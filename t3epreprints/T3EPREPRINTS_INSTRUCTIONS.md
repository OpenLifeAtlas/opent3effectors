# T3Epreprints Curation & Non-Punitive Review Instructions (Phase 2B)

Before processing any preprint, read **all three** shared documents:
1. `t3epreprints/T3EPREPRINTS_INSTRUCTIONS.md` (this file)
2. `t3epreprints/RANKING_RUBRIC.md`
3. `t3epedia/data/t3epedia_reference_summary.txt`

Operate strictly inside the `OpenT3Effectors/` workspace root. Use relative paths from `OpenT3Effectors/` in all outputs (`t3epreprints/downloads/<preprint_id>/...`). Never touch files outside `OpenT3Effectors/`. Never reference legacy clustering frameworks.

## Per-Preprint End-to-End Workflow (Execute Sequentially, One Preprint at a Time)

1. **Legal Full-Text Retrieval & Magic-Header Check:**
   - Check `t3epreprints/downloads/<preprint_id>/` (and read `t3epreprints/downloads/<preprint_id>/logs.json`, NEVER the shared `t3epreprints/downloads/logs.json`).
   - Verify any `.pdf` starts with `%PDF-`. Zero shadow libraries, zero paywall/CAPTCHA bypass.
   - If unreachable or fake-PDF/HTML after legal attempts, record `status: "E7_UNAVAILABLE_FULLTEXT"` in `t3epreprints/curation_outputs/<preprint_id>.status.json`, write `[]` to `t3epreprints/curation_outputs/<preprint_id>.json`, do NOT write a review file, and move on.

2. **Synchronous Decomposition via `paper-processing`:**
   ```bash
   uv run ~/.gemini/config/plugins/dataset-curator/skills/paper-processing/scripts/process_paper.py \
     --paper_dir t3epreprints/downloads/<preprint_id> \
     --output_dir t3epreprints/downloads/<preprint_id>/processed
   ```
   - Execute **synchronously in the foreground**.
   - **Never open raw `.pdf` files with `read_file`.** Read `paper_manifest.json`, `<pdf_basename>.txt` (full chunks — do NOT rely solely on grep), and page/figure PNGs when helpful.

3. **Full-Text `E2`–`E7` Scope Verification (BEFORE Extracting Claims):**
   - `E2_OUT_OF_DATE_WINDOW`: authoritative `v1` posted date outside `2024-01-01`..`2026-12-30` (even if revised later).
   - `E3_NON_T3SS_OR_FALSE_ACRONYM`: eukaryotic pathogens, viruses, T1SS/T2SS/T4SS/T5SS/T6SS/T7SS/T9SS effectors, flagellar-only proteins without non-flagellar effector function, clinical antibiotic trials, or false acronyms (thyroid hormone T3, T3 phage, T3 MRI).
   - `E4_NON_EFFECTOR_BACTERIAL_BIOLOGY`: general bacterial epidemiology, AMR, vaccines, diagnostics, 16S microbiome, host GWAS, or injectisome basal-body assembly WITHOUT direct experimental focus on at least one Type III effector. (**Symbiotic/mutualist T3Es such as rhizobial Nops / InnB ARE IN SCOPE — do NOT exclude them under E4!**)
   - `E5_PURE_IN_SILICO_OR_DESCRIPTIVE`: pure genome assembly, annotation, unvalidated effector-list prediction, phylogeny, or descriptive transcriptomics without wet-lab experimental validation or rigorous quantitative benchmark validation. (**ML/structural tools WITH experimental validation or rigorous quantitative benchmarking DO qualify as `Resource / Methodological`!**)
   - `E6_REVIEW_OR_ABSTRACT_ONLY`: review, perspective, commentary, protocol-only, or abstract-only document.
   - `E7_UNAVAILABLE_FULLTEXT`: unreadable/corrupted/missing full text.
   - If excluded under `E2`–`E7`, write `[]` to `t3epreprints/curation_outputs/<preprint_id>.json`, record `status` = exact code (`E2_...`..`E7_...`) and concise `reason` in `t3epreprints/curation_outputs/<preprint_id>.status.json`, do NOT write a review file, and move on!

