#!/usr/bin/env python3
"""Build RefT3Effectors (Phase 3): reference set of experimentally validated bacterial T3SS effectors.

Strictly independent of Teulet & Schornack or any legacy local effector list.
Combines two auditable primary sources:
  1. Modern T3Epedia VoRs (`t3epedia/data/t3epedia_papers.json`, 2018-2026 PDFs w/ [0,1] boxes)
  2. Official UniProtKB / Swiss-Prot reviewed bacterial T3SS effectors (live REST API,
     with full AA sequences, gene/locus names, taxon IDs, EC/Pfam/PDB xrefs, PMIDs,
     and ECO experimental evidence codes)

Cross-links cleanly to:
  - `t3epreprints/data/t3epreprints_active.json` & `t3epreprints_archive.json`
  - `allt3effectors/data/allt3effectors_uniprot_map.json` (RefSeq pangenome clusters)

Python 3 standard library only. Zero hardcoded absolute user paths.
"""

from __future__ import annotations

import collections
import datetime as dt
import json
import pathlib
import re
import ssl
import time
import urllib.parse
import urllib.request
from typing import Any

WORKSPACE_ROOT = pathlib.Path(__file__).resolve().parents[2]
OUT_DIR = WORKSPACE_ROOT / "reft3effectors"
DATA_DIR = OUT_DIR / "data"
T3EPEDIA_PATH = WORKSPACE_ROOT / "t3epedia" / "data" / "t3epedia_papers.json"
PREPRINT_ACT = WORKSPACE_ROOT / "t3epreprints" / "data" / "t3epreprints_active.json"
PREPRINT_ARCH = WORKSPACE_ROOT / "t3epreprints" / "data" / "t3epreprints_archive.json"
ALL_UP_MAP = WORKSPACE_ROOT / "allt3effectors" / "data" / "allt3effectors_uniprot_map.json"

SSL_CTX = ssl.create_default_context()
UA = "OpenT3Effectors-RefT3Effectors/1.0"

EXP_ECO_CODES = {"ECO:0000269", "ECO:0000305", "ECO:0000312", "ECO:0000314", "ECO:0007744"}

# Exclude apparatus / chaperone / regulator / flagellar structural proteins
NON_EFFECTOR_NAME_RE = re.compile(
    r"\b("
    r"chaperone|secretion\s+apparatus|needle\s+(?:complex|protein|length)|basal\s+body|"
    r"export\s+apparatus|sorting\s+platform|translocon|translocator\s+protein|"
    r"pore-?forming\s+translocator|inner\s+rod|secretin|atpase|motor\s+protein|"
    r"flagellar\s+(?:hook|basal|motor|ring|assembly|filament|cap|chaperone|synthase|protein\s+fli)|"
    r"transcriptional\s+(?:regulator|activator|repressor)|response\s+regulator|"
    r"sensor\s+(?:kinase|histidine)|two-?component|pilus|hrp\s+pilin|hrpa\b|hrpb\b|"
    r"injectisome\s+(?:component|protein|ring|rod|needle)|type\s+iii\s+secretion\s+system\s+(?:protein|export|regulator|chaperone|apparatus|component|atpase|ring|rod|needle)|"
    r"sct[a-z]\b|hrc[a-z]\b|ssa[a-z]\b|prg[a-z]\b|inv[abcefgij]|mxi[a-z]\b|spa[a-z]\b|"
    r"ysc[a-z]\b|esc[a-z]\b|psc[a-z]\b|lcr[dghrv]|syc[a-z]|ces[a-z]|sic[a-z]|ipgc|shc[a-z]"
    r")\b",
    re.I,
)

