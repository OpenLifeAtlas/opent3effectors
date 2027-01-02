#!/usr/bin/env python3
"""Build AllT3Effectors (Phase 4) from t3e_refseq_pangenome (read-only).

Connects cleanly via SQLite immutable read-only URI (`mode=ro&immutable=1`),
never modifies the source database, and writes portable relative-path outputs
inside `allt3effectors/`:
  - allt3effectors/data/allt3effectors_summary.json
  - allt3effectors/data/allt3effectors_families.json
  - allt3effectors/data/allt3effectors_genera.json
  - allt3effectors/data/allt3effectors_structural_clusters.json
  - allt3effectors/data/allt3effectors_t3ss_backed.tsv.gz (all 55,435 T3SS-backed effectors)
  - allt3effectors/data/allt3effectors_t3ss_backed.faa.gz (all 55,435 T3SS-backed AA sequences)
  - allt3effectors/data/allt3effectors_uniprot_map.json (compact UniProt->WP_ cross-link map for RefT3Effectors)
  - allt3effectors/SOURCES.md

Python 3 standard library only. Zero hardcoded absolute user paths.
"""

from __future__ import annotations

import argparse
import collections
import datetime as dt
import gzip
import json
import pathlib
import sqlite3
from typing import Any

WORKSPACE_ROOT = pathlib.Path(__file__).resolve().parents[2]
OUT_DIR = WORKSPACE_ROOT / "allt3effectors"
DATA_DIR = OUT_DIR / "data"
DEFAULT_SQLITE = WORKSPACE_ROOT.parent / "t3e_refseq_pangenome" / "results" / "t3e_pangenome.sqlite"


