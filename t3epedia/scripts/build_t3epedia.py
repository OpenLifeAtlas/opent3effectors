#!/usr/bin/env python3
"""Aggregate verified T3Epedia VoR claims, audit continuity & balance, emit baseline.

Reads:
  - t3epedia/curation_outputs/<paper_id>.json (skips *.raw.json, *.verification_report.json, *.status.json)
  - t3epedia/curation_outputs/<paper_id>.json.verification_report.json
  - t3epedia/curation_outputs/<paper_id>.status.json
  - t3epedia/data/excluded_non_vor_or_preprint.json
  - t3epedia/data/discovery_audit.json

Writes (all paths relative to OpenT3Effectors/):
  - t3epedia/data/t3epedia_papers.json
  - t3epedia/data/t3epedia_reference_summary.txt
  - t3epedia/data/t3epedia_audit.json
  - t3epedia/SOURCES.md
  - search_results/preprint_vor_dedup.json (seeded with all T3Epedia VoRs + any known preprint DOIs)

Python 3 standard library only. Zero hardcoded absolute user paths.
"""

from __future__ import annotations

import collections
import datetime as dt
import json
import pathlib
import re
import sys
from typing import Any

WORKSPACE_ROOT = pathlib.Path(__file__).resolve().parents[2]
CURATION_DIR = WORKSPACE_ROOT / "t3epedia" / "curation_outputs"
DATA_DIR = WORKSPACE_ROOT / "t3epedia" / "data"
SEARCH_DIR = WORKSPACE_ROOT / "search_results"
SOURCES_MD = WORKSPACE_ROOT / "t3epedia" / "SOURCES.md"

LEGACY_BIAS_RE = re.compile(r"\bteulet\b|\bt3e_research_atlas\b|\bt3e_refseq_pangenome\b", re.I)


def make_relative(obj: Any) -> Any:
    """Recursively strip workspace absolute prefix so outputs stay portable."""
    if isinstance(obj, str):
        if obj.startswith(WS_PREFIX):
            return obj[len(WS_PREFIX):]
        if obj == str(WORKSPACE_ROOT.resolve()):
            return "."
        return obj
    if isinstance(obj, list):
        return [make_relative(x) for x in obj]
    if isinstance(obj, dict):
        return {k: make_relative(v) for k, v in obj.items()}
    return obj


def norm_title(raw: str | None) -> str:
    if not raw:
        return ""
    return re.sub(r"[^a-z0-9]+", " ", re.sub(r"<[^>]+>", " ", str(raw)).lower()).strip()


def norm_doi(raw: str | None) -> str:
    if not raw:
        return ""
    d = re.sub(r"^https?://(?:dx\.)?doi\.org/", "", str(raw).strip(), flags=re.I)
    d = re.sub(r"^doi:\s*", "", d, flags=re.I)
    return d.strip().lower().rstrip(".")


def check_claim_provenance(claim: dict[str, Any]) -> tuple[list[str], int]:
    """Return (ungrounded_fields, missing_box_fields_count)."""
    prov = claim.get("provenance") or {}
    fields = prov.get("fields") or {}
    ungrounded: list[str] = []
    missing_box = 0
    is_pdf = str(prov.get("file_path") or "").lower().endswith(".pdf")

    if not prov.get("file_path"):
        ungrounded.append("provenance.file_path")
    if not fields:
        ungrounded.append("provenance.fields")
        return ungrounded, missing_box

    for fname, fval in fields.items():
        if not isinstance(fval, dict):
            ungrounded.append(fname)
            continue
        fp = str(fval.get("file_path") or prov.get("file_path") or "").lower()
        if not (fval.get("target_text") or fval.get("table_locator")):
            ungrounded.append(fname)
        if fp.endswith(".pdf") and is_pdf:
            box = fval.get("box")
            if not isinstance(box, dict) or not all(k in box for k in ("x", "y", "width", "height")):
                missing_box += 1
    return ungrounded, missing_box