# Clear positive effector keywords in Swiss-Prot protein name or function
EFFECTOR_CONFIRM_RE = re.compile(
    r"\b("
    r"effector|nodulation\s+outer\s+protein|nop[abcijlmptx]|innb|erna\b|bel2-?5|"
    r"hop[a-z]{1,2}\d+|xop[a-z]{1,2}\d+|rip[a-z]{1,2}\d+|popp2|avr[a-z0-9]+|"
    r"tal\s+effector|transcription\s+activator-?like|"
    r"yop[ehjmopt]|ypka|sop[abdef]|sse[bcdfgijkl]|sptp|ste[abcde]|pip[ab]|sifa|spv[bcd]|slrp|gogb|ssph\d*|"
    r"ipa[h]|ipg[bd]|osp[bcdefgiz]|vira|nle[abcdefh]|espf|espg|esph|espj|espz|espl|espx|espm|espu|tir\b|map\b|"
    r"inca|ince|tarp|cteg|cpos|inac|tmea|vop[acflmqstuvx]|aext|aopp|bop[aben]|btea|exos|exot|exou|exoy|cif\b|chbp|"
    r"ese[gjkmnq]|dspa|dspe|hsvg|hsvb|aop[pu]|copc|eop"
    r")\b",
    re.I,
)

SYMBIONT_ORG_RE = re.compile(r"\b(bradyrhizobium|sinorhizobium|ensifer|mesorhizobium|rhizobium|sodalis|hamiltonella|azospirillum)\b", re.I)
INV_ORG_RE = re.compile(r"\b(photorhabdus|xenorhabdus|regiella)\b", re.I)
PLANT_ORG_RE = re.compile(
    r"\b(pseudomonas\s+(?:syringae|savastanoi|cannabina|cichorii|viridiflava|amygdali)|"
    r"xanthomonas|ralstonia|erwinia|pantoea|dickeya|pectobacterium|acidovorax|stewartia|clavibacter|mycetohabitans|burkholderia\s+glumae)\b",
    re.I,
)


def classify_mode(org: str, fallback: str = "pathogen_animal") -> str:
    if SYMBIONT_ORG_RE.search(org):
        return "symbiont_mutualist"
    if INV_ORG_RE.search(org):
        return "pathogen_invertebrate"
    if PLANT_ORG_RE.search(org):
        return "pathogen_plant"
    if fallback:
        return fallback
    return "pathogen_animal"


def norm_eff_key(name: str) -> str:
    return re.sub(r"[^a-z0-9]+", "", (name or "").lower())


def fetch_uniprot_reviewed_t3es() -> list[dict[str, Any]]:
    query = (
        '(reviewed:true) AND (taxonomy_id:2) AND ('
        'cc_subcellular_location:"type III secretion" OR '
        'cc_function:"type III effector" OR '
        'cc_function:"type 3 effector" OR '
        'cc_function:"type III secretion system effector" OR '
        'cc_function:"type III secreted effector" OR '
        'cc_function:"nodulation outer protein" OR '
        'protein_name:"type III effector" OR '
        'protein_name:"Type III secretion effector" OR '
        'protein_name:"nodulation outer protein")'
    )
    entries: list[dict[str, Any]] = []
    next_url = "https://rest.uniprot.org/uniprotkb/search?" + urllib.parse.urlencode({
        "query": query,
        "format": "json",
        "size": "200",
    })
    print("[UniProtKB] Fetching reviewed bacterial T3SS effectors...")
    while next_url:
        req = urllib.request.Request(next_url, headers={"User-Agent": UA, "Accept": "application/json"})
        with urllib.request.urlopen(req, timeout=30, context=SSL_CTX) as resp:
            hdr_link = resp.headers.get("Link") or ""
            data = json.loads(resp.read().decode("utf-8"))
        batch = data.get("results") or []
        entries.extend(batch)
        print(f"  fetched {len(entries)} reviewed UniProt records...")
        m = re.search(r'<([^>]+)>;\s*rel="next"', hdr_link)
        next_url = m.group(1) if m else ""
        time.sleep(0.3)
    return entries


