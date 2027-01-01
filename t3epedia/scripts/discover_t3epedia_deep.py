#!/usr/bin/env python3
"""Deep contribution-based T3Epedia discovery v2 (NO artificial year quotas).

Uses two high-precision discovery axes across ALL years (1985–2026):
  1. ALL uncurated Swiss-Prot `RefT3Effectors` PMIDs (421 papers) — OA PMC-backed
     ones enter `selected_vors_deep.json` for full provenance-verified extraction;
     non-OA / paywalled ones enter `foundational_credit_index.json` (honest
     bibliographic credit, `claims: []`).
  2. Precision `TITLE:`-anchored Europe PMC OA sweeps (`OPEN_ACCESS:y NOT SRC:PPR`)
     for canonical effector families, enzymologies, NLR trails, TAL effector biology,
     animal/human pathogens, symbionts, and invertebrate/marine T3Es — sorted by
     citations (`CITED desc`) with zero year quotas and strict biotech/review/noise
     exclusion (zero TALEN/Cas9/genome-editing papers, zero genome announcements).

Python 3 standard library only. Zero hardcoded absolute user paths.
"""

from __future__ import annotations

import collections
import json
import pathlib
import re
import time
import urllib.parse
import urllib.request
from typing import Any

WORKSPACE_ROOT = pathlib.Path(__file__).resolve().parents[2]
DATA_DIR = WORKSPACE_ROOT / "t3epedia" / "data"
REF_JSON = WORKSPACE_ROOT / "reft3effectors" / "data" / "reft3effectors.json"
EXISTING_PAPERS = DATA_DIR / "t3epedia_papers.json"
EXCLUDED_FILE = DATA_DIR / "excluded_non_vor_or_preprint.json"

UA = "OpenT3Effectors-T3Epedia/2.1 (living-evidence academic curation)"
EPMC_SEARCH = "https://www.ebi.ac.uk/europepmc/webservices/rest/search"

HARD_EXCLUDE_PMC = {"PMC13667924", "PMC6815186", "PMC13556937"}
HARD_EXCLUDE_DOI_SUB = ("10.64898/2026.07.12.738046",)

REVIEW_RE = re.compile(
    r"\b(review|mini-review|minireview|perspective|commentary|editorial|opinion|"
    r"correction|erratum|corrigendum|retraction|retracted|meeting report|"
    r"conference|news & views|research highlight|primer|snapshot|protocols?|"
    r"methods in molecular biology|book chapter|author correction|publisher correction|"
    r"thirty years of resistance|zig-zag|adaptable guards)\b",
    re.I,
)
BIOTECH_OR_NOISE_RE = re.compile(
    r"\b(talen|talens|taln|talns|cas9|sgrna|crispr|foki|genome editing|gene editing|"
    r"gene therapy|pluripotency|oct4|clybl|hepatitis b|lentiviral|adenoviral|"
    r"designer tales?|custom tale|synthetic tale|tale-nt|iterative capped assembly|"
    r"tale activator|tale repressor|tale nuclease|human gene expression|mammalian cell.*tale|"
    r"genome dynamics and diversity|comparative genomics of \d+|complete genome sequence|"
    r"draft genome sequence|pan-genome analysis|polymorphic toxin|"
    r"thyroid|triiodothyronine|bacteriophage t3|phage t3|t3 mri|ripk[1-4]|"
    r"wolbachia|mycobacterium|helicobacter|legionella|agrobacterium|brucella|"
    r"bartonella|coxiella|anaplasma|ehrlichia|rickettsia|oomycete|phytophthora|"
    r"magnaporthe|fusarium|puccinia|ustilago|blumeria|botrytis|plasmodium|toxoplasma|"
    r"leishmania|trypanosoma|type iv secretion|t4ss|type vi secretion|t6ss|"
    r"type vii secretion|esx-1|t7ss|type ii secretion|t2ss|t1ss|t5ss|t9ss|"
    r"microRNA|gwas|genome-wide association|vaccination|vaccine|antibiotic trial|"
    r"retarded growth|cost of virulence|arl8 and skip)\b",
    re.I,
)