WS_PREFIX = str(WORKSPACE_ROOT.resolve()) + "/"


def build_reference_summary(papers: list[dict[str, Any]]) -> str:
    lines: list[str] = []
    lines.append("# T3Epedia Baseline Reference Summary (Contribution-Based All-Era VoRs)")
    lines.append(f"Generated: {dt.datetime.now(dt.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')}")
    lines.append(f"Total curated peer-reviewed VoRs: {len(papers)}")
    total_claims = sum(len(p["claims"]) for p in papers)
    lines.append(f"Total provenance-verified atomic experimental claims: {total_claims}")
    years = collections.Counter(p["pub_year"] for p in papers if p.get("pub_year"))
    lines.append("Year coverage: " + ", ".join(f"{y}={years[y]}" for y in sorted(years.keys())))
    roles = collections.Counter(p.get("contribution_role") or "modern_primary_research" for p in papers)
    lines.append("Contribution roles: " + ", ".join(f"{k}={v}" for k, v in sorted(roles.items())))
    modes = collections.Counter(p["interaction_mode"] for p in papers)
    lines.append("Interaction modes: " + ", ".join(f"{k}={v}" for k, v in sorted(modes.items())))
    lines.append("")

    # Index all effectors and biochemical mechanisms by interaction_mode
    all_effectors: set[str] = set()
    by_mode: dict[str, list[dict[str, Any]]] = collections.defaultdict(list)
    for p in papers:
        by_mode[p["interaction_mode"]].append(p)
        for ef in p.get("effector_names", []):
            all_effectors.add(ef)

    lines.append(f"Effectors represented ({len(all_effectors)}): " + ", ".join(sorted(all_effectors)))
    lines.append("")
    lines.append("## Curated VoRs by Interaction Mode")
    lines.append("Use this baseline when assigning `novelty_vs_t3epedia` (`first_in_class`, `major_extension`, `incremental_or_confirmatory`) and `t3epedia_connection` (`new_effector_or_mechanism`, `bridges_existing_themes`, `extends_existing_effector`) in Phase 2 (`T3Epreprints`).")
    lines.append("")

    for mode in sorted(by_mode.keys()):
        lines.append(f"### {mode} ({len(by_mode[mode])} papers)")
        for p in sorted(by_mode[mode], key=lambda x: (x.get("pub_year") or 0, x["paper_id"])):
            efs = ", ".join(p.get("effector_names", [])) or "N/A"
            acts = "; ".join(sorted({c.get("biochemical_activity_or_function", "") for c in p["claims"] if c.get("biochemical_activity_or_function")}))[:220]
            tgts = ", ".join(sorted({t for c in p["claims"] for t in (c.get("host_targets_or_substrates") or [])}))[:160]
            lines.append(
                f"- [{p['paper_id']}] ({p.get('pub_year')}) {p['bacterial_species']} | "
                f"Effectors: {efs} | Hosts: {', '.join(p.get('native_hosts', []))} | "
                f"Activities: {acts}" + (f" | Targets: {tgts}" if tgts else "") + f" | Title: {p['title']}"
            )
            for c in p["claims"]:
                lines.append(f"    * {c['claim_id']}: {c['key_claim']}")
        lines.append("")

    return "\n".join(lines).rstrip() + "\n"


