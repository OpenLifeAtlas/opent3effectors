# T3Epedia Curation Instructions (Deep Contribution-Based Corpus)

Operate strictly inside the `OpenT3Effectors/` workspace root (all paths in JSON outputs must remain relative to `OpenT3Effectors/`, e.g., `t3epedia/downloads/<paper_id>/main.pdf`). Never reference, import, or copy anything from outside this workspace root. Never reference legacy clustering frameworks or prior local exercises.

## Scope & Domain Rules
- **Pan-T3SS Zero-Bias Scope:** Bacterial Type III secretion system (T3SS) effectors across ALL biological contexts are equally in scope: animal/human pathogens, plant pathogens, invertebrate/insect/marine/environmental pathogens, commensals, and mutualists/symbionts (including rhizobial Nops / InnB, *Sodalis*, *Photorhabdus*, *Hamiltonella*, etc.).
- **Exclude:** Preprints, reviews/commentaries/perspectives/corrections, non-T3SS secretion systems (T1SS/T2SS/T4SS/T5SS/T6SS/T7SS/T9SS, OMVs alone), Gram-positive toxins, eukaryotic effectors, flagellar assembly proteins lacking non-flagellar effector translocation, pure basal-body/needle mechanics without effector biology, and pure in-silico unvalidated lists.
- **Contribution-Based All-Era VoR Literature (NO Year Quotas!):** Every assigned paper is a peer-reviewed Version of Record from **any publication year (`1985–2026`)**, selected strictly for its scientific contribution (foundational first-description of an effector, canonical NLR/ETI trail, structural/mechanistic paradigm, symbiosis/invertebrate breadth, or modern breakthrough). Preserve `contribution_role` and `swissprot_first_desc_effectors` when supplied in the assignment.

## Per-Paper End-to-End Workflow (Execute Sequentially, One Paper at a Time)
1. **Verify Full-Text Download:**
   - Check `t3epedia/downloads/<paper_id>/` (bulk-downloaded ahead of time, or download via `paper-download` `get_papers.py` if missing).
   - **Always read `t3epedia/downloads/<paper_id>/logs.json`**, NEVER the shared `t3epedia/downloads/logs.json`.
   - Confirm any `.pdf` starts with the `%PDF-` magic header. Zero shadow libraries, zero paywall/CAPTCHA bypass.
   - If no valid PDF/full-text XML is legally available, write `[]` to `t3epedia/curation_outputs/<paper_id>.json` and record the reason in `t3epedia/curation_outputs/<paper_id>.status.json`, then move on.
2. **Decompose Synchronously via `paper-processing`:**
   ```bash
   uv run ~/.gemini/config/plugins/dataset-curator/skills/paper-processing/scripts/process_paper.py \
     --paper_dir t3epedia/downloads/<paper_id> \
     --output_dir t3epedia/downloads/<paper_id>/processed
   ```
   - Run **synchronously in the foreground** (no `&`, `nohup`, or backgrounding).
   - **Never open raw `.pdf` files with `read_file`.** Always read `t3epedia/downloads/<paper_id>/processed/paper_manifest.json`, `<pdf_basename>.txt` (in full chunks — do NOT rely solely on grep), and `<pdf_basename>_page<N>.png` or `_img<M>.png` when visual/table layout matters.
3. **Full-Text Scope Verification:**
   - Confirm from the full text that this is a primary peer-reviewed experimental (or rigorously quantitatively benchmarked resource/method) study directly investigating one or more bacterial T3SS effectors. If it fails scope (e.g., turns out to be a review, T6SS/T4SS paper, flagellar-only, or pure genome announcement), write `[]` to `t3epedia/curation_outputs/<paper_id>.json` and log the reason in `<paper_id>.status.json`.
4. **Extract 3–5 Atomic `primary_experimental` Claims:**
   - **STRICTLY Results, Figures, and Tables ONLY.** Zero Introduction background claims, zero Discussion speculation, zero citations of prior papers framed as findings of this paper!
   - **Strict Zero-Mock Policy:** Never invent numbers, strains, targets, accessions, or quotes. Every `target_text` MUST be an exact, verbatim substring copy-pasted from `<pdf_basename>.txt` (matching punctuation/spelling on the specified `page_number`).
   - Keep these four metadata axes **strictly separate** in every record:
     - `bacterial_species`: exact species + serovar/pathovar/strain (e.g. `"Salmonella enterica serovar Typhimurium strain SL1344"`)
     - `interaction_mode`: exact enum — one of:
       - `"pathogen_animal"`
       - `"pathogen_plant"`
       - `"pathogen_invertebrate"`
       - `"symbiont_mutualist"`
       - `"commensal_environmental"`
       - `"multi_kingdom_or_general"`
     - `native_hosts`: list of natural/co-evolved host organism(s) (e.g. `["Homo sapiens", "Mus musculus"]` or `["Glycine max"]` or `["Arabidopsis thaliana", "Solanum lycopersicum"]`)
     - `assay_systems`: list distinguishing experimental systems ACTUALLY USED (e.g. `["in_vitro biochemical assay", "HEK293T cell transfection", "Nicotiana benthamiana transient expression", "native host infection"]`)
   - For **`provenance`**, include:
     - Top-level defaults: `id`, `paper_id`, `file_path` (relative: `t3epedia/downloads/<paper_id>/<filename>`), `source_type` (`"pdf_text"` | `"pdf_table"` | `"xml_text"` | `"supplement_table"`), `type` (`"text"`), `page_number` (1-indexed integer for PDFs), `target_text` (exact verbatim substring from Results/table).
     - `license`, `oa_status`, `download_source` are populated automatically by `verify_provenance.py` from `t3epedia/downloads/<paper_id>/logs.json` (do not invent them!).
     - **`provenance.fields`**: MUST explicitly populate verified verbatim `target_text` + `page_number` (plus `"normalized"` whenever normalized) for at least:
       - `key_claim`
       - `effector_names`
       - `bacterial_species`
       - `quantitative_or_control_evidence`
       - (and `host_targets_or_substrates` or `biochemical_activity_or_function` when non-empty).
     - Keep each `target_text` concise (one clean sentence or exact phrase of ~5–30 words that appears verbatim on that exact single PDF page without crossing page breaks or column hyphenation glitches — verify before writing!).
