#!/usr/bin/env python3
"""Deterministic ranking (R1-R7), multi-API graduation check, Active/Archive split & linters for T3Epreprints.

Python 3 standard library only. Relative paths from OpenT3Effectors/.
Zero numeric 1-5 scores. Zero journal prestige terms. Zero punitive phrasing.
Zero hardcoded absolute home paths.
"""

from __future__ import annotations

import argparse
import collections
import datetime as dt
import difflib
import json
import os
import pathlib
import re
import ssl
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from typing import Any

WORKSPACE_ROOT = pathlib.Path(__file__).resolve().parents[2]
T3EPEDIA_DATA = WORKSPACE_ROOT / "t3epedia" / "data"
PREPRINT_DATA = WORKSPACE_ROOT / "t3epreprints" / "data"
CURATION_DIR = WORKSPACE_ROOT / "t3epreprints" / "curation_outputs"
REVIEWS_DIR = WORKSPACE_ROOT / "t3epreprints" / "reviews"
SEARCH_DIR = WORKSPACE_ROOT / "search_results"
SOURCES_MD = WORKSPACE_ROOT / "t3epreprints" / "SOURCES.md"
WS_PREFIX = str(WORKSPACE_ROOT.resolve()) + "/"

USER_AGENT_BASE = "OpenT3Effectors-T3Epreprints-Graduation/1.0"
SSL_CTX = ssl.create_default_context()

REJECTED_GRADUATION_PREFIXES = (
    "10.64898/",
    "10.21203/",
    "10.20944/",
    "10.2139/",
    "10.48550/",
    "10.1101/",
    "10.22541/",
    "10.31219/",
    "10.31220/",
    "10.31222/",
    "10.26434/",
    "10.1590/scielopreprints",
    "10.14293/",
    "10.5281/zenodo",
    "10.6084/m9.figshare",
    "10.5061/dryad",
    "10.17605/osf.io",
)

NON_JOURNAL_VENUE_RE = re.compile(
    r"\b(biorxiv|medrxiv|research\s*square|preprints\.org|ssrn|arxiv|authorea|"
    r"chemrxiv|osf|zenodo|figshare|dryad|scielo\s*preprints|peerj\s*preprints|"
    r"qeios|scienceopen\s*preprint|f1000\s*preprint)\b",
    re.I,
)

# Strictly banned punitive phrases (exact & regex checks)
BANNED_PUNITIVE_PATTERNS = [
    r"\blacks\b",
    r"\black\s+of\b",
    r"\blacking\b",
    r"\bdid\s+not\s+test\b",
    r"\bdoes\s+not\s+test\b",
    r"\bnot\s+tested\b",
    r"\bwere\s+not\s+tested\b",
    r"\bno\s+(?:in\s+vivo|in\s+planta|structural|control|controls|validation|complementation|mutant|mutants|native\s+host|crystal|cryo-?em|biochemical|functional|direct\s+evidence|experimental\s+evidence|binding\s+data|kinetic|statistics|statistical|replicate|replicates|code|data|accession|structure)\b",
    r"\bmissing\b",
    r"\bfailed\s+to\b",
    r"\bfails\s+to\s+show\b",
    r"\bfail\s+to\b",
    r"\bshould\s+have\b",
    r"\bwould\s+benefit\s+from\b",
    r"\bneeds\s+to\b",
    r"\bneed\s+to\b",
    r"\bweakness(?:es)?\b",
    r"\blimitation(?:s)?\b",
    r"\bcaveat(?:s)?\b",
    r"\bincomplete\b",
    r"\binsufficient\b",
    r"\bunvalidated\b",
    r"\bonly\s+tested\s+in\b",
    r"\bremains\s+to\s+be\b",
]

BANNED_PRESTIGE_PATTERNS = [
    r"\bimpact\s+factor\b",
    r"\bprestigious\b",
    r"\btop-?tier\b",
    r"\bhigh-?impact\b",
    r"\bflagship\s+journal\b",
    r"\bleading\s+journal\b",
    r"\bcell\s+press\b",
    r"\bnature\s+portfolio\b",
    r"\bnature\s+communications\b",
    r"\bnature\s+microbiology\b",
    r"\bnature\s+plants\b",
    r"\bscience\s+advances\b",
    r"\bpnas\b",
    r"\belife\b",
    r"\bplos\s+pathogens\b",
    r"\bcell\s+host\b",
    r"\bmolecular\s+plant\b",
    r"\bnew\s+phytologist\b",
    r"\bplant\s+cell\b",
    r"\bcurrent\s+biology\b",
    r"\bembo\s+journal\b",
    r"\bmolecular\s+cell\b",
    r"\bcell\s+reports\b",
    r"\bmicrobiology\s+spectrum\b",
    r"\bmBio\b",
]

BANNED_SCORE_KEYS = {
    "score",
    "numeric_score",
    "overall_score",
    "rigor_score",
    "novelty_score",
    "rating",
    "stars",
    "grade_numeric",
    "impact_score",
}