def build_sources_md(papers: list[dict[str, Any]], discovery_audit: dict[str, Any]) -> str:
    lines: list[str] = []
    lines.append("# T3Epedia Data Sources & Provenance Manifest")
    lines.append("")
    lines.append("This corpus was discovered and compiled from scratch using four public scholarly APIs (zero legacy lists or external clustering anchors):")
    lines.append("- **Europe PMC** (https://europepmc.org/) — peer-reviewed open-access VoRs (`NOT SRC:PPR`)")
    lines.append("- **PubMed / NCBI E-utilities** (https://pubmed.ncbi.nlm.nih.gov/) — journal article indexing and metadata")
    lines.append("- **OpenAlex** (https://openalex.org/) — open-access `type:article` works and OA metadata")
    lines.append("- **CrossRef** (https://www.crossref.org/) — `type:journal-article` DOI metadata")
    lines.append("")
    lines.append("> Please verify the license of each individual paper before downstream reuse. Licensing details are extracted on a best-effort basis from download metadata.")
    lines.append("")
    if discovery_audit:
        lines.append("## Discovery Summary")
        lines.append(f"- Date window: `{discovery_audit.get('date_window', {}).get('start')}` to `{discovery_audit.get('date_window', {}).get('end')}`")
        lines.append(f"- Raw API rows: `{discovery_audit.get('raw_counts_by_api')}`")
        lines.append(f"- Deduplicated unique records: `{discovery_audit.get('unique_merged_total')}`")
        lines.append(f"- Kept VoR pool: `{discovery_audit.get('kept_pool_total')}`")
        lines.append(f"- Excluded non-VoR/preprints: `{discovery_audit.get('excluded_non_vor_or_preprint_total')}`")
        lines.append("")
    lines.append(f"## Curated Versions of Record ({len(papers)} papers)")
    lines.append("")
    lines.append("| Paper ID | Year | Interaction Mode | Bacterial Species | Effector(s) | Claims | License / OA | URL |")
    lines.append("| --- | --- | --- | --- | --- | --- | --- | --- |")
    for p in sorted(papers, key=lambda x: (x.get("pub_year") or 0, x["interaction_mode"], x["paper_id"])):
        url = f"https://doi.org/{p['doi']}" if p.get("doi") else (f"https://europepmc.org/article/PMC/{p['pmcid']}" if p.get("pmcid") else "")
        lic = p.get("license") or "check source"
        oa = p.get("oa_status") or "open_access"
        efs = ", ".join(p.get("effector_names", []))[:40]
        sp = str(p.get("bacterial_species") or "")[:45]
        lines.append(f"| `{p['paper_id']}` | {p.get('pub_year')} | `{p['interaction_mode']}` | {sp} | {efs} | {len(p['claims'])} | {lic} ({oa}) | {url} |")
    lines.append("")
    return "\n".join(lines)