# Precision TITLE-anchored queries (NO year cap, sorted by CITED desc)
TITLE_QUERIES: list[tuple[str, str, str, int]] = [
    ("immunity_nlr_trail", "pathogen_plant",
     'TITLE:(AvrPto OR AvrPtoB OR AvrRpt2 OR AvrRpm1 OR AvrB OR AvrPphB OR AvrAC OR AvrBs2 OR AvrBs3 OR AvrBsT OR AvrRxo1 OR PopP2 OR XopQ) AND (Pseudomonas OR Xanthomonas OR Ralstonia OR Arabidopsis OR RIN4 OR PBS1 OR ZAR1 OR RRS1 OR RPS4 OR RPS2 OR RPM1 OR RPS5 OR Roq1 OR Bs3)', 80),
    ("mechanism_enzymology", "pathogen_plant",
     'TITLE:(HopZ1 OR HopZ1a OR HopM1 OR HopAI1 OR HopU1 OR HopF2 OR HopN1 OR HopAM1 OR HopAB2 OR AvrE OR XopD OR XopJ OR XopL OR XopN OR XopP OR RipTPS OR RipAY OR RipG OR RipI OR RipAC OR DspE OR DspA) AND (effector OR virulence OR Pseudomonas OR Xanthomonas OR Ralstonia OR Erwinia OR Pantoea)', 80),
    ("structure_complex", "pathogen_plant",
     'TITLE:(AvrBs3 OR "TAL effector" OR XopD OR AvrPto OR AvrPtoB OR AvrRpt2 OR AvrPphB OR AvrB OR AvrAC OR PopP2 OR HopF2 OR HopZ1 OR HopAI1 OR HopM1 OR AvrRxo1) AND (structure OR crystal OR "cryo-EM" OR complex OR DNA-binding OR code)', 60),
    ("mechanism_enzymology", "pathogen_animal",
     'TITLE:(YopJ OR YopH OR YopE OR YopM OR YopT OR YpkA OR YopO OR YopK) AND (Yersinia OR effector OR acetylation OR phosphatase OR protease OR GTPase OR inflammasome)', 70),
    ("mechanism_enzymology", "pathogen_animal",
     'TITLE:(IpaH OR IpaH9.8 OR IpaH4.5 OR OspF OR OspG OR OspI OR IpaJ OR IpgD OR IpgB1 OR IpgB2 OR VirA OR IcsB OR IpaB OR IpaC) AND (Shigella OR effector OR ubiquitin OR ligase OR lyase OR phosphatase OR membrane)', 70),
    ("mechanism_enzymology", "pathogen_animal",
     'TITLE:(Tir OR EspF OR EspG OR EspH OR EspJ OR EspZ OR NleB OR NleC OR NleD OR NleE OR NleF OR NleH OR Map OR Cif) AND (EPEC OR EHEC OR "Escherichia coli" OR Citrobacter OR effector OR caspase OR GlcNAc OR ubiquitin OR NF-kappaB OR intimin)', 80),
    ("mechanism_enzymology", "pathogen_animal",
     'TITLE:(SopE OR SopE2 OR SopB OR SopA OR SopD OR SptP OR SifA OR SpvC OR SseF OR SseG OR SseJ OR SseL OR SseK OR PipB2 OR SteC OR SteE OR GogB OR GtgA OR SipA) AND (Salmonella OR effector OR GTPase OR ubiquitin OR kinase OR phosphatase OR lyase OR GlcNAc)', 80),
    ("mechanism_enzymology", "pathogen_animal",
     'TITLE:(VopS OR VopQ OR VopL OR VopF OR VopA OR VopC OR VopZ OR VopR OR AexT OR ExoU OR ExoS OR ExoT OR ExoY) AND (Vibrio OR Aeromonas OR "Pseudomonas aeruginosa" OR effector OR AMPylation OR actin OR ADP-ribosyl)', 60),
    ("mechanism_enzymology", "pathogen_animal",
     'TITLE:(TarP OR Tarp OR IncA OR IncD OR IncE OR IncG OR InaC OR CteG OR SinC OR BteA OR BopA OR BopE OR BopN OR Cpn0728) AND (Chlamydia OR Burkholderia OR Bordetella OR effector OR inclusion)', 60),
    ("symbiosis_nodulation", "symbiont_mutualist",
     'TITLE:(NopL OR NopM OR NopP OR NopT OR NopA OR NopB OR NopC OR NopAA OR InnB OR NopE1 OR NopE2) AND (Sinorhizobium OR Bradyrhizobium OR Mesorhizobium OR Ensifer OR rhizobi* OR nodulation OR symbiosis OR effector)', 60),
    ("invertebrate_marine", "pathogen_invertebrate",
     'TITLE:(Photorhabdus OR Xenorhabdus OR Sodalis OR Hamiltonella OR "Edwardsiella" OR Chromobacterium) AND (effector OR T3SS OR "type III" OR EseJ OR EseG OR EseK OR EseN OR Cif OR Mcf)', 50),
    ("systems_resource", "multi_kingdom_or_general",
     'TITLE:(("type III effector" OR "type III secreted effector" OR "T3SS effector" OR "T3SE") AND (EffectiveT3 OR Bastion3 OR EffectorP OR secretion OR chaperone OR translocation OR structure OR atlas OR repertoire))', 50),
]