P5_TOKEN_RE = re.compile(r"\bP5\b|\bP5_|\bP5-")
LEGACY_BIAS_RE = re.compile(r"\bteulet\b|\bschornack\b|\bt3e_research_atlas\b|\bt3e_refseq_pangenome\b", re.I)

VALID_QUALITY_TIERS = {
    "Rigorous Multi-Modal",
    "Strong Experimental",
    "Focused / Mechanistic",
    "Resource / Methodological",
    "Preliminary / Exploratory",
}


def load_optional_env() -> dict[str, str]:
    env: dict[str, str] = {}
    dotenv_path = pathlib.Path.home() / ".env"
    if dotenv_path.is_file():
        for raw_line in dotenv_path.read_text(encoding="utf-8", errors="ignore").splitlines():
            line = raw_line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            k, v = line.split("=", 1)
            k = k.strip()
            v = v.strip().strip('"').strip("'")
            if k in ("OPENALEX_API_KEY", "USER_EMAIL") and v:
                env[k] = v
    for k in ("OPENALEX_API_KEY", "USER_EMAIL"):
        if os.environ.get(k):
            env[k] = os.environ[k]
    return env


def make_ua(env: dict[str, str]) -> str:
    email = env.get("USER_EMAIL", "")
    return f"{USER_AGENT_BASE} (mailto:{email})" if email else USER_AGENT_BASE


def make_relative(obj: Any) -> Any:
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


def norm_doi(raw: str | None) -> str:
    if not raw:
        return ""
    d = re.sub(r"^https?://(?:dx\.)?doi\.org/", "", str(raw).strip(), flags=re.I)
    d = re.sub(r"^doi:\s*", "", d, flags=re.I)
    return d.strip().lower().rstrip(".")


def norm_title(raw: str | None) -> str:
    if not raw:
        return ""
    return re.sub(r"[^a-z0-9]+", " ", re.sub(r"<[^>]+>", " ", str(raw)).lower()).strip()


def surname(name: str) -> str:
    parts = re.findall(r"[a-z]+", (name or "").lower())
    return parts[-1] if parts else ""


def is_valid_journal_doi(doi: str, venue: str = "") -> bool:
    d = norm_doi(doi)
    if not d or not d.startswith("10."):
        return False
    if any(d.startswith(p) for p in REJECTED_GRADUATION_PREFIXES):
        return False
    if venue and NON_JOURNAL_VENUE_RE.search(venue):
        return False
    return True


def parse_iso_date(raw: str | None) -> str:
    if not raw:
        return ""
    s = str(raw).strip()
    m = re.match(r"(\d{4})-(\d{1,2})-(\d{1,2})", s)
    if m:
        return f"{m.group(1)}-{m.group(2).zfill(2)}-{m.group(3).zfill(2)}"
    m2 = re.match(r"(\d{4})-(\d{1,2})", s)
    if m2:
        return f"{m2.group(1)}-{m2.group(2).zfill(2)}-01"
    m3 = re.match(r"(\d{4})", s)
    if m3:
        return f"{m3.group(1)}-01-01"
    return ""


def http_get(url: str, ua: str, timeout: int = 20, delay: float = 0.25) -> bytes:
    req = urllib.request.Request(url, headers={"User-Agent": ua, "Accept": "application/json"})
    with urllib.request.urlopen(req, timeout=timeout, context=SSL_CTX) as resp:
        data = resp.read()
        time.sleep(delay)
        return data


def apply_rank_rule(q: dict[str, Any]) -> tuple[str, str]:
    """Deterministic zero-numeric R1-R7 decision tree."""
    rigor = str(q.get("evidence_rigor") or "focused").strip().lower()
    novelty = str(q.get("novelty_vs_t3epedia") or "incremental_or_confirmatory").strip().lower()
    conn = str(q.get("t3epedia_connection") or "extends_existing_effector").strip().lower()
    scope = str(q.get("utility_scope") or "taxon_specific").strip().lower()

    if rigor == "high" and novelty == "first_in_class" and scope in {"broad_cross_system", "field_relevant_framework"}:
        return ("R1_BREAKTHROUGH_FIRST_IN_CLASS", "Breakthrough")
    if (
        rigor == "high"
        and novelty == "major_extension"
        and scope == "broad_cross_system"
        and conn in {"new_effector_or_mechanism", "bridges_existing_themes"}
    ):
        return ("R2_BREAKTHROUGH_CROSS_SYSTEM_BRIDGE", "Breakthrough")
    if rigor == "high" and novelty in {"first_in_class", "major_extension"}:
        return ("R3_MAJOR_HIGH_RIGOR_EXTENSION", "Major advance")
    if rigor == "moderate" and novelty == "first_in_class" and scope in {"broad_cross_system", "field_relevant_framework"}:
        return ("R4_MAJOR_MODERATE_FIRST_IN_CLASS", "Major advance")
    if rigor == "moderate" and novelty == "major_extension" and scope in {"broad_cross_system", "field_relevant_framework"}:
        return ("R5_MAJOR_MODERATE_BROAD_EXTENSION", "Major advance")
    if rigor == "focused" and novelty == "first_in_class" and scope == "broad_cross_system":
        return ("R6_MAJOR_FOCUSED_FIRST_IN_CLASS_BROAD", "Major advance")
    return ("R7_NOTABLE_DEFAULT", "Notable advance")