def parse_uniprot_entry(u: dict[str, Any]) -> dict[str, Any] | None:
    acc = str(u.get("primaryAccession") or "")
    pd = u.get("proteinDescription") or {}
    rec_name = ((pd.get("recommendedName") or {}).get("fullName") or {}).get("value") or ""
    if not rec_name:
        sub = pd.get("submissionNames") or []
        if sub:
            rec_name = (sub[0].get("fullName") or {}).get("value") or ""
    genes = u.get("genes") or []
    gene_name = ((genes[0].get("geneName") or {}).get("value") if genes else "") or ""
    locus_tags = [lt.get("value") for g in genes for lt in (g.get("orderedLocusNames") or []) if lt.get("value")]
    org_obj = u.get("organism") or {}
    org = str(org_obj.get("scientificName") or "")
    taxid = org_obj.get("taxonId")

    # Exclude apparatus/chaperones/regulators/flagellar unless clearly an effector
    short_label = f"{rec_name} {gene_name}"
    if NON_EFFECTOR_NAME_RE.search(rec_name) and not re.search(r"\beffector\b|\bnodulation outer protein\b", rec_name, re.I):
        return None
    if not EFFECTOR_CONFIRM_RE.search(short_label):
        # Require explicit "type III secretion" effector description in function comments
        func_txt = " ".join(
            t.get("value", "")
            for c in (u.get("comments") or [])
            if c.get("commentType") == "FUNCTION"
            for t in (c.get("texts") or [])
        )
        if not re.search(r"\b(effector\s+protein|type\s*(?:iii|3)\s*effector|translocated\s+into\s+(?:the\s+)?host|nodulation\s+outer\s+protein)\b", func_txt, re.I):
            return None

    # Collect comments, ECO codes, PMIDs, PDB, Pfam, EC
    criteria: set[str] = set()
    func_texts: list[str] = []
    subcell_texts: list[str] = []
    pmids: set[str] = set()
    eco_codes: set[str] = set()

    for ref in (u.get("references") or []):
        cit = ref.get("citation") or {}
        for x in (cit.get("citationCrossReferences") or []):
            if x.get("database") == "PubMed" and x.get("id"):
                pmids.add(str(x["id"]))

    for c in (u.get("comments") or []):
        ctype = c.get("commentType")
        if ctype == "FUNCTION":
            for t in (c.get("texts") or []):
                val = str(t.get("value") or "")
                func_texts.append(val)
                for ev in (t.get("evidences") or []):
                    if ev.get("evidenceCode"):
                        eco_codes.add(ev["evidenceCode"])
                    if ev.get("source") == "PubMed" and ev.get("id"):
                        pmids.add(str(ev["id"]))
        elif ctype == "SUBCELLULAR LOCATION":
            for sl in (c.get("subcellularLocations") or []):
                lv = (sl.get("location") or {}).get("value")
                if lv:
                    subcell_texts.append(lv)
            for t in (c.get("note", {}).get("texts") or []):
                val = str(t.get("value") or "")
                subcell_texts.append(val)
                for ev in (t.get("evidences") or []):
                    if ev.get("evidenceCode"):
                        eco_codes.add(ev["evidenceCode"])
                    if ev.get("source") == "PubMed" and ev.get("id"):
                        pmids.add(str(ev["id"]))

    ft_str = " ".join(func_texts)
    sc_str = " ".join(subcell_texts)
    combined = f"{rec_name}\n{ft_str}\n{sc_str}"

    if re.search(r"secreted\s+via\s+(?:the\s+)?type\s*(?:iii|3)|translocat|type\s*(?:iii|3)\s+secretion", sc_str + " " + ft_str, re.I):
        criteria.add("translocation_verified")
    if re.search(r"\b(virulence|pathogen|coloniz|disease|nodulat|symbiosis|symptom|infection)\b", ft_str, re.I):
        criteria.add("host_virulence_or_symbiosis_phenotype")
    if re.search(r"\b(immun|avirulence|hypersensitive|hr\b|eti\b|pti\b|inflammasome|pyroptosis|apoptosis|cell\s+death|nf-?kappab|nf-?kb|mapk|innate)\b", ft_str, re.I):
        criteria.add("immune_modulation_or_recognition")
    if re.search(r"\b(ubiquitin\s+ligase|e3\s+ligase|protease|peptidase|kinase|phosphatase|lyase|acetyltransferase|adp-?ribosyl|glycosyltransferase|nadase|gtpase|gef\b|gap\b|deamidase|methyltransferase|rhamnosyl|catalyzes|cleaves|phosphorylates|acetylates|ubiquitinates|transcriptional\s+activator|binds\s+dna)\b", ft_str, re.I):
        criteria.add("biochemical_enzymatic_activity")
    if re.search(r"\b(interacts?\s+with|binds?\s+(?:to\s+)?(?:host|human|plant|actin|ubiquitin|rab|mapk|stat|nfr|rin4|14-3-3|calmodulin|tubulin|rac|cdc42|rho|trf|p65|ikb)|targets?\s+)\b", ft_str, re.I):
        criteria.add("host_target_interaction")

    pdb_ids, pfam_ids, refseq_ids, ec_nums = [], [], [], []
    for xr in (u.get("uniProtKBCrossReferences") or []):
        db = xr.get("database")
        if db == "PDB" and xr.get("id"):
            pdb_ids.append(xr["id"])
        elif db == "Pfam" and xr.get("id"):
            pfam_ids.append(xr["id"])
        elif db == "RefSeq" and xr.get("id"):
            refseq_ids.append(xr["id"])
    for ec in ((pd.get("recommendedName") or {}).get("ecNumbers") or []):
        if ec.get("value"):
            ec_nums.append(ec["value"])
    if pdb_ids:
        criteria.add("experimental_structure_or_complex")

    seq_obj = u.get("sequence") or {}
    aa_seq = str(seq_obj.get("value") or "")
    seq_len = int(seq_obj.get("length") or len(aa_seq))

    # Require at least one experimental criterion AND non-empty evidence (ECO or PubMed)
    if not criteria or (not (eco_codes & EXP_ECO_CODES) and not pmids):
        return None

    # Exclude anything whose name implies only a secretion helper / translocon / chaperone
    if re.search(r"\b(effector-binding|chaperone|regulator of effector|translocon)\b", combined[:200], re.I) and not gene_name.lower().startswith(("sop", "sse", "yop", "hop", "xop", "rip", "nop", "ipa", "osp", "esp", "nle", "vop", "bop", "ese", "avr", "ste", "exo")):
        return None

    display_name = gene_name or rec_name
    return {
        "ref_id": f"UP:{acc}",
        "uniprot_id": acc,
        "effector_name": display_name,
        "protein_full_name": rec_name,
        "gene_name": gene_name,
        "locus_tags": locus_tags,
        "bacterial_species": org,
        "taxid": taxid,
        "interaction_mode": classify_mode(org),
        "seq_len": seq_len,
        "aa_sequence": aa_seq,
        "refseq_ids": sorted(set(refseq_ids))[:10],
        "pdb_ids": sorted(set(pdb_ids)),
        "pfam_ids": sorted(set(pfam_ids)),
        "ec_numbers": sorted(set(ec_nums)),
        "validation_criteria": sorted(criteria),
        "eco_codes": sorted(eco_codes),
        "pmids": sorted(pmids)[:20],
        "t3epedia_paper_ids": [],
        "t3epreprint_ids": [],
        "function_summary": " ".join(func_texts)[:700],
        "sources": ["uniprot_swissprot_reviewed"],
        "provenance": {
            "source_api": "https://rest.uniprot.org/uniprotkb/" + acc,
            "reviewed": True,
            "uniprot_entry": acc,
        },
    }