5. **Run Deterministic Provenance Verification (`verify_provenance.py`):**
   Write candidates to `t3epedia/curation_outputs/<paper_id>.raw.json` (JSON list of 3–5 records), then run:
   ```bash
   uv run ~/.gemini/config/plugins/dataset-curator/skills/dataset-curator/scripts/verify_provenance.py \
     --input-json t3epedia/curation_outputs/<paper_id>.raw.json \
     --output-json t3epedia/curation_outputs/<paper_id>.json \
     --paper-directory t3epedia/downloads/<paper_id> \
     --download-logs t3epedia/downloads/<paper_id>/logs.json
   ```
   - Inspect `t3epedia/curation_outputs/<paper_id>.json.verification_report.json`.
   - **Hard Gate:** You MUST achieve `rejected_records == 0`, `3 <= verified_records <= 5`, zero ungrounded fields (`ungrounded_field_counts == {}`), and every PDF field in `provenance.fields` having a non-null `[0, 1]` `box` (`missing_box_fields == 0`).
   - If any record fails verification, inspect the exact reason in the report, fix the verbatim `target_text` or `page_number` from `<pdf_basename>.txt` (never fabricate quotes!), and re-run `verify_provenance.py` until `rejected_records == 0`.
   - After verification succeeds, normalize any absolute workspace-root prefix in `file_path` back to a relative path starting with `t3epedia/downloads/...` (and verify no `absolute-home-path/` strings remain in `<paper_id>.json`!).
6. **Clean Completion Signal:**
   - Also write `t3epedia/curation_outputs/<paper_id>.status.json` summarizing `paper_id`, `status` (`"curated"` | `"excluded_fulltext"` | `"unavailable_fulltext"`), `verified_records`, `rejected_records`, `interaction_mode`, `notes`.
   - Never dump full JSON records in chat/board messages. Post a concise one-line status per paper (e.g., `"Curated 4 verified claims for PMC1234567 (rejected=0, mode=pathogen_plant)"`).

## Exact JSON Record Schema (`t3epedia/curation_outputs/<paper_id>.raw.json`)
```json
[
  {
    "claim_id": "<paper_id>-C1",
    "paper_id": "<paper_id>",
    "claim_type": "primary_experimental",
    "contribution_role": "first_description_effector",
    "doi": "10.xxxx/...",
    "pmid": "12345678",
    "pmcid": "PMC1234567",
    "title": "...",
    "authors": ["First Last", "..."],
    "journal": "...",
    "pub_date": "2023-06-15",
    "pub_year": 2023,
    "effector_names": ["EffectorX"],
    "bacterial_species": "Genus species pathovar/serovar strain",
    "interaction_mode": "pathogen_animal",
    "native_hosts": ["Natural Host"],
    "assay_systems": ["in_vitro assay", "native host model"],
    "host_targets_or_substrates": ["TargetA"],
    "biochemical_activity_or_function": "Concise functional description",
    "experimental_methods": ["cryo-EM", "mutagenesis", "co-IP"],
    "key_claim": "Single atomic factual claim established directly in Results/figures/tables.",
    "quantitative_or_control_evidence": "Exact reported values, fold-changes, KD, p-values, sample sizes, or mutant controls.",
    "section_locator": "Results, Figure 2A-C, page 4",
    "data_accessions_or_code": ["PDB:XXXX"],
    "provenance": {
      "id": "prov-1",
      "paper_id": "<paper_id>",
      "file_path": "t3epedia/downloads/<paper_id>/main.pdf",
      "source_type": "pdf_text",
      "type": "text",
      "page_number": 4,
      "target_text": "Exact verbatim quote from Results on page 4.",
      "fields": {
        "key_claim": {
          "target_text": "Exact verbatim quote on page 4.",
          "page_number": 4
        },
        "effector_names": {
          "target_text": "EffectorX",
          "normalized": ["EffectorX"],
          "page_number": 4
        },
        "bacterial_species": {
          "target_text": "exact verbatim strain/species phrase",
          "normalized": "Genus species pathovar/serovar strain",
          "page_number": 2
        },
        "quantitative_or_control_evidence": {
          "target_text": "exact verbatim number/control phrase",
          "page_number": 4
        }
      }
    }
  }
]
```