def main() -> None:
    parser = argparse.ArgumentParser(description="Build AllT3Effectors (Phase 4) from t3e_refseq_pangenome SQLite (read-only).")
    parser.add_argument("--source-sqlite", type=pathlib.Path, default=DEFAULT_SQLITE)
    args = parser.parse_args()

    src = args.source_sqlite.resolve()
    if not src.is_file():
        raise FileNotFoundError(f"Source pangenome SQLite not found: {src.name}")

    DATA_DIR.mkdir(parents=True, exist_ok=True)
    uri = f"file:{src}?mode=ro&immutable=1"
    con = sqlite3.connect(uri, uri=True)
    con.row_factory = sqlite3.Row

    # 1. Headline counts
    total_genomes = con.execute("SELECT COUNT(*) FROM genomes").fetchone()[0]
    total_proteome_seqs = con.execute("SELECT SUM(COALESCE(proteome_seqs, 0)) FROM genomes").fetchone()[0]
    genomes_with_hits = con.execute("SELECT COUNT(*) FROM genomes WHERE (COALESCE(diamond_hits,0) + COALESCE(kw_only_hits,0)) > 0").fetchone()[0]
    total_effectors = con.execute("SELECT COUNT(*) FROM effectors").fetchone()[0]
    t3ss_backed = con.execute("SELECT COUNT(*) FROM effectors WHERE t3ss_backed = 1").fetchone()[0]
    distinct_seqs = con.execute("SELECT COUNT(*) FROM sequences").fetchone()[0]
    novel_wp = con.execute("SELECT COUNT(*) FROM effectors WHERE novel_vs_ref_wp = 1").fetchone()[0]
    novel_seq = con.execute("SELECT COUNT(*) FROM effectors WHERE novel_vs_ref_seq = 1").fetchone()[0]
    novel_t3ss_backed = con.execute("SELECT COUNT(*) FROM effectors WHERE novel_vs_ref_wp = 1 AND t3ss_backed = 1").fetchone()[0]
    draft_only = con.execute("SELECT COUNT(*) FROM effectors WHERE has_draft_only = 1").fetchone()[0]
    total_clusters = con.execute("SELECT COUNT(*) FROM mmseqs_clusters WHERE is_rep = 1").fetchone()[0]
    total_ext_links = con.execute("SELECT COUNT(*) FROM external_links").fetchone()[0]
    uniprot_mapped = con.execute("SELECT COUNT(*) FROM external_links WHERE uniprot_id IS NOT NULL AND uniprot_id != ''").fetchone()[0]
    swissprot_cnt = con.execute("SELECT COUNT(*) FROM external_links WHERE uniprot_reviewed = 1 OR uniprot_reviewed = 'true' OR uniprot_reviewed = 'reviewed'").fetchone()[0]
    afdb_cnt = con.execute("SELECT COUNT(*) FROM external_links WHERE afdb_available = 1").fetchone()[0]
    struct_models = con.execute("SELECT COUNT(*) FROM structural_models").fetchone()[0]
    struct_units = con.execute("SELECT COUNT(*) FROM structural_units").fetchone()[0]
    struct_clusters = con.execute("SELECT COUNT(*) FROM structural_clusters").fetchone()[0]
    novel_folds = con.execute("SELECT COUNT(*) FROM structural_clusters WHERE is_novel_vs_pdb = 1").fetchone()[0]

    # Breakdowns
    by_clade = {
        str(r["clade"] or "unknown"): int(r["n"])
        for r in con.execute("SELECT clade, COUNT(*) AS n FROM genomes GROUP BY clade ORDER BY n DESC")
    }
    by_clade_proteins = {
        str(r["clade"] or "unknown"): int(r["p"])
        for r in con.execute("SELECT clade, SUM(COALESCE(proteome_seqs, 0)) AS p FROM genomes GROUP BY clade ORDER BY p DESC")
    }
    by_assembly_level = {
        str(r["assembly_level"] or "unknown"): int(r["n"])
        for r in con.execute("SELECT assembly_level, COUNT(*) AS n FROM genomes GROUP BY assembly_level ORDER BY n DESC")
    }
    by_tier = {
        str(r["tier"] or "unknown"): int(r["n"])
        for r in con.execute("SELECT tier, COUNT(*) AS n FROM genomes GROUP BY tier ORDER BY tier")
    }
    eff_by_host = {
        str(r["host_category"] or "unknown"): int(r["n"])
        for r in con.execute("SELECT host_category, COUNT(*) AS n FROM effectors WHERE t3ss_backed = 1 GROUP BY host_category ORDER BY n DESC")
    }
    eff_by_ev = {
        str(r["evidence_level"] or "unknown"): int(r["n"])
        for r in con.execute("SELECT evidence_level, COUNT(*) AS n FROM effectors WHERE t3ss_backed = 1 GROUP BY evidence_level ORDER BY n DESC")
    }

    # 2. Families summary (T3SS-backed focus + total count)
    families: list[dict[str, Any]] = []
    for r in con.execute("""
        SELECT
            COALESCE(NULLIF(e.family, ''), 'Unassigned') AS family,
            COUNT(*) AS total_proteins,
            SUM(CASE WHEN e.t3ss_backed = 1 THEN 1 ELSE 0 END) AS t3ss_backed_proteins,
            SUM(CASE WHEN e.novel_vs_ref_wp = 1 AND e.t3ss_backed = 1 THEN 1 ELSE 0 END) AS novel_t3ss_backed,
            COUNT(DISTINCT e.mmseqs_cluster_rep) AS clusters_90,
            COUNT(DISTINCT e.representative_genus) AS genera_count,
            SUM(COALESCE(e.assembly_count, 0)) AS assembly_occurrences,
            SUM(CASE WHEN el.uniprot_id IS NOT NULL AND el.uniprot_id != '' THEN 1 ELSE 0 END) AS uniprot_mapped,
            SUM(CASE WHEN el.afdb_available = 1 THEN 1 ELSE 0 END) AS afdb_models,
            GROUP_CONCAT(DISTINCT e.host_category) AS host_categories
        FROM effectors e
        LEFT JOIN external_links el ON e.refseq_id = el.refseq_id
        GROUP BY COALESCE(NULLIF(e.family, ''), 'Unassigned')
        ORDER BY t3ss_backed_proteins DESC, total_proteins DESC
    """):
        hcs = sorted({x.strip() for x in str(r["host_categories"] or "").split(",") if x.strip()})
        families.append({
            "family": r["family"],
            "total_proteins": int(r["total_proteins"]),
            "t3ss_backed_proteins": int(r["t3ss_backed_proteins"]),
            "novel_t3ss_backed": int(r["novel_t3ss_backed"]),
            "clusters_90": int(r["clusters_90"]),
            "genera_count": int(r["genera_count"]),
            "assembly_occurrences": int(r["assembly_occurrences"]),
            "uniprot_mapped": int(r["uniprot_mapped"]),
            "afdb_models": int(r["afdb_models"]),
            "host_categories": hcs,
        })

    # 3. Genera summary (top + full T3SS-backed breakdown)
    genera: list[dict[str, Any]] = []
    for r in con.execute("""
        SELECT
            COALESCE(NULLIF(e.representative_genus, ''), 'Unknown') AS genus,
            COUNT(*) AS total_proteins,
            SUM(CASE WHEN e.t3ss_backed = 1 THEN 1 ELSE 0 END) AS t3ss_backed_proteins,
            SUM(CASE WHEN e.novel_vs_ref_wp = 1 AND e.t3ss_backed = 1 THEN 1 ELSE 0 END) AS novel_t3ss_backed,
            COUNT(DISTINCT e.mmseqs_cluster_rep) AS clusters_90,
            COUNT(DISTINCT COALESCE(NULLIF(e.family, ''), 'Unassigned')) AS families_count,
            SUM(CASE WHEN el.afdb_available = 1 THEN 1 ELSE 0 END) AS afdb_models,
            GROUP_CONCAT(DISTINCT e.host_category) AS host_categories,
            GROUP_CONCAT(DISTINCT e.clade_any) AS clades
        FROM effectors e
        LEFT JOIN external_links el ON e.refseq_id = el.refseq_id
        GROUP BY COALESCE(NULLIF(e.representative_genus, ''), 'Unknown')
        HAVING t3ss_backed_proteins > 0
        ORDER BY t3ss_backed_proteins DESC, total_proteins DESC
    """):
        genera.append({
            "genus": r["genus"],
            "total_proteins": int(r["total_proteins"]),
            "t3ss_backed_proteins": int(r["t3ss_backed_proteins"]),
            "novel_t3ss_backed": int(r["novel_t3ss_backed"]),
            "clusters_90": int(r["clusters_90"]),
            "families_count": int(r["families_count"]),
            "afdb_models": int(r["afdb_models"]),
            "host_categories": sorted({x.strip() for x in str(r["host_categories"] or "").split(",") if x.strip()}),
            "clades": sorted({x.strip() for x in str(r["clades"] or "").split(",") if x.strip()}),
        })

    # 4. Structural cluster summaries (quantitative metadata only, source attributed cleanly)
    sclusters: list[dict[str, Any]] = []
    for r in con.execute("""
        SELECT
            cluster_rep, cluster_size, is_singleton, rep_domain_id, rep_dom_len, rep_mean_plddt,
            rep_refseq_id, rep_name, rep_family, host_categories, n_host_categories,
            genera_count, top_genera, families, novel_t3e_members, new_afdb_members,
            is_novel_vs_pdb, top_pdb_target, top_pdb_tmscore, top_pdb_lddt, top_pdb_header, fold_class
        FROM structural_clusters
        ORDER BY cluster_size DESC, rep_mean_plddt DESC
    """):
        sclusters.append({k: r[k] for k in r.keys()})

    # 5. Export full T3SS-backed catalog as compact gzipped TSV + gzipped FASTA + UniProt cross-link map
    tsv_path = DATA_DIR / "allt3effectors_t3ss_backed.tsv.gz"
    fasta_path = DATA_DIR / "allt3effectors_t3ss_backed.faa.gz"
    cols = [
        "refseq_id", "name", "family", "host_category", "representative_genus",
        "representative_species", "representative_strain", "seq_len", "sequence_hash",
        "assembly_count", "strain_count", "pathovar_count", "mmseqs_cluster_rep",
        "mmseqs_cluster_size", "evidence_level", "novel_vs_ref_wp", "novel_vs_ref_seq",
        "has_draft_only", "clade_any", "uniprot_id", "uniprot_reviewed", "afdb_available",
        "afdb_global_plddt", "pdb_ids",
    ]
    def _clean_tok(v: Any, fallback: str = "unknown") -> str:
        s = " ".join(str(v or "").split()).strip()
        return s.replace(" ", "_").replace("|", "/") if s else fallback

    uniprot_map: dict[str, dict[str, Any]] = {}
    exported_rows = 0
    exported_fasta_rows = 0
    with open(tsv_path, "wb") as raw_tsv, \
            gzip.GzipFile(filename="", mode="wb", fileobj=raw_tsv, mtime=0, compresslevel=6) as gz_bin, \
            open(fasta_path, "wb") as raw_faa, \
            gzip.GzipFile(filename="", mode="wb", fileobj=raw_faa, mtime=0, compresslevel=6) as faa_gz:
        gz_bin.write(("\t".join(cols) + "\n").encode("utf-8"))
        for r in con.execute("""
            SELECT
                e.refseq_id, e.name, e.family, e.host_category, e.representative_genus,
                e.representative_species, e.representative_strain, e.seq_len, e.sequence_hash,
                e.assembly_count, e.strain_count, e.pathovar_count, e.mmseqs_cluster_rep,
                e.mmseqs_cluster_size, e.evidence_level, e.novel_vs_ref_wp, e.novel_vs_ref_seq,
                e.has_draft_only, e.clade_any, el.uniprot_id, el.uniprot_reviewed,
                el.afdb_available, el.afdb_global_plddt, el.pdb_ids, s.aa_sequence
            FROM effectors e
            LEFT JOIN external_links el ON e.refseq_id = el.refseq_id
            LEFT JOIN sequences s ON e.sequence_hash = s.sequence_hash
            WHERE e.t3ss_backed = 1
            ORDER BY e.assembly_count DESC, e.refseq_id
        """):
            vals = ["" if r[c] is None else str(r[c]).replace("\t", " ").replace("\n", " ") for c in cols]
            gz_bin.write(("\t".join(vals) + "\n").encode("utf-8"))
            exported_rows += 1

            seq = str(r["aa_sequence"] or "").strip().upper()
            if seq:
                meta = [
                    _clean_tok(r["name"], "unnamed"),
                    _clean_tok(r["host_category"], "unclassified"),
                    _clean_tok(r["representative_species"], "unknown_species"),
                    f"family={_clean_tok(r['family'], 'Unassigned')}",
                    f"len={len(seq)}",
                    f"assemblies={int(r['assembly_count'] or 0)}",
                    f"mmseqs90={_clean_tok(r['mmseqs_cluster_rep'], r['refseq_id'])}",
                ]
                uid_hdr = str(r["uniprot_id"] or "").strip()
                if uid_hdr:
                    meta.append(f"uniprot={_clean_tok(uid_hdr)}")
                header = f">{r['refseq_id']} {'|'.join(meta)}\n"
                wrapped = "\n".join(seq[i:i + 60] for i in range(0, len(seq), 60)) + "\n"
                faa_gz.write((header + wrapped).encode("utf-8"))
                exported_fasta_rows += 1

            uid = str(r["uniprot_id"] or "").strip()
            if uid:
                prev = uniprot_map.get(uid)
                asm = int(r["assembly_count"] or 0)
                if prev is None:
                    uniprot_map[uid] = {
                        "refseq_id": r["refseq_id"],
                        "assembly_count": asm,
                        "mmseqs_cluster_rep": r["mmseqs_cluster_rep"],
                        "mmseqs_cluster_size": int(r["mmseqs_cluster_size"] or 1),
                        "afdb_available": bool(r["afdb_available"]),
                        "afdb_global_plddt": r["afdb_global_plddt"],
                        "n_wp_ids": 1,
                    }
                else:
                    prev["n_wp_ids"] += 1
                    prev["assembly_count"] += asm
                    if int(r["mmseqs_cluster_size"] or 1) > prev["mmseqs_cluster_size"]:
                        prev["mmseqs_cluster_rep"] = r["mmseqs_cluster_rep"]
                        prev["mmseqs_cluster_size"] = int(r["mmseqs_cluster_size"] or 1)

    if exported_fasta_rows != exported_rows:
        raise RuntimeError(f"FASTA row mismatch: {exported_fasta_rows} sequences for {exported_rows} T3SS-backed effectors")

    con.close()

    summary = {
        "generated_at_utc": dt.datetime.now(dt.timezone.utc).isoformat(),
        "source_dataset": "t3e_refseq_pangenome/results/t3e_pangenome.sqlite (read-only)",
        "genomes": {
            "total_assemblies_harvested": total_genomes,
            "total_proteome_proteins_scanned": total_proteome_seqs,
            "assemblies_with_t3e_hits": genomes_with_hits,
            "by_clade": by_clade,
            "by_clade_proteins": by_clade_proteins,
            "by_assembly_level": by_assembly_level,
            "by_tier": by_tier,
        },
        "effectors": {
            "total_unique_protein_ids": total_effectors,
            "t3ss_backed_protein_ids": t3ss_backed,
            "t3ss_negative_paralogs_or_orphans": total_effectors - t3ss_backed,
            "distinct_aa_sequences": distinct_seqs,
            "novel_vs_ref_wp": novel_wp,
            "novel_vs_ref_seq": novel_seq,
            "novel_t3ss_backed_wp": novel_t3ss_backed,
            "draft_only_effectors": draft_only,
            "mmseqs_90_clusters": total_clusters,
            "t3ss_backed_by_host_category": eff_by_host,
            "t3ss_backed_by_evidence_level": eff_by_ev,
            "families_count": len(families),
            "t3ss_backed_genera_count": len(genera),
        },
        "external_links": {
            "total_rows": total_ext_links,
            "uniprot_mapped_rows": uniprot_mapped,
            "unique_uniprot_ids_t3ss_backed": len(uniprot_map),
            "swissprot_reviewed_rows": swissprot_cnt,
            "afdb_available_rows": afdb_cnt,
        },
        "structural_annotations": {
            "afdb_models_sliced": struct_models,
            "domains_plddt_ge70_len_ge40": struct_units,
            "foldseek_tm05_clusters": struct_clusters,
            "novel_folds_vs_pdb_tm_lt_05": novel_folds,
        },
        "exported_files": {
            "summary": "allt3effectors/data/allt3effectors_summary.json",
            "families": "allt3effectors/data/allt3effectors_families.json",
            "genera": "allt3effectors/data/allt3effectors_genera.json",
            "structural_clusters": "allt3effectors/data/allt3effectors_structural_clusters.json",
            "t3ss_backed_catalog_gz": "allt3effectors/data/allt3effectors_t3ss_backed.tsv.gz",
            "t3ss_backed_fasta_gz": "allt3effectors/data/allt3effectors_t3ss_backed.faa.gz",
            "uniprot_crosslink_map": "allt3effectors/data/allt3effectors_uniprot_map.json",
        },
        "exported_t3ss_backed_rows": exported_rows,
        "exported_t3ss_backed_fasta_rows": exported_fasta_rows,
        "exported_t3ss_backed_tsv_bytes": tsv_path.stat().st_size,
        "exported_t3ss_backed_fasta_bytes": fasta_path.stat().st_size,
    }

    (DATA_DIR / "allt3effectors_summary.json").write_text(json.dumps(summary, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    (DATA_DIR / "allt3effectors_families.json").write_text(json.dumps(families, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    (DATA_DIR / "allt3effectors_genera.json").write_text(json.dumps(genera, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    (DATA_DIR / "allt3effectors_structural_clusters.json").write_text(json.dumps(sclusters, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    (DATA_DIR / "allt3effectors_uniprot_map.json").write_text(json.dumps(uniprot_map, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    # SOURCES.md
    src_md = [
        "# AllT3Effectors Data Sources (Phase 4)",
        "",
        "Populated read-only from the sibling `t3e_refseq_pangenome` RefSeq pangenome harvest (`mode=ro&immutable=1`; source database untouched).",
        "",
        "## Headline Counts",
        f"- RefSeq assemblies harvested: **{total_genomes:,}** (`{genomes_with_hits:,}` with hits; **`{total_proteome_seqs:,}`** total proteins scanned)",
        f"- Unique effector protein IDs: **{total_effectors:,}** (`{distinct_seqs:,}` distinct AA sequences)",
        f"- T3SS-backed effectors exported: **{t3ss_backed:,}** (`{novel_t3ss_backed:,}` novel vs. initial reference DB; catalog: `allt3effectors_t3ss_backed.tsv.gz`, sequences: `allt3effectors_t3ss_backed.faa.gz`)",
        f"- MMseqs2 90% sequence clusters: **{total_clusters:,}**",
        f"- External links: **{total_ext_links:,}** rows (`{uniprot_mapped:,}` UniProtKB, `{afdb_cnt:,}` AFDB models)",
        f"- Structural domain annotations: **{struct_models:,}** AFDB models → **{struct_units:,}** domains → **{struct_clusters:,}** Foldseek clusters (`{novel_folds:,}` novel vs. PDB)",
        f"- Families: **{len(families):,}** | T3SS-backed genera: **{len(genera):,}**",
        "",
        "## Top 15 T3SS-Backed Genera",
        "",
        "| Genus | T3SS-Backed | Novel | 90% Clusters | Families | AFDB Models | Host Categories |",
        "| --- | ---: | ---: | ---: | ---: | ---: | --- |",
    ]
    for g in genera[:15]:
        src_md.append(f"| *{g['genus']}* | {g['t3ss_backed_proteins']:,} | {g['novel_t3ss_backed']:,} | {g['clusters_90']:,} | {g['families_count']} | {g['afdb_models']} | {', '.join(g['host_categories'])} |")
    src_md.append("")
    (OUT_DIR / "SOURCES.md").write_text("\n".join(src_md), encoding="utf-8")

    print("=== AllT3Effectors Build Summary ===")
    print(json.dumps(summary["effectors"], indent=2))
    print(f"Exported {exported_rows:,} T3SS-backed rows -> {tsv_path.name} ({tsv_path.stat().st_size//1024:,} KB)")
    print(f"Exported {exported_fasta_rows:,} T3SS-backed AA sequences -> {fasta_path.name} ({fasta_path.stat().st_size/1048576:.2f} MiB)")
    print(f"Unique UniProt cross-links: {len(uniprot_map):,} | Families: {len(families)} | Genera: {len(genera)}")


if __name__ == "__main__":
    main()