GENUS_PATTERNS: list[tuple[str, str]] = [
    ("Yersinia", "pathogen_animal"),
    ("Shigella", "pathogen_animal"),
    ("Salmonella", "pathogen_animal"),
    ("Escherichia", "pathogen_animal"),
    ("EPEC", "pathogen_animal"),
    ("EHEC", "pathogen_animal"),
    ("Citrobacter", "pathogen_animal"),
    ("Chlamydia", "pathogen_animal"),
    ("Vibrio", "pathogen_animal"),
    ("Aeromonas", "pathogen_animal"),
    ("Burkholderia", "pathogen_animal"),
    ("Bordetella", "pathogen_animal"),
    ("Edwardsiella", "pathogen_animal"),
    ("Chromobacterium", "pathogen_animal"),
    ("Pseudomonas aeruginosa", "pathogen_animal"),
    ("Pseudomonas", "pathogen_plant"),
    ("Xanthomonas", "pathogen_plant"),
    ("Ralstonia", "pathogen_plant"),
    ("Erwinia", "pathogen_plant"),
    ("Pantoea", "pathogen_plant"),
    ("Acidovorax", "pathogen_plant"),
    ("Pectobacterium", "pathogen_plant"),
    ("Sinorhizobium", "symbiont_mutualist"),
    ("Ensifer", "symbiont_mutualist"),
    ("Bradyrhizobium", "symbiont_mutualist"),
    ("Mesorhizobium", "symbiont_mutualist"),
    ("Photorhabdus", "pathogen_invertebrate"),
    ("Xenorhabdus", "pathogen_invertebrate"),
    ("Sodalis", "symbiont_mutualist"),
    ("Hamiltonella", "symbiont_mutualist"),
]


def _get_json(url: str, timeout: int = 25) -> dict[str, Any]:
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.loads(resp.read().decode("utf-8"))


def epmc_search(query: str, max_results: int = 60, sort: str = "CITED desc", oa_only: bool = True) -> list[dict[str, Any]]:
    q = f"({query}) AND NOT SRC:PPR"
    if oa_only:
        q = f'({q}) AND OPEN_ACCESS:y AND NOT PUB_TYPE:"Review" AND NOT PUB_TYPE:"Editorial"'
    params = {
        "query": q,
        "format": "json",
        "pageSize": str(min(max_results, 100)),
        "resultType": "core",
    }
    if sort:
        params["sort"] = sort
    url = f"{EPMC_SEARCH}?{urllib.parse.urlencode(params)}"
    for attempt in range(3):
        try:
            data = _get_json(url)
            return data.get("resultList", {}).get("result", []) or []
        except Exception:
            time.sleep(1.5 * (attempt + 1))
    return []


