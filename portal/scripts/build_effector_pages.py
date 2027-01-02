#!/usr/bin/env python3
"""Build static sharded effector pages and lazy index for AllT3Effectors (55,435 T3SS-backed effectors).

Reads strictly read-only from the sibling `t3e_refseq_pangenome` SQLite (`mode=ro&immutable=1`)
and `reft3effectors/data/reft3effectors.json` for cross-pillar links.

Emits portable, relative-path static JS payloads that work over BOTH `http(s)://` (GitHub Pages)
and offline `file://` with zero CORS requirements:
  - portal/data/allt3_index.js            (lazy-loaded dictionary-encoded search/filter index)
  - portal/data/effectors/s_00.js..s_ff.js (256 FNV-1a shards containing full metadata + AA sequences)

Python 3 standard library only. Zero hardcoded absolute user paths.
"""

from __future__ import annotations

import argparse
import collections
import json
import pathlib
import sqlite3
from typing import Any

WORKSPACE_ROOT = pathlib.Path(__file__).resolve().parents[2]
PORTAL_DATA_DIR = WORKSPACE_ROOT / "portal" / "data"
SHARDS_DIR = PORTAL_DATA_DIR / "effectors"
DEFAULT_SQLITE = WORKSPACE_ROOT.parent / "t3e_refseq_pangenome" / "results" / "t3e_pangenome.sqlite"
DEFAULT_REF_JSON = WORKSPACE_ROOT / "reft3effectors" / "data" / "reft3effectors.json"

N_SHARDS = 256


def fnv1a_256(s: str) -> int:
    """Deterministic unsigned 32-bit FNV-1a hash modulo 256 (exact match to JS)."""
    h = 2166136261
    for ch in s.encode("utf-8"):
        h ^= ch
        h = (h * 16777619) & 0xFFFFFFFF
    return h & 0xFF


def _dict_id(table: list[str], index: dict[str, int], val: str) -> int:
    idx = index.get(val)
    if idx is None:
        idx = len(table)
        table.append(val)
        index[val] = idx
    return idx


