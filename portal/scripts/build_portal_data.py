#!/usr/bin/env python3
"""Bundle all four OpenT3Effectors pillars into a portable offline/static JS payload.

Reads strictly from relative workspace JSON files inside OpenT3Effectors/:
  - t3epedia/data/t3epedia_papers.json (+ audit)
  - t3epreprints/data/t3epreprints_active.json (+ archive, audit)
  - reft3effectors/data/reft3effectors.json (+ audit)
  - allt3effectors/data/allt3effectors_{summary,families,genera,structural_clusters}.json

Emits:
  - portal/data/ot3e_bundle.js  (assigns window.OT3E_DATA; works over file:// and HTTP)

Trims redundant per-word `rects` arrays inside provenance.fields while keeping
file_path, page_number, target_text, normalized, box, license, oa_status, and
download_source intact. Python 3 stdlib only. Zero hardcoded user paths.
"""

from __future__ import annotations

import datetime as dt
import json
import pathlib
import re
from typing import Any

WORKSPACE_ROOT = pathlib.Path(__file__).resolve().parents[2]
OUT_DIR = WORKSPACE_ROOT / "portal" / "data"


def compact_prov(prov: dict[str, Any] | None) -> dict[str, Any]:
    if not isinstance(prov, dict):
        return {}
    out: dict[str, Any] = {
        k: prov.get(k)
        for k in ("paper_id", "license", "oa_status", "download_source", "file_path", "source_type", "page_number", "target_text")
        if prov.get(k) not in (None, "")
    }
    raw_fields = prov.get("fields") or {}
    cfields: dict[str, Any] = {}
    for fname, fv in raw_fields.items():
        if not isinstance(fv, dict):
            continue
        entry: dict[str, Any] = {}
        for k in ("target_text", "normalized", "page_number", "box"):
            if fv.get(k) not in (None, ""):
                if k == "box" and isinstance(fv[k], dict):
                    entry[k] = {bk: round(float(fv[k][bk]), 4) for bk in ("x", "y", "width", "height") if bk in fv[k]}
                else:
                    entry[k] = fv[k]
        if entry:
            cfields[fname] = entry
    if cfields:
        out["fields"] = cfields
    return out


def compact_t3epedia_paper(p: dict[str, Any]) -> dict[str, Any]:
    claims = []
    for c in p.get("claims") or []:
        claims.append({
            "claim_id": c.get("claim_id", ""),
            "effector_names": c.get("effector_names") or [],
            "biochemical_activity_or_function": c.get("biochemical_activity_or_function", ""),
            "host_targets_or_substrates": c.get("host_targets_or_substrates") or [],
            "experimental_methods": c.get("experimental_methods") or [],
            "key_claim": c.get("key_claim", ""),
            "quantitative_or_control_evidence": c.get("quantitative_or_control_evidence", ""),
            "section_locator": c.get("section_locator", ""),
            "data_accessions_or_code": c.get("data_accessions_or_code") or [],
            "provenance": compact_prov(c.get("provenance")),
        })
    return {
        "paper_id": p.get("paper_id", ""),
        "doi": p.get("doi", ""),
        "pmid": p.get("pmid", ""),
        "pmcid": p.get("pmcid", ""),
        "title": re.sub(r"<[^>]+>", "", str(p.get("title", ""))).replace("&lt;i&gt;", "").replace("&lt;/i&gt;", "").replace("&amp;", "&"),
        "authors": (p.get("authors") or [])[:12],
        "author_count": len(p.get("authors") or []),
        "journal": p.get("journal", ""),
        "pub_date": p.get("pub_date", ""),
        "pub_year": p.get("pub_year"),
        "contribution_role": p.get("contribution_role", "modern_primary_research"),
        "swissprot_first_desc_effectors": p.get("swissprot_first_desc_effectors") or [],
        "cited_by_count": p.get("cited_by_count"),
        "bacterial_species": p.get("bacterial_species", ""),
        "interaction_mode": p.get("interaction_mode", "multi_kingdom_or_general"),
        "native_hosts": p.get("native_hosts") or [],
        "assay_systems": p.get("assay_systems") or [],
        "effector_names": p.get("effector_names") or [],
        "host_targets_or_substrates": p.get("host_targets_or_substrates") or [],
        "experimental_methods": p.get("experimental_methods") or [],
        "data_accessions_or_code": p.get("data_accessions_or_code") or [],
        "license": p.get("license", ""),
        "oa_status": p.get("oa_status", ""),
        "source_file_path": p.get("source_file_path", ""),
        "claims_count": len(claims),
        "claims": claims,
    }


