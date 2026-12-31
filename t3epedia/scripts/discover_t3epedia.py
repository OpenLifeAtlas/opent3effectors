#!/usr/bin/env python3
"""Stratified multi-API discovery and temporal-continuity funnel for T3Epedia.

Queries four scholarly APIs across a contiguous modern timeframe
(default: 2018-01-01..2026-12-30) with zero host/kingdom/lifestyle bias:
  1. Europe PMC (peer-reviewed VoRs, NOT SRC:PPR)
  2. PubMed / NCBI E-utilities (journal articles)
  3. OpenAlex (type:article)
  4. CrossRef (type:journal-article)

Python 3 standard library only. Uses paths relative to the workspace root
(OpenT3Effectors/). Optionally reads OPENALEX_API_KEY, NCBI_API_KEY, and
USER_EMAIL from environment variables or ~/.env in memory only without ever
printing, logging, or serializing credentials.
"""

from __future__ import annotations

import argparse
import collections
import datetime as dt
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
DATA_DIR = WORKSPACE_ROOT / "t3epedia" / "data"
SEARCH_DIR = WORKSPACE_ROOT / "search_results"

DATE_START = "2018-01-01"
DATE_END = "2026-12-30"
YEARS = list(range(2018, 2027))

USER_AGENT_BASE = "OpenT3Effectors-T3Epedia-Discovery/1.0"

PREPRINT_DOI_PREFIXES = (
    "10.1101/",
    "10.64898/",
    "10.21203/",
    "10.20944/",
    "10.2139/",
    "10.48550/",
    "10.22541/",
    "10.31219/",
    "10.31220/",
    "10.31222/",
    "10.26434/",
    "10.1590/scielopreprints",
    "10.14293/",
)

PREPRINT_VENUE_RE = re.compile(
    r"\b(biorxiv|medrxiv|research\s*square|preprints\.org|ssrn|arxiv|authorea|"
    r"chemrxiv|osf\s*preprints|edarxiv|psyarxiv|socarxiv|scienceopen\s*preprint|"
    r"scielo\s*preprints|f1000research\s*preprint|peerj\s*preprints)\b",
    re.I,
)

REVIEW_TITLE_RE = re.compile(
    r"\b(a\s+review|mini-?review|systematic\s+review|scoping\s+review|"
    r"overview\s+of|recent\s+advances\s+in|perspectives?\s+on|"
    r"commentary\s*:|editorial\s*:|corrigendum|erratum|retraction\s+note|"
    r"author\s+correction|publisher\s+correction|meeting\s+report|"
    r"conference\s+report|book\s+chapter|reply\s+to|response\s+to|"
    r"expression\s+of\s+concern|protocols?\s+for|step-by-step\s+protocol)\b",
    re.I,
)

REVIEW_PUBTYPE_TOKENS = {
    "review",
    "systematic review",
    "meta-analysis",
    "editorial",
    "comment",
    "letter",
    "erratum",
    "published erratum",
    "retracted publication",
    "retraction of publication",
    "expression of concern",
    "biography",
    "historical article",
    "news",
    "congress",
    "consensus development conference",
    "practice guideline",
    "guideline",
    "preprint",
    "book chapter",
    "book",
    "interview",
    "lecture",
    "abstract",
    "corrigendum",
    "correction",
}

