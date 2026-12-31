# T3Epreprints Ranking Rubric & Non-Punitive Review Protocol (Phase 2)

This rubric defines the **zero-numeric, transparent, strictly non-punitive** qualitative assessment system for `T3Epreprints`. It never uses 1–5 scores, never cites journal prestige or impact factors, and never penalizes preprints for missing experiments.

## Four Qualitative Axes (Per Claim and Per Preprint)

1. **`evidence_rigor`**:
   - `high`: Multiple orthogonal experimental lines with direct mechanistic/structural/genetic controls or rigorous held-out quantitative benchmarking (e.g., catalytic mutant + complementation + structural or biochemical reconstitution, or multi-dataset benchmark with strict leakage-free validation).
   - `moderate`: Solid experimental or quantitative evidence with appropriate controls (e.g., direct binding/activity assay, in-cell/in-planta phenotype with mutant control, or clear benchmarking against strong baselines).
   - `focused`: Targeted experimental observation, single-modality characterization, or initial proof-of-concept with clear internal controls.

2. **`novelty_vs_t3epedia`** (relative to `t3epedia/data/t3epedia_reference_summary.txt`):
   - `first_in_class`: Establishes a previously unrepresented enzymatic chemistry, structural fold, host target class, translocation/delivery paradigm, effector-driven symbiosis mechanism, or benchmark/methodological class relative to the `T3Epedia` baseline.
   - `major_extension`: Substantially deepens or expands a known effector family, mechanism, or cross-species paradigm represented in `T3Epedia` (e.g., new host target, high-resolution complex structure resolving mechanism, or new kingdom/lifestyle context).
   - `incremental_or_confirmatory`: Refines parameters, extends a known mechanism to a close homolog/strain, or independently corroborates a principle already established in `T3Epedia`.

3. **`t3epedia_connection`**:
   - `new_effector_or_mechanism`: Introduces an effector, biochemical activity, or mechanistic class not yet represented in `T3Epedia`.
   - `bridges_existing_themes`: Connects two or more distinct themes, host kingdoms, effector families, or biological modes already present in `T3Epedia`.
   - `extends_existing_effector`: Directly extends functional or structural characterization of an effector family already present in `T3Epedia`.

4. **`utility_scope`**:
   - `broad_cross_system`: Principles, structures, datasets, or tools transferable across multiple bacterial genera, host kingdoms, or T3SS biology generally.
   - `field_relevant_framework`: Reusable experimental, structural, or conceptual framework informing a major sub-field (e.g., *Salmonella*/*Shigella*/A/E pathogens, plant *Pseudomonas*/*Xanthomonas*/*Ralstonia*, rhizobial symbiosis, or computational effector discovery).
   - `taxon_specific`: Insights specifically focused on a single species, strain, pathovar, or effector allele.

## Deterministic Decision Tree (`R1`–`R7`)
Implemented verbatim in `t3epreprints/scripts/build_t3epreprints.py` (stores matched `rank_rule_id` on every claim and preprint):

| Rule ID | Condition | Tier Label |
| --- | --- | --- |
| `R1_BREAKTHROUGH_FIRST_IN_CLASS` | `evidence_rigor == "high"` AND `novelty_vs_t3epedia == "first_in_class"` AND `utility_scope in {"broad_cross_system", "field_relevant_framework"}` | `Breakthrough` |
| `R2_BREAKTHROUGH_CROSS_SYSTEM_BRIDGE` | `evidence_rigor == "high"` AND `novelty_vs_t3epedia == "major_extension"` AND `utility_scope == "broad_cross_system"` AND `t3epedia_connection in {"new_effector_or_mechanism", "bridges_existing_themes"}` | `Breakthrough` |
| `R3_MAJOR_HIGH_RIGOR_EXTENSION` | `evidence_rigor == "high"` AND `novelty_vs_t3epedia in {"first_in_class", "major_extension"}` | `Major advance` |
| `R4_MAJOR_MODERATE_FIRST_IN_CLASS` | `evidence_rigor == "moderate"` AND `novelty_vs_t3epedia == "first_in_class"` AND `utility_scope in {"broad_cross_system", "field_relevant_framework"}` | `Major advance` |
| `R5_MAJOR_MODERATE_BROAD_EXTENSION` | `evidence_rigor == "moderate"` AND `novelty_vs_t3epedia == "major_extension"` AND `utility_scope in {"broad_cross_system", "field_relevant_framework"}` | `Major advance` |
| `R6_MAJOR_FOCUSED_FIRST_IN_CLASS_BROAD` | `evidence_rigor == "focused"` AND `novelty_vs_t3epedia == "first_in_class"` AND `utility_scope == "broad_cross_system"` | `Major advance` |
| `R7_NOTABLE_DEFAULT` | All remaining verified claims/preprints | `Notable advance` |

## `quality_tier` Exact Enum (Descriptive of Study Design Accomplished)
- `Rigorous Multi-Modal`
- `Strong Experimental`
- `Focused / Mechanistic`
- `Resource / Methodological`
- `Preliminary / Exploratory`

## Deterministic Badges
- `native_host_tested` (`true` | `false`): `true` **ONLY** when the study tested effector function in a natural/co-evolved host organism or physiological infection/symbiosis model (e.g., natural host plant, natural animal/insect/fish infection model, or host legume nodulation assay); `false` for strictly heterologous overexpression in *Nicotiana benthamiana*, HEK293T/HeLa transfection alone, *Saccharomyces cerevisiae* yeast alone, or purely in-vitro/computational work.
- `structural_data` (`true` | `false`): `true` **ONLY** for original X-ray/cryo-EM/NMR/SAXS experimental structures OR dedicated AlphaFold2/AlphaFold3/ESMFold/Foldseek structural analysis generated in the preprint.
- `open_data_or_code` (`true` | `false`): `true` **ONLY** with explicit PDB, EMDB, GEO, SRA, BioProject, PRIDE, MassIVE, GitHub, GitLab, Zenodo, Figshare, Dryad, or OSF accession IDs or URLs stated in the preprint.

## Strictly Non-Punitive Objective Writing Rule
Evaluate **ONLY what the preprint accomplished**. NEVER critique, speculate about missing controls, or suggest future experiments.

**BANNED phrases/patterns (enforced by automated linter):**
- `"lacks"`, `"lack of"`, `"lacking"`
- `"did not test"`, `"does not test"`, `"not tested"`, `"were not tested"`
- `"no X"` used as a deficit critique (e.g. `"no in vivo"`, `"no structural"`, `"no control"`, `"no validation"`, `"no complementation"`)
- `"missing"`, `"failed to"`, `"fails to show"`, `"fail to"`
- `"should have"`, `"would benefit from"`, `"needs to"`, `"need to"`
- `"weakness"`, `"weaknesses"`, `"limitation"`, `"limitations"`, `"caveat"`, `"caveats"`
- `"incomplete"`, `"insufficient"`, `"unvalidated"`, `"only tested in"`, `"remains to be"`
- Any journal name, journal prestige adjective (`"prestigious"`, `"top-tier"`, `"high-impact"`, `"flagship"`, `"leading journal"`), impact factor, or numeric 1–5 score!