def check_graduation_multi_api(
    rec: dict[str, Any],
    env: dict[str, str],
    ua: str,
) -> dict[str, Any]:
    """Multi-API peer-reviewed publication check + independent first+last-author revised-title check."""
    doi = norm_doi(rec.get("doi"))
    server = rec.get("server") or ""
    title = rec.get("title") or ""
    nt = norm_title(title)
    v1_date = parse_iso_date(rec.get("v1_date"))
    authors = rec.get("authors") or []
    fa = surname(authors[0]) if authors else ""
    la = surname(authors[-1]) if authors else ""
    email = env.get("USER_EMAIL", "")
    oa_key = env.get("OPENALEX_API_KEY", "")

    candidates: list[dict[str, Any]] = []

    def add_cand(c_doi: str, c_date: str, c_journal: str, c_title: str, source: str, sim: float, extra_note: str = "") -> None:
        cd = norm_doi(c_doi)
        pdate = parse_iso_date(c_date)
        if not is_valid_journal_doi(cd, c_journal):
            return
        if v1_date and pdate and pdate < v1_date:
            # Must satisfy pub_date >= v1_date (ignore earlier unrelated papers by same author)
            return
        candidates.append({
            "published_doi": cd,
            "published_date": pdate,
            "published_journal": c_journal,
            "published_title": c_title,
            "title_similarity": round(sim, 3),
            "source": source,
            "note": extra_note,
        })

    # 1. bioRxiv / medRxiv official /details and /pubs
    if server in ("biorxiv", "medrxiv") and doi:
        for ep in ("pubs", "details"):
            url = f"https://api.biorxiv.org/{ep}/{server}/{urllib.parse.quote(doi, safe='/')}"
            try:
                raw = http_get(url, ua, delay=0.2)
                data = json.loads(raw.decode("utf-8"))
                for item in (data.get("collection") or []):
                    pd = norm_doi(item.get("published_doi") or item.get("published"))
                    if pd and pd not in ("na", "none"):
                        add_cand(
                            pd,
                            str(item.get("published_date") or ""),
                            str(item.get("published_journal") or ""),
                            str(item.get("preprint_title") or item.get("title") or title),
                            f"{server}_api_{ep}",
                            1.0,
                        )
            except Exception:
                pass

    # 2. CrossRef relation.is-preprint-of + title+author search (>= 0.90)
    if doi:
        try:
            url = f"https://api.crossref.org/works/{urllib.parse.quote(doi, safe='')}"
            if email:
                url += f"?mailto={urllib.parse.quote(email)}"
            raw = http_get(url, ua, delay=0.25)
            msg = (json.loads(raw.decode("utf-8")).get("message") or {})
            for rel_it in (msg.get("relation", {}).get("is-preprint-of") or []):
                if isinstance(rel_it, dict) and rel_it.get("id"):
                    rdoi = norm_doi(rel_it["id"])
                    if is_valid_journal_doi(rdoi):
                        # Fetch journal-article metadata
                        try:
                            jurl = f"https://api.crossref.org/works/{urllib.parse.quote(rdoi, safe='')}"
                            if email:
                                jurl += f"?mailto={urllib.parse.quote(email)}"
                            jmsg = (json.loads(http_get(jurl, ua, delay=0.2).decode("utf-8")).get("message") or {})
                            cont = (jmsg.get("container-title") or [""])[0]
                            dp = (jmsg.get("published-online") or jmsg.get("published") or {}).get("date-parts") or [[]]
                            pd_str = "-".join(str(x).zfill(2) if i > 0 else str(x) for i, x in enumerate(dp[0][:3])) if dp[0] else ""
                            jt = (jmsg.get("title") or [""])[0]
                            sim = difflib.SequenceMatcher(None, nt, norm_title(jt)).ratio() if jt else 1.0
                            add_cand(rdoi, pd_str, cont, jt, "crossref_relation_is_preprint_of", sim)
                        except Exception:
                            add_cand(rdoi, "", "", title, "crossref_relation_is_preprint_of", 1.0)
        except Exception:
            pass

    if title:
        try:
            qp = {
                "query.title": title[:160],
                "filter": f"type:journal-article,from-pub-date:{v1_date or '2024-01-01'}",
                "rows": "5",
                "select": "DOI,title,author,container-title,published,published-online",
            }
            if email:
                qp["mailto"] = email
            raw = http_get(f"https://api.crossref.org/works?{urllib.parse.urlencode(qp)}", ua, delay=0.25)
            for it in (json.loads(raw.decode("utf-8")).get("message", {}).get("items") or []):
                jt = (it.get("title") or [""])[0]
                sim = difflib.SequenceMatcher(None, nt, norm_title(jt)).ratio()
                if sim >= 0.90:
                    jauths = [surname(f"{a.get('given', '')} {a.get('family', '')}") for a in (it.get("author") or [])]
                    if (not fa and not la) or (fa in jauths or la in jauths):
                        cont = (it.get("container-title") or [""])[0]
                        dp = (it.get("published-online") or it.get("published") or {}).get("date-parts") or [[]]
                        pd_str = "-".join(str(x).zfill(2) if i > 0 else str(x) for i, x in enumerate(dp[0][:3])) if dp[0] else ""
                        add_cand(norm_doi(it.get("DOI")), pd_str, cont, jt, "crossref_title_author", sim)
        except Exception:
            pass

    # 3. OpenAlex merged works & search
    if title:
        try:
            qp = {
                "search": title[:140],
                "filter": f"type:article,from_publication_date:{v1_date or '2024-01-01'}",
                "per-page": "5",
                "select": "id,doi,title,publication_date,primary_location,authorships",
            }
            if oa_key:
                qp["api_key"] = oa_key
            raw = http_get(f"https://api.openalex.org/works?{urllib.parse.urlencode(qp)}", ua, delay=0.2)
            for w in (json.loads(raw.decode("utf-8")).get("results") or []):
                jt = str(w.get("title") or "")
                sim = difflib.SequenceMatcher(None, nt, norm_title(jt)).ratio()
                if sim >= 0.90:
                    wauths = [surname((a.get("author") or {}).get("display_name", "")) for a in (w.get("authorships") or [])]
                    if (not fa and not la) or (fa in wauths or la in wauths):
                        pl = w.get("primary_location") or {}
                        src = (pl.get("source") or {}) if isinstance(pl, dict) else {}
                        add_cand(norm_doi(w.get("doi")), str(w.get("publication_date") or ""), str(src.get("display_name") or ""), jt, "openalex_search", sim)
        except Exception:
            pass

    # 4. Europe PMC NOT SRC:PPR exact title check
    if title:
        try:
            t_clean = re.sub(r"[^a-zA-Z0-9 ]+", " ", title).strip()
            q = f'TITLE:"{t_clean[:120]}" AND NOT SRC:PPR'
            params = urllib.parse.urlencode({"query": q, "format": "json", "pageSize": "5", "resultType": "lite"})
            raw = http_get(f"https://www.ebi.ac.uk/europepmc/webservices/rest/search?{params}", ua, delay=0.25)
            for r in (json.loads(raw.decode("utf-8")).get("resultList", {}).get("result") or []):
                jt = str(r.get("title") or "")
                sim = difflib.SequenceMatcher(None, nt, norm_title(jt)).ratio()
                if sim >= 0.90:
                    add_cand(
                        norm_doi(r.get("doi")),
                        str(r.get("firstPublicationDate") or r.get("pubYear") or ""),
                        str(r.get("journalTitle") or ""),
                        jt,
                        "europepmc_not_ppr",
                        sim,
                    )
        except Exception:
            pass

    # 5. Independent first+last-author revised-title check on every otherwise-Active preprint!
    if not candidates and fa and la and fa != la:
        try:
            q = f'AUTH:"{fa}" AND AUTH:"{la}" AND NOT SRC:PPR AND FIRST_PDATE:[{v1_date or "2024-01-01"} TO 2026-12-30]'
            params = urllib.parse.urlencode({"query": q, "format": "json", "pageSize": "10", "resultType": "lite"})
            raw = http_get(f"https://www.ebi.ac.uk/europepmc/webservices/rest/search?{params}", ua, delay=0.25)
            # Token overlap on domain keywords (effector names + title content words)
            stop = {"the", "and", "for", "with", "that", "from", "into", "via", "type", "iii", "effector", "effectors", "secretion", "system", "bacterial", "protein", "proteins", "host", "cell", "cells", "role", "during", "through"}
            p_tokens = {w for w in nt.split() if len(w) >= 4 and w not in stop}
            for r in (json.loads(raw.decode("utf-8")).get("resultList", {}).get("result") or []):
                jt = str(r.get("title") or "")
                jnt = norm_title(jt)
                sim = difflib.SequenceMatcher(None, nt, jnt).ratio()
                j_tokens = {w for w in jnt.split() if len(w) >= 4 and w not in stop}
                jacc = len(p_tokens & j_tokens) / max(1, len(p_tokens | j_tokens)) if (p_tokens and j_tokens) else 0.0
                if sim >= 0.72 or jacc >= 0.45:
                    add_cand(
                        norm_doi(r.get("doi")),
                        str(r.get("firstPublicationDate") or r.get("pubYear") or ""),
                        str(r.get("journalTitle") or ""),
                        jt,
                        "epmc_first_last_author_revised_title",
                        max(sim, round(jacc, 3)),
                        f"token_jaccard={jacc:.3f},title_sim={sim:.3f}",
                    )
        except Exception:
            pass

    if candidates:
        candidates.sort(key=lambda c: (c["title_similarity"], 1 if c["published_date"] else 0), reverse=True)
        best = candidates[0]
        return {
            "graduated": True,
            "published_doi": best["published_doi"],
            "published_date": best["published_date"],
            "published_journal": best["published_journal"],
            "published_title": best["published_title"],
            "match_source": best["source"],
            "title_similarity": best["title_similarity"],
            "all_candidates_checked": candidates,
        }
    return {
        "graduated": False,
        "published_doi": "",
        "published_date": "",
        "published_journal": "",
        "published_title": "",
        "match_source": "",
        "title_similarity": 0.0,
        "all_candidates_checked": [],
    }