4. **Extract 3–5 Atomic `primary_experimental` Claims + `claim_qualitative_inputs`:**
   - **Results, Figures, and Tables ONLY** (zero Intro background, zero Discussion speculation!).
   - Keep `bacterial_species` (with strain/pathovar/serovar), `interaction_mode` (`pathogen_animal` | `pathogen_plant` | `pathogen_invertebrate` | `symbiont_mutualist` | `commensal_environmental` | `multi_kingdom_or_general`), `native_hosts`, and `assay_systems` **strictly separate**.
   - Include `claim_qualitative_inputs` on each claim:
     ```json
     "claim_qualitative_inputs": {
       "evidence_rigor": "high|moderate|focused",
       "novelty_vs_t3epedia": "first_in_class|major_extension|incremental_or_confirmatory",
       "t3epedia_connection": "new_effector_or_mechanism|bridges_existing_themes|extends_existing_effector",
       "utility_scope": "broad_cross_system|field_relevant_framework|taxon_specific",
       "rationale": "Factual, non-punitive rationale grounded in the assays and T3Epedia baseline."
     }
     ```
   - Populate `provenance` and `provenance.fields` (`key_claim`, `effector_names`, `bacterial_species`, `quantitative_or_control_evidence`, etc.) with exact verbatim substrings from `<pdf_basename>.txt` and run:
     ```bash
     uv run ~/.gemini/config/plugins/dataset-curator/skills/dataset-curator/scripts/verify_provenance.py \
       --input-json t3epreprints/curation_outputs/<preprint_id>.raw.json \
       --output-json t3epreprints/curation_outputs/<preprint_id>.json \
       --paper-directory t3epreprints/downloads/<preprint_id> \
       --download-logs t3epreprints/downloads/<preprint_id>/logs.json
     ```
   - **Hard Gate:** `rejected_records == 0`, `ungrounded_field_counts == {}`, `missing_box_fields == 0` (for PDFs), `3 <= verified_records <= 5`. Fix any quote mismatches and re-run until clean.
   - Normalize any absolute `absolute-home-path` path prefix back to `t3epreprints/downloads/...`!

5. **Write Strictly Non-Punitive Objective Quality Review (`t3epreprints/reviews/<preprint_id>.review.json`):**
   ```json
   {
     "preprint_id": "<preprint_id>",
     "doi": "10.xxxx/...",
     "title": "...",
     "server": "biorxiv|medrxiv|research_square|preprints_org|arxiv|ssrn|other",
     "v1_date": "YYYY-MM-DD",
     "bacterial_species": "Genus species pathovar/serovar strain",
     "interaction_mode": "pathogen_animal|pathogen_plant|pathogen_invertebrate|symbiont_mutualist|commensal_environmental|multi_kingdom_or_general",
     "native_hosts": ["..."],
     "assay_systems": ["..."],
     "effector_names": ["..."],
     "experimental_outputs_summary": "2-4 factual sentences describing strictly what this preprint reports and accomplished.",
     "strengths": [
       "Concrete bullet citing specific assay, figure, dataset, or control present.",
       "Second concrete bullet."
     ],
     "scope_and_context": "Neutral framing situating the findings relative to the T3Epedia baseline without criticizing omissions.",
     "quality_tier": "Rigorous Multi-Modal|Strong Experimental|Focused / Mechanistic|Resource / Methodological|Preliminary / Exploratory",
     "badges": {
       "native_host_tested": false,
       "structural_data": false,
       "open_data_or_code": false,
       "data_and_resources_note": "Exact accessions/URLs present, or neutral statement describing data availability reported in the preprint."
     },
     "preprint_qualitative_inputs": {
       "evidence_rigor": "high|moderate|focused",
       "novelty_vs_t3epedia": "first_in_class|major_extension|incremental_or_confirmatory",
       "t3epedia_connection": "new_effector_or_mechanism|bridges_existing_themes|extends_existing_effector",
       "utility_scope": "broad_cross_system|field_relevant_framework|taxon_specific",
       "rationale": "Neutral, non-punitive synthesis of the four qualitative axes referencing T3Epedia baseline."
     }
   }
   ```
   - **Double-check ZERO banned punitive phrases** (`lacks`, `did not test`, `does not test`, `not tested`, `no in vivo`, `no structural`, `no control`, `no validation`, `missing`, `failed to`, `fails to show`, `should have`, `would benefit from`, `needs to`, `weakness`, `limitation`, `caveat`, `incomplete`, `insufficient`, `unvalidated`, `only tested in`, `remains to be`), **ZERO journal names/prestige/impact factors**, and **ZERO numeric 1–5 score keys**!
   - **Double-check badge determinism:**
     - `native_host_tested = true` ONLY for natural/co-evolved host or physiological infection/symbiosis model (NOT *N. benthamiana* alone, HEK293T/HeLa alone, or yeast alone!).
     - `structural_data = true` ONLY for original X-ray/cryo-EM/NMR/SAXS or dedicated AF2/AF3/ESMFold/Foldseek structural analysis.
     - `open_data_or_code = true` ONLY with explicit PDB/EMDB/GEO/SRA/BioProject/PRIDE/GitHub/Zenodo/Figshare/Dryad/OSF accession ID or URL.

6. **Completion Signal:**
   - Write `t3epreprints/curation_outputs/<preprint_id>.status.json` (`preprint_id`, `status`: `"curated"` or `"E2_..."`..`"E7_..."`, `verified_records`, `rejected_records`, `interaction_mode`, `quality_tier`, `notes`).
   - Post only a concise one-line status per preprint.