def compact_preprint(p: dict[str, Any]) -> dict[str, Any]:
    claims = []
    for c in p.get("claims") or []:
        claims.append({
            "claim_id": c.get("claim_id", ""),
            "effector_names": c.get("effector_names") or [],
            "biochemical_activity_or_function": c.get("biochemical_activity_or_function", ""),
            "host_targets_or_substrates": c.get("host_targets_or_substrates") or [],
            "key_claim": c.get("key_claim", ""),
            "quantitative_or_control_evidence": c.get("quantitative_or_control_evidence", ""),
            "section_locator": c.get("section_locator", ""),
            "claim_qualitative_inputs": c.get("claim_qualitative_inputs") or {},
            "rank_rule_id": c.get("rank_rule_id", ""),
            "rank_tier": c.get("rank_tier", ""),
            "provenance": compact_prov(c.get("provenance")),
        })
    g = p.get("graduation") or {}
    return {
        "preprint_id": p.get("preprint_id", ""),
        "doi": p.get("doi", ""),
        "server": p.get("server", ""),
        "title": re.sub(r"<[^>]+>", "", str(p.get("title", ""))).replace("&lt;i&gt;", "").replace("&lt;/i&gt;", ""),
        "authors": (p.get("authors") or [])[:12],
        "author_count": len(p.get("authors") or []),
        "v1_date": p.get("v1_date", ""),
        "bacterial_species": p.get("bacterial_species", ""),
        "interaction_mode": p.get("interaction_mode", "multi_kingdom_or_general"),
        "native_hosts": p.get("native_hosts") or [],
        "assay_systems": p.get("assay_systems") or [],
        "effector_names": p.get("effector_names") or [],
        "experimental_outputs_summary": p.get("experimental_outputs_summary", ""),
        "strengths": p.get("strengths") or [],
        "scope_and_context": p.get("scope_and_context", ""),
        "quality_tier": p.get("quality_tier", ""),
        "badges": p.get("badges") or {},
        "preprint_qualitative_inputs": p.get("preprint_qualitative_inputs") or {},
        "rank_rule_id": p.get("rank_rule_id", ""),
        "rank_tier": p.get("rank_tier", ""),
        "lifecycle_status": p.get("lifecycle_status", "active_preprint"),
        "graduation": {
            "graduated": bool(g.get("graduated")),
            "published_doi": g.get("published_doi", ""),
            "published_date": g.get("published_date", ""),
            "published_journal": g.get("published_journal", ""),
            "match_source": g.get("match_source", ""),
        },
        "source_file_path": p.get("source_file_path", ""),
        "claims_count": len(claims),
        "claims": claims,
    }


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    t3e = [compact_t3epedia_paper(p) for p in json.loads((WORKSPACE_ROOT / "t3epedia/data/t3epedia_papers.json").read_text(encoding="utf-8"))]
    t3e_audit = json.loads((WORKSPACE_ROOT / "t3epedia/data/t3epedia_audit.json").read_text(encoding="utf-8"))
    credit_path = WORKSPACE_ROOT / "t3epedia/data/foundational_credit_index.json"
    t3e_credit = []
    if credit_path.is_file():
        for cr in json.loads(credit_path.read_text(encoding="utf-8")):
            cr = dict(cr)
            cr["title"] = re.sub(r"<[^>]+>", "", str(cr.get("title", "")).replace("&lt;", "<").replace("&gt;", ">")).replace("&amp;", "&")
            t3e_credit.append(cr)
    pre_act = [compact_preprint(p) for p in json.loads((WORKSPACE_ROOT / "t3epreprints/data/t3epreprints_active.json").read_text(encoding="utf-8"))]
    pre_arch = [compact_preprint(p) for p in json.loads((WORKSPACE_ROOT / "t3epreprints/data/t3epreprints_archive.json").read_text(encoding="utf-8"))]
    pre_audit = json.loads((WORKSPACE_ROOT / "t3epreprints/data/t3epreprints_audit.json").read_text(encoding="utf-8"))
    refs = json.loads((WORKSPACE_ROOT / "reft3effectors/data/reft3effectors.json").read_text(encoding="utf-8"))
    ref_audit = json.loads((WORKSPACE_ROOT / "reft3effectors/data/reft3effectors_audit.json").read_text(encoding="utf-8"))
    all_sum = json.loads((WORKSPACE_ROOT / "allt3effectors/data/allt3effectors_summary.json").read_text(encoding="utf-8"))
    all_fam = json.loads((WORKSPACE_ROOT / "allt3effectors/data/allt3effectors_families.json").read_text(encoding="utf-8"))
    all_gen = json.loads((WORKSPACE_ROOT / "allt3effectors/data/allt3effectors_genera.json").read_text(encoding="utf-8"))
    all_sc = json.loads((WORKSPACE_ROOT / "allt3effectors/data/allt3effectors_structural_clusters.json").read_text(encoding="utf-8"))

    # Keep structural_clusters compact (top 789 entries)
    payload = {
        "generated_at_utc": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%d %H:%M UTC"),
        "t3epedia": {"audit": t3e_audit, "papers": t3e, "credit_index": t3e_credit},
        "t3epreprints": {"audit": pre_audit, "active": pre_act, "archive": pre_arch},
        "reft3effectors": {"audit": ref_audit, "items": refs},
        "allt3effectors": {
            "summary": all_sum,
            "families": all_fam,
            "genera": all_gen,
            "structural_clusters": all_sc,
        },
    }

    js_text = "window.OT3E_DATA = " + json.dumps(payload, separators=(",", ":"), ensure_ascii=False) + ";\n"
    out_path = OUT_DIR / "ot3e_bundle.js"
    out_path.write_text(js_text, encoding="utf-8")
    print(f"Wrote {out_path.relative_to(WORKSPACE_ROOT)} ({len(js_text)//1024:,} KB)")


if __name__ == "__main__":
    main()