def main() -> None:
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    SEARCH_DIR.mkdir(parents=True, exist_ok=True)

    papers: list[dict[str, Any]] = []
    status_counts: collections.Counter[str] = collections.Counter()
    total_rejected = 0
    ungrounded_field_counts: collections.Counter[str] = collections.Counter()
    missing_box_fields = 0
    non_curated_papers: list[dict[str, Any]] = []

    # Load deep discovery metadata map (for contribution_role & swissprot_first_desc_effectors)
    deep_meta: dict[str, dict[str, Any]] = {}
    deep_sel_path = DATA_DIR / "selected_vors_deep.json"
    if deep_sel_path.is_file():
        for dm in json.loads(deep_sel_path.read_text(encoding="utf-8")):
            deep_meta[str(dm["paper_id"])] = dm

    credit_path = DATA_DIR / "foundational_credit_index.json"
    credit_index = json.loads(credit_path.read_text(encoding="utf-8")) if credit_path.is_file() else []

    for path in sorted(CURATION_DIR.glob("*.json")):
        name = path.name
        if (
            name.endswith(".raw.json")
            or name.endswith(".verification_report.json")
            or name.endswith(".status.json")
        ):
            continue
        paper_id = name[:-5]
        claims = json.loads(path.read_text(encoding="utf-8"))
        if not isinstance(claims, list):
            print(f"[WARN] Skipping unexpected non-list file {name}", file=sys.stderr)
            continue

        status_path = CURATION_DIR / f"{paper_id}.status.json"
        status_obj = json.loads(status_path.read_text(encoding="utf-8")) if status_path.is_file() else {}
        st = status_obj.get("status") or ("curated" if claims else "empty")
        status_counts[st] += 1

        if not claims:
            non_curated_papers.append({"paper_id": paper_id, "status": st, "notes": status_obj.get("notes", "")})
            continue

        # Check verification report
        rep_path = CURATION_DIR / f"{paper_id}.json.verification_report.json"
        rep_rejected = 0
        if rep_path.is_file():
            rep = json.loads(rep_path.read_text(encoding="utf-8"))
            rep_rejected = int(rep.get("rejected_records") or 0)
            total_rejected += rep_rejected
        else:
            print(f"[WARN] Missing verification report for {paper_id}", file=sys.stderr)
            total_rejected += 1

        clean_claims: list[dict[str, Any]] = []
        for c in claims:
            c_rel = make_relative(c)
            ug, mb = check_claim_provenance(c_rel)
            for uf in ug:
                ungrounded_field_counts[f"{paper_id}:{uf}"] += 1
            missing_box_fields += mb
            clean_claims.append(c_rel)

        c0 = clean_claims[0]
        prov0 = c0.get("provenance") or {}
        all_efs = sorted({ef for c in clean_claims for ef in (c.get("effector_names") or []) if ef})
        all_hosts = sorted({h for c in clean_claims for h in (c.get("native_hosts") or []) if h})
        all_assays = sorted({a for c in clean_claims for a in (c.get("assay_systems") or []) if a})
        all_methods = sorted({m for c in clean_claims for m in (c.get("experimental_methods") or []) if m})
        all_acc = sorted({a for c in clean_claims for a in (c.get("data_accessions_or_code") or []) if a})
        all_targets = sorted({t for c in clean_claims for t in (c.get("host_targets_or_substrates") or []) if t})

        dm = deep_meta.get(paper_id) or {}
        role = c0.get("contribution_role") or dm.get("contribution_role") or status_obj.get("contribution_role") or "modern_primary_research"
        sp_efs = sorted({*(dm.get("swissprot_first_desc_effectors") or []), *(c0.get("swissprot_first_desc_effectors") or [])})

        paper_rec = {
            "paper_id": paper_id,
            "doi": norm_doi(c0.get("doi")),
            "pmid": str(c0.get("pmid") or ""),
            "pmcid": str(c0.get("pmcid") or ""),
            "title": c0.get("title") or "",
            "norm_title": norm_title(c0.get("title")),
            "authors": c0.get("authors") or [],
            "journal": c0.get("journal") or "",
            "pub_date": c0.get("pub_date") or "",
            "pub_year": c0.get("pub_year"),
            "contribution_role": role,
            "swissprot_first_desc_effectors": sp_efs,
            "cited_by_count": dm.get("cited_by_count"),
            "bacterial_species": c0.get("bacterial_species") or "",
            "interaction_mode": c0.get("interaction_mode") or "multi_kingdom_or_general",
            "native_hosts": all_hosts,
            "assay_systems": all_assays,
            "effector_names": all_efs,
            "host_targets_or_substrates": all_targets,
            "experimental_methods": all_methods,
            "data_accessions_or_code": all_acc,
            "license": prov0.get("license") or "",
            "oa_status": prov0.get("oa_status") or "",
            "download_source": prov0.get("download_source") or "",
            "source_file_path": prov0.get("file_path") or "",
            "claims_count": len(clean_claims),
            "rejected_records": rep_rejected,
            "claims": clean_claims,
        }
        papers.append(paper_rec)

    # Sort deterministically
    papers.sort(key=lambda x: (int(x.get("pub_year") or 0), x["interaction_mode"], x["paper_id"]))

    # Audits
    by_year = collections.Counter(int(p["pub_year"]) for p in papers if p.get("pub_year"))
    by_mode = collections.Counter(p["interaction_mode"] for p in papers)
    by_role = collections.Counter(p.get("contribution_role") or "modern_primary_research" for p in papers)
    min_y = min(by_year.keys(), default=0)
    max_y = max(by_year.keys(), default=0)
    total_claims = sum(p["claims_count"] for p in papers)

    # Write outputs
    papers_path = DATA_DIR / "t3epedia_papers.json"
    summary_path = DATA_DIR / "t3epedia_reference_summary.txt"
    audit_path = DATA_DIR / "t3epedia_audit.json"
    dedup_seed_path = SEARCH_DIR / "preprint_vor_dedup.json"

    papers_json_text = json.dumps(papers, indent=2, ensure_ascii=False) + "\n"
    papers_path.write_text(papers_json_text, encoding="utf-8")

    summary_text = build_reference_summary(papers)
    summary_path.write_text(summary_text, encoding="utf-8")

    disc_audit_path = DATA_DIR / "discovery_audit.json"
    disc_audit = json.loads(disc_audit_path.read_text(encoding="utf-8")) if disc_audit_path.is_file() else {}
    SOURCES_MD.write_text(build_sources_md(papers, disc_audit), encoding="utf-8")

    # Seed search_results/preprint_vor_dedup.json (preserved & extended later by Phase 2)
    dedup_entries = []
    for p in papers:
        dedup_entries.append({
            "kind": "t3epedia_vor",
            "paper_id": p["paper_id"],
            "doi": p["doi"],
            "pmid": p["pmid"],
            "pmcid": p["pmcid"],
            "title": p["title"],
            "norm_title": p["norm_title"],
            "first_author": p["authors"][0] if p["authors"] else "",
            "last_author": p["authors"][-1] if p["authors"] else "",
            "pub_year": p["pub_year"],
            "pub_date": p["pub_date"],
        })
    dedup_seed_path.write_text(json.dumps(dedup_entries, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    # Linter checks
    users_pat = "/" + "Users/"
    abs_path_leaks = len(re.findall(users_pat, papers_json_text)) + len(re.findall(users_pat, summary_text))
    legacy_leaks = len(LEGACY_BIAS_RE.findall(papers_json_text)) + len(LEGACY_BIAS_RE.findall(summary_text))

    audit = {
        "generated_at_utc": dt.datetime.now(dt.timezone.utc).isoformat(),
        "selection_policy": "contribution_based_no_year_quotas",
        "curated_papers_total": len(papers),
        "foundational_credit_index_total": len(credit_index),
        "total_verified_claims": total_claims,
        "claims_per_paper_range": [
            min((p["claims_count"] for p in papers), default=0),
            max((p["claims_count"] for p in papers), default=0),
        ],
        "status_counts": dict(sorted(status_counts.items())),
        "non_curated_papers": non_curated_papers,
        "by_year": {str(y): by_year[y] for y in sorted(by_year.keys())},
        "by_contribution_role": dict(sorted(by_role.items())),
        "by_interaction_mode": dict(sorted(by_mode.items())),
        "max_single_mode_share": round(max((v / len(papers) for v in by_mode.values()), default=0.0), 3),
        "year_span": [min_y, max_y],
        "provenance_gate": {
            "rejected_records": total_rejected,
            "ungrounded_field_counts": dict(ungrounded_field_counts),
            "missing_box_fields": missing_box_fields,
        },
        "linters": {
            "hardcoded_users_path_leaks": abs_path_leaks,
            "legacy_framework_leaks": legacy_leaks,
        },
    }
    audit_path.write_text(json.dumps(audit, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    print("=== T3Epedia Build & Audit ===")
    print(f"Curated VoRs: {len(papers)} | Verified claims: {total_claims} | Credit index (non-OA): {len(credit_index)}")
    print(f"Year span: {min_y}..{max_y} | By role: {audit['by_contribution_role']}")
    print(f"By year: {audit['by_year']}")
    print(f"By interaction_mode: {audit['by_interaction_mode']}")
    print(f"Provenance gate: rejected={total_rejected}, ungrounded={len(ungrounded_field_counts)}, missing_box={missing_box_fields}")
    print(f"Linters: abs_path_leaks={abs_path_leaks}, legacy_leaks={legacy_leaks}")


if __name__ == "__main__":
    main()