def lint_review_text(preprint_id: str, review: dict[str, Any]) -> dict[str, list[str]]:
    issues: dict[str, list[str]] = {"punitive": [], "prestige": [], "numeric_score_keys": [], "quality_tier": []}
    if review.get("quality_tier") not in VALID_QUALITY_TIERS:
        issues["quality_tier"].append(f"{preprint_id}: invalid quality_tier={review.get('quality_tier')}")

    def scan_keys(obj: Any, path: str = "") -> None:
        if isinstance(obj, dict):
            for k, v in obj.items():
                if k.lower() in BANNED_SCORE_KEYS:
                    issues["numeric_score_keys"].append(f"{preprint_id}:{path}.{k}")
                scan_keys(v, f"{path}.{k}")
        elif isinstance(obj, list):
            for i, v in enumerate(obj):
                scan_keys(v, f"{path}[{i}]")

    scan_keys(review)

    text_blobs = [
        str(review.get("experimental_outputs_summary") or ""),
        " ".join(str(x) for x in (review.get("strengths") or [])),
        str(review.get("scope_and_context") or ""),
        str((review.get("badges") or {}).get("data_and_resources_note") or ""),
        str((review.get("preprint_qualitative_inputs") or {}).get("rationale") or ""),
    ]
    joined = "\n".join(text_blobs)
    for pat in BANNED_PUNITIVE_PATTERNS:
        m = re.search(pat, joined, re.I)
        if m:
            issues["punitive"].append(f"{preprint_id}: matched '{m.group(0)}'")
    for pat in BANNED_PRESTIGE_PATTERNS:
        m = re.search(pat, joined, re.I)
        if m:
            issues["prestige"].append(f"{preprint_id}: matched '{m.group(0)}'")
    return issues