T3E_ANCHOR_RE = re.compile(
    r"\b("
    r"type\s*(?:iii|3)\s*(?:secreted\s+|secretion\s+system\s+)?effectors?|"
    r"t3ss\s*(?:secreted\s+)?effectors?|"
    r"t3se(?:s)?|"
    r"t3e(?:s)?|"
    r"injectisome\s+effectors?|"
    r"translocated\s+effectors?|"
    r"type\s*(?:iii|3)\s*(?:secreted|translocated)\s+proteins?|"
    r"type\s*(?:iii|3)\s*effector\s+proteins?|"
    r"tal\s+effectors?|"
    r"tales\b|"
    r"nodulation\s+outer\s+proteins?|"
    r"(?:sop[abdef]|[sS]se[bcdfgijkl]|sptp|ste[abcde]|pipb2?|sifa|spv[bcd]|slrp|gogb)|"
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

T3SS_CONTEXT_RE = re.compile(
    r"\b("
    r"type\s*(?:iii|3)\s*secretion|"
    r"t3ss|t3se|t3e\b|injectisome|"
    r"type\s*(?:iii|3)\s*effector|"
    r"type\s*(?:iii|3)\s*secreted|"
    r"spi-?1|spi-?2|hrp\b|hrc\b|tts\b|symbiotic\s+t3ss|"
    r"effector\s+translocation|tal\s+effector|nodulation\s+outer\s+protein"
    r")\b",
    re.I,
)

FALSE_POSITIVE_RE = re.compile(
    r"\b("
    r"thyroid|triiodothyronine|t3[- ]weighted|t3[- ]mri|mri\s+t3|"
    r"bacteriophage\s+t3|t3\s+phage|t3\s+rna\s+polymerase|"
    r"t3\s+lymphocyte|t3\s+stage|pt3\b|ct3\b|t3n[0-3]|"
    r"crispr|type\s+iii-[a-f]\b|cas10|csm\b|cmr\b|"
    r"ripk[1-4]|wolbachia|cytoplasmic\s+incompatibility|"
    r"rxlr|crn\s+effector|oomycete\s+effector|fungal\s+effector|"
    r"nematode\s+effector|plasmodium|toxoplasma|apicomplexan|"
    r"phytophthora|magnaporthe|fusarium|puccinia|ustilago|botrytis|"
    r"legionella\s+dot/icm|cox\s*iella|bartonella\s+t4ss|agrobacterium\s+t4ss|"
    r"helicobacter\s+caga|type\s*(?:iv|4)\s*secretion\s+effector|"
    r"type\s*(?:vi|6)\s*secretion\s+effector|t6ss\s+effector|"
    r"t4ss\s+effector|t7ss\s+effector|t9ss"
    r")\b",
    re.I,
)

NON_T3SS_ONLY_RE = re.compile(
    r"\b(t1ss|t2ss|t4ss|t5ss|t6ss|t7ss|t9ss|type\s*(?:i|ii|iv|v|vi|vii|ix)\s*secretion|"
    r"outer\s+membrane\s+vesicles?|omvs?)\b",
    re.I,
)

FLAGELLAR_ONLY_RE = re.compile(
    r"\b(flagellar\s+assembly|flagellum\s+assembly|flagellar\s+hook|"
    r"flagellar\s+basal\s+body|flagellar\s+motor|ft3ss|flagellar\s+type\s*(?:iii|3))\b",
    re.I,
)

NON_FLAGELLAR_HINT_RE = re.compile(
    r"\b(effector|translocat|virulence\s+factor|host\s+target|injectisome|nf-?t3ss)\b",
    re.I,
)

PURE_BASAL_BODY_RE = re.compile(
    r"\b(needle\s+complex|basal\s+body|export\s+apparatus|sorting\s+platform|"
    r"inner\s+rod|secretin\s+ring|atpase\s+complex|syringe\s+assembly|"
    r"translocon\s+pore\s+structure|cryo-?et\s+structure\s+of\s+the\s+(?:injectisome|t3ss|needle))\b",
    re.I,
)

PURE_INSILICO_TITLE_RE = re.compile(
    r"\b(draft\s+genome|complete\s+genome\s+sequence|whole-?genome\s+sequence|"
    r"genome\s+announcement|pan-?genome\s+analysis|comparative\s+genomics\s+of|"
    r"in\s+silico\s+prediction|in\s+silico\s+identification|"
    r"phylogenetic\s+analysis\s+of|phylogenomic\s+analysis|"
    r"mining\s+of\s+type\s*(?:iii|3)|survey\s+of\s+effector\s+repertoires?)\b",
    re.I,
)

EXPERIMENTAL_SIGNAL_RE = re.compile(
    r"\b("
    r"crystal\s+structure|cryo-?em|nmr|saxs|x-?ray|"
    r"co-?immunoprecipitation|co-?ip|pull-?down|yeast\s+two-?hybrid|y2h|bifc|lca|"
    r"split-?luciferase|mass\s+spectrometry|proteomics|ubiquitin|phosphorylat|"
    r"acetyla|deubiquitin|protease|cleav|cysteine\s+protease|metalloprotease|"
    r"glycosyl|adenylyl|fic\s+domain|gtpase|gef\b|gap\b|e3\s+ligase|nel\b|"
    r"kinase|phosphatase|methyltransfer|adp-?ribosyl|eliminase|lyase|"
    r"translocat|mutagen|mutant|deletion|complement|knockout|effector\s+function|"
    r"hypersensitive\s+response|cell\s+death|nlr|immune\s+suppress|immunity|"
    r"innate\s+immune|autophagy|vesicle|actin|cytoskeleton|nf-?\s*kb|mapk|"
    r"nodulat|symbiosis|legume|virulence|coloniz|infection|pathogen|"
    r"in\s+planta|in\s+vivo|in\s+vitro|mice|mouse|hela|hek293|macrophage|"
    r"arabidopsis|nicotiana|tomato|rice|soybean|pepper|wheat|potato|"
    r"benchmark|f1\s+score|auroc|auprc|cross-?validation|precision-?recall|"
    r"alphafold|foldseek|structural\s+atlas|catalytic"
    r")\b",
    re.I,
)

# Guild classification patterns (strictly zero-bias, multi-kingdom)
SYMBIONT_RE = re.compile(
    r"\b(sinorhizobium|bradyrhizobium|mesorhizobium|ensifer|rhizobium|"
    r"rhizobi(?:a|al)|azospirillum|nop[abcijlmptx]|innb|nodulat(?:ion|ing)|"
    r"legume|soybean|lotus\s+japonicus|medicago|vigna|phaseolus|"
    r"mutualis(?:t|m|tic)|symbio(?:nt|sis|tic)|endosymbiont|"
    r"sodalis|hamiltonella|regiella|serratia\s+symbiotica)\b",
    re.I,
)

INVERTEBRATE_MARINE_RE = re.compile(
    r"\b(photorhabdus|xenorhabdus|entomopathogen|insect|drosophila|galleria|"
    r"lepidopter|aphid|beetle|nematode|vibrio\s+(?:parahaemolyticus|vulnificus|alginolyticus|cholerae|harveyi|splendidus|coralliilyticus|tasmaniensis)|"
    r"aeromonas\s+(?:salmonicida|hydrophila|veronii)|edwardsiella\s+(?:tarda|piscicida|ictaluri)|"
    r"fish\s+pathogen|marine|coral|shrimp|oyster|zebrafish|teleost|carp|trout|salmon|"
    r"benthic|aquatic|envir(?:onmental)?\s+bacteri|chromobacterium\s+violaceum)\b",
    re.I,
)

PLANT_RE = re.compile(
    r"\b(pseudomonas\s+(?:syringae|savastanoi|cannabina|cichorii|viridiflava|fluorescens\s+.*plant)|"
    r"xanthomonas|ralstonia|erwinia|pantoea|dickeya|pectobacterium|acidovorax|"
    r"clavibacter|stewartia|phytopathogen|plant\s+pathogen|plant\s+immun|"
    r"in\s+planta|arabidopsis|nicotiana|tomato|solanum|rice|oryza|wheat|triticum|"
    r"maize|zea|pepper|capsicum|citrus|apple|pear|barley|brassica|cabbage|"
    r"potato|banana|cassava|cotton|bean|grape|hop[a-z]{1,2}\d+|hopz\d*|"
    r"xop[a-z]{1,2}\d*|rip[a-z]{1,2}\d*|avrpto|avrrpm|avrrpt|avrbs|avrrxo|"
    r"tal\s+effector|tales?\b|dsp[ae]|hsvg|hrp\b|eti\b|pti\b|nlr\b|pamp|effector-?triggered\s+immunity)\b",
    re.I,
)

ANIMAL_RE = re.compile(
    r"\b(salmonella|shigella|yersinia|escherichia\s+coli|epec|ehec|citrobacter|"
    r"chlamydia|bordetella|burkholderia\s+(?:pseudomallei|mallei|thailandensis|cenocepacia)|"
    r"pseudomonas\s+aeruginosa|chromobacterium|desulfovibrio|"
    r"vibrio\s+(?:parahaemolyticus|vulnificus|cholerae)|"
    r"macrophage|epithelial|hela|hek293|jurkat|caco-?2|raw264|neutrophil|dendritic|"
    r"mouse|mice|murine|human|mammalian|bovine|porcine|poultry|chicken|gut|intestin|"
    r"sop[abdef]|sse[bcdfgijkl]|sptp|ste[abcde]|pipb2?|sifa|spv[bcd]|slrp|gogb|"
    r"ipa[abch]|ipg[bd]|osp[bcdefgiz]|vira|yop[ehjmopt]|ypka|"
    r"espf|espg|esph|espj|espz|nle[abcdefh]|tir\b|inca|ince|tarp|cteg|cpos|inac|tmea|"
    r"bop[aben]|btea|exos|exot|exou|exoy|chbp|cif\b|spi-?1|spi-?2|inflammasome|"
    r"pyroptosis|nf-?\s*kb|caspase|stat3|mapk|ubiqut|nedd8)\b",
    re.I,
)

GENUS_LIST = [
    ("Salmonella", r"\bsalmonella\b"),
    ("Shigella", r"\bshigella\b"),
    ("Yersinia", r"\byersinia\b"),
    ("Escherichia", r"\b(escherichia\s+coli|epec|ehec|enteropathogenic\s+e\.?\s*coli|enterohemorrhagic\s+e\.?\s*coli)\b"),
    ("Citrobacter", r"\bcitrobacter\b"),
    ("Chlamydia", r"\bchlamydia\b"),
    ("Vibrio", r"\bvibrio\b"),
    ("Aeromonas", r"\baeromonas\b"),
    ("Burkholderia", r"\bburkholderia\b"),
    ("Bordetella", r"\bbordetella\b"),
    ("Edwardsiella", r"\bedwardsiella\b"),
    ("Chromobacterium", r"\bchromobacterium\b"),
    ("Pseudomonas_aeruginosa", r"\bpseudomonas\s+aeruginosa\b"),
    ("Pseudomonas_syringae", r"\bpseudomonas\s+(?:syringae|savastanoi|cannabina|cichorii|viridiflava)\b"),
    ("Xanthomonas", r"\bxanthomonas\b"),
    ("Ralstonia", r"\bralstonia\b"),
    ("Erwinia", r"\berwinia\b"),
    ("Pantoea", r"\bpantoea\b"),
    ("Dickeya", r"\bdickeya\b"),
    ("Acidovorax", r"\bacidovorax\b"),
    ("Sinorhizobium_Ensifer", r"\b(sinorhizobium|ensifer)\b"),
    ("Bradyrhizobium", r"\bbradyrhizobium\b"),
    ("Mesorhizobium", r"\bmesorhizobium\b"),
    ("Rhizobium", r"\brhizobium\b"),
    ("Photorhabdus", r"\bphotorhabdus\b"),
    ("Xenorhabdus", r"\bxenorhabdus\b"),
    ("Sodalis", r"\bsodalis\b"),
    ("Hamiltonella", r"\bhamiltonella\b"),
]

# Stratified queries covering all kingdoms & lifestyles equally
EPMC_STRATA = [
    ("core_t3e", '(TITLE:"type III effector" OR TITLE:"type 3 effector" OR TITLE:"T3SS effector" OR TITLE:"type III secreted" OR TITLE:"T3SE" OR TITLE:"injectisome effector")'),
    ("animal_salmonella", '("type III" OR T3SS) AND Salmonella AND (SopB OR SopD OR SopE OR SseF OR SseG OR SseJ OR SseK OR SseL OR SptP OR SteC OR SteD OR SteE OR PipB2 OR SifA OR SpvC OR SlrP OR GogB OR effector)'),
    ("animal_shigella", '("type III" OR T3SS) AND Shigella AND (IpaH OR IpaA OR IpaB OR IpaC OR IpgB OR IpgD OR OspC OR OspF OR OspG OR OspI OR OspZ OR VirA OR effector)'),
    ("animal_yersinia", '("type III" OR T3SS) AND Yersinia AND (YopE OR YopH OR YopJ OR YopM OR YopO OR YopP OR YopT OR YpkA OR effector)'),
    ("animal_ae_chlamydia", '("type III" OR T3SS) AND (EPEC OR EHEC OR Citrobacter OR Chlamydia) AND (Tir OR EspF OR EspG OR EspH OR EspZ OR NleA OR NleB OR NleC OR NleD OR NleE OR NleF OR NleH OR Map OR IncA OR IncE OR Tarp OR CteG OR CpoS OR TmeA OR effector)'),
    ("animal_other", '("type III" OR T3SS) AND (Burkholderia OR Bordetella OR "Pseudomonas aeruginosa" OR Chromobacterium) AND (BopA OR BopE OR BopN OR BteA OR ExoS OR ExoT OR ExoU OR ExoY OR CHBP OR Cif OR CopN OR effector)'),
    ("plant_pseudomonas", '("type III" OR T3SS OR T3SE) AND ("Pseudomonas syringae" OR "Pseudomonas savastanoi") AND (Hop OR AvrPto OR AvrPtoB OR AvrRpm1 OR AvrRpt2 OR AvrB OR AvrE OR effector)'),
    ("plant_xanthomonas", '("type III" OR T3SS OR T3SE) AND Xanthomonas AND (Xop OR "TAL effector" OR TALE OR AvrBs2 OR AvrBs3 OR AvrBsT OR AvrRxo1 OR effector)'),
    ("plant_ralstonia", '("type III" OR T3SS OR T3SE) AND Ralstonia AND (Rip OR PopP2 OR RipP2 OR RipAC OR RipAK OR RipAW OR RipAY OR RipTAL OR effector)'),
    ("plant_erwinia_others", '("type III" OR T3SS OR T3SE) AND (Erwinia OR Pantoea OR Dickeya OR Acidovorax) AND (DspE OR DspA OR HsvG OR HsvB OR HrpN OR Aop OR Eop OR effector)'),
    ("symbiont_rhizobia", '(Sinorhizobium OR Bradyrhizobium OR Mesorhizobium OR Ensifer OR rhizobial OR rhizobia) AND (T3SS OR "type III" OR NopA OR NopL OR NopM OR NopP OR NopT OR NopB OR NopC OR NopJ OR InnB) AND (nodulation OR effector OR symbiosis)'),
    ("invertebrate_marine", '(Photorhabdus OR Xenorhabdus OR Sodalis OR Hamiltonella OR Edwardsiella OR Vibrio OR Aeromonas) AND ("type III" OR T3SS) AND (Vop OR AopP OR AexT OR effector OR translocated)'),
]

PUBMED_STRATA = [
    ("core_t3e", '("type III effector"[Title/Abstract] OR "type 3 effector"[Title/Abstract] OR "T3SS effector"[Title/Abstract] OR "type III secreted effector"[Title/Abstract] OR "T3SE"[Title/Abstract] OR "injectisome effector"[Title/Abstract])'),
    ("animal_core", '(Salmonella[Title/Abstract] OR Shigella[Title/Abstract] OR Yersinia[Title/Abstract] OR Citrobacter[Title/Abstract] OR EPEC[Title/Abstract] OR EHEC[Title/Abstract] OR Chlamydia[Title/Abstract] OR Bordetella[Title/Abstract] OR Burkholderia[Title/Abstract]) AND ("type III"[Title/Abstract] OR T3SS[Title/Abstract]) AND effector[Title/Abstract]'),
    ("plant_core", '(Xanthomonas[Title/Abstract] OR Ralstonia[Title/Abstract] OR "Pseudomonas syringae"[Title/Abstract] OR Erwinia[Title/Abstract] OR Pantoea[Title/Abstract] OR Dickeya[Title/Abstract] OR Acidovorax[Title/Abstract]) AND ("type III"[Title/Abstract] OR T3SS[Title/Abstract] OR T3SE[Title/Abstract]) AND effector[Title/Abstract]'),
    ("symbiont_core", '(Sinorhizobium[Title/Abstract] OR Bradyrhizobium[Title/Abstract] OR Mesorhizobium[Title/Abstract] OR Ensifer[Title/Abstract] OR rhizobial[Title/Abstract] OR rhizobia[Title/Abstract]) AND ("type III"[Title/Abstract] OR T3SS[Title/Abstract] OR NopL[Title/Abstract] OR NopM[Title/Abstract] OR NopP[Title/Abstract] OR NopT[Title/Abstract] OR InnB[Title/Abstract] OR NopJ[Title/Abstract] OR NopA[Title/Abstract])'),
    ("invertebrate_marine", '(Photorhabdus[Title/Abstract] OR Xenorhabdus[Title/Abstract] OR Sodalis[Title/Abstract] OR Hamiltonella[Title/Abstract] OR Edwardsiella[Title/Abstract] OR Vibrio[Title/Abstract] OR Aeromonas[Title/Abstract]) AND ("type III"[Title/Abstract] OR T3SS[Title/Abstract]) AND effector[Title/Abstract]'),
]

OPENALEX_STRATA = [
    ("core_t3e", "type III secreted effector"),
    ("animal_t3e", "Salmonella Shigella Yersinia type III effector"),
    ("plant_t3e", "Pseudomonas syringae Xanthomonas Ralstonia type III effector"),
    ("symbiont_t3e", "rhizobia NopL NopM NopP NopT InnB type III secretion effector"),
    ("invertebrate_marine_t3e", "Vibrio Aeromonas Photorhabdus Sodalis Edwardsiella type III effector"),
]

CROSSREF_STRATA = [
    ("core_t3e", "type III secreted effector"),
    ("animal_t3e", "type III effector Salmonella Shigella Yersinia Chlamydia"),
    ("plant_t3e", "type III effector Pseudomonas syringae Xanthomonas Ralstonia"),
    ("symbiont_t3e", "rhizobial nodulation outer protein type III effector"),
    ("invertebrate_marine_t3e", "type III effector Vibrio Aeromonas Photorhabdus Edwardsiella"),
]


def load_optional_env() -> dict[str, str]:
    """Read optional API credentials into memory only (never printed/saved)."""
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
            if k in ("OPENALEX_API_KEY", "NCBI_API_KEY", "USER_EMAIL") and v:
                env[k] = v
    for k in ("OPENALEX_API_KEY", "NCBI_API_KEY", "USER_EMAIL"):
        if os.environ.get(k):
            env[k] = os.environ[k]
    return env


def make_ssl_context() -> ssl.SSLContext:
    ctx = ssl.create_default_context()
    return ctx


SSL_CTX = make_ssl_context()


def http_get(url: str, user_agent: str, timeout: int = 30, retries: int = 3, delay: float = 0.4) -> bytes:
    """Polite stdlib HTTP GET with retries and backoff."""
    last_err: Exception | None = None
    for attempt in range(retries):
        req = urllib.request.Request(url, headers={"User-Agent": user_agent, "Accept": "application/json,application/xml,text/xml,*/*"})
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
    d = str(raw).strip()
    d = re.sub(r"^https?://(?:dx\.)?doi\.org/", "", d, flags=re.I)
    d = re.sub(r"^doi:\s*", "", d, flags=re.I)
    return d.strip().lower().rstrip(".")


def norm_title(raw: str | None) -> str:
    if not raw:
        return ""
    t = re.sub(r"<[^>]+>", " ", str(raw))
    t = re.sub(r"[^a-z0-9]+", " ", t.lower()).strip()
    return t


def is_preprint_doi(doi: str) -> bool:
    return any(doi.startswith(p) for p in PREPRINT_DOI_PREFIXES)


def strip_html(raw: str | None) -> str:
    if not raw:
        return ""
    return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", str(raw))).strip()


def reconstruct_openalex_abstract(inv_idx: dict[str, list[int]] | None) -> str:
    if not inv_idx or not isinstance(inv_idx, dict):
        return ""
    pos_map: dict[int, str] = {}
    for word, positions in inv_idx.items():
        for p in positions:
            if isinstance(p, int):
                pos_map[p] = word
    if not pos_map:
        return ""
    return " ".join(pos_map[k] for k in sorted(pos_map))


def parse_year(date_str: str | None) -> int | None:
    if not date_str:
        return None
    m = re.match(r"(\d{4})", str(date_str))
    if not m:
        return None
    y = int(m.group(1))
    if 1900 <= y <= 2030:
        return y
    return None


def classify_guild(text: str, stratum_hints: set[str]) -> str:
    """Zero-bias biological guild assignment for balancing discovery pool."""
    has_sym = bool(SYMBIONT_RE.search(text))
    has_inv = bool(INVERTEBRATE_MARINE_RE.search(text))
    has_plant = bool(PLANT_RE.search(text))
    has_animal = bool(ANIMAL_RE.search(text))

    # Multi-kingdom studies (e.g., cross-kingdom T3SS atlas / conserved effector)
    hits = sum([has_sym, has_plant, has_animal])
    if hits >= 2 and re.search(r"\b(across\s+(?:kingdoms|hosts|pathogens)|pan-?t3ss|cross-?kingdom|plant\s+and\s+animal|animal\s+and\s+plant|broad\s+host|universal|effector\s+family|diverse\s+bacteria)\b", text, re.I):
        return "multi_kingdom_or_general"

    if has_sym and ("symbiont_rhizobia" in stratum_hints or "symbiont_core" in stratum_hints or "symbiont_t3e" in stratum_hints or not (has_plant and re.search(r"\b(pathogen|disease|blight|wilt|canker|spot|speck)\b", text, re.I))):
        # Ensure pure plant pathogen papers mentioning "nodulation" in passing aren't mislabeled
        if re.search(r"\b(sinorhizobium|bradyrhizobium|mesorhizobium|ensifer|rhizobi|nop[abcijlmptx]|innb|mutualis|symbio|sodalis|hamiltonella)\b", text, re.I):
            return "symbiont_mutualist"

    if has_inv and re.search(r"\b(photorhabdus|xenorhabdus|sodalis|hamiltonella|entomopathogen|insect|coral|shrimp|fish|salmonicida|piscicida|ictaluri|alginolyticus|harveyi|splendidus|coralliilyticus|aeromonas|edwardsiella|marine)\b", text, re.I):
        return "pathogen_invertebrate_or_marine"

    if has_plant and not has_animal:
        return "pathogen_plant"
    if has_animal and not has_plant:
        return "pathogen_animal"
    if has_plant and has_animal:
        # Tie-break by explicit focal organism mentions
        pc = len(PLANT_RE.findall(text))
        ac = len(ANIMAL_RE.findall(text))
        if pc > ac:
            return "pathogen_plant"
        if ac > pc:
            return "pathogen_animal"
        return "multi_kingdom_or_general"

    # Fallback on stratum hints
    if any("symbiont" in s for s in stratum_hints):
        return "symbiont_mutualist"
    if any("invertebrate" in s for s in stratum_hints):
        return "pathogen_invertebrate_or_marine"
    if any("plant" in s for s in stratum_hints):
        return "pathogen_plant"
    if any("animal" in s for s in stratum_hints):
        return "pathogen_animal"
    return "multi_kingdom_or_general"


def detect_genera(text: str) -> list[str]:
    found = []
    for name, pat in GENUS_LIST:
        if re.search(pat, text, re.I):
            found.append(name)
    return found


def make_ua(env: dict[str, str]) -> str:
    email = env.get("USER_EMAIL", "")
    if email:
        return f"{USER_AGENT_BASE} (mailto:{email})"
    return USER_AGENT_BASE


def fetch_europepmc(ua: str, max_per_year_stratum: int = 35) -> list[dict[str, Any]]:
    records: list[dict[str, Any]] = []
    print(f"[Europe PMC] Querying {len(EPMC_STRATA)} strata x {len(YEARS)} years...")
    for stratum, base_q in EPMC_STRATA:
        # Use 2-year or 1-year slices so EVERY single year 2018-2026 has balanced recall
        for year in YEARS:
            # Prefer OPEN_ACCESS:y for legally retrievable full texts, sorted by CITED desc for core strata and P_PDATE_D desc for 2025-2026
            sort_order = "CITED desc" if year <= 2024 else "P_PDATE_D desc"
            q = f'({base_q}) AND PUB_YEAR:{year} AND NOT SRC:PPR AND OPEN_ACCESS:y'
            params = urllib.parse.urlencode({
                "query": q,
                "format": "json",
                "pageSize": str(max_per_year_stratum),
                "resultType": "core",
                "sort": sort_order,
            })
            url = f"https://www.ebi.ac.uk/europepmc/webservices/rest/search?{params}"
            try:
                raw = http_get(url, ua, delay=0.35)
                payload = json.loads(raw.decode("utf-8"))
                results = payload.get("resultList", {}).get("result", [])
                for r in results:
                    pub_types = [pt.lower() for pt in (r.get("pubTypeList", {}).get("pubType") or [])]
                    authors = []
                    for a in (r.get("authorList", {}).get("author") or []):
                        fn = a.get("fullName") or f"{a.get('firstName', '')} {a.get('lastName', '')}".strip()
                        if fn:
                            authors.append(fn)
                    jinfo = r.get("journalInfo", {}).get("journal", {}) or {}
                    records.append({
                        "source_api": "europepmc",
                        "stratum": stratum,
                        "doi": norm_doi(r.get("doi")),
                        "pmid": str(r.get("pmid") or ""),
                        "pmcid": str(r.get("pmcid") or ""),
                        "openalex_id": "",
                        "title": strip_html(r.get("title")),
                        "abstract": strip_html(r.get("abstractText")),
                        "authors": authors[:20],
                        "journal": jinfo.get("title") or r.get("journalTitle") or "",
                        "pub_date": r.get("firstPublicationDate") or str(r.get("pubYear") or ""),
                        "pub_year": parse_year(r.get("firstPublicationDate") or str(r.get("pubYear") or "")),
                        "pub_types": pub_types,
                        "is_oa": str(r.get("isOpenAccess", "")).upper() == "Y",
                        "has_pdf": str(r.get("hasPDF", "")).upper() == "Y",
                        "has_fulltext_xml": str(r.get("inPMC", "")).upper() == "Y" or str(r.get("hasTextMinedTerms", "")).upper() == "Y",
                        "cited_by_count": int(r.get("citedByCount") or 0),
                        "license": str(r.get("license") or ""),
                        "epmc_source": str(r.get("source") or ""),
                    })
            except Exception as exc:
                print(f"  [WARN] Europe PMC {stratum}/{year}: {type(exc).__name__}", file=sys.stderr)
        print(f"  Europe PMC stratum={stratum} cum_rows={len(records)}")
    return records


def fetch_pubmed(env: dict[str, str], ua: str, max_per_stratum_year: int = 20) -> list[dict[str, Any]]:
    records: list[dict[str, Any]] = []
    api_key = env.get("NCBI_API_KEY", "")
    email = env.get("USER_EMAIL", "")
    delay = 0.15 if api_key else 0.42
    pmids_by_stratum: dict[str, list[str]] = collections.defaultdict(list)
    seen_pmids: set[str] = set()

    print(f"[PubMed] Querying {len(PUBMED_STRATA)} strata x {len(YEARS)} years...")
    for stratum, base_q in PUBMED_STRATA:
        for year in YEARS:
            term = f'({base_q}) AND ("{year}/01/01"[Date - Publication] : "{year}/12/31"[Date - Publication]) AND "journal article"[Publication Type] NOT review[Publication Type] NOT preprint[Publication Type]'
            qp: dict[str, str] = {
                "db": "pubmed",
                "term": term,
                "retmax": str(max_per_stratum_year),
                "retmode": "json",
                "sort": "relevance",
                "tool": "OpenT3Effectors",
            }
            if email:
                qp["email"] = email
            if api_key:
                qp["api_key"] = api_key
            url = f"https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi?{urllib.parse.urlencode(qp)}"
            try:
                raw = http_get(url, ua, delay=delay)
                data = json.loads(raw.decode("utf-8"))
                idlist = data.get("esearchresult", {}).get("idlist", [])
                for pid in idlist:
                    pmids_by_stratum[stratum].append(pid)
                    seen_pmids.add(pid)
            except Exception as exc:
                print(f"  [WARN] PubMed esearch {stratum}/{year}: {type(exc).__name__}", file=sys.stderr)

    # Fetch XML details in batches of 150
    all_pmids = sorted(seen_pmids)
    pmid_to_strata: dict[str, list[str]] = collections.defaultdict(list)
    for st, plist in pmids_by_stratum.items():
        for p in plist:
            if st not in pmid_to_strata[p]:
                pmid_to_strata[p].append(st)

    print(f"  [PubMed] Fetching XML metadata for {len(all_pmids)} unique PMIDs...")
    for i in range(0, len(all_pmids), 150):
        chunk = all_pmids[i : i + 150]
        qp = {
            "db": "pubmed",
            "id": ",".join(chunk),
            "retmode": "xml",
            "tool": "OpenT3Effectors",
        }
        if email:
            qp["email"] = email
        if api_key:
            qp["api_key"] = api_key
        url = f"https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi?{urllib.parse.urlencode(qp)}"
        try:
            raw = http_get(url, ua, delay=delay, timeout=45)
            root = ET.fromstring(raw)
            for art in root.findall(".//PubmedArticle"):
                pmid = (art.findtext(".//MedlineCitation/PMID") or "").strip()
                title = "".join(art.find(".//Article/ArticleTitle").itertext()).strip() if art.find(".//Article/ArticleTitle") is not None else ""
                abs_parts = []
                for ab in art.findall(".//Article/Abstract/AbstractText"):
                    abs_parts.append("".join(ab.itertext()).strip())
                abstract = " ".join(p for p in abs_parts if p)
                journal = (art.findtext(".//Article/Journal/Title") or "").strip()
                doi = ""
                pmcid = ""
                for aid in art.findall(".//PubmedData/ArticleIdList/ArticleId"):
                    idt = aid.attrib.get("IdType", "").lower()
                    if idt == "doi" and not doi:
                        doi = norm_doi(aid.text)
                    elif idt == "pmc" and not pmcid:
                        pmcid = (aid.text or "").strip()
                pub_types = [(pt.text or "").strip().lower() for pt in art.findall(".//Article/PublicationTypeList/PublicationType")]
                # Date parsing
                py_el = art.find(".//Article/Journal/JournalIssue/PubDate/Year")
                pm_el = art.find(".//Article/Journal/JournalIssue/PubDate/Month")
                pd_el = art.find(".//Article/Journal/JournalIssue/PubDate/Day")
                pub_date_str = ""
                pub_year = None
                ad_el = art.find(".//Article/ArticleDate")
                if ad_el is not None and ad_el.findtext("Year"):
                    yy = ad_el.findtext("Year") or ""
                    mm = (ad_el.findtext("Month") or "01").zfill(2)
                    dd = (ad_el.findtext("Day") or "01").zfill(2)
                    pub_date_str = f"{yy}-{mm}-{dd}"
                    pub_year = parse_year(yy)
                elif py_el is not None and py_el.text:
                    pub_year = parse_year(py_el.text)
                    pub_date_str = f"{py_el.text}"
                    if pm_el is not None and pm_el.text:
                        pub_date_str += f"-{pm_el.text}"
                    if pd_el is not None and pd_el.text:
                        pub_date_str += f"-{pd_el.text}"
                authors = []
                for au in art.findall(".//Article/AuthorList/Author")[:20]:
                    ln = (au.findtext("LastName") or "").strip()
                    fn = (au.findtext("ForeName") or "").strip()
                    if ln or fn:
                        authors.append(f"{fn} {ln}".strip())
                records.append({
                    "source_api": "pubmed",
                    "stratum": ",".join(pmid_to_strata.get(pmid, ["pubmed"])),
                    "doi": doi,
                    "pmid": pmid,
                    "pmcid": pmcid,
                    "openalex_id": "",
                    "title": strip_html(title),
                    "abstract": strip_html(abstract),
                    "authors": authors,
                    "journal": journal,
                    "pub_date": pub_date_str,
                    "pub_year": pub_year,
                    "pub_types": pub_types,
                    "is_oa": bool(pmcid),
                    "has_pdf": bool(pmcid),
                    "has_fulltext_xml": bool(pmcid),
                    "cited_by_count": 0,
                    "license": "",
                    "epmc_source": "MED",
                })
        except Exception as exc:
            print(f"  [WARN] PubMed efetch chunk {i}: {type(exc).__name__}", file=sys.stderr)
    print(f"  PubMed fetched rows={len(records)}")
    return records


def fetch_openalex(env: dict[str, str], ua: str, per_page: int = 50) -> list[dict[str, Any]]:
    records: list[dict[str, Any]] = []
    api_key = env.get("OPENALEX_API_KEY", "")
    print(f"[OpenAlex] Querying {len(OPENALEX_STRATA)} strata (2018-2026, type:article)...")
    select_fields = "id,doi,ids,title,display_name,publication_date,publication_year,type,open_access,primary_location,authorships,abstract_inverted_index,cited_by_count"
    # Keep OpenAlex queries bounded to protect API credit budget
    for stratum, search_q in OPENALEX_STRATA:
        for span_start, span_end in [("2018-01-01", "2020-12-31"), ("2021-01-01", "2023-12-31"), ("2024-01-01", "2026-12-30")]:
            flt = f"type:article,is_oa:true,from_publication_date:{span_start},to_publication_date:{span_end}"
            qp = {
                "search": search_q,
                "filter": flt,
                "sort": "cited_by_count:desc" if span_start < "2024" else "publication_date:desc",
                "per-page": str(per_page),
                "select": select_fields,
            }
            if api_key:
                qp["api_key"] = api_key
            url = f"https://api.openalex.org/works?{urllib.parse.urlencode(qp)}"
            try:
                raw = http_get(url, ua, delay=0.25)
                data = json.loads(raw.decode("utf-8"))
                for w in data.get("results", []):
                    ids = w.get("ids") or {}
                    oa = w.get("open_access") or {}
                    pl = w.get("primary_location") or {}
                    src = (pl.get("source") or {}) if isinstance(pl, dict) else {}
                    pmid_raw = str(ids.get("pmid") or "")
                    pmid = re.sub(r"\D+", "", pmid_raw)
                    pmcid_raw = str(ids.get("pmcid") or "")
                    m_pmc = re.search(r"(PMC\d+)", pmcid_raw, re.I)
                    pmcid = m_pmc.group(1).upper() if m_pmc else ""
                    authors = []
                    for au in (w.get("authorships") or [])[:20]:
                        an = (au.get("author") or {}).get("display_name")
                        if an:
                            authors.append(an)
                    oa_id = str(w.get("id") or "").rsplit("/", 1)[-1]
                    records.append({
                        "source_api": "openalex",
                        "stratum": stratum,
                        "doi": norm_doi(w.get("doi")),
                        "pmid": pmid,
                        "pmcid": pmcid,
                        "openalex_id": oa_id,
                        "title": strip_html(w.get("title") or w.get("display_name")),
                        "abstract": reconstruct_openalex_abstract(w.get("abstract_inverted_index")),
                        "authors": authors,
                        "journal": str(src.get("display_name") or ""),
                        "pub_date": str(w.get("publication_date") or ""),
                        "pub_year": parse_year(str(w.get("publication_date") or w.get("publication_year") or "")),
                        "pub_types": [str(w.get("type") or "").lower()],
                        "is_oa": bool(oa.get("is_oa")),
                        "has_pdf": bool(pl.get("pdf_url") or oa.get("oa_url")),
                        "has_fulltext_xml": bool(pmcid),
                        "cited_by_count": int(w.get("cited_by_count") or 0),
                        "license": str(pl.get("license") or ""),
                        "epmc_source": "",
                    })
            except Exception as exc:
                print(f"  [WARN] OpenAlex {stratum}/{span_start}: {type(exc).__name__}", file=sys.stderr)
    print(f"  OpenAlex fetched rows={len(records)}")
    return records


def fetch_crossref(env: dict[str, str], ua: str, rows_per_query: int = 40) -> list[dict[str, Any]]:
    records: list[dict[str, Any]] = []
    email = env.get("USER_EMAIL", "")
    print(f"[CrossRef] Querying {len(CROSSREF_STRATA)} strata (2018-2026, journal-article)...")
    for stratum, q in CROSSREF_STRATA:
        for span_start, span_end in [("2018-01-01", "2020-12-31"), ("2021-01-01", "2023-12-31"), ("2024-01-01", "2026-12-30")]:
            qp: dict[str, str] = {
                "query.title": q,
                "filter": f"type:journal-article,from-pub-date:{span_start},until-pub-date:{span_end}",
                "rows": str(rows_per_query),
                "select": "DOI,title,author,container-title,published,published-print,published-online,abstract,is-referenced-by-count,type,license",
            }
            if email:
                qp["mailto"] = email
            url = f"https://api.crossref.org/works?{urllib.parse.urlencode(qp)}"
            try:
                raw = http_get(url, ua, delay=0.35, timeout=35)
                data = json.loads(raw.decode("utf-8"))
                for it in data.get("message", {}).get("items", []):
                    titles = it.get("title") or []
                    title = strip_html(titles[0] if titles else "")
                    cont = it.get("container-title") or []
                    journal = strip_html(cont[0] if cont else "")
                    pdate = ""
                    pyear = None
                    for dk in ("published-online", "published", "published-print"):
                        dp = (it.get(dk) or {}).get("date-parts") or []
                        if dp and dp[0]:
                            parts = dp[0]
                            pyear = parse_year(str(parts[0]))
                            pdate = "-".join(str(x).zfill(2) if idx > 0 else str(x) for idx, x in enumerate(parts[:3]))
                            break
                    authors = []
                    for au in (it.get("author") or [])[:20]:
                        fn = f"{au.get('given', '')} {au.get('family', '')}".strip()
                        if fn:
                            authors.append(fn)
                    lics = it.get("license") or []
                    lic = str(lics[0].get("URL") or "") if lics and isinstance(lics[0], dict) else ""
                    records.append({
                        "source_api": "crossref",
                        "stratum": stratum,
                        "doi": norm_doi(it.get("DOI")),
                        "pmid": "",
                        "pmcid": "",
                        "openalex_id": "",
                        "title": title,
                        "abstract": strip_html(it.get("abstract")),
                        "authors": authors,
                        "journal": journal,
                        "pub_date": pdate,
                        "pub_year": pyear,
                        "pub_types": [str(it.get("type") or "").lower()],
                        "is_oa": bool("creativecommons" in lic.lower()),
                        "has_pdf": False,
                        "has_fulltext_xml": False,
                        "cited_by_count": int(it.get("is-referenced-by-count") or 0),
                        "license": lic,
                        "epmc_source": "",
                    })
            except Exception as exc:
                print(f"  [WARN] CrossRef {stratum}/{span_start}: {type(exc).__name__}", file=sys.stderr)
    print(f"  CrossRef fetched rows={len(records)}")
    return records


def merge_records(raw_records: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Deduplicate by DOI, PMID, PMCID, and normalized title."""
    merged: list[dict[str, Any]] = []
    doi_idx: dict[str, int] = {}
    pmid_idx: dict[str, int] = {}
    title_idx: dict[str, int] = {}

    for rec in raw_records:
        doi = norm_doi(rec.get("doi"))
        pmid = str(rec.get("pmid") or "").strip()
        ntitle = norm_title(rec.get("title"))
        if not ntitle and not doi:
            continue

        idx: int | None = None
        if doi and doi in doi_idx:
            idx = doi_idx[doi]
        elif pmid and pmid in pmid_idx:
            idx = pmid_idx[pmid]
        elif ntitle and len(ntitle) >= 25 and ntitle in title_idx:
            idx = title_idx[ntitle]

        if idx is None:
            idx = len(merged)
            entry = {
                "doi": doi,
                "pmid": pmid,
                "pmcid": rec.get("pmcid") or "",
                "openalex_id": rec.get("openalex_id") or "",
                "title": rec.get("title") or "",
                "norm_title": ntitle,
                "abstract": rec.get("abstract") or "",
                "authors": rec.get("authors") or [],
                "journal": rec.get("journal") or "",
                "pub_date": rec.get("pub_date") or "",
                "pub_year": rec.get("pub_year"),
                "pub_types": sorted(set(rec.get("pub_types") or [])),
                "source_apis": sorted({rec["source_api"]}),
                "strata": sorted(set(s for s in str(rec.get("stratum") or "").split(",") if s)),
                "is_oa": bool(rec.get("is_oa")),
                "has_pdf": bool(rec.get("has_pdf")),
                "has_fulltext_xml": bool(rec.get("has_fulltext_xml")),
                "cited_by_count": int(rec.get("cited_by_count") or 0),
                "license": rec.get("license") or "",
                "epmc_source": rec.get("epmc_source") or "",
            }
            merged.append(entry)
        else:
            entry = merged[idx]
            for field in ("doi", "pmid", "pmcid", "openalex_id", "journal", "license", "epmc_source"):
                if not entry[field] and rec.get(field):
                    entry[field] = rec[field]
            if len(rec.get("title") or "") > len(entry["title"]):
                entry["title"] = rec["title"]
            if len(rec.get("abstract") or "") > len(entry["abstract"]):
                entry["abstract"] = rec["abstract"]
            if len(rec.get("authors") or []) > len(entry["authors"]):
                entry["authors"] = rec["authors"]
            if rec.get("pub_date") and (not entry["pub_date"] or len(str(rec["pub_date"])) > len(str(entry["pub_date"]))):
                entry["pub_date"] = rec["pub_date"]
            if not entry["pub_year"] and rec.get("pub_year"):
                entry["pub_year"] = rec["pub_year"]
            entry["pub_types"] = sorted(set(entry["pub_types"]) | set(rec.get("pub_types") or []))
            entry["source_apis"] = sorted(set(entry["source_apis"]) | {rec["source_api"]})
            entry["strata"] = sorted(set(entry["strata"]) | set(s for s in str(rec.get("stratum") or "").split(",") if s))
            entry["is_oa"] = entry["is_oa"] or bool(rec.get("is_oa"))
            entry["has_pdf"] = entry["has_pdf"] or bool(rec.get("has_pdf"))
            entry["has_fulltext_xml"] = entry["has_fulltext_xml"] or bool(rec.get("has_fulltext_xml"))
            entry["cited_by_count"] = max(entry["cited_by_count"], int(rec.get("cited_by_count") or 0))

        if entry["doi"]:
            doi_idx[entry["doi"]] = idx
        if entry["pmid"]:
            pmid_idx[entry["pmid"]] = idx
        if entry["norm_title"] and len(entry["norm_title"]) >= 25:
            title_idx[entry["norm_title"]] = idx

    return merged


def evaluate_record(entry: dict[str, Any]) -> tuple[str, str]:
    """Return ('KEEP', '') or ('EXCLUDE', reason_code)."""
    title = entry["title"]
    abstract = entry["abstract"]
    combined = f"{title}\n{abstract}"
    journal = entry["journal"]
    doi = entry["doi"]
    pub_types = set(entry["pub_types"])

    # 1. Preprint check -> logged to excluded_non_vor_or_preprint.json
    if entry.get("epmc_source") == "PPR" or "preprint" in pub_types or is_preprint_doi(doi) or PREPRINT_VENUE_RE.search(journal):
        return ("EXCLUDE_NON_VOR", "PREPRINT")

    # 2. Date window check
    y = entry.get("pub_year")
    if y is None or y < 2018 or y > 2026:
        return ("EXCLUDE_OUT_OF_WINDOW", f"YEAR_{y}")

    # 3. Review / editorial / non-primary check
    if pub_types & REVIEW_PUBTYPE_TOKENS:
        return ("EXCLUDE_NON_VOR", "NON_PRIMARY_PUBTYPE")
    if REVIEW_TITLE_RE.search(title):
        return ("EXCLUDE_NON_VOR", "REVIEW_OR_CORRECTION_TITLE")

    # 4. False acronym / non-T3SS eukaryotic or T4/T6/etc. check
    if FALSE_POSITIVE_RE.search(title) or (FALSE_POSITIVE_RE.search(combined) and not T3SS_CONTEXT_RE.search(combined)):
        return ("EXCLUDE_SCOPE", "FALSE_ACRONYM_OR_NON_T3SS")
    if NON_T3SS_ONLY_RE.search(title) and not T3SS_CONTEXT_RE.search(title):
        return ("EXCLUDE_SCOPE", "OTHER_SECRETION_SYSTEM")

    # 5. Must actually relate to bacterial T3SS effectors
    if not (T3E_ANCHOR_RE.search(combined) and (T3SS_CONTEXT_RE.search(combined) or T3E_ANCHOR_RE.search(title))):
        return ("EXCLUDE_SCOPE", "NO_T3E_ANCHOR")

    # 6. Flagellar assembly only
    if FLAGELLAR_ONLY_RE.search(title) and not NON_FLAGELLAR_HINT_RE.search(title):
        return ("EXCLUDE_SCOPE", "FLAGELLAR_ONLY")

    # 7. Pure basal-body / needle mechanics without effector biology
    if PURE_BASAL_BODY_RE.search(title) and not re.search(r"\b(effector|sop|sse|ipa|osp|yop|esp|nle|hop|xop|rip|nop|vop|bop|exo[stuy]|translocated\s+substrate)\b", title, re.I):
        return ("EXCLUDE_SCOPE", "PURE_INJECTISOME_STRUCTURE")

    # 8. Pure in-silico / genome announcement / survey without experimental or benchmark signal
    if PURE_INSILICO_TITLE_RE.search(title) and not re.search(r"\b(benchmark|evaluat|validat|functional|crystal|cryo-?em|characteriz|translocat|mutan)\b", combined, re.I):
        return ("EXCLUDE_SCOPE", "PURE_IN_SILICO_OR_GENOME")

    # 9. Require experimental or rigorous quantitative benchmark signal (when abstract is present)
    if len(abstract) >= 120 and not EXPERIMENTAL_SIGNAL_RE.search(combined):
        return ("EXCLUDE_SCOPE", "NO_EXPERIMENTAL_OR_BENCHMARK_SIGNAL")

    return ("KEEP", "")


def score_selection_priority(entry: dict[str, Any]) -> float:
    """Rank OA candidates strictly on mechanistic/experimental depth & retrievability (zero journal prestige bias)."""
    title = entry["title"]
    combined = f"{title}\n{entry['abstract']}"
    score = 0.0
    if entry.get("pmcid"):
        score += 35.0
    elif entry.get("is_oa"):
        score += 18.0
    if entry.get("has_pdf") or entry.get("has_fulltext_xml"):
        score += 10.0
    if len(entry.get("source_apis", [])) >= 2:
        score += 8.0
    if len(entry.get("source_apis", [])) >= 3:
        score += 6.0
    if re.search(r"\b(crystal\s+structure|cryo-?em|structure\s+of|structural\s+basis|alphafold|mechanism|catalytic|ubiquitin|e3\s+ligase|phosphothreonine|lyase|acetyltransferase|protease|kinase|gtpase|eliminase|glycosyltransferase|adp-?ribosyl)\b", combined, re.I):
        score += 14.0
    if re.search(r"\b(type\s*(?:iii|3)\s*effector|t3ss\s*effector|t3se|nodulation\s+outer\s+protein|tal\s+effector)\b", title, re.I):
        score += 10.0
    if T3E_ANCHOR_RE.search(title):
        score += 8.0
    if len(entry.get("abstract", "")) >= 600:
        score += 6.0
    # Modest citation log bonus normalized by age (so 2025-2026 aren't penalized vs 2018)
    cites = entry.get("cited_by_count", 0)
    age = max(1, 2027 - int(entry.get("pub_year") or 2026))
    cites_per_yr = cites / age
    score += min(18.0, cites_per_yr * 1.2)
    return round(score, 2)


def make_paper_id(entry: dict[str, Any]) -> str:
    if entry.get("pmcid"):
        return entry["pmcid"].upper()
    if entry.get("pmid"):
        return f"PMID_{entry['pmid']}"
    if entry.get("doi"):
        safe = re.sub(r"[^a-zA-Z0-9._-]+", "_", entry["doi"])
        return f"DOI_{safe[:60]}"
    safe = re.sub(r"[^a-zA-Z0-9]+", "_", entry["norm_title"])[:40]
    return f"OA_{safe}"


def select_balanced_cohort(kept: list[dict[str, Any]], per_year_target: int = 5) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    """Select balanced, gap-free cohort across 2018..2026 and biological guilds.

    Target per year (5 papers/yr => 45 total across 9 consecutive years):
      - 2 pathogen_animal
      - 2 pathogen_plant
      - 1 symbiont_mutualist / pathogen_invertebrate_or_marine / multi_kingdom_or_general
    Prioritizes PMCID/OA full-text availability and genus diversity.
    """
    by_year: dict[int, list[dict[str, Any]]] = collections.defaultdict(list)
    for e in kept:
        # Prioritize legally retrievable PMC OA full text first
        if e.get("pmcid") or e.get("is_oa"):
            by_year[int(e["pub_year"])].append(e)

    selected: list[dict[str, Any]] = []
    backups: list[dict[str, Any]] = []
    seen_ids: set[str] = set()
    genus_counts: collections.Counter[str] = collections.Counter()

    # Alternate symbiont/invertebrate/multi slots across years so ALL guilds get rich representation
    third_slot_pref = [
        ["symbiont_mutualist", "pathogen_invertebrate_or_marine", "multi_kingdom_or_general"],
        ["pathogen_invertebrate_or_marine", "symbiont_mutualist", "multi_kingdom_or_general"],
        ["symbiont_mutualist", "multi_kingdom_or_general", "pathogen_invertebrate_or_marine"],
    ]

    for y_idx, year in enumerate(YEARS):
        pool = by_year.get(year, [])
        # Prefer PMCID papers for reliable legal full-text retrieval + high mechanistic priority
        pool.sort(key=lambda r: (1 if r.get("pmcid") else 0, r["selection_priority"]), reverse=True)

        def pick_one(allowed_guilds: list[str], allow_any: bool = False) -> dict[str, Any] | None:
            best = None
            best_adj = -1e9
            for cand in pool:
                pid = cand["paper_id"]
                if pid in seen_ids:
                    continue
                if not allow_any and cand["guild_hint"] not in allowed_guilds:
                    continue
                # Slight diversity penalty for already over-represented genera
                penalty = sum(genus_counts[g] * 3.0 for g in cand["genera"][:2])
                adj = (40.0 if cand.get("pmcid") else 0.0) + cand["selection_priority"] - penalty
                if adj > best_adj:
                    best_adj = adj
                    best = cand
            return best

        year_slots: list[list[str]] = [
            ["pathogen_animal"],
            ["pathogen_animal"],
            ["pathogen_plant"],
            ["pathogen_plant"],
            third_slot_pref[y_idx % len(third_slot_pref)],
        ]
        # Allow a 6th backup candidate per guild pair into backups
        year_selected: list[dict[str, Any]] = []
        for slot_guilds in year_slots[:per_year_target]:
            picked = pick_one(slot_guilds)
            if picked is None:
                picked = pick_one(third_slot_pref[y_idx % len(third_slot_pref)])
            if picked is None:
                picked = pick_one([], allow_any=True)
            if picked is not None:
                seen_ids.add(picked["paper_id"])
                for g in picked["genera"][:2]:
                    genus_counts[g] += 1
                year_selected.append(picked)

        selected.extend(year_selected)
        # Collect up to 6 backups per year (2 animal, 2 plant, 2 symbiont/invertebrate/multi)
        for bg in (["pathogen_animal"], ["pathogen_plant"], ["symbiont_mutualist", "pathogen_invertebrate_or_marine", "multi_kingdom_or_general"]):
            for _ in range(2):
                b = pick_one(bg)
                if b is not None:
                    seen_ids.add(b["paper_id"])
                    backups.append(b)

    return selected, backups


def main() -> None:
    parser = argparse.ArgumentParser(description="Stratified multi-API discovery for T3Epedia (2018-2026).")
    parser.add_argument("--per-year", type=int, default=5, help="Target selected VoRs per year (default: 5 -> 45 total).")
    args = parser.parse_args()

    DATA_DIR.mkdir(parents=True, exist_ok=True)
    SEARCH_DIR.mkdir(parents=True, exist_ok=True)

    env = load_optional_env()
    ua = make_ua(env)

    raw_records: list[dict[str, Any]] = []
    epmc_rows = fetch_europepmc(ua, max_per_year_stratum=30)
    raw_records.extend(epmc_rows)
    pm_rows = fetch_pubmed(env, ua, max_per_stratum_year=20)
    raw_records.extend(pm_rows)
    oa_rows = fetch_openalex(env, ua, per_page=50)
    raw_records.extend(oa_rows)
    cr_rows = fetch_crossref(env, ua, rows_per_query=40)
    raw_records.extend(cr_rows)

    print(f"\nTotal raw API rows: {len(raw_records)}")
    merged = merge_records(raw_records)
    print(f"Total deduplicated unique records: {len(merged)}")

    kept: list[dict[str, Any]] = []
    excluded_non_vor: list[dict[str, Any]] = []
    exclusion_counts: collections.Counter[str] = collections.Counter()

    for entry in merged:
        status, reason = evaluate_record(entry)
        combined = f"{entry['title']}\n{entry['abstract']}"
        entry["paper_id"] = make_paper_id(entry)
        entry["guild_hint"] = classify_guild(combined, set(entry["strata"]))
        entry["genera"] = detect_genera(combined)
        entry["selection_priority"] = score_selection_priority(entry)
        # Drop internal norm_title? Keep for dedup utility!
        if status == "KEEP":
            kept.append(entry)
        elif status == "EXCLUDE_NON_VOR":
            exclusion_counts[f"NON_VOR:{reason}"] += 1
            excluded_non_vor.append({
                "paper_id": entry["paper_id"],
                "doi": entry["doi"],
                "pmid": entry["pmid"],
                "pmcid": entry["pmcid"],
                "title": entry["title"],
                "norm_title": entry["norm_title"],
                "journal": entry["journal"],
                "pub_date": entry["pub_date"],
                "pub_year": entry["pub_year"],
                "reason": reason,
                "source_apis": entry["source_apis"],
            })
        else:
            exclusion_counts[f"{status}:{reason}"] += 1

    # Balance and select cohort + backups
    selected, backups = select_balanced_cohort(kept, per_year_target=args.per_year)

    # Distributions & temporal continuity audit
    pool_by_year = collections.Counter(e["pub_year"] for e in kept)
    pool_by_guild = collections.Counter(e["guild_hint"] for e in kept)
    sel_by_year = collections.Counter(e["pub_year"] for e in selected)
    sel_by_guild = collections.Counter(e["guild_hint"] for e in selected)
    sel_by_genus = collections.Counter(g for e in selected for g in e["genera"])
    sel_pmcid_count = sum(1 for e in selected if e.get("pmcid"))
    empty_years_pool = [y for y in YEARS if pool_by_year.get(y, 0) == 0]
    empty_years_selected = [y for y in YEARS if sel_by_year.get(y, 0) == 0]

    # Save outputs (relative paths only, zero credentials)
    pool_path = DATA_DIR / "discovery_pool.json"
    excl_path = DATA_DIR / "excluded_non_vor_or_preprint.json"
    sel_path = DATA_DIR / "selected_vors.json"
    backup_path = DATA_DIR / "backup_vors.json"
    audit_path = DATA_DIR / "discovery_audit.json"

    pool_path.write_text(json.dumps(kept, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    excl_path.write_text(json.dumps(excluded_non_vor, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    sel_path.write_text(json.dumps(selected, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    backup_path.write_text(json.dumps(backups, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    # Save raw API summary in search_results/
    audit = {
        "generated_at_utc": dt.datetime.now(dt.timezone.utc).isoformat(),
        "date_window": {"start": DATE_START, "end": DATE_END},
        "raw_counts_by_api": {
            "europepmc": len(epmc_rows),
            "pubmed": len(pm_rows),
            "openalex": len(oa_rows),
            "crossref": len(cr_rows),
        },
        "unique_merged_total": len(merged),
        "kept_pool_total": len(kept),
        "excluded_non_vor_or_preprint_total": len(excluded_non_vor),
        "exclusion_breakdown": dict(sorted(exclusion_counts.items())),
        "pool_by_year": {str(y): pool_by_year.get(y, 0) for y in YEARS},
        "pool_by_guild": dict(sorted(pool_by_guild.items())),
        "selected_total": len(selected),
        "selected_with_pmcid": sel_pmcid_count,
        "selected_by_year": {str(y): sel_by_year.get(y, 0) for y in YEARS},
        "selected_by_guild": dict(sorted(sel_by_guild.items())),
        "selected_by_genus": dict(sel_by_genus.most_common()),
        "backup_total": len(backups),
        "temporal_continuity": {
            "empty_years_in_pool": empty_years_pool,
            "empty_years_in_selected": empty_years_selected,
            "zero_gaps": len(empty_years_selected) == 0,
        },
        "output_files": {
            "discovery_pool": "t3epedia/data/discovery_pool.json",
            "excluded_non_vor_or_preprint": "t3epedia/data/excluded_non_vor_or_preprint.json",
            "selected_vors": "t3epedia/data/selected_vors.json",
            "backup_vors": "t3epedia/data/backup_vors.json",
        },
    }
    audit_path.write_text(json.dumps(audit, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    (SEARCH_DIR / "t3epedia_discovery_audit.json").write_text(
        json.dumps(audit, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )

    print("\n=== T3Epedia Discovery Summary ===")
    print(f"Kept pool: {len(kept)} | Excluded non-VoR/preprint: {len(excluded_non_vor)}")
    print(f"Selected cohort: {len(selected)} (with PMCID: {sel_pmcid_count}) | Backups: {len(backups)}")
    print("Pool by year:", {y: pool_by_year.get(y, 0) for y in YEARS})
    print("Selected by year:", {y: sel_by_year.get(y, 0) for y in YEARS})
    print("Selected by guild:", dict(sorted(sel_by_guild.items())))
    print("Empty years in selected:", empty_years_selected)
    print("Top genera in selected:", dict(sel_by_genus.most_common(15)))


if __name__ == "__main__":
    main()