def main() -> None:
    parser = argparse.ArgumentParser(description="Build sharded AllT3Effectors pages and index.")
    parser.add_argument("--source-sqlite", type=pathlib.Path, default=DEFAULT_SQLITE)
    parser.add_argument("--ref-json", type=pathlib.Path, default=DEFAULT_REF_JSON)
    args = parser.parse_args()

    src = args.source_sqlite.resolve()
    if not src.is_file():
        raise FileNotFoundError(f"Source pangenome SQLite not found: {src.name}")

    # Build RefT3Effectors cross-link maps
    refseq_to_ref: dict[str, str] = {}
    uniprot_to_ref: dict[str, str] = {}
    if args.ref_json.is_file():
        ref_items = json.loads(args.ref_json.read_text(encoding="utf-8"))
        for item in ref_items:
            rid = str(item.get("ref_id") or "").strip()
            if not rid:
                continue
            pg = item.get("pangenome_link") or {}
            pg_wp = str(pg.get("refseq_id") or "").strip()
            if pg_wp and pg_wp not in refseq_to_ref:
                refseq_to_ref[pg_wp] = rid
            for wp in item.get("refseq_ids") or []:
                wp_s = str(wp or "").strip()
                if wp_s and wp_s not in refseq_to_ref:
                    refseq_to_ref[wp_s] = rid
            uid = str(item.get("uniprot_id") or "").strip()
            if uid and uid not in uniprot_to_ref:
                uniprot_to_ref[uid] = rid

    SHARDS_DIR.mkdir(parents=True, exist_ok=True)
    uri = f"file:{src}?mode=ro&immutable=1"
    con = sqlite3.connect(uri, uri=True)
    con.row_factory = sqlite3.Row

    # Preload structural units keyed by refseq_id
    su_by_refseq: dict[str, list[list[Any]]] = collections.defaultdict(list)
    for r in con.execute("""
        SELECT
            refseq_id, domain_id, start_res, end_res, dom_len, mean_plddt,
            cluster_rep, cluster_size, is_novel_vs_pdb, top_pdb_target,
            top_pdb_tmscore, top_pdb_header, fold_class
        FROM structural_units
        ORDER BY refseq_id, domain_idx, start_res
    """):
        su_by_refseq[str(r["refseq_id"])].append([
            r["domain_id"] or "",
            int(r["start_res"] or 0),
            int(r["end_res"] or 0),
            int(r["dom_len"] or 0),
            round(float(r["mean_plddt"]), 2) if r["mean_plddt"] is not None else None,
            r["cluster_rep"] or "",
            int(r["cluster_size"] or 0),
            1 if r["is_novel_vs_pdb"] else 0,
            r["top_pdb_target"] or "",
            round(float(r["top_pdb_tmscore"]), 3) if r["top_pdb_tmscore"] is not None else None,
            str(r["top_pdb_header"] or "")[:120],
            r["fold_class"] or "",
        ])

    shards: list[dict[str, dict[str, Any]]] = [{} for _ in range(N_SHARDS)]
    families: list[str] = []
    fam_idx: dict[str, int] = {}
    hosts: list[str] = []
    host_idx: dict[str, int] = {}
    genera: list[str] = []
    gen_idx: dict[str, int] = {}
    species: list[str] = []
    sp_idx: dict[str, int] = {}
    evidence: list[str] = []
    ev_idx: dict[str, int] = {}
    descriptions: list[str] = []
    desc_idx: dict[str, int] = {}
    index_rows: list[list[Any]] = []

    count = 0
    missing_seq = 0
    non_ascii = 0
    t3ss_ids = {
        str(x[0])
        for x in con.execute("SELECT refseq_id FROM effectors WHERE t3ss_backed = 1")
    }

    for r in con.execute("""
        SELECT
            e.refseq_id, e.sequence_hash, e.seq_len, e.t3ss_markers_any,
            e.assembly_count, e.strain_count, e.pathovar_count,
            e.representative_assembly, e.representative_taxid,
            e.representative_genus, e.representative_species,
            e.representative_strain, e.representative_infra, e.clade_any,
            e.name, e.family, e.host_category, e.evidence_level,
            e.source_database, e.best_bitscore, e.search_hit_meta,
            e.description, e.reference_note, e.novel_vs_ref_wp,
            e.novel_vs_ref_seq, e.has_draft_only,
            e.mmseqs_cluster_rep, e.mmseqs_cluster_size,
            e.assemblies_sample, e.species_sample, e.strains_sample,
            e.genera_sample,
            el.uniprot_id, el.uniprot_reviewed, el.afdb_url,
            el.afdb_available, el.afdb_global_plddt, el.afdb_model_version,
            el.pdb_ids,
            s.aa_sequence
        FROM effectors e
        LEFT JOIN external_links el ON e.refseq_id = el.refseq_id
        LEFT JOIN sequences s ON e.sequence_hash = s.sequence_hash
        WHERE e.t3ss_backed = 1
        ORDER BY e.assembly_count DESC, e.refseq_id
    """):
        rid = str(r["refseq_id"])
        if not rid.isascii():
            non_ascii += 1
        seq = str(r["aa_sequence"] or "").strip().upper()
        if not seq:
            missing_seq += 1
            continue

        b = fnv1a_256(rid)
        shard_hex = f"{b:02x}"
        name = str(r["name"] or "").strip() or rid
        fam = str(r["family"] or "").strip() or "Unassigned"
        host = str(r["host_category"] or "").strip() or "unclassified"
        genus = str(r["representative_genus"] or "").strip() or "Unknown"
        sp = str(r["representative_species"] or "").strip() or "Unknown"
        ev = str(r["evidence_level"] or "").strip() or "unknown"
        uid = str(r["uniprot_id"] or "").strip()
        rep = str(r["mmseqs_cluster_rep"] or "").strip() or rid
        afdb = 1 if r["afdb_available"] else 0
        novel = 1 if r["novel_vs_ref_wp"] else 0
        ref_id = refseq_to_ref.get(rid) or (uniprot_to_ref.get(uid) if uid else "") or ""

        rec: dict[str, Any] = {
            "n": name,
            "f": fam,
            "hc": host,
            "g": genus,
            "sp": sp,
            "len": len(seq),
            "h": str(r["sequence_hash"] or ""),
            "asmc": int(r["assembly_count"] or 0),
            "strc": int(r["strain_count"] or 0),
            "pvc": int(r["pathovar_count"] or 0),
            "rep": rep,
            "rep_ok": 1 if rep in t3ss_ids else 0,
            "cs": int(r["mmseqs_cluster_size"] or 1),
            "ev": ev,
            "nwp": novel,
            "nseq": 1 if r["novel_vs_ref_seq"] else 0,
            "draft": 1 if r["has_draft_only"] else 0,
            "seq": seq,
        }
        # Optional fields omitted when empty to keep shards lean
        opt_str = [
            ("st", r["representative_strain"]),
            ("inf", r["representative_infra"]),
            ("asm", r["representative_assembly"]),
            ("cl", r["clade_any"]),
            ("db", r["source_database"]),
            ("meta", r["search_hit_meta"]),
            ("desc", r["description"]),
            ("note", r["reference_note"]),
            ("mk", r["t3ss_markers_any"]),
            ("gs", r["genera_sample"]),
            ("sps", r["species_sample"]),
            ("asms", r["assemblies_sample"]),
            ("uid", uid),
            ("afurl", r["afdb_url"]),
            ("afver", r["afdb_model_version"]),
            ("pdb", r["pdb_ids"]),
            ("ref", ref_id),
        ]
        for k, v in opt_str:
            sv = str(v or "").strip()
            if sv:
                rec[k] = sv
        if r["representative_taxid"]:
            rec["tax"] = int(r["representative_taxid"])
        if r["best_bitscore"] is not None:
            rec["bs"] = round(float(r["best_bitscore"]), 1)
        if r["uniprot_reviewed"] in (1, "1", True, "true", "reviewed"):
            rec["rev"] = 1
        if afdb:
            rec["afdb"] = 1
        if r["afdb_global_plddt"] is not None:
            rec["plddt"] = round(float(r["afdb_global_plddt"]), 2)
        if rid in su_by_refseq:
            rec["su"] = su_by_refseq[rid]

        shards[b][rid] = rec

        index_rows.append([
            rid,
            name,
            _dict_id(families, fam_idx, fam),
            _dict_id(hosts, host_idx, host),
            _dict_id(genera, gen_idx, genus),
            _dict_id(species, sp_idx, sp),
            len(seq),
            int(r["assembly_count"] or 0),
            rep,
            int(r["mmseqs_cluster_size"] or 1),
            _dict_id(evidence, ev_idx, ev),
            uid,
            afdb,
            novel,
            shard_hex,
            _dict_id(descriptions, desc_idx, str(r["description"] or "").strip()),
        ])
        count += 1

    con.close()

    if missing_seq or non_ascii:
        raise RuntimeError(f"Integrity failure: missing_seq={missing_seq}, non_ascii={non_ascii}")

    # Write 256 shard scripts
    total_shard_bytes = 0
    min_b, max_b = 10**12, 0
    for i, bucket in enumerate(shards):
        hx = f"{i:02x}"
        out = SHARDS_DIR / f"s_{hx}.js"
        payload = json.dumps(bucket, separators=(",", ":"), ensure_ascii=False)
        txt = f'(window.OT3E_SHARDS=window.OT3E_SHARDS||{{}})["{hx}"]={payload};\n'
        out.write_text(txt, encoding="utf-8")
        sz = out.stat().st_size
        total_shard_bytes += sz
        if sz < min_b:
            min_b = sz
        if sz > max_b:
            max_b = sz

    # Write lazy-loaded compact index script
    index_payload = {
        "families": families,
        "hosts": hosts,
        "genera": genera,
        "species": species,
        "evidence": evidence,
        "descriptions": descriptions,
        "total": count,
        "rows": index_rows,
    }
    index_path = PORTAL_DATA_DIR / "allt3_index.js"
    idx_txt = "window.OT3E_ALL_INDEX=" + json.dumps(index_payload, separators=(",", ":"), ensure_ascii=False) + ";\n"
    index_path.write_text(idx_txt, encoding="utf-8")

    print(f"Wrote {N_SHARDS} shards -> portal/data/effectors/s_00.js..s_ff.js")
    print(f"  Total effectors: {count:,} | Shard size min/avg/max: {min_b//1024} / {(total_shard_bytes//N_SHARDS)//1024} / {max_b//1024} KB (total {total_shard_bytes/1e6:.1f} MB)")
    print(f"Wrote lazy index -> portal/data/allt3_index.js ({index_path.stat().st_size/1e6:.2f} MB)")
    print(f"Cross-linked to RefT3Effectors: {sum(1 for sh in shards for rec in sh.values() if rec.get('ref')):,} effectors")


if __name__ == "__main__":
    main()