def check_claim_provenance(claim: dict[str, Any]) -> tuple[list[str], int]:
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


def build_sources_md(active: list[dict[str, Any]], archive: list[dict[str, Any]], excl: list[dict[str, Any]], disc_audit: dict[str, Any]) -> str:
    lines: list[str] = []
    lines.append("# T3Epreprints Data Sources & Living-Evidence Manifest")
    lines.append("")
    lines.append("Sources queried across `2023-01-01`..`2026-12-30` (authoritative `v1` filter: `2024-01-01`..`2026-12-30`):")
    lines.append("- **Europe PMC** (`SRC:PPR`, https://europepmc.org/)")
    lines.append("- **CrossRef** (`type:posted-content`, https://www.crossref.org/)")
    lines.append("- **OpenAlex** (`type:preprint`, https://openalex.org/)")
    lines.append("- **bioRxiv / medRxiv official API** (https://api.biorxiv.org/)")
    lines.append("- **arXiv Atom API** (`q-bio.*`, `cs.LG`, https://arxiv.org/)")
    lines.append("")
    if disc_audit:
        lines.append("## Discovery Funnel Summary")
        lines.append(f"- Raw API rows: `{disc_audit.get('raw_counts_by_api')}`")
        lines.append(f"- Unique after cross-server twin dedup: `{disc_audit.get('unique_after_twin_dedup')}` (twins merged: `{disc_audit.get('twins_merged')}`)")
        lines.append(f"- Mandatory FN-audit promotions: `{disc_audit.get('fn_audit_promoted_count')}`")
        lines.append(f"- Discovery exclusions (`E1`-`E6`): `{disc_audit.get('exclusion_counts')}`")
        lines.append("")
    lines.append(f"## Active Preprints ({len(active)})")
    lines.append("")
    lines.append("| Preprint ID | v1 Date | Server | Interaction Mode | Rank Tier | Rule | Quality Tier | DOI |")
    lines.append("| --- | --- | --- | --- | --- | --- | --- | --- |")
    for p in active:
        lines.append(
            f"| `{p['preprint_id']}` | {p['v1_date']} | `{p['server']}` | `{p['interaction_mode']}` | "
            f"{p['rank_tier']} | `{p['rank_rule_id']}` | {p['quality_tier']} | https://doi.org/{p['doi']} |"
        )
    lines.append("")
    lines.append(f"## Published-in-Journal Archive ({len(archive)})")
    lines.append("")
    if archive:
        lines.append("| Preprint ID | v1 Date | Published Date | Published DOI | Match Source |")
        lines.append("| --- | --- | --- | --- | --- |")
        for p in archive:
            g = p.get("graduation") or {}
            lines.append(f"| `{p['preprint_id']}` | {p['v1_date']} | {g.get('published_date', '')} | https://doi.org/{g.get('published_doi', '')} | `{g.get('match_source', '')}` |")
    else:
        lines.append("_None graduated to peer-reviewed journal articles as of this build._")
    lines.append("")
    lines.append(f"## Total Excluded Records (Discovery + Full-Text E2-E7): {len(excl)}")
    return "\n".join(lines) + "\n"