def infer_genus_mode(title: str, abstract: str, fallback: str) -> tuple[str, str]:
    text = f"{title} {abstract[:600]}"
    if re.search(r"\bpseudomonas aeruginosa\b", text, re.I):
        return "Pseudomonas aeruginosa", "pathogen_animal"
    for g, m in GENUS_PATTERNS:
        if re.search(rf"\b{g}\b", text, re.I):
            if g in ("EPEC", "EHEC"):
                return "Escherichia", "pathogen_animal"
            if g == "Ensifer":
                return "Sinorhizobium", "symbiont_mutualist"
            return g, m
    return "Other", fallback


def is_review_record(r: dict[str, Any]) -> bool:
    title = str(r.get("title") or "")
    pt_list = r.get("pubTypeList", {}).get("pubType", []) or []
    pt_str = " ".join(str(x) for x in pt_list)
    if re.search(r"\b(Review|Editorial|Comment|Letter|Published Erratum|Retracted Publication|News)\b", pt_str, re.I):
        return True
    if REVIEW_RE.search(title):
        return True
    return False


def main() -> None:
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    existing = json.loads(EXISTING_PAPERS.read_text(encoding="utf-8"))
    ex_pmc = {str(p.get("pmcid") or "").upper() for p in existing if p.get("pmcid")} | HARD_EXCLUDE_PMC
    ex_pmid = {str(p.get("pmid") or "") for p in existing if p.get("pmid")}
    ex_doi = {str(p.get("doi") or "").lower() for p in existing if p.get("doi")}
    if EXCLUDED_FILE.is_file():
        excl_data = json.loads(EXCLUDED_FILE.read_text(encoding="utf-8"))
        for item in (excl_data if isinstance(excl_data, list) else excl_data.get("excluded", [])):
            if isinstance(item, dict):
                if item.get("pmcid"): ex_pmc.add(str(item["pmcid"]).upper())
                if item.get("pmid"): ex_pmid.add(str(item["pmid"]))
                if item.get("doi"): ex_doi.add(str(item["doi"]).lower())

    # 1. ALL Swiss-Prot RefT3Effectors uncurated PMIDs (421)
    refs = json.loads(REF_JSON.read_text(encoding="utf-8"))
    pmid_to_effectors: dict[str, list[str]] = collections.defaultdict(list)
    pmid_to_modes: dict[str, list[str]] = collections.defaultdict(list)
    for r in refs:
        if "uniprot_swissprot_reviewed" not in (r.get("sources") or []):
            continue
        for pm in r.get("pmids") or []:
            pm_s = str(pm).strip()
            if pm_s and pm_s not in ex_pmid:
                pmid_to_effectors[pm_s].append(r.get("effector_name") or r.get("ref_id"))
                pmid_to_modes[pm_s].append(r.get("interaction_mode") or "multi_kingdom_or_general")

    all_sp_pmids = sorted(pmid_to_effectors.keys())
    sp_records: dict[str, dict[str, Any]] = {}
    for i in range(0, len(all_sp_pmids), 35):
        batch = all_sp_pmids[i:i + 35]
        q = " OR ".join(f"(EXT_ID:{pm} AND SRC:MED)" for pm in batch)
        hits = epmc_search(q, max_results=50, sort="", oa_only=False)
        for h in hits:
            pm = str(h.get("pmid") or h.get("id") or "")
            if pm in pmid_to_effectors:
                sp_records[pm] = h
        time.sleep(0.35)

    candidates: dict[str, dict[str, Any]] = {}
    paywalled_credit: list[dict[str, Any]] = []

    def add_cand(h: dict[str, Any], role: str, guild_hint: str, ref_effectors: list[str] | None = None, sp_hit: bool = False) -> None:
        pmcid = str(h.get("pmcid") or "").upper().strip()
        pmid = str(h.get("pmid") or "").strip()
        doi = str(h.get("doi") or "").lower().strip()
        if not pmcid or not pmcid.startswith("PMC"):
            return
        if pmcid in ex_pmc or (pmid and pmid in ex_pmid) or (doi and doi in ex_doi):
            return
        if any(sub in doi for sub in HARD_EXCLUDE_DOI_SUB):
            return
        if str(h.get("isOpenAccess") or "").upper() != "Y":
            return
        if str(h.get("pubType") or "").lower() == "preprint":
            return
        title = re.sub(r"<[^>]+>", "", str(h.get("title") or "")).strip()
        abstract = str(h.get("abstractText") or "")
        if is_review_record(h):
            return
        if BIOTECH_OR_NOISE_RE.search(title):
            return
        if not sp_hit and re.search(r"\b(genome editing|gene therapy|talen|foki|cas9)\b", abstract[:500], re.I):
            return

        yr = int(str(h.get("pubYear") or "0") or 0)
        cited = int(h.get("citedByCount") or 0)
        genus, mode = infer_genus_mode(title, abstract, guild_hint)
        if ref_effectors and sp_hit and pmid in pmid_to_modes:
            mode = collections.Counter(pmid_to_modes[pmid]).most_common(1)[0][0]
        # Cleanly filter out genome-announcement / unrelated "Other" hits
        if not sp_hit and genus == "Other" and not re.search(r"\b(type iii|type 3|t3ss|t3se|effector)\b", title, re.I):
            return

        # Contribution score: first-description Swiss-Prot + citations + structural/NLR/underrepresented paradigm
        score = (
            (1200 if sp_hit else 0)
            + min(cited, 1500) * 1.2
            + (320 if role == "immunity_nlr_trail" else 0)
            + (240 if role == "structure_complex" else 0)
            + (260 if mode in ("symbiont_mutualist", "pathogen_invertebrate") else 0)
            + (180 if genus in ("Yersinia", "Shigella", "Escherichia", "Erwinia", "Pantoea", "Burkholderia", "Aeromonas", "Vibrio", "Bordetella") else 0)
            + (150 if yr and yr < 2010 else 0)
        )
        prev = candidates.get(pmcid)
        if prev is None or score > prev["score"]:
            candidates[pmcid] = {
                "paper_id": pmcid,
                "pmcid": pmcid,
                "pmid": pmid,
                "doi": doi,
                "title": title,
                "journal": str(h.get("journalTitle") or ""),
                "pub_year": yr,
                "pub_date": str(h.get("firstPublicationDate") or f"{yr}-01-01"),
                "cited_by_count": cited,
                "is_oa": True,
                "contribution_role": role,
                "guild_hint": mode,
                "genus_hint": genus,
                "swissprot_first_desc_effectors": sorted(set(ref_effectors or [])),
                "from_swissprot_reft3e": bool(sp_hit),
                "score": round(score, 1),
            }
        elif ref_effectors:
            prev["swissprot_first_desc_effectors"] = sorted(set(prev["swissprot_first_desc_effectors"]) | set(ref_effectors))
            prev["from_swissprot_reft3e"] = prev["from_swissprot_reft3e"] or bool(sp_hit)

    for pm, h in sp_records.items():
        if is_review_record(h):
            continue
        pmcid = str(h.get("pmcid") or "").upper().strip()
        is_oa = str(h.get("isOpenAccess") or "").upper() == "Y"
        doi = str(h.get("doi") or "").lower().strip()
        if pmcid and is_oa and pmcid not in ex_pmc and not any(s in doi for s in HARD_EXCLUDE_DOI_SUB):
            add_cand(h, "first_description_effector", pmid_to_modes[pm][0], pmid_to_effectors[pm], sp_hit=True)
        else:
            yr = int(str(h.get("pubYear") or "0") or 0)
            paywalled_credit.append({
                "pmid": pm,
                "pmcid": pmcid,
                "doi": doi,
                "title": re.sub(r"<[^>]+>", "", str(h.get("title") or "")).strip(),
                "authors": str(h.get("authorString") or ""),
                "journal": str(h.get("journalTitle") or ""),
                "pub_year": yr,
                "pub_date": str(h.get("firstPublicationDate") or ""),
                "cited_by_count": int(h.get("citedByCount") or 0),
                "is_oa": is_oa,
                "fulltext_status": "non_oa_or_no_pmc_fulltext",
                "contribution_role": "first_description_effector",
                "linked_effectors": sorted(set(pmid_to_effectors[pm])),
                "interaction_mode": collections.Counter(pmid_to_modes[pm]).most_common(1)[0][0],
                "claims": [],
            })

    print(f"Swiss-Prot split -> OA PMC: {len(candidates)} | non-OA credit index: {len(paywalled_credit)}")

    # 2. TITLE-anchored high-precision Europe PMC OA sweeps
    for role, guild, q, mx in TITLE_QUERIES:
        hits = epmc_search(q, max_results=mx, sort="CITED desc", oa_only=True)
        before = len(candidates)
        for h in hits:
            add_cand(h, role, guild, sp_hit=False)
        print(f"  [{role}/{guild}]: fetched={len(hits)}, +{len(candidates)-before} new (pool={len(candidates)})")
        time.sleep(0.45)

    pool_list = sorted(candidates.values(), key=lambda x: -x["score"])
    (DATA_DIR / "deep_discovery_pool.json").write_text(json.dumps(pool_list, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    # 3. Select 120 highest-contribution NEW papers (zero year quotas; soft genus balance only)
    selected: list[dict[str, Any]] = []
    selected_ids: set[str] = set()
    add_genus_counts = collections.Counter()

    # Always include ALL Swiss-Prot OA first-description papers (unless excluded as pure non-T3E)
    for c in pool_list:
        if c["from_swissprot_reft3e"]:
            selected.append(c)
            selected_ids.add(c["paper_id"])
            add_genus_counts[c["genus_hint"]] += 1

    # Soft cap on NEW additions per genus to give broad multi-kingdom depth
    NEW_CAP = {
        "Pseudomonas": 14,
        "Xanthomonas": 14,
        "Ralstonia": 8,
        "Salmonella": 14,
        "Yersinia": 14,
        "Shigella": 14,
        "Escherichia": 14,
        "Chlamydia": 8,
        "Vibrio": 8,
        "Pseudomonas aeruginosa": 6,
        "Burkholderia": 6,
        "Bordetella": 6,
        "Bradyrhizobium": 7,
        "Sinorhizobium": 7,
        "Mesorhizobium": 5,
    }
    TARGET_ADD = 120

    for c in pool_list:
        if len(selected) >= TARGET_ADD:
            break
        if c["paper_id"] in selected_ids:
            continue
        g = c["genus_hint"]
        if add_genus_counts[g] >= NEW_CAP.get(g, 8):
            continue
        selected.append(c)
        selected_ids.add(c["paper_id"])
        add_genus_counts[g] += 1

    paywalled_credit.sort(key=lambda x: (-x["cited_by_count"], x["pub_year"] or 9999))
    (DATA_DIR / "selected_vors_deep.json").write_text(json.dumps(selected, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    (DATA_DIR / "foundational_credit_index.json").write_text(json.dumps(paywalled_credit, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    print("\n=== DEEP DISCOVERY v2 SUMMARY ===")
    print(f"Pool: {len(pool_list)} | Selected NEW OA papers: {len(selected)}")
    print(f"  Swiss-Prot first-desc OA: {sum(1 for x in selected if x['from_swissprot_reft3e'])}")
    print(f"  by role: {dict(collections.Counter(x['contribution_role'] for x in selected))}")
    print(f"  by mode: {dict(collections.Counter(x['guild_hint'] for x in selected))}")
    print(f"  by genus: {collections.Counter(x['genus_hint'] for x in selected).most_common(22)}")
    print(f"  by 5-yr era: {dict(sorted(collections.Counter((x['pub_year']//5)*5 if x['pub_year'] else 0 for x in selected).items()))}")
    print(f"  year span: {min(x['pub_year'] for x in selected if x['pub_year'])}..{max(x['pub_year'] for x in selected if x['pub_year'])}")
    print(f"  median/max citations: {sorted(x['cited_by_count'] for x in selected)[len(selected)//2]} / {max(x['cited_by_count'] for x in selected)}")
    print(f"Paywalled credit index: {len(paywalled_credit)}")
    print("\n=== TOP 25 SELECTED BY CITATIONS ===")
    for x in sorted(selected, key=lambda r: -r["cited_by_count"])[:25]:
        print(f"  {x['paper_id']} ({x['pub_year']}, cit={x['cited_by_count']}, {x['genus_hint']}/{x['contribution_role']}): {x['title'][:92]}")


if __name__ == "__main__":
    main()
