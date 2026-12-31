# OpenT3Effectors (v2026.12, 2026-12-30)

**An Open, Provenance-Grounded Living-Evidence Atlas of Bacterial Type III Secreted Effectors**

- **Zenodo Version DOI (v2026.12):** `10.5281/zenodo.25818213` (https://doi.org/10.5281/zenodo.25818213)
- **Zenodo Concept DOI (always latest):** `10.5281/zenodo.25818212` (https://doi.org/10.5281/zenodo.25818212)
- **Paradigm:** OpenLifeAtlas Tier 2 living-evidence domain portal ([From Static PDFs to Living Evidence](https://medium.com/classroom/from-static-pdfs-to-living-evidence-a163c95e3dd4))
- **Stewardship:** Sophien Kamoun, The Sainsbury Laboratory, Norwich, UK & OpenT3Effectors Community Curation Initiative
- **Licensing:** Curated datasets and metadata under **CC-BY-4.0**; scripts and portal code under **MIT** (underlying third-party papers and preprints retain their original licenses).

---

## Corpus Summary (Release `2026.12`)

| Pillar | Directory | Scale | Highlights |
| --- | --- | --- | --- |
| **`T3Epedia`** | `t3epedia/` | **98 VoRs**, **482 verified claims** | Contiguous modern literature (`2018`–`2026`, zero empty years); `pathogen_animal`: 46, `pathogen_plant`: 36, `symbiont_mutualist`: 15, `pathogen_invertebrate`: 1 |
| **`T3Epreprints`** | `t3epreprints/` | **28 Active** (`135` claims) + **12 Published Archive** (`57` claims) | Authoritative `v1` `2024`–`2026` (fetch widened to `2023-01-01`); zero-numeric `R1`–`R7` rubric; strictly non-punitive reviews; 5-API + revised-title graduation check |
| **`RefT3Effectors`** | `reft3effectors/` | **370 reference effectors**, **28 genera** | 186 UniProtKB/Swiss-Prot reviewed AA sequences, 65 PDB xrefs, 7-criterion rubric; cross-linked to `T3Epedia` (`206`), `T3Epreprints` (`96`), and `AllT3Effectors` (`118`) |
| **`AllT3Effectors`** | `allt3effectors/` | **55,435 T3SS-backed effectors** (`82,959` total protein IDs) | Derived read-only from 49,933 RefSeq assemblies across 4 bacterial clades; 21,198 MMseqs2 90% clusters, 193 families, 208 genera, 789 Foldseek structural clusters (`347` novel vs. PDB) |

---

## Directory Structure

```text
OpenT3Effectors/
├── README.md
├── LICENSE
├── CITATION.cff
├── portal/                # Standalone static Editorial Scientific Atlas (index.html, styles.css, app.js, data/ot3e_bundle.js)
├── t3epedia/              # Phase 1: VoR discovery/build scripts, instructions, data JSONs, verified curation_outputs/, SOURCES.md
├── t3epreprints/          # Phase 2: Preprint discovery/ranking scripts, rubric, data JSONs, curation_outputs/, reviews/, SOURCES.md
├── reft3effectors/        # Phase 3: Experimental validation rubric, UniProt+T3Epedia builder, JSON, FASTA, audit, SOURCES.md
├── allt3effectors/        # Phase 4: Read-only pangenome export (allt3effectors_t3ss_backed.tsv.gz + family/genus/structural summaries)
├── search_results/        # Shared cross-pillar dedup registry (preprint_vor_dedup.json) and discovery audits
├── automation/            # Inactive Phase 6 refresh orchestrator, setup guide, and GitHub Actions template
└── .licenses/             # API/source terms notices recorded during discovery
```

*Note on third-party full texts:* Raw downloaded PDFs and rendered page PNGs (`t3epedia/downloads/` and `t3epreprints/downloads/`, ~1.4 GB) are intentionally omitted from this Zenodo archive to respect individual publisher/author copyright and licensing terms. Every claim record preserves its `provenance` object (`paper_id`, `file_path`, `page_number`, verbatim `target_text`, normalized `[0, 1]` `box`, `license`, `oa_status`, and `download_source`) so anyone can legally re-fetch open-access copies and reproduce verification.

---

## Opening the Static Portal Offline

Open `portal/index.html` directly in any modern browser (the bundled `portal/data/ot3e_bundle.js` works over `file://` without a web server), or serve locally:

```bash
python3 -m http.server 8791 --bind 127.0.0.1
# Visit http://127.0.0.1:8791/portal/
```

---

## Rebuilding & Verification

All scripts use Python 3 standard library only and relative paths from `OpenT3Effectors/`:

```bash
python3 t3epedia/scripts/build_t3epedia.py
python3 t3epreprints/scripts/build_t3epreprints.py --skip-network-graduation
python3 reft3effectors/scripts/build_reft3effectors.py
python3 portal/scripts/build_portal_data.py
python3 automation/refresh_living_evidence.py --dry-run
```

Verification gates achieved on this release:
- Provenance (`T3Epedia` + `T3Epreprints`): `rejected_records = 0`, `ungrounded_field_counts = {}`, `missing_box_fields = 0`
- Non-punitive / prestige / numeric-score linters: `0` hits
- Overlap & leak linters: `e1_overlap = 0`, `active_archive_overlap = 0`, `p5_token_leaks = 0`, `hardcoded_users_path_leaks = 0`
- Temporal continuity (`T3Epedia`, `2018`–`2026`): `empty_years = []`

---

## Citations & Licensing

See `CITATION.cff` or open the **Citations & Archives** page inside `portal/index.html#/citations` for copy-ready prose citations and BibTeX entries for the umbrella dataset and each individual pillar. Always cite the underlying primary papers and preprints alongside `OpenT3Effectors`.

Data & API terms notices: please verify the licenses of individual source papers and consult https://europepmc.org/, https://help.openalex.org/, https://www.crossref.org/, https://www.uniprot.org/help/license, https://pubmed.ncbi.nlm.nih.gov/disclaimer/, and https://www.ncbi.nlm.nih.gov/home/about/policies/.
