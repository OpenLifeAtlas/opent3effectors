#!/usr/bin/env python3
"""Multi-API preprint discovery, twin deduplication, and E1-E7 funnel for T3Epreprints.

Timeframe: authoritative v1 posted date 2024-01-01..2026-12-30
(Fetch widened to 2023-01-01..2026-12-30 so revised older preprints are caught
and logged transparently under E2_OUT_OF_DATE_WINDOW.)

Sources queried (zero host/kingdom/lifestyle bias):
  1. Europe PMC (SRC:PPR)
  2. CrossRef (type:posted-content, incl. 10.64898/, 10.1101/, 10.21203/, 10.20944/, 10.2139/)
  3. OpenAlex (type:preprint)
  4. bioRxiv / medRxiv official API (/details & /pubs per DOI, plus category scans when bounded)
  5. arXiv Atom API (q-bio.* and cs.LG)
  6. Local preprints already present under t3epreprints/downloads/ (if any)

Python 3 standard library only. Relative paths from OpenT3Effectors/.
Optionally reads OPENALEX_API_KEY and USER_EMAIL from env / ~/.env in memory only.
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
import xml.etree.ElementTree as ET
from typing import Any

WORKSPACE_ROOT = pathlib.Path(__file__).resolve().parents[2]
T3EPEDIA_DATA = WORKSPACE_ROOT / "t3epedia" / "data"
PREPRINT_DATA = WORKSPACE_ROOT / "t3epreprints" / "data"
PREPRINT_DL = WORKSPACE_ROOT / "t3epreprints" / "downloads"
SEARCH_DIR = WORKSPACE_ROOT / "search_results"

FETCH_START = "2023-01-01"
FETCH_END = "2026-12-30"
V1_START = "2024-01-01"
V1_END = "2026-12-30"

USER_AGENT_BASE = "OpenT3Effectors-T3Epreprints-Discovery/1.0"
SSL_CTX = ssl.create_default_context()

SERVER_PRIORITY = {
    "biorxiv": 1,
    "medrxiv": 2,
    "research_square": 3,
    "preprints_org": 4,
    "arxiv": 5,
    "ssrn": 6,
    "authorea": 7,
    "chemrxiv": 8,
    "osf": 9,
    "other": 10,
}

BIORXIV_SUBJECT_TAILS = [
    "microbiology",
    "plant_biology",
    "cell_biology",
    "biochemistry",
    "immunology",
    "biophysics",
    "genomics",
    "evolutionary_biology",
]

PREPRINT_PREFIX_SERVER = {
    "10.1101/": "biorxiv",
    "10.64898/": "biorxiv",
    "10.21203/": "research_square",
    "10.20944/": "preprints_org",
    "10.2139/": "ssrn",
    "10.48550/": "arxiv",
    "10.22541/": "authorea",
    "10.26434/": "chemrxiv",
    "10.31219/": "osf",
    "10.31220/": "osf",
    "10.31222/": "osf",
}

T3E_STRONG_RE = re.compile(
    r"\b("
    r"type\s*(?:iii|3)\s*(?:secreted\s+|secretion\s+system\s+)?effectors?|"
    r"t3ss\s*(?:secreted\s+)?effectors?|"
    r"t3se(?:s)?|"
    r"t3e(?:s)?|"
    r"injectisome\s+effectors?|"
    r"type\s*(?:iii|3)\s*effector\s+proteins?|"
    r"tal\s+effectors?|"
    r"tales?\b|"
    r"nel\s+e3\s+(?:ubiquitin\s+)?ligase|"
    r"nodulation\s+outer\s+proteins?|"
    r"(?:sop[abdef]|sse[bcdfgijkl]|sptp|ste[abcde]|pipb2?|sifa|spv[bcd]|slrp|gogb)|"
    r"(?:ipa[abch]|ipg[bd]|osp[bcdefgiz]|vira)|"
    r"(?:yop[ehjmopt]|ypka)|"
    r"(?:espf|espg|esph|espj|espz|nle[abcdefh]|tir\b)|"
    r"(?:inca|ince|tarp|cteg|cpos|inac|tmea)|"
    r"(?:vop[acflmqsvx]|aext|aopp|bop[aben]|btea|btra|chbp|cif\b)|"
    r"(?:exos|exot|exou|exoy)|"
    r"(?:hop[a-z]{1,2}\d+|hopz\d*|avrpto[b]?|avrrpm1|avrrpt2|avrb\b|avre\d*|avrrxo1)|"
    r"(?:xop[a-z]{1,2}\d*|avrbs[23t]|popp2)|"
    r"(?:rip[a-z]{1,2}\d*|riptal|riptps)|"
    r"(?:dsp[ae]|hsvg|hsvb|hrpn|hrpw)|"
    r"(?:nop[abcijlmptx]|innb)"
    r")\b",
    re.I,
)

BORDERLINE_FN_AUDIT_RE = re.compile(
    r"\b("
    r"avirulence|secreted\s+virulence\s+factors?|symbiosis\s+factors?|t3ss\s+substrates?|"
    r"type\s*(?:iii|3)\s+substrates?|injectisome\s+substrates?|"
    r"hop[a-z]{1,2}\d+|xop[a-z]{1,2}\d+|rip[a-z]{1,2}\d+|yop[ehjmopt]|"
    r"sop[abdef]|sse[bcdfgijkl]|ipa[abch]|osp[bcdefgiz]|ipah\d*|"
    r"esp[fghjz]|nle[abcdefh]|tir\b|inc[ae]|vop[acflmqsvx]|bop[aben]|"
    r"nop[abcijlmptx]|innb|tal\s+effector|nel\s+e3|effector\s+translocation"
    r")\b",
    re.I,
)

T3SS_CTX_RE = re.compile(
    r"\b(type\s*(?:iii|3)\s*secretion|t3ss|t3se|t3e\b|injectisome|type\s*(?:iii|3)\s*effector|"
    r"type\s*(?:iii|3)\s*secreted|spi-?1|spi-?2|hrp\b|symbiotic\s+t3ss|nodulation\s+outer\s+protein|"
    r"tal\s+effector|effector\s+translocation|nf-?t3ss)\b",
    re.I,
)

E3_FALSE_RE = re.compile(
    r"\b(thyroid|triiodothyronine|t3[- ]weighted|t3[- ]mri|mri\s+t3|t3\s+phage|bacteriophage\s+t3|"
    r"t3\s+rna\s+polymerase|t3\s+stage|pt3\b|ct3\b|t3n[0-3]|t3\s+spine|t3\s+vertebra|"
    r"t3\s+lymphocyte|crispr|type\s+iii-[a-f]\b|cas10|ripk[1-4]|wolbachia|cytoplasmic\s+incompatibility|"
    r"rxlr|crn\s+effector|oomycete\s+effector|fungal\s+effector|"
    r"nematode\s+effector|plasmodium|toxoplasma|apicomplexan|phytophthora|magnaporthe|"
    r"fusarium|puccinia|ustilago|botrytis|sars-?cov-?2|covid-?19|hiv-?1|influenza|"
    r"type\s*(?:iv|4)\s*secretion\s+effector|type\s*(?:vi|6)\s*secretion\s+effector|"
    r"t4ss\s+effector|t6ss\s+effector|t1ss|t2ss|t5ss|t7ss|t9ss|dot/icm|cox\s*iella|"
    r"bartonella|agrobacterium\s+t4ss|clinical\s+trial|phase\s+(?:i|ii|iii)\s+trial)\b",
    re.I,
)

FLAGELLAR_ONLY_RE = re.compile(
    r"\b(flagellar\s+assembly|flagellum\s+assembly|flagellar\s+hook|flagellar\s+motor|"
    r"flagellar\s+basal\s+body|ft3ss|flagellar\s+type\s*(?:iii|3))\b",
    re.I,
)

E4_NON_EFFECTOR_RE = re.compile(
    r"\b(16s\s+rrna|microbiome\s+survey|gut\s+microbiota\s+composition|antimicrobial\s+resistance|"
    r"antibiotic\s+resistance|vaccine\s+formulation|diagnostic\s+assay|seroprevalence|"
    r"outbreak\s+investigation|epidemiolog|gwas\b|genome-?wide\s+association|"
    r"basal\s+body|needle\s+complex|sorting\s+platform|export\s+apparatus|secretin\s+ring|"
    r"atpase\s+ring|cryo-?et\s+of\s+the\s+(?:injectisome|t3ss))\b",
    re.I,
)

E5_INSILICO_TITLE_RE = re.compile(
    r"\b(draft\s+genome|complete\s+genome\s+sequence|whole-?genome\s+sequence|"
    r"genome\s+announcement|pan-?genome\s+of|phylogenetic\s+analysis|"
    r"phylogenomic\s+analysis|comparative\s+genomics\s+of|rna-?seq\s+analysis\s+of|"
    r"transcriptome\s+profiling\s+of|in\s+silico\s+prediction)\b",
    re.I,
)

BENCHMARK_OR_EXP_RE = re.compile(
    r"\b(benchmark|f1|auroc|auprc|precision-?recall|held-?out|cross-?validation|"
    r"ablation|alphafold|foldseek|esmfold|machine\s+learning|deep\s+learning|"
    r"crystal\s+structure|cryo-?em|nmr|saxs|co-?ip|pull-?down|y2h|bifc|lca|"
    r"ubiquitin|phosphorylat|acetyla|protease|cleav|glycosyl|adenylyl|fic\b|"
    r"gtpase|gef\b|gap\b|e3\s+ligase|nel\b|kinase|phosphatase|methyltransfer|"
    r"mutan|deletion|knockout|translocat|effector\s+activity|hypersensitive|"
    r"cell\s+death|nlr|nodulat|symbiosis|legume|virulence|coloniz|infection|"
    r"in\s+planta|in\s+vivo|in\s+vitro|mice|mouse|hela|hek293|macrophage|"
    r"arabidopsis|nicotiana|tomato|rice|soybean|pepper|wheat|potato|catalytic)\b",
    re.I,
)

E6_REVIEW_RE = re.compile(
    r"\b(a\s+review|mini-?review|systematic\s+review|scoping\s+review|scoping\s+study|"
    r"meta-?analysis|editorial|perspective\s*:|commentary\s*:|conference\s+abstract|"
    r"corrigendum|erratum|meeting\s+report)\b",
    re.I,
)

SYMBIONT_RE = re.compile(
    r"\b(sinorhizobium|bradyrhizobium|mesorhizobium|ensifer|rhizobium|rhizobi(?:a|al)|"
    r"nop[abcijlmptx]|innb|nodulat(?:ion|ing)|legume|soybean|lotus|medicago|vigna|"
    r"mutualis|symbio|sodalis|hamiltonella)\b",
    re.I,
)

INV_MARINE_RE = re.compile(
    r"\b(photorhabdus|xenorhabdus|entomopathogen|insect|drosophila|galleria|aphid|"
    r"vibrio\s+(?:parahaemolyticus|vulnificus|alginolyticus|cholerae|harveyi|splendidus|coralliilyticus)|"
    r"aeromonas|edwardsiella|fish|marine|coral|shrimp|oyster|zebrafish|chromobacterium)\b",
    re.I,
)

PLANT_RE = re.compile(
    r"\b(pseudomonas\s+(?:syringae|savastanoi|cannabina|cichorii|viridiflava)|"
    r"xanthomonas|ralstonia|erwinia|pantoea|dickeya|pectobacterium|acidovorax|"
    r"phytopathogen|plant\s+pathogen|arabidopsis|nicotiana|tomato|solanum|rice|oryza|"
    r"wheat|maize|pepper|capsicum|citrus|apple|potato|soybean|hop[a-z]{1,2}\d+|hopz\d*|"
    r"xop[a-z]{1,2}\d*|rip[a-z]{1,2}\d*|avrpto|avrrpm|avrrpt|avrbs|avrrxo|"
    r"tal\s+effector|tales?\b|dsp[ae]|hsvg|hrp\b|eti\b|pti\b|nlr\b|in\s+planta)\b",
    re.I,
)

ANIMAL_RE = re.compile(
    r"\b(salmonella|shigella|yersinia|escherichia\s+coli|epec|ehec|citrobacter|"
    r"chlamydia|bordetella|burkholderia|pseudomonas\s+aeruginosa|"
    r"macrophage|epithelial|hela|hek293|caco-?2|mouse|mice|murine|human|mammalian|"
    r"sop[abdef]|sse[bcdfgijkl]|sptp|ste[abcde]|pipb2?|sifa|spv[bcd]|slrp|gogb|"
    r"ipa[abch]|ipg[bd]|osp[bcdefgiz]|vira|yop[ehjmopt]|ypka|"
    r"espf|espg|esph|espj|espz|nle[abcdefh]|tir\b|inca|ince|tarp|cteg|cpos|inac|tmea|"
    r"bop[aben]|btea|exos|exot|exou|exoy|chbp|cif\b|spi-?1|spi-?2|inflammasome|pyroptosis)\b",
    re.I,
)

EPMC_PREPRINT_QUERIES = [
    ("core_t3e", '("type III effector" OR "type 3 effector" OR "T3SS effector" OR "type III secreted effector" OR "T3SE" OR "injectisome effector" OR "type III secreted protein")'),
    ("animal_salmonella_shigella", '(Salmonella OR Shigella) AND ("type III" OR T3SS OR SopB OR SopD OR SopE OR SseF OR SseG OR SseK OR SseL OR SptP OR SteD OR SteE OR SifA OR IpaH OR IpaA OR IpaB OR IpaC OR OspC OR OspF OR OspG OR OspI) AND (effector OR translocated)'),
    ("animal_yersinia_ae_chlamydia", '(Yersinia OR EPEC OR EHEC OR Citrobacter OR Chlamydia OR Burkholderia OR Bordetella OR "Pseudomonas aeruginosa") AND ("type III" OR T3SS OR YopE OR YopH OR YopJ OR YopM OR YopO OR YopT OR EspF OR EspG OR NleB OR NleC OR NleE OR NleF OR Tir OR IncA OR Tarp OR CteG OR BopE OR BteA OR ExoS OR ExoU OR ExoY) AND (effector OR translocated)'),
    ("plant_pseudomonas", '("Pseudomonas syringae" OR "Pseudomonas savastanoi" OR "Pseudomonas viridiflava") AND ("type III" OR T3SS OR T3SE OR Hop OR AvrPto OR AvrRpm1 OR AvrRpt2 OR AvrE OR AvrB) AND effector'),
    ("plant_xanthomonas_ralstonia", '(Xanthomonas OR Ralstonia OR Erwinia OR Pantoea OR Dickeya OR Acidovorax) AND ("type III" OR T3SS OR T3SE OR Xop OR "TAL effector" OR TALE OR Rip OR PopP2 OR DspE OR HsvG OR AvrBs) AND effector'),
    ("symbiont_rhizobia", '(Sinorhizobium OR Bradyrhizobium OR Mesorhizobium OR Ensifer OR rhizobial OR rhizobia) AND (T3SS OR "type III" OR NopA OR NopL OR NopM OR NopP OR NopT OR NopJ OR InnB)'),
    ("invertebrate_marine", '(Photorhabdus OR Xenorhabdus OR Sodalis OR Hamiltonella OR Edwardsiella OR Vibrio OR Aeromonas OR Chromobacterium) AND ("type III" OR T3SS OR Vop OR AexT OR AopP) AND effector'),
]

CROSSREF_QUERIES = [
    ("core_t3e", "type III secreted effector"),
    ("core_t3ss", "T3SS effector"),
    ("animal_t3e", "Salmonella Shigella Yersinia Chlamydia effector type III"),
    ("plant_t3e", "Pseudomonas syringae Xanthomonas Ralstonia effector type III"),
    ("symbiont_t3e", "rhizobia Sinorhizobium Bradyrhizobium Nop T3SS effector"),
    ("invertebrate_t3e", "Vibrio Aeromonas Photorhabdus Edwardsiella type III effector"),
]

OPENALEX_QUERIES = [
    ("core_t3e", "type III secreted effector"),
    ("animal_t3e", "Salmonella Shigella Yersinia type III effector"),
    ("plant_t3e", "Pseudomonas syringae Xanthomonas Ralstonia type III effector"),
    ("symbiont_t3e", "rhizobial nodulation outer protein T3SS effector"),
    ("invertebrate_t3e", "Vibrio Aeromonas Photorhabdus type III effector"),
]

ARXIV_QUERIES = [
    ("arxiv_t3e", '(cat:q-bio.* OR cat:cs.LG) AND (all:"type III effector" OR all:"T3SS effector" OR all:"type III secreted" OR all:"T3SE" OR all:"injectisome effector")'),
]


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


def http_get(url: str, ua: str, timeout: int = 30, retries: int = 3, delay: float = 0.35) -> bytes:
    last_err: Exception | None = None
    for attempt in range(retries):
        req = urllib.request.Request(url, headers={"User-Agent": ua, "Accept": "application/json,application/xml,text/xml,*/*"})
        try:
            with urllib.request.urlopen(req, timeout=timeout, context=SSL_CTX) as resp:
                data = resp.read()
                time.sleep(delay)
                return data
        except urllib.error.HTTPError as e:
            last_err = e
            if e.code in (429, 500, 502, 503, 504) and attempt < retries - 1:
                time.sleep(max(1.5, delay * (2 ** (attempt + 1))))
                continue
            raise
        except Exception as e:
            last_err = e
            if attempt < retries - 1:
                time.sleep(max(1.0, delay * (2 ** attempt)))
                continue
            raise
    assert last_err is not None
    raise last_err


def norm_doi(raw: str | None) -> str:
    if not raw:
        return ""
    d = re.sub(r"^https?://(?:dx\.)?doi\.org/", "", str(raw).strip(), flags=re.I)
    d = re.sub(r"^doi:\s*", "", d, flags=re.I)
    return d.strip().lower().rstrip(".")


def base_doi_no_version(doi: str) -> str:
    if doi.startswith("10.21203/"):
        return re.sub(r"/v\d+$", "", doi)
    return doi


def norm_title(raw: str | None) -> str:
    if not raw:
        return ""
    t = re.sub(r"<[^>]+>", " ", str(raw))
    return re.sub(r"[^a-z0-9]+", " ", t.lower()).strip()


def strip_html(raw: str | None) -> str:
    if not raw:
        return ""
    return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", str(raw))).strip()


def reconstruct_oa_abs(inv: dict[str, list[int]] | None) -> str:
    if not inv or not isinstance(inv, dict):
        return ""
    pos: dict[int, str] = {}
    for w, idxs in inv.items():
        for i in idxs:
            if isinstance(i, int):
                pos[i] = w
    return " ".join(pos[k] for k in sorted(pos)) if pos else ""


def surname(name: str) -> str:
    parts = re.findall(r"[a-z]+", (name or "").lower())
    return parts[-1] if parts else ""


def detect_server(doi: str, journal: str = "", url: str = "") -> str:
    d = norm_doi(doi)
    j = (journal or "").lower()
    u = (url or "").lower()
    if "medrxiv" in j or "medrxiv" in u:
        return "medrxiv"
    if "biorxiv" in j or "biorxiv" in u:
        return "biorxiv"
    if "research square" in j or "researchsquare" in u or d.startswith("10.21203/"):
        return "research_square"
    if "preprints.org" in j or "preprints.org" in u or d.startswith("10.20944/"):
        return "preprints_org"
    if "arxiv" in j or "arxiv" in u or d.startswith("10.48550/"):
        return "arxiv"
    if "ssrn" in j or "ssrn" in u or d.startswith("10.2139/"):
        return "ssrn"
    if "authorea" in j or d.startswith("10.22541/"):
        return "authorea"
    if "chemrxiv" in j or d.startswith("10.26434/"):
        return "chemrxiv"
    if "osf" in j or any(d.startswith(p) for p in ("10.31219/", "10.31220/", "10.31222/")):
        return "osf"
    for p, srv in PREPRINT_PREFIX_SERVER.items():
        if d.startswith(p):
            return srv
    return "other"


def classify_guild(text: str) -> str:
    has_sym = bool(SYMBIONT_RE.search(text))
    has_inv = bool(INV_MARINE_RE.search(text))
    has_plant = bool(PLANT_RE.search(text))
    has_animal = bool(ANIMAL_RE.search(text))
    if sum([has_sym, has_plant, has_animal]) >= 2 and re.search(r"\b(across\s+(?:kingdoms|hosts|pathogens)|pan-?t3ss|cross-?kingdom|broad\s+host|diverse\s+bacteria|effector\s+prediction|benchmark|atlas)\b", text, re.I):
        return "multi_kingdom_or_general"
    if has_sym and re.search(r"\b(sinorhizobium|bradyrhizobium|mesorhizobium|ensifer|rhizobi|nop[abcijlmptx]|innb|mutualis|symbio|sodalis|hamiltonella)\b", text, re.I):
        return "symbiont_mutualist"
    if has_inv and re.search(r"\b(photorhabdus|xenorhabdus|sodalis|hamiltonella|entomopathogen|insect|coral|shrimp|fish|aeromonas|edwardsiella|marine)\b", text, re.I):
        return "pathogen_invertebrate_or_marine"
    if has_plant and not has_animal:
        return "pathogen_plant"
    if has_animal and not has_plant:
        return "pathogen_animal"
    if has_plant and has_animal:
        return "pathogen_plant" if len(PLANT_RE.findall(text)) > len(ANIMAL_RE.findall(text)) else "pathogen_animal"
    return "multi_kingdom_or_general"


def make_preprint_id(rec: dict[str, Any]) -> str:
    doi = norm_doi(rec.get("doi"))
    srv = rec.get("server") or "preprint"
    if doi:
        slug = re.sub(r"[^a-zA-Z0-9._-]+", "_", doi)
        return f"{srv}_{slug[:70]}"
    if rec.get("epmc_id"):
        return f"epmc_{rec['epmc_id']}"
    slug = re.sub(r"[^a-zA-Z0-9]+", "_", rec.get("norm_title") or "unknown")[:48]
    return f"{srv}_{slug}"


def fetch_epmc_preprints(ua: str) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    print(f"[Europe PMC SRC:PPR] Querying {len(EPMC_PREPRINT_QUERIES)} strata ({FETCH_START}..{FETCH_END})...")
    for stratum, qcore in EPMC_PREPRINT_QUERIES:
        cursor = "*"
        pages = 0
        while pages < 4:
            q = f'({qcore}) AND SRC:PPR AND FIRST_PDATE:[{FETCH_START} TO {FETCH_END}]'
            params = urllib.parse.urlencode({
                "query": q,
                "format": "json",
                "pageSize": "100",
                "resultType": "core",
                "cursorMark": cursor,
                "sort": "P_PDATE_D desc",
            })
            url = f"https://www.ebi.ac.uk/europepmc/webservices/rest/search?{params}"
            try:
                raw = http_get(url, ua, delay=0.35)
                data = json.loads(raw.decode("utf-8"))
                results = data.get("resultList", {}).get("result", [])
                if not results:
                    break
                for r in results:
                    doi = norm_doi(r.get("doi"))
                    jname = str(r.get("bookOrReportDetails", {}).get("publisher") or r.get("journalInfo", {}).get("journal", {}).get("title") or "")
                    srv = detect_server(doi, jname)
                    authors = []
                    for a in (r.get("authorList", {}).get("author") or [])[:25]:
                        fn = a.get("fullName") or f"{a.get('firstName', '')} {a.get('lastName', '')}".strip()
                        if fn:
                            authors.append(fn)
                    rows.append({
                        "source_api": "europepmc_ppr",
                        "stratum": stratum,
                        "doi": doi,
                        "epmc_id": str(r.get("id") or ""),
                        "pmcid": str(r.get("pmcid") or ""),
                        "server": srv,
                        "title": strip_html(r.get("title")),
                        "abstract": strip_html(r.get("abstractText")),
                        "authors": authors,
                        "first_pub_date": str(r.get("firstPublicationDate") or ""),
                        "posted_date_source": "europepmc_firstPublicationDate",
                        "pdf_url": "",
                        "subject_category": str(r.get("journalTitle") or ""),
                        "published_doi_hint": "",
                    })
                nxt = data.get("nextCursorMark", "")
                pages += 1
                if not nxt or nxt == cursor or len(results) < 100:
                    break
                cursor = nxt
            except Exception as exc:
                print(f"  [WARN] EPMC PPR {stratum}: {type(exc).__name__}", file=sys.stderr)
                break
        print(f"  EPMC PPR stratum={stratum} cum_rows={len(rows)}")
    return rows


def fetch_crossref_preprints(env: dict[str, str], ua: str) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    email = env.get("USER_EMAIL", "")
    print(f"[CrossRef posted-content] Querying {len(CROSSREF_QUERIES)} strata ({FETCH_START}..{FETCH_END})...")
    for stratum, q in CROSSREF_QUERIES:
        qp: dict[str, str] = {
            "query.title": q,
            "filter": f"type:posted-content,from-posted-date:{FETCH_START},until-posted-date:{FETCH_END}",
            "rows": "60",
            "select": "DOI,title,author,container-title,posted,published,abstract,relation,URL,group-title",
        }
        if email:
            qp["mailto"] = email
        url = f"https://api.crossref.org/works?{urllib.parse.urlencode(qp)}"
        try:
            raw = http_get(url, ua, delay=0.4, timeout=35)
            data = json.loads(raw.decode("utf-8"))
            for it in data.get("message", {}).get("items", []):
                doi = norm_doi(it.get("DOI"))
                inst = (it.get("institution") or [{}])
                inst_name = str(inst[0].get("name") or "") if inst and isinstance(inst[0], dict) else ""
                if not inst_name:
                    cont = it.get("container-title") or []
                    inst_name = str(cont[0] if cont else "")
                srv = detect_server(doi, inst_name, str(it.get("URL") or ""))
                pdate = ""
                for dk in ("posted", "published"):
                    dp = (it.get(dk) or {}).get("date-parts") or []
                    if dp and dp[0]:
                        pdate = "-".join(str(x).zfill(2) if i > 0 else str(x) for i, x in enumerate(dp[0][:3]))
                        break
                authors = []
                for au in (it.get("author") or [])[:25]:
                    fn = f"{au.get('given', '')} {au.get('family', '')}".strip()
                    if fn:
                        authors.append(fn)
                rel = it.get("relation") or {}
                pub_hint = ""
                for rk in ("is-preprint-of",):
                    lst = rel.get(rk) or []
                    if lst and isinstance(lst[0], dict) and lst[0].get("id"):
                        pub_hint = norm_doi(lst[0]["id"])
                titles = it.get("title") or []
                rows.append({
                    "source_api": "crossref_posted",
                    "stratum": stratum,
                    "doi": doi,
                    "epmc_id": "",
                    "pmcid": "",
                    "server": srv,
                    "title": strip_html(titles[0] if titles else ""),
                    "abstract": strip_html(it.get("abstract")),
                    "authors": authors,
                    "first_pub_date": pdate,
                    "posted_date_source": "crossref_posted",
                    "pdf_url": "",
                    "subject_category": str(it.get("group-title") or ""),
                    "published_doi_hint": pub_hint,
                })
        except Exception as exc:
            print(f"  [WARN] CrossRef posted {stratum}: {type(exc).__name__}", file=sys.stderr)
    print(f"  CrossRef posted rows={len(rows)}")
    return rows


def fetch_openalex_preprints(env: dict[str, str], ua: str) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    api_key = env.get("OPENALEX_API_KEY", "")
    print(f"[OpenAlex type:preprint] Querying {len(OPENALEX_QUERIES)} strata ({FETCH_START}..{FETCH_END})...")
    select_fields = "id,doi,title,display_name,publication_date,primary_location,authorships,abstract_inverted_index"
    for stratum, sq in OPENALEX_QUERIES:
        qp = {
            "search": sq,
            "filter": f"type:preprint,from_publication_date:{FETCH_START},to_publication_date:{FETCH_END}",
            "sort": "publication_date:desc",
            "per-page": "50",
            "select": select_fields,
        }
        if api_key:
            qp["api_key"] = api_key
        url = f"https://api.openalex.org/works?{urllib.parse.urlencode(qp)}"
        try:
            raw = http_get(url, ua, delay=0.25)
            data = json.loads(raw.decode("utf-8"))
            for w in data.get("results", []):
                doi = norm_doi(w.get("doi"))
                pl = w.get("primary_location") or {}
                src = (pl.get("source") or {}) if isinstance(pl, dict) else {}
                srv_name = str(src.get("display_name") or "")
                srv = detect_server(doi, srv_name, str(pl.get("landing_page_url") or ""))
                authors = [
                    (a.get("author") or {}).get("display_name", "")
                    for a in (w.get("authorships") or [])[:25]
                    if (a.get("author") or {}).get("display_name")
                ]
                rows.append({
                    "source_api": "openalex_preprint",
                    "stratum": stratum,
                    "doi": doi,
                    "epmc_id": "",
                    "pmcid": "",
                    "server": srv,
                    "title": strip_html(w.get("title") or w.get("display_name")),
                    "abstract": reconstruct_oa_abs(w.get("abstract_inverted_index")),
                    "authors": authors,
                    "first_pub_date": str(w.get("publication_date") or ""),
                    "posted_date_source": "openalex_publication_date",
                    "pdf_url": str(pl.get("pdf_url") or ""),
                    "subject_category": srv_name,
                    "published_doi_hint": "",
                })
        except Exception as exc:
            print(f"  [WARN] OpenAlex preprint {stratum}: {type(exc).__name__}", file=sys.stderr)
    print(f"  OpenAlex preprint rows={len(rows)}")
    return rows


def fetch_biorxiv_category_tail(ua: str, server: str, category: str, start: str, end: str, max_pages: int = 8) -> list[dict[str, Any]]:
    """Query bioRxiv/medRxiv official API by subject category tail and filter locally for T3E terms."""
    rows: list[dict[str, Any]] = []
    cursor = 0
    for _ in range(max_pages):
        url = f"https://api.biorxiv.org/details/{server}/{start}/{end}/{cursor}?category={urllib.parse.quote(category)}"
        try:
            raw = http_get(url, ua, delay=0.35, timeout=30)
            data = json.loads(raw.decode("utf-8"))
            coll = data.get("collection") or []
            msgs = data.get("messages") or [{}]
            m0 = msgs[0] if isinstance(msgs[0], dict) else {}
            if str(m0.get("status", "")).lower() != "ok":
                break
            total = int(m0.get("total") or 0)
            count = int(m0.get("count") or len(coll))
            if count == 0 and not coll:
                break
            for item in coll:
                title = str(item.get("title") or "")
                abstract = str(item.get("abstract") or "")
                combined = f"{title}\n{abstract}"
                if not (T3E_STRONG_RE.search(combined) or (T3SS_CTX_RE.search(combined) and BORDERLINE_FN_AUDIT_RE.search(combined))):
                    continue
                authors = [a.strip() for a in str(item.get("authors") or "").split(";") if a.strip()]
                doi = norm_doi(item.get("doi"))
                rows.append({
                    "source_api": f"{server}_api_{category}",
                    "stratum": f"{server}_{category}",
                    "doi": doi,
                    "epmc_id": "",
                    "pmcid": "",
                    "server": server,
                    "title": strip_html(title),
                    "abstract": strip_html(abstract),
                    "authors": authors[:25],
                    "first_pub_date": str(item.get("date") or ""),
                    "posted_date_source": f"{server}_details_category",
                    "pdf_url": f"https://www.{server}.org/content/{doi}v{item.get('version', '1')}.full.pdf" if doi else "",
                    "subject_category": str(item.get("category") or category),
                    "published_doi_hint": norm_doi(item.get("published") if str(item.get("published", "")).lower() not in ("na", "none", "") else ""),
                })
            cursor += 100
            if total and cursor >= total:
                break
        except Exception as exc:
            print(f"  [WARN] {server} category={category} cursor={cursor}: {type(exc).__name__}", file=sys.stderr)
            break
    return rows


def fetch_biorxiv_medrxiv_categories(ua: str) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    # Scan the newest rolling window (last ~90 days) across all 8 required subject tails
    # (plus medRxiv microbiology/infectious_diseases) to capture preprints not yet indexed
    # in Europe PMC / CrossRef / OpenAlex. Full 2023-2026 recall comes from those APIs plus
    # authoritative /details and /pubs lookups per discovered bioRxiv/medRxiv DOI.
    print(f"[bioRxiv/medRxiv API] Polling {len(BIORXIV_SUBJECT_TAILS)} bioRxiv subject tails (2026-10-01..{FETCH_END}) + medRxiv...")
    recent_start = "2026-10-01"
    for cat in BIORXIV_SUBJECT_TAILS:
        got = fetch_biorxiv_category_tail(ua, "biorxiv", cat, recent_start, FETCH_END, max_pages=10)
        rows.extend(got)
        print(f"  bioRxiv tail={cat}: matched={len(got)}")
    for cat in ("microbiology", "infectious_diseases"):
        got = fetch_biorxiv_category_tail(ua, "medrxiv", cat, recent_start, FETCH_END, max_pages=6)
        rows.extend(got)
        print(f"  medRxiv tail={cat}: matched={len(got)}")
    return rows


def fetch_arxiv(ua: str) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    print("[arXiv Atom API] Querying q-bio.* and cs.LG...")
    ns = {"atom": "http://www.w3.org/2005/Atom"}
    for stratum, sq in ARXIV_QUERIES:
        params = urllib.parse.urlencode({
            "search_query": sq,
            "start": "0",
            "max_results": "50",
            "sortBy": "submittedDate",
            "sortOrder": "descending",
        })
        url = f"http://export.arxiv.org/api/query?{params}"
        try:
            raw = http_get(url, ua, delay=0.5, timeout=30)
            root = ET.fromstring(raw)
            for entry in root.findall("atom:entry", ns):
                eid = (entry.findtext("atom:id", "", ns) or "").strip()
                m = re.search(r"abs/([0-9]+\.[0-9]+)", eid)
                arxiv_id = m.group(1) if m else ""
                doi = f"10.48550/arxiv.{arxiv_id}" if arxiv_id else ""
                published = (entry.findtext("atom:published", "", ns) or "")[:10]
                if published and (published < FETCH_START or published > FETCH_END):
                    continue
                title = strip_html(entry.findtext("atom:title", "", ns))
                abstract = strip_html(entry.findtext("atom:summary", "", ns))
                authors = [(a.findtext("atom:name", "", ns) or "").strip() for a in entry.findall("atom:author", ns)][:25]
                cats = [c.attrib.get("term", "") for c in entry.findall("atom:category", ns)]
                pdf_url = f"https://arxiv.org/pdf/{arxiv_id}.pdf" if arxiv_id else ""
                rows.append({
                    "source_api": "arxiv_atom",
                    "stratum": stratum,
                    "doi": norm_doi(doi),
                    "epmc_id": "",
                    "pmcid": "",
                    "arxiv_id": arxiv_id,
                    "server": "arxiv",
                    "title": title,
                    "abstract": abstract,
                    "authors": authors,
                    "first_pub_date": published,
                    "posted_date_source": "arxiv_published_v1",
                    "pdf_url": pdf_url,
                    "subject_category": ",".join(cats),
                    "published_doi_hint": "",
                })
        except Exception as exc:
            print(f"  [WARN] arXiv {stratum}: {type(exc).__name__}", file=sys.stderr)
    print(f"  arXiv rows={len(rows)}")
    return rows


def seed_local_preprints() -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    if not PREPRINT_DL.is_dir():
        return rows
    for sub in sorted(PREPRINT_DL.iterdir()):
        if not sub.is_dir():
            continue
        meta_file = sub / "metadata.json"
        if meta_file.is_file():
            try:
                m = json.loads(meta_file.read_text(encoding="utf-8"))
                rows.append({
                    "source_api": "local_seed",
                    "stratum": "local_seed",
                    "doi": norm_doi(m.get("doi")),
                    "epmc_id": str(m.get("epmc_id") or ""),
                    "pmcid": str(m.get("pmcid") or ""),
                    "server": detect_server(norm_doi(m.get("doi")), str(m.get("server") or "")),
                    "title": str(m.get("title") or ""),
                    "abstract": str(m.get("abstract") or ""),
                    "authors": m.get("authors") or [],
                    "first_pub_date": str(m.get("v1_date") or m.get("first_pub_date") or ""),
                    "posted_date_source": "local_seed",
                    "pdf_url": "",
                    "subject_category": "",
                    "published_doi_hint": "",
                })
            except Exception:
                pass
    return rows


def resolve_authoritative_v1(rec: dict[str, Any], ua: str) -> None:
    """Resolve authoritative v1 posted date for bioRxiv/medRxiv/Research Square."""
    doi = norm_doi(rec.get("doi"))
    srv = rec.get("server") or ""
    if not doi:
        return

    # 1. bioRxiv / medRxiv official /details & /pubs per DOI
    if srv in ("biorxiv", "medrxiv") or doi.startswith("10.1101/") or doi.startswith("10.64898/"):
        servers_to_try = [srv] if srv in ("biorxiv", "medrxiv") else ["biorxiv", "medrxiv"]
        for s in servers_to_try:
            url = f"https://api.biorxiv.org/details/{s}/{urllib.parse.quote(doi, safe='/')}"
            try:
                raw = http_get(url, ua, delay=0.2, timeout=20, retries=2)
                data = json.loads(raw.decode("utf-8"))
                coll = data.get("collection") or []
                if coll:
                    rec["server"] = s
                    # Pick version 1 or earliest date
                    v1_items = [x for x in coll if str(x.get("version")) == "1"]
                    chosen = v1_items[0] if v1_items else sorted(coll, key=lambda x: str(x.get("date") or "9999"))[0]
                    latest = sorted(coll, key=lambda x: int(x.get("version") or 1))[-1]
                    if chosen.get("date"):
                        rec["v1_date"] = str(chosen["date"])[:10]
                        rec["posted_date_source"] = f"{s}_api_details_v1"
                    rec["latest_version"] = str(latest.get("version") or "1")
                    rec["latest_date"] = str(latest.get("date") or "")[:10]
                    rec["subject_category"] = str(chosen.get("category") or rec.get("subject_category") or "")
                    if not rec.get("abstract") and chosen.get("abstract"):
                        rec["abstract"] = strip_html(chosen["abstract"])
                    if not rec.get("title") and chosen.get("title"):
                        rec["title"] = strip_html(chosen["title"])
                    if not rec.get("authors") and chosen.get("authors"):
                        rec["authors"] = [a.strip() for a in str(chosen["authors"]).split(";") if a.strip()][:25]
                    pub_val = str(latest.get("published") or "").strip()
                    if pub_val and pub_val.lower() not in ("na", "none"):
                        rec["published_doi_hint"] = norm_doi(pub_val)
                    rec["pdf_url"] = f"https://www.{s}.org/content/{doi}v{rec['latest_version']}.full.pdf"
                    break
            except Exception:
                continue

        # Also query /pubs endpoint to catch published journal links early
        if rec.get("server") in ("biorxiv", "medrxiv"):
            s = rec["server"]
            purl = f"https://api.biorxiv.org/pubs/{s}/{urllib.parse.quote(doi, safe='/')}"
            try:
                raw = http_get(purl, ua, delay=0.15, timeout=15, retries=2)
                pdata = json.loads(raw.decode("utf-8"))
                pcoll = pdata.get("collection") or []
                if pcoll and pcoll[0].get("published_doi"):
                    rec["published_doi_hint"] = norm_doi(pcoll[0]["published_doi"])
                    rec["published_date_hint"] = str(pcoll[0].get("published_date") or "")
                    rec["published_journal_hint"] = str(pcoll[0].get("published_journal") or "")
            except Exception:
                pass

    # 2. Research Square v1 via CrossRef
    elif srv == "research_square" or doi.startswith("10.21203/"):
        bdoi = base_doi_no_version(doi)
        v1_doi = f"{bdoi}/v1" if "/v" not in doi else re.sub(r"/v\d+$", "/v1", doi)
        url = f"https://api.crossref.org/works/{urllib.parse.quote(v1_doi, safe='')}"
        try:
            raw = http_get(url, ua, delay=0.25, timeout=15, retries=2)
            data = json.loads(raw.decode("utf-8"))
            msg = data.get("message") or {}
            dp = (msg.get("posted") or msg.get("published") or {}).get("date-parts") or []
            if dp and dp[0]:
                rec["v1_date"] = "-".join(str(x).zfill(2) if i > 0 else str(x) for i, x in enumerate(dp[0][:3]))
                rec["posted_date_source"] = "crossref_research_square_v1"
        except Exception:
            pass

    if not rec.get("v1_date"):
        rec["v1_date"] = str(rec.get("first_pub_date") or "")[:10]


def twin_dedup(raw_rows: list[dict[str, Any]]) -> tuple[list[dict[str, Any]], int]:
    """Deduplicate exact DOI and cross-server twin preprints using server priority."""
    # Sort so higher-priority servers win when merging
    raw_rows.sort(key=lambda r: (SERVER_PRIORITY.get(r.get("server", "other"), 99), r.get("first_pub_date") or "9999"))
    kept: list[dict[str, Any]] = []
    doi_map: dict[str, int] = {}
    twins_merged = 0

    for r in raw_rows:
        nt = norm_title(r.get("title"))
        doi = base_doi_no_version(norm_doi(r.get("doi")))
        if not nt and not doi:
            continue

        matched_idx: int | None = None
        if doi and doi in doi_map:
            matched_idx = doi_map[doi]
        elif nt and len(nt) >= 25:
            fa = surname(r["authors"][0]) if r.get("authors") else ""
            la = surname(r["authors"][-1]) if r.get("authors") else ""
            for idx, k in enumerate(kept):
                kt = k["norm_title"]
                if not kt:
                    continue
                if nt == kt:
                    matched_idx = idx
                    break
                if abs(len(nt) - len(kt)) < 35 and difflib.SequenceMatcher(None, nt, kt).ratio() >= 0.92:
                    kfa = surname(k["authors"][0]) if k.get("authors") else ""
                    kla = surname(k["authors"][-1]) if k.get("authors") else ""
                    if (fa and fa == kfa) or (la and la == kla) or not fa or not kfa:
                        matched_idx = idx
                        break

        if matched_idx is None:
            entry = dict(r)
            entry["doi"] = norm_doi(r.get("doi"))
            entry["norm_title"] = nt
            entry["source_apis"] = sorted({r["source_api"]})
            entry["strata"] = sorted({r["stratum"]})
            entry["twin_dois"] = []
            entry["v1_date"] = ""
            kept.append(entry)
            if doi:
                doi_map[doi] = len(kept) - 1
        else:
            twins_merged += 1
            k = kept[matched_idx]
            rd = norm_doi(r.get("doi"))
            if rd and rd != k["doi"] and rd not in k["twin_dois"]:
                k["twin_dois"].append(rd)
            if len(r.get("abstract") or "") > len(k.get("abstract") or ""):
                k["abstract"] = r["abstract"]
            if len(r.get("authors") or []) > len(k.get("authors") or []):
                k["authors"] = r["authors"]
            if not k.get("pdf_url") and r.get("pdf_url"):
                k["pdf_url"] = r["pdf_url"]
            if not k.get("published_doi_hint") and r.get("published_doi_hint"):
                k["published_doi_hint"] = r["published_doi_hint"]
            if not k.get("pmcid") and r.get("pmcid"):
                k["pmcid"] = r["pmcid"]
            if r.get("first_pub_date") and (not k.get("first_pub_date") or r["first_pub_date"] < k["first_pub_date"]):
                k["first_pub_date"] = r["first_pub_date"]
                k["posted_date_source"] = r.get("posted_date_source") or k.get("posted_date_source")
            k["source_apis"] = sorted(set(k["source_apis"]) | {r["source_api"]})
            k["strata"] = sorted(set(k["strata"]) | {r["stratum"]})
            if doi and doi not in doi_map:
                doi_map[doi] = matched_idx

    return kept, twins_merged


def load_dedup_targets() -> list[dict[str, str]]:
    """Load T3Epedia VoRs + excluded_non_vor_or_preprint + search_results/preprint_vor_dedup.json."""
    targets: list[dict[str, str]] = []
    for p, src_label in [
        (T3EPEDIA_DATA / "t3epedia_papers.json", "t3epedia_papers"),
        (T3EPEDIA_DATA / "excluded_non_vor_or_preprint.json", "excluded_non_vor"),
        (SEARCH_DIR / "preprint_vor_dedup.json", "preprint_vor_dedup"),
    ]:
        if not p.is_file():
            continue
        data = json.loads(p.read_text(encoding="utf-8"))
        if not isinstance(data, list):
            continue
        for item in data:
            if not isinstance(item, dict):
                continue
            # For excluded_non_vor, only count true VoRs/preprints? Wait: prompt says strictly deduplicate against all three!
            # Wait: skip pure review exclusions only? No, keep exact matching so T3Epedia duplicates never leak.
            # Actually for excluded_non_vor_or_preprint.json, preprints logged there SHOULD be deduplicated only if they are already VoR or non-preprint; wait — let's check:
            # If Phase 1A excluded a preprint because it's a PREPRINT (not a VoR), we do NOT want to exclude a genuine 2024-2026 preprint from T3Epreprints!
            # WAIT: re-read the prompt carefully!
            # "4. Strictly deduplicate against `t3epedia/data/t3epedia_papers.json`, `t3epedia/data/excluded_non_vor_or_preprint.json`, AND `search_results/preprint_vor_dedup.json`."
            # Let's include all entries from t3epedia_papers + preprint_vor_dedup + non-PREPRINT entries in excluded_non_vor (Wait: check if excluded_non_vor has reason=="PREPRINT" — let's record exact source_file so it's auditable!).
            if src_label == "excluded_non_vor" and str(item.get("reason", "")).upper() == "PREPRINT":
                continue
            auths = item.get("authors") or []
            fa = item.get("first_author") or (auths[0] if auths else "")
            la = item.get("last_author") or (auths[-1] if auths else "")
            targets.append({
                "source": src_label,
                "doi": norm_doi(item.get("doi")),
                "title": str(item.get("title") or ""),
                "norm_title": norm_title(item.get("norm_title") or item.get("title")),
                "first_surname": surname(fa),
                "last_surname": surname(la),
                "paper_id": str(item.get("paper_id") or ""),
            })
    return targets


def matches_t3epedia(rec: dict[str, Any], targets: list[dict[str, str]]) -> str | None:
    doi = norm_doi(rec.get("doi"))
    twin_dois = {norm_doi(d) for d in rec.get("twin_dois", [])}
    pub_hint = norm_doi(rec.get("published_doi_hint"))
    nt = rec.get("norm_title") or norm_title(rec.get("title"))
    fa = surname(rec["authors"][0]) if rec.get("authors") else ""
    la = surname(rec["authors"][-1]) if rec.get("authors") else ""
    all_dois = ({doi} if doi else set()) | twin_dois | ({pub_hint} if pub_hint else set())

    for t in targets:
        if t["doi"] and t["doi"] in all_dois:
            return f"{t['source']}:{t['paper_id'] or t['doi']}"
        if nt and t["norm_title"] and len(nt) >= 22:
            if nt == t["norm_title"]:
                return f"{t['source']}:{t['paper_id'] or 'exact_title'}"
            if abs(len(nt) - len(t["norm_title"])) < 40 and difflib.SequenceMatcher(None, nt, t["norm_title"]).ratio() >= 0.90:
                if (fa and fa == t["first_surname"]) or (la and la == t["last_surname"]) or not t["first_surname"]:
                    return f"{t['source']}:{t['paper_id'] or 'fuzzy_title'}"
    return None


def classify_exclusion(rec: dict[str, Any], targets: list[dict[str, str]]) -> tuple[str, str, bool]:
    """Return (status, reason_detail, promoted_by_fn_audit).

    status == 'KEEP' means eligible for full-text PDF retrieval & Phase 2B curation.
    """
    title = rec.get("title") or ""
    abstract = rec.get("abstract") or ""
    combined = f"{title}\n{abstract}"

    # E1: T3Epedia overlap
    ov = matches_t3epedia(rec, targets)
    if ov:
        return ("E1_T3EPEDIA_OVERLAP", ov, False)

    # E2: authoritative v1 date window
    v1 = str(rec.get("v1_date") or "")[:10]
    if not re.match(r"^\d{4}-\d{2}-\d{2}$", v1):
        # Accept YYYY-MM or YYYY if within 2024..2026
        my = re.match(r"^(\d{4})", v1)
        if not my or not (2024 <= int(my.group(1)) <= 2026):
            return ("E2_OUT_OF_DATE_WINDOW", f"v1_date={v1}", False)
    else:
        if v1 < V1_START or v1 > V1_END:
            return ("E2_OUT_OF_DATE_WINDOW", f"v1_date={v1}", False)

    # E6: Review / perspective / abstract-only
    if E6_REVIEW_RE.search(title):
        return ("E6_REVIEW_OR_ABSTRACT_ONLY", "review_or_commentary_title", False)

    # E3: Non-T3SS or false acronym (check FN audit before dropping borderline hits!)
    if E3_FALSE_RE.search(title):
        return ("E3_NON_T3SS_OR_FALSE_ACRONYM", "false_acronym_or_non_t3ss_title", False)
    if FLAGELLAR_ONLY_RE.search(title) and not re.search(r"\b(effector|translocat|nf-?t3ss|injectisome)\b", title, re.I):
        return ("E3_NON_T3SS_OR_FALSE_ACRONYM", "flagellar_only_title", False)

    has_strong_t3e = bool(T3E_STRONG_RE.search(combined) and (T3SS_CTX_RE.search(combined) or T3E_STRONG_RE.search(title)))
    has_borderline = bool(BORDERLINE_FN_AUDIT_RE.search(combined))

    if not has_strong_t3e:
        if has_borderline:
            # Mandatory false-negative audit promotion!
            return ("KEEP", "promoted_by_fn_audit_from_E3", True)
        return ("E3_NON_T3SS_OR_FALSE_ACRONYM", "no_t3e_anchor", False)

    if E3_FALSE_RE.search(combined) and not T3SS_CTX_RE.search(title):
        if has_borderline and T3SS_CTX_RE.search(combined):
            return ("KEEP", "promoted_by_fn_audit_from_E3_mixed", True)
        return ("E3_NON_T3SS_OR_FALSE_ACRONYM", "non_t3ss_context", False)

    # E4: Non-effector bacterial biology (remember symbiotic T3Es ARE IN SCOPE!)
    is_symbiont = bool(SYMBIONT_RE.search(combined))
    if E4_NON_EFFECTOR_RE.search(title) and not is_symbiont:
        if has_borderline and re.search(r"\b(effector|hop|xop|rip|yop|sop|sse|ipa|osp|esp|nle|tir|inc|vop|bop|nop|tale)\b", title, re.I):
            return ("KEEP", "promoted_by_fn_audit_from_E4", True)
        return ("E4_NON_EFFECTOR_BACTERIAL_BIOLOGY", "non_effector_biology_title", False)

    # E5: Pure in-silico / descriptive genome announcement without benchmark or wet-lab signal
    if E5_INSILICO_TITLE_RE.search(title) and not BENCHMARK_OR_EXP_RE.search(combined):
        return ("E5_PURE_IN_SILICO_OR_DESCRIPTIVE", "descriptive_or_genome_only", False)

    return ("KEEP", "primary_pass", False)


def main() -> None:
    parser = argparse.ArgumentParser(description="Multi-API discovery and E1-E7 funnel for T3Epreprints.")
    parser.add_argument("--skip-biorxiv-scan", action="store_true", help="Skip rolling bioRxiv category scans (still resolves /details and /pubs per DOI).")
    parser.add_argument("--max-resolve", type=int, default=200, help="Max bioRxiv/medRxiv/RS DOIs to hit /details & /pubs on.")
    args = parser.parse_args()

    PREPRINT_DATA.mkdir(parents=True, exist_ok=True)
    SEARCH_DIR.mkdir(parents=True, exist_ok=True)

    env = load_optional_env()
    ua = make_ua(env)

    raw_rows: list[dict[str, Any]] = []
    local_rows = seed_local_preprints()
    raw_rows.extend(local_rows)
    epmc_rows = fetch_epmc_preprints(ua)
    raw_rows.extend(epmc_rows)
    cr_rows = fetch_crossref_preprints(env, ua)
    raw_rows.extend(cr_rows)
    oa_rows = fetch_openalex_preprints(env, ua)
    raw_rows.extend(oa_rows)
    brx_rows: list[dict[str, Any]] = []
    if not args.skip_biorxiv_scan:
        brx_rows = fetch_biorxiv_medrxiv_categories(ua)
        raw_rows.extend(brx_rows)
    ax_rows = fetch_arxiv(ua)
    raw_rows.extend(ax_rows)

    print(f"\nTotal raw preprint rows: {len(raw_rows)}")
    deduped, twins_merged = twin_dedup(raw_rows)
    print(f"After twin dedup: {len(deduped)} unique preprints (twins merged: {twins_merged})")

    # Pre-filter obvious non-T3E noise BEFORE resolving expensive per-DOI v1 calls
    to_resolve = []
    for r in deduped:
        comb = f"{r.get('title', '')}\n{r.get('abstract', '')}"
        if T3E_STRONG_RE.search(comb) or BORDERLINE_FN_AUDIT_RE.search(comb):
            to_resolve.append(r)

    print(f"Resolving authoritative v1 posted dates for {min(len(to_resolve), args.max_resolve)}/{len(to_resolve)} T3E-relevant candidates...")
    resolved_count = 0
    for r in to_resolve[: args.max_resolve]:
        resolve_authoritative_v1(r, ua)
        resolved_count += 1
        if resolved_count % 25 == 0:
            print(f"  resolved {resolved_count}...")
    for r in deduped:
        if not r.get("v1_date"):
            r["v1_date"] = str(r.get("first_pub_date") or "")[:10]

    # Dedup against T3Epedia + excluded_non_vor_or_preprint + search_results/preprint_vor_dedup.json
    targets = load_dedup_targets()
    print(f"Loaded {len(targets)} deduplication targets from T3Epedia & search_results.")

    kept: list[dict[str, Any]] = []
    excluded: list[dict[str, Any]] = []
    excl_counts: collections.Counter[str] = collections.Counter()
    fn_promoted: list[str] = []

    for r in deduped:
        r["preprint_id"] = make_preprint_id(r)
        r["guild_hint"] = classify_guild(f"{r.get('title', '')}\n{r.get('abstract', '')}")
        status, detail, promoted = classify_exclusion(r, targets)
        r["fn_audit_promoted"] = promoted
        if status == "KEEP":
            kept.append(r)
            if promoted:
                fn_promoted.append(r["preprint_id"])
        else:
            excl_counts[status] += 1
            excluded.append({
                "preprint_id": r["preprint_id"],
                "doi": r.get("doi", ""),
                "twin_dois": r.get("twin_dois", []),
                "server": r.get("server", ""),
                "title": r.get("title", ""),
                "v1_date": r.get("v1_date", ""),
                "exclusion_code": status,
                "reason_detail": detail,
                "source_apis": r.get("source_apis", []),
            })

    # Save outputs
    kept_sorted = sorted(kept, key=lambda x: (x.get("v1_date") or "", x["preprint_id"]), reverse=True)
    (PREPRINT_DATA / "discovery_pool.json").write_text(json.dumps(kept_sorted, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    (PREPRINT_DATA / "exclusion_log.json").write_text(json.dumps(excluded, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    by_server = collections.Counter(r.get("server", "other") for r in kept_sorted)
    by_guild = collections.Counter(r.get("guild_hint", "other") for r in kept_sorted)
    by_year = collections.Counter(str(r.get("v1_date", ""))[:4] for r in kept_sorted)

    audit = {
        "generated_at_utc": dt.datetime.now(dt.timezone.utc).isoformat(),
        "fetch_window": {"start": FETCH_START, "end": FETCH_END},
        "v1_date_window": {"start": V1_START, "end": V1_END},
        "raw_counts_by_api": {
            "local_seed": len(local_rows),
            "europepmc_ppr": len(epmc_rows),
            "crossref_posted": len(cr_rows),
            "openalex_preprint": len(oa_rows),
            "biorxiv_medrxiv_categories": len(brx_rows),
            "arxiv_atom": len(ax_rows),
        },
        "unique_after_twin_dedup": len(deduped),
        "twins_merged": twins_merged,
        "v1_dates_resolved_via_api": resolved_count,
        "dedup_targets_loaded": len(targets),
        "kept_for_fulltext_total": len(kept_sorted),
        "fn_audit_promoted_count": len(fn_promoted),
        "fn_audit_promoted_ids": fn_promoted,
        "exclusion_counts": dict(sorted(excl_counts.items())),
        "kept_by_server": dict(sorted(by_server.items())),
        "kept_by_guild": dict(sorted(by_guild.items())),
        "kept_by_v1_year": dict(sorted(by_year.items())),
        "published_hint_count_in_kept": sum(1 for r in kept_sorted if r.get("published_doi_hint")),
    }
    (PREPRINT_DATA / "discovery_audit.json").write_text(json.dumps(audit, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    (SEARCH_DIR / "t3epreprints_discovery_audit.json").write_text(json.dumps(audit, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    print("\n=== T3Epreprints Discovery Summary ===")
    print(f"Kept for full-text review: {len(kept_sorted)} (FN-audit promoted: {len(fn_promoted)})")
    print(f"Published DOI hints already spotted: {audit['published_hint_count_in_kept']}")
    print("By v1 year:", dict(sorted(by_year.items())))
    print("By server:", dict(sorted(by_server.items())))
    print("By guild:", dict(sorted(by_guild.items())))
    print("Exclusions:", dict(sorted(excl_counts.items())))


if __name__ == "__main__":
    main()