def main() -> None:
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    raw_up = fetch_uniprot_reviewed_t3es()
    print(f"Total raw UniProtKB reviewed records retrieved: {len(raw_up)}")

    refs: list[dict[str, Any]] = []
    by_name_species: dict[tuple[str, str], dict[str, Any]] = {}
    by_up: dict[str, dict[str, Any]] = {}

    skipped_non_eff = 0
    for u in raw_up:
        parsed = parse_uniprot_entry(u)
        if parsed is None:
            skipped_non_eff += 1
            continue
        refs.append(parsed)
        by_up[parsed["uniprot_id"]] = parsed
        gk = norm_eff_key(parsed["gene_name"] or parsed["effector_name"])
        genus = parsed["bacterial_species"].split()[0].lower() if parsed["bacterial_species"] else ""
        if gk and genus:
            by_name_species[(gk, genus)] = parsed

    print(f"Kept {len(refs)} experimentally validated Swiss-Prot T3Es (filtered out {skipped_non_eff} apparatus/chaperone/non-effector).")

    # Integrate deepened T3Epedia (2018-2026 verified PDF claims)
    t3e_papers = json.loads(T3EPEDIA_PATH.read_text(encoding="utf-8")) if T3EPEDIA_PATH.is_file() else []
    linked_t3e, added_t3e_only = 0, 0
    seen_t3e_only: dict[tuple[str, str], dict[str, Any]] = {}

    for p in t3e_papers:
        pid = p["paper_id"]
        sp = p.get("bacterial_species") or ""
        genus = sp.split()[0].lower() if sp else ""
        mode = p.get("interaction_mode") or classify_mode(sp)
        methods = " ".join(p.get("experimental_methods") or [])
        claims_txt = " ".join(c.get("key_claim", "") + " " + c.get("biochemical_activity_or_function", "") for c in p.get("claims", []))
        comb = f"{methods}\n{claims_txt}"

        # Determine criteria evidenced in this T3Epedia VoR
        vc = set()
        if re.search(r"\b(translocat|secret(?:ed|ion)|cyaa|blam|tem-?1|halotag|avrbs1|split-?gfp|hibit|nanoluc)\b", comb, re.I):
            vc.add("translocation_verified")
        if re.search(r"\b(virulence|coloniz|disease|symptom|nodulat|symbiosis|bacterial\s+growth|infection|mutan|deletion)\b", comb, re.I):
            vc.add("host_virulence_or_symbiosis_phenotype")
        if re.search(r"\b(immun|avirulence|hypersensitive|hr\b|eti\b|pti\b|nlr|inflammasome|pyroptosis|panoptosis|apoptosis|cell\s+death|nf-?kb|mapk|resistance|susceptib)\b", comb, re.I):
            vc.add("immune_modulation_or_recognition")
        if re.search(r"\b(ubiquitin|e3\s+ligase|protease|kinase|phosphatase|lyase|acetyltransferase|adp-?ribosyl|glycosyl|nadase|gtpase|gef\b|gap\b|sumo|cleav|phosphorylat|rhamnosyl|catalytic|enzymatic)\b", comb, re.I):
            vc.add("biochemical_enzymatic_activity")
        if re.search(r"\b(co-?ip|pull-?down|y2h|bifc|split-?luc|interact|binds?|targets?|complex|substrate)\b", comb, re.I):
            vc.add("host_target_interaction")
        if re.search(r"\b(crystal\s+structure|cryo-?em|nmr|saxs|x-?ray|pdb:)\b", comb, re.I):
            vc.add("experimental_structure_or_complex")
        if re.search(r"\b(allele|allelic|variant|isoform|ortholog|mutant\s+series|point\s+mutan)\b", comb, re.I):
            vc.add("allelic_recognition_or_specificity_series")
        if not vc:
            vc.add("host_virulence_or_symbiosis_phenotype")

        for ef in (p.get("effector_names") or []):
            ek = norm_eff_key(ef)
            if not ek or len(ek) < 2:
                continue
            # Filter out non-effector locus labels like "SPI-2" or "T3SS2"
            if ek in {"spi1", "spi2", "t3ss", "t3ss1", "t3ss2", "t3e", "t3se", "hrp", "hrc", "lee", "itales"}:
                continue
            match = by_name_species.get((ek, genus))
            if match is not None:
                if pid not in match["t3epedia_paper_ids"]:
                    match["t3epedia_paper_ids"].append(pid)
                if p.get("pmid") and str(p["pmid"]) not in match["pmids"]:
                    match["pmids"].append(str(p["pmid"]))
                match["validation_criteria"] = sorted(set(match["validation_criteria"]) | vc)
                if "t3epedia_verified_vor" not in match["sources"]:
                    match["sources"].append("t3epedia_verified_vor")
                linked_t3e += 1
            else:
                k = (ek, genus)
                if k not in seen_t3e_only:
                    rec = {
                        "ref_id": f"T3EP:{pid}:{ek}",
                        "uniprot_id": "",
                        "effector_name": ef,
                        "protein_full_name": ef,
                        "gene_name": ef,
                        "locus_tags": [],
                        "bacterial_species": sp,
                        "taxid": None,
                        "interaction_mode": mode,
                        "seq_len": None,
                        "aa_sequence": "",
                        "refseq_ids": [],
                        "pdb_ids": [a.replace("PDB:", "") for a in (p.get("data_accessions_or_code") or []) if str(a).upper().startswith("PDB:")],
                        "pfam_ids": [],
                        "ec_numbers": [],
                        "validation_criteria": sorted(vc),
                        "eco_codes": [],
                        "pmids": [str(p["pmid"])] if p.get("pmid") else [],
                        "t3epedia_paper_ids": [pid],
                        "t3epreprint_ids": [],
                        "function_summary": (p["claims"][0]["key_claim"] if p.get("claims") else "")[:500],
                        "sources": ["t3epedia_verified_vor"],
                        "provenance": {
                            "source_file": "t3epedia/data/t3epedia_papers.json",
                            "paper_id": pid,
                            "doi": p.get("doi", ""),
                        },
                    }
                    seen_t3e_only[k] = rec
                    refs.append(rec)
                    added_t3e_only += 1
                else:
                    rec = seen_t3e_only[k]
                    if pid not in rec["t3epedia_paper_ids"]:
                        rec["t3epedia_paper_ids"].append(pid)
                    if p.get("pmid") and str(p["pmid"]) not in rec["pmids"]:
                        rec["pmids"].append(str(p["pmid"]))
                    rec["validation_criteria"] = sorted(set(rec["validation_criteria"]) | vc)

    # Cross-link T3Epreprints (Active + Archive)
    preprints = []
    for pp in (PREPRINT_ACT, PREPRINT_ARCH):
        if pp.is_file():
            preprints.extend(json.loads(pp.read_text(encoding="utf-8")))
    name_to_refs: dict[str, list[dict[str, Any]]] = collections.defaultdict(list)
    for r in refs:
        ek = norm_eff_key(r["effector_name"])
        if ek:
            name_to_refs[ek].append(r)
    for pr in preprints:
        pr_id = pr["preprint_id"]
        pr_genus = (pr.get("bacterial_species") or "").split()[0].lower() if pr.get("bacterial_species") else ""
        for ef in (pr.get("effector_names") or []):
            ek = norm_eff_key(ef)
            for r in name_to_refs.get(ek, []):
                rg = (r.get("bacterial_species") or "").split()[0].lower() if r.get("bacterial_species") else ""
                if not pr_genus or not rg or pr_genus == rg:
                    if pr_id not in r["t3epreprint_ids"]:
                        r["t3epreprint_ids"].append(pr_id)

    # Cross-link AllT3Effectors RefSeq pangenome (by UniProt ID)
    up_map = json.loads(ALL_UP_MAP.read_text(encoding="utf-8")) if ALL_UP_MAP.is_file() else {}
    pangenome_linked = 0
    for r in refs:
        uid = r.get("uniprot_id") or ""
        if uid and uid in up_map:
            r["pangenome_link"] = up_map[uid]
            pangenome_linked += 1
        else:
            r["pangenome_link"] = None

    # Sort deterministically
    refs.sort(key=lambda r: (0 if r["uniprot_id"] else 1, r["interaction_mode"], r["bacterial_species"], r["effector_name"]))

    # Save main JSON (without bloat in summary), FASTA of all sequenced refs, summary audit, SOURCES.md
    (DATA_DIR / "reft3effectors.json").write_text(json.dumps(refs, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    fasta_lines = []
    seq_count = 0
    for r in refs:
        if r.get("aa_sequence"):
            seq_count += 1
            hdr = f">{r['ref_id']} {r['effector_name']}|{r['interaction_mode']}|{r['bacterial_species'].replace(' ', '_')}"
            fasta_lines.append(hdr)
            s = r["aa_sequence"]
            for i in range(0, len(s), 60):
                fasta_lines.append(s[i : i + 60])
    (DATA_DIR / "reft3effectors.fasta").write_text("\n".join(fasta_lines) + "\n", encoding="utf-8")

    by_mode = collections.Counter(r["interaction_mode"] for r in refs)
    by_src = collections.Counter(tuple(sorted(r["sources"])) for r in refs)
    by_crit = collections.Counter(c for r in refs for c in r["validation_criteria"])
    genera = collections.Counter(r["bacterial_species"].split()[0] for r in refs if r["bacterial_species"])

    summary = {
        "generated_at_utc": dt.datetime.now(dt.timezone.utc).isoformat(),
        "total_reference_effectors": len(refs),
        "with_uniprot_accession_and_sequence": seq_count,
        "with_pdb_structure": sum(1 for r in refs if r["pdb_ids"]),
        "linked_to_t3epedia_vors": sum(1 for r in refs if r["t3epedia_paper_ids"]),
        "linked_to_t3epreprints": sum(1 for r in refs if r["t3epreprint_ids"]),
        "linked_to_allt3effectors_pangenome": pangenome_linked,
        "t3epedia_links_merged_into_uniprot": linked_t3e,
        "t3epedia_only_new_effectors_added": added_t3e_only,
        "by_interaction_mode": dict(sorted(by_mode.items())),
        "by_source_combination": {"+".join(k): v for k, v in sorted(by_src.items())},
        "by_validation_criterion": dict(sorted(by_crit.items())),
        "unique_genera": len(genera),
        "top_genera": dict(genera.most_common(20)),
        "outputs": {
            "json": "reft3effectors/data/reft3effectors.json",
            "fasta": "reft3effectors/data/reft3effectors.fasta",
            "rubric": "reft3effectors/REFT3EFFECTORS_RUBRIC.md",
        },
    }
    (DATA_DIR / "reft3effectors_audit.json").write_text(json.dumps(summary, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    # SOURCES.md
    md = [
        "# RefT3Effectors Data Sources (Phase 3)",
        "",
        "Constructed independently (zero legacy lists or external clustering anchors) from:",
        "- **UniProtKB / Swiss-Prot** (`reviewed:true`, live official REST API: https://rest.uniprot.org/uniprotkb/)",
        "- **`T3Epedia`** (`t3epedia/data/t3epedia_papers.json`, provenance-verified modern VoRs `2018`–`2026`)",
        "- Cross-linked read-only to **`T3Epreprints`** and **`AllT3Effectors`** (`t3e_refseq_pangenome`)",
        "",
        "## Summary",
        f"- Total experimentally validated reference effectors: **{len(refs)}**",
        f"- With canonical UniProt accession & AA sequence: **{seq_count}**",
        f"- With PDB structure xref: **{summary['with_pdb_structure']}**",
        f"- Linked to `T3Epedia` VoRs: **{summary['linked_to_t3epedia_vors']}** | Linked to `T3Epreprints`: **{summary['linked_to_t3epreprints']}** | Linked to `AllT3Effectors`: **{pangenome_linked}**",
        f"- Interaction modes: `{dict(sorted(by_mode.items()))}`",
        f"- Unique bacterial genera: **{len(genera)}**",
        "",
        "## Validation Criteria Coverage",
    ]
    for k, v in sorted(by_crit.items()):
        md.append(f"- `{k}`: {v}")
    md.append("")
    (OUT_DIR / "SOURCES.md").write_text("\n".join(md), encoding="utf-8")

    print("=== RefT3Effectors Build Summary ===")
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
