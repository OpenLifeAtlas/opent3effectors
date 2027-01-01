#!/usr/bin/env python3
"""Build compact client-side protein similarity database for OpenT3Effectors.

Exports one representative T3SS-backed effector (highest assembly_count) per
MMseqs2 90% sequence cluster from the read-only `t3e_refseq_pangenome` SQLite
(`mode=ro&immutable=1`) into `portal/data/sim_db.js` (lazy-loaded ONLY when
the user opens the Similarity tab).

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
OUT_PATH = WORKSPACE_ROOT / "portal" / "data" / "sim_db.js"
DEFAULT_SQLITE = WORKSPACE_ROOT.parent / "t3e_refseq_pangenome" / "results" / "t3e_pangenome.sqlite"


def _dict_id(table: list[str], idx: dict[str, int], val: str) -> int:
    i = idx.get(val)
    if i is None:
        i = len(table)
        table.append(val)
        idx[val] = i
    return i


def main() -> None:
    parser = argparse.ArgumentParser(description="Build lazy client-side similarity DB for AllT3Effectors clusters.")
    parser.add_argument("--source-sqlite", type=pathlib.Path, default=DEFAULT_SQLITE)
    args = parser.parse_args()

    src = args.source_sqlite.resolve()
    if not src.is_file():
        raise FileNotFoundError(f"Source pangenome SQLite not found: {src.name}")

    uri = f"file:{src}?mode=ro&immutable=1"
    con = sqlite3.connect(uri, uri=True)
    con.row_factory = sqlite3.Row

    # Count T3SS-backed members per MMseqs2 90% cluster
    cluster_t3ss_counts = collections.Counter()
    for r in con.execute("SELECT mmseqs_cluster_rep, COUNT(*) AS n FROM effectors WHERE t3ss_backed = 1 GROUP BY mmseqs_cluster_rep"):
        cluster_t3ss_counts[str(r["mmseqs_cluster_rep"] or "")] = int(r["n"])

    # Pick highest-assembly T3SS-backed member per cluster
    families: list[str] = []
    fam_idx: dict[str, int] = {}
    hosts: list[str] = []
    host_idx: dict[str, int] = {}
    species: list[str] = []
    sp_idx: dict[str, int] = {}

    seen_clusters: set[str] = set()
    rows: list[list[Any]] = []
    total_aa = 0

    for r in con.execute("""
        SELECT
            e.refseq_id, e.mmseqs_cluster_rep, e.mmseqs_cluster_size,
            e.assembly_count, e.name, e.family, e.host_category,
            e.representative_species, el.uniprot_id, el.afdb_available,
            s.aa_sequence
        FROM effectors e
        LEFT JOIN external_links el ON e.refseq_id = el.refseq_id
        JOIN sequences s ON e.sequence_hash = s.sequence_hash
        WHERE e.t3ss_backed = 1
        ORDER BY e.mmseqs_cluster_rep, e.assembly_count DESC, e.refseq_id
    """):
        rep = str(r["mmseqs_cluster_rep"] or r["refseq_id"])
        if rep in seen_clusters:
            continue
        seq = str(r["aa_sequence"] or "").strip().upper()
        if not seq:
            continue
        seen_clusters.add(rep)
        total_aa += len(seq)

        rid = str(r["refseq_id"])
        name = str(r["name"] or "").strip() or rid
        fam = str(r["family"] or "").strip() or "Unassigned"
        host = str(r["host_category"] or "").strip() or "unclassified"
        sp = str(r["representative_species"] or "").strip() or "Unknown"
        uid = str(r["uniprot_id"] or "").strip()
        afdb = 1 if r["afdb_available"] else 0
        rows.append([
            rid,
            rep,
            cluster_t3ss_counts.get(rep, 1),
            int(r["mmseqs_cluster_size"] or 1),
            name,
            _dict_id(families, fam_idx, fam),
            _dict_id(hosts, host_idx, host),
            _dict_id(species, sp_idx, sp),
            uid,
            afdb,
            seq,
        ])

    con.close()

    # Sort descending by cluster member count so common families sit first
    rows.sort(key=lambda x: (-x[2], -x[3], x[0]))

    payload = {
        "families": families,
        "hosts": hosts,
        "species": species,
        "total_clusters": len(rows),
        "total_t3ss_backed_covered": sum(x[2] for x in rows),
        "rows": rows,
    }
    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    txt = "window.OT3E_SIM_DB=" + json.dumps(payload, separators=(",", ":"), ensure_ascii=False) + ";\n"
    OUT_PATH.write_text(txt, encoding="utf-8")
    print(f"Wrote {OUT_PATH.relative_to(WORKSPACE_ROOT)} ({OUT_PATH.stat().st_size/1e6:.2f} MB)")
    print(f"  Clusters: {len(rows):,} | T3SS-backed covered: {sum(x[2] for x in rows):,} | Total AA: {total_aa:,}")


if __name__ == "__main__":
    main()