def main() -> None:
    parser = argparse.ArgumentParser(description="Rank, check graduation, split Active/Archive, and lint T3Epreprints.")
    parser.add_argument("--skip-network-graduation", action="store_true", help="Reuse cached graduation_check.json without making network calls.")
    args = parser.parse_args()

    PREPRINT_DATA.mkdir(parents=True, exist_ok=True)
    env = load_optional_env()
    ua = make_ua(env)

    # Load T3Epedia baseline for overlap check
    t3e_papers = json.loads((T3EPEDIA_DATA / "t3epedia_papers.json").read_text(encoding="utf-8")) if (T3EPEDIA_DATA / "t3epedia_papers.json").is_file() else []
    t3e_dois = {norm_doi(p.get("doi")) for p in t3e_papers if p.get("doi")}
    t3e_titles = {norm_title(p.get("title")) for p in t3e_papers if p.get("title")}

    # Load discovery exclusions & pool lookup
    disc_excl = json.loads((PREPRINT_DATA / "exclusion_log.json").read_text(encoding="utf-8")) if (PREPRINT_DATA / "exclusion_log.json").is_file() else []
    pool_list = json.loads((PREPRINT_DATA / "discovery_pool.json").read_text(encoding="utf-8")) if (PREPRINT_DATA / "discovery_pool.json").is_file() else []
    pool_map = {r["preprint_id"]: r for r in pool_list}

    cached_grad_path = PREPRINT_DATA / "graduation_check.json"
    cached_grad = json.loads(cached_grad_path.read_text(encoding="utf-8")) if cached_grad_path.is_file() else {}

    active: list[dict[str, Any]] = []
    archive: list[dict[str, Any]] = []
    fulltext_excluded: list[dict[str, Any]] = []

    total_rejected = 0
    ungrounded_field_counts: collections.Counter[str] = collections.Counter()
    missing_box_fields = 0
    punitive_hits: list[str] = []
    prestige_hits: list[str] = []
    score_key_hits: list[str] = []
    tier_issues: list[str] = []
    grad_results: dict[str, Any] = dict(cached_grad)

    for path in sorted(CURATION_DIR.glob("*.json")):
        name = path.name
        if (
            name.endswith(".raw.json")
            or name.endswith(".verification_report.json")
            or name.endswith(".status.json")
        ):
            continue
        pid = name[:-5]
        claims = json.loads(path.read_text(encoding="utf-8"))
        status_path = CURATION_DIR / f"{pid}.status.json"
        status_obj = json.loads(status_path.read_text(encoding="utf-8")) if status_path.is_file() else {}
        st = status_obj.get("status") or ("curated" if claims else "E7_UNAVAILABLE_FULLTEXT")

        if not claims or st.startswith("E"):
            pmeta = pool_map.get(pid, {})
            fulltext_excluded.append({
                "preprint_id": pid,
                "doi": pmeta.get("doi", ""),
                "server": pmeta.get("server", ""),
                "title": pmeta.get("title", ""),
                "v1_date": pmeta.get("v1_date", ""),
                "exclusion_code": st if st.startswith("E") else "E7_UNAVAILABLE_FULLTEXT",
                "reason_detail": status_obj.get("notes", ""),
                "stage": "fulltext_verification",
            })
            continue

        # Verification report check
        rep_path = CURATION_DIR / f"{pid}.json.verification_report.json"
        rep_rejected = 0
        if rep_path.is_file():
            rep = json.loads(rep_path.read_text(encoding="utf-8"))
            rep_rejected = int(rep.get("rejected_records") or 0)
            total_rejected += rep_rejected
        else:
            total_rejected += 1

        # Process claims + deterministic R1-R7 ranking per claim
        clean_claims: list[dict[str, Any]] = []
        for c in claims:
            c_rel = make_relative(c)
            ug, mb = check_claim_provenance(c_rel)
            for uf in ug:
                ungrounded_field_counts[f"{pid}:{uf}"] += 1
            missing_box_fields += mb
            cqi = c_rel.get("claim_qualitative_inputs") or {}
            rule_id, tier_label = apply_rank_rule(cqi)
            c_rel["rank_rule_id"] = rule_id
            c_rel["rank_tier"] = tier_label
            clean_claims.append(c_rel)

        # Load non-punitive review
        rev_path = REVIEWS_DIR / f"{pid}.review.json"
        if not rev_path.is_file():
            print(f"[WARN] Missing review JSON for {pid}", file=sys.stderr)
            continue
        review = make_relative(json.loads(rev_path.read_text(encoding="utf-8")))
        lint = lint_review_text(pid, review)
        punitive_hits.extend(lint["punitive"])
        prestige_hits.extend(lint["prestige"])
        score_key_hits.extend(lint["numeric_score_keys"])
        tier_issues.extend(lint["quality_tier"])

        pqi = review.get("preprint_qualitative_inputs") or {}
        p_rule_id, p_rank_tier = apply_rank_rule(pqi)

        pmeta = pool_map.get(pid, {})
        c0 = clean_claims[0]
        prov0 = c0.get("provenance") or {}
        rec = {
            "preprint_id": pid,
            "doi": norm_doi(review.get("doi") or c0.get("doi") or pmeta.get("doi")),
            "twin_dois": pmeta.get("twin_dois") or [],
            "server": review.get("server") or pmeta.get("server") or "other",
            "title": review.get("title") or c0.get("title") or pmeta.get("title") or "",
            "authors": c0.get("authors") or pmeta.get("authors") or [],
            "v1_date": parse_iso_date(review.get("v1_date") or pmeta.get("v1_date") or c0.get("v1_date")),
            "posted_date_source": pmeta.get("posted_date_source") or "",
            "bacterial_species": review.get("bacterial_species") or c0.get("bacterial_species") or "",
            "interaction_mode": review.get("interaction_mode") or c0.get("interaction_mode") or "multi_kingdom_or_general",
            "native_hosts": review.get("native_hosts") or sorted({h for c in clean_claims for h in (c.get("native_hosts") or [])}),
            "assay_systems": review.get("assay_systems") or sorted({a for c in clean_claims for a in (c.get("assay_systems") or [])}),
            "effector_names": review.get("effector_names") or sorted({e for c in clean_claims for e in (c.get("effector_names") or [])}),
            "experimental_outputs_summary": review.get("experimental_outputs_summary") or "",
            "strengths": review.get("strengths") or [],
            "scope_and_context": review.get("scope_and_context") or "",
            "quality_tier": review.get("quality_tier") or "Focused / Mechanistic",
            "badges": review.get("badges") or {},
            "preprint_qualitative_inputs": pqi,
            "rank_rule_id": p_rule_id,
            "rank_tier": p_rank_tier,
            "license": prov0.get("license") or "",
            "oa_status": prov0.get("oa_status") or "",
            "download_source": prov0.get("download_source") or "",
            "source_file_path": prov0.get("file_path") or "",
            "claims_count": len(clean_claims),
            "rejected_records": rep_rejected,
            "claims": clean_claims,
        }

        # Multi-API graduation check
        if not args.skip_network_graduation or pid not in grad_results:
            grad = check_graduation_multi_api(rec, env, ua)
            grad_results[pid] = grad
        else:
            grad = grad_results[pid]
        rec["graduation"] = grad

        if grad.get("graduated"):
            rec["lifecycle_status"] = "published_archive"
            archive.append(rec)
        else:
            rec["lifecycle_status"] = "active_preprint"
            active.append(rec)

    # Sort deterministically by rank tier then v1_date desc
    tier_order = {"Breakthrough": 0, "Major advance": 1, "Notable advance": 2}
    active.sort(key=lambda r: (tier_order.get(r["rank_tier"], 9), r["v1_date"]), reverse=False)
    active.sort(key=lambda r: (tier_order.get(r["rank_tier"], 9), -int(r["v1_date"].replace("-", "") or "0")))
    archive.sort(key=lambda r: (tier_order.get(r["rank_tier"], 9), -int(r["v1_date"].replace("-", "") or "0")))

    all_excluded = disc_excl + fulltext_excluded

    # Write outputs
    active_txt = json.dumps(active, indent=2, ensure_ascii=False) + "\n"
    archive_txt = json.dumps(archive, indent=2, ensure_ascii=False) + "\n"
    excl_txt = json.dumps(all_excluded, indent=2, ensure_ascii=False) + "\n"

    (PREPRINT_DATA / "t3epreprints_active.json").write_text(active_txt, encoding="utf-8")
    (PREPRINT_DATA / "t3epreprints_archive.json").write_text(archive_txt, encoding="utf-8")
    (PREPRINT_DATA / "t3epreprints_excluded.json").write_text(excl_txt, encoding="utf-8")
    cached_grad_path.write_text(json.dumps(grad_results, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    disc_audit_path = PREPRINT_DATA / "discovery_audit.json"
    disc_audit = json.loads(disc_audit_path.read_text(encoding="utf-8")) if disc_audit_path.is_file() else {}
    SOURCES_MD.write_text(build_sources_md(active, archive, all_excluded, disc_audit), encoding="utf-8")

    # Cross-check E1 overlap == 0 and Active ∩ Archive == 0
    active_ids = {r["preprint_id"] for r in active}
    archive_ids = {r["preprint_id"] for r in archive}
    active_archive_overlap = sorted(active_ids & archive_ids)
    e1_overlap = []
    for r in active + archive:
        if (r["doi"] and r["doi"] in t3e_dois) or (norm_title(r["title"]) in t3e_titles):
            e1_overlap.append(r["preprint_id"])

    # Also update search_results/preprint_vor_dedup.json with graduated archive links
    dedup_path = SEARCH_DIR / "preprint_vor_dedup.json"
    dedup_list = json.loads(dedup_path.read_text(encoding="utf-8")) if dedup_path.is_file() else []
    existing_keys = {(x.get("kind"), x.get("doi")) for x in dedup_list}
    for r in archive:
        k = ("graduated_preprint", r["doi"])
        if k not in existing_keys:
            dedup_list.append({
                "kind": "graduated_preprint",
                "preprint_id": r["preprint_id"],
                "doi": r["doi"],
                "published_doi": (r.get("graduation") or {}).get("published_doi", ""),
                "published_date": (r.get("graduation") or {}).get("published_date", ""),
                "title": r["title"],
                "norm_title": norm_title(r["title"]),
            })
    dedup_path.write_text(json.dumps(dedup_list, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    # Automated linters across ALL generated JSON + SOURCES.md + scripts
    users_pat = "/" + "Users/"
    combined_out = active_txt + archive_txt + excl_txt
    abs_path_leaks = len(re.findall(users_pat, combined_out))
    p5_leaks = len(P5_TOKEN_RE.findall(combined_out))
    legacy_leaks = len(LEGACY_BIAS_RE.findall(combined_out))
    # Also scan scripts & T3Epedia JSONs
    t3e_json_path = T3EPEDIA_DATA / "t3epedia_papers.json"
    t3e_abs_leaks = len(re.findall(users_pat, t3e_json_path.read_text(encoding="utf-8"))) if t3e_json_path.is_file() else 0
    script_abs_leaks = 0
    for sp in list((WORKSPACE_ROOT / "t3epedia" / "scripts").glob("*.py")) + list((WORKSPACE_ROOT / "t3epreprints" / "scripts").glob("*.py")):
        script_abs_leaks += len(re.findall(users_pat, sp.read_text(encoding="utf-8")))

    excl_counts = collections.Counter(e.get("exclusion_code", "UNKNOWN") for e in all_excluded)
    active_by_rank = collections.Counter(r["rank_tier"] for r in active)
    active_by_mode = collections.Counter(r["interaction_mode"] for r in active)
    active_by_qtier = collections.Counter(r["quality_tier"] for r in active)
    t3e_audit = json.loads((T3EPEDIA_DATA / "t3epedia_audit.json").read_text(encoding="utf-8")) if (T3EPEDIA_DATA / "t3epedia_audit.json").is_file() else {}

    audit = {
        "generated_at_utc": dt.datetime.now(dt.timezone.utc).isoformat(),
        "active_preprints_total": len(active),
        "published_archive_total": len(archive),
        "total_verified_claims_active": sum(r["claims_count"] for r in active),
        "total_verified_claims_archive": sum(r["claims_count"] for r in archive),
        "active_by_rank_tier": dict(sorted(active_by_rank.items())),
        "active_by_interaction_mode": dict(sorted(active_by_mode.items())),
        "active_by_quality_tier": dict(sorted(active_by_qtier.items())),
        "exclusion_counts_total": dict(sorted(excl_counts.items())),
        "provenance_gate": {
            "rejected_records": total_rejected,
            "ungrounded_field_counts": dict(ungrounded_field_counts),
            "missing_box_fields": missing_box_fields,
        },
        "linters": {
            "punitive_hits": punitive_hits,
            "punitive_hit_count": len(punitive_hits),
            "prestige_hits": prestige_hits,
            "prestige_hit_count": len(prestige_hits),
            "numeric_score_key_hits": score_key_hits,
            "numeric_score_key_hit_count": len(score_key_hits),
            "quality_tier_issues": tier_issues,
            "p5_token_leaks": p5_leaks,
            "legacy_framework_leaks": legacy_leaks,
            "hardcoded_users_path_leaks_t3epreprints": abs_path_leaks,
            "hardcoded_users_path_leaks_t3epedia": t3e_abs_leaks,
            "hardcoded_users_path_leaks_scripts": script_abs_leaks,
            "e1_overlap_with_t3epedia": e1_overlap,
            "e1_overlap_count": len(e1_overlap),
            "active_archive_overlap": active_archive_overlap,
            "active_archive_overlap_count": len(active_archive_overlap),
            "t3epedia_empty_years": t3e_audit.get("temporal_continuity", {}).get("empty_years", []),
        },
    }
    (PREPRINT_DATA / "t3epreprints_audit.json").write_text(json.dumps(audit, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    print("=== T3Epreprints Build, Graduation & Linter Audit ===")
    print(f"Active preprints: {len(active)} | Published Archive: {len(archive)}")
    print(f"Active by rank: {audit['active_by_rank_tier']}")
    print(f"Active by interaction_mode: {audit['active_by_interaction_mode']}")
    print(f"Active by quality_tier: {audit['active_by_quality_tier']}")
    print(f"Provenance: rejected={total_rejected}, ungrounded={len(ungrounded_field_counts)}, missing_box={missing_box_fields}")
    print(f"Linters: punitive={len(punitive_hits)}, prestige={len(prestige_hits)}, score_keys={len(score_key_hits)}, p5={p5_leaks}, legacy={legacy_leaks}, abs_paths={abs_path_leaks+t3e_abs_leaks+script_abs_leaks}, e1_overlap={len(e1_overlap)}, active_archive_overlap={len(active_archive_overlap)}")
    if punitive_hits:
        print("  PUNITIVE:", punitive_hits[:10])
    if prestige_hits:
        print("  PRESTIGE:", prestige_hits[:10])


if __name__ == "__main__":
    main()
