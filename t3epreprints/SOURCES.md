# T3Epreprints Data Sources & Living-Evidence Manifest

Sources queried across `2023-01-01`..`2026-12-30` (authoritative `v1` filter: `2024-01-01`..`2026-12-30`):
- **Europe PMC** (`SRC:PPR`, https://europepmc.org/)
- **CrossRef** (`type:posted-content`, https://www.crossref.org/)
- **OpenAlex** (`type:preprint`, https://openalex.org/)
- **bioRxiv / medRxiv official API** (https://api.biorxiv.org/)
- **arXiv Atom API** (`q-bio.*`, `cs.LG`, https://arxiv.org/)

## Discovery Funnel Summary
- Raw API rows: `{'local_seed': 0, 'europepmc_ppr': 485, 'crossref_posted': 360, 'openalex_preprint': 128, 'biorxiv_medrxiv_categories': 18, 'arxiv_atom': 0}`
- Unique after cross-server twin dedup: `434` (twins merged: `197`)
- Mandatory FN-audit promotions: `30`
- Discovery exclusions (`E1`-`E6`): `{'E1_T3EPEDIA_OVERLAP': 5, 'E2_OUT_OF_DATE_WINDOW': 108, 'E3_NON_T3SS_OR_FALSE_ACRONYM': 365, 'E6_REVIEW_OR_ABSTRACT_ONLY': 2}`

## Active Preprints (28)

| Preprint ID | v1 Date | Server | Interaction Mode | Rank Tier | Rule | Quality Tier | DOI |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `biorxiv_10.64898_2026.10.02.755967` | 2026-10-05 | `biorxiv` | `multi_kingdom_or_general` | Breakthrough | `R1_BREAKTHROUGH_FIRST_IN_CLASS` | Resource / Methodological | https://doi.org/10.64898/2026.10.02.755967 |
| `research_square_10.21203_rs.3.rs-10728838_v1` | 2026-09-22 | `research_square` | `pathogen_plant` | Breakthrough | `R1_BREAKTHROUGH_FIRST_IN_CLASS` | Rigorous Multi-Modal | https://doi.org/10.21203/rs.3.rs-10728838/v1 |
| `biorxiv_10.64898_2026.08.13.744596` | 2026-08-17 | `biorxiv` | `pathogen_animal` | Breakthrough | `R1_BREAKTHROUGH_FIRST_IN_CLASS` | Rigorous Multi-Modal | https://doi.org/10.64898/2026.08.13.744596 |
| `biorxiv_10.64898_2026.06.15.732069` | 2026-06-16 | `biorxiv` | `pathogen_plant` | Breakthrough | `R1_BREAKTHROUGH_FIRST_IN_CLASS` | Rigorous Multi-Modal | https://doi.org/10.64898/2026.06.15.732069 |
| `biorxiv_10.64898_2026.06.04.729515` | 2026-06-05 | `biorxiv` | `pathogen_animal` | Breakthrough | `R1_BREAKTHROUGH_FIRST_IN_CLASS` | Rigorous Multi-Modal | https://doi.org/10.64898/2026.06.04.729515 |
| `research_square_10.21203_rs.3.rs-9571766_v1` | 2026-06-02 | `research_square` | `pathogen_animal` | Breakthrough | `R1_BREAKTHROUGH_FIRST_IN_CLASS` | Rigorous Multi-Modal | https://doi.org/10.21203/rs.3.rs-9571766/v1 |
| `biorxiv_10.64898_2026.03.06.710167` | 2026-03-09 | `biorxiv` | `pathogen_animal` | Breakthrough | `R2_BREAKTHROUGH_CROSS_SYSTEM_BRIDGE` | Resource / Methodological | https://doi.org/10.64898/2026.03.06.710167 |
| `biorxiv_10.64898_2025.12.03.691928` | 2025-12-04 | `biorxiv` | `pathogen_animal` | Breakthrough | `R1_BREAKTHROUGH_FIRST_IN_CLASS` | Rigorous Multi-Modal | https://doi.org/10.64898/2025.12.03.691928 |
| `biorxiv_10.1101_2025.09.18.677024` | 2025-09-18 | `biorxiv` | `pathogen_animal` | Breakthrough | `R1_BREAKTHROUGH_FIRST_IN_CLASS` | Rigorous Multi-Modal | https://doi.org/10.1101/2025.09.18.677024 |
| `research_square_10.21203_rs.3.rs-6692970_v1` | 2025-06-04 | `research_square` | `pathogen_plant` | Breakthrough | `R1_BREAKTHROUGH_FIRST_IN_CLASS` | Rigorous Multi-Modal | https://doi.org/10.21203/rs.3.rs-6692970/v1 |
| `biorxiv_10.64898_2026.11.07.764371` | 2026-11-07 | `biorxiv` | `pathogen_animal` | Major advance | `R4_MAJOR_MODERATE_FIRST_IN_CLASS` | Strong Experimental | https://doi.org/10.64898/2026.11.07.764371 |
| `biorxiv_10.64898_2026.10.14.759247` | 2026-10-16 | `biorxiv` | `pathogen_animal` | Major advance | `R5_MAJOR_MODERATE_BROAD_EXTENSION` | Focused / Mechanistic | https://doi.org/10.64898/2026.10.14.759247 |
| `biorxiv_10.64898_2026.08.26.747443` | 2026-08-27 | `biorxiv` | `pathogen_plant` | Major advance | `R4_MAJOR_MODERATE_FIRST_IN_CLASS` | Strong Experimental | https://doi.org/10.64898/2026.08.26.747443 |
| `biorxiv_10.64898_2026.07.27.741084` | 2026-07-28 | `biorxiv` | `pathogen_plant` | Major advance | `R3_MAJOR_HIGH_RIGOR_EXTENSION` | Rigorous Multi-Modal | https://doi.org/10.64898/2026.07.27.741084 |
| `biorxiv_10.64898_2026.07.25.740577` | 2026-07-25 | `biorxiv` | `pathogen_animal` | Major advance | `R3_MAJOR_HIGH_RIGOR_EXTENSION` | Strong Experimental | https://doi.org/10.64898/2026.07.25.740577 |
| `biorxiv_10.64898_2026.07.06.736757` | 2026-07-06 | `biorxiv` | `pathogen_plant` | Major advance | `R5_MAJOR_MODERATE_BROAD_EXTENSION` | Strong Experimental | https://doi.org/10.64898/2026.07.06.736757 |
| `biorxiv_10.64898_2026.05.31.729057` | 2026-06-01 | `biorxiv` | `pathogen_animal` | Major advance | `R4_MAJOR_MODERATE_FIRST_IN_CLASS` | Resource / Methodological | https://doi.org/10.64898/2026.05.31.729057 |
| `biorxiv_10.64898_2026.05.26.727984` | 2026-05-27 | `biorxiv` | `pathogen_animal` | Major advance | `R5_MAJOR_MODERATE_BROAD_EXTENSION` | Strong Experimental | https://doi.org/10.64898/2026.05.26.727984 |
| `biorxiv_10.64898_2026.05.12.724320` | 2026-05-13 | `biorxiv` | `pathogen_animal` | Major advance | `R5_MAJOR_MODERATE_BROAD_EXTENSION` | Focused / Mechanistic | https://doi.org/10.64898/2026.05.12.724320 |
| `biorxiv_10.64898_2026.05.07.723553` | 2026-05-08 | `biorxiv` | `pathogen_animal` | Major advance | `R4_MAJOR_MODERATE_FIRST_IN_CLASS` | Strong Experimental | https://doi.org/10.64898/2026.05.07.723553 |
| `biorxiv_10.64898_2026.04.28.721327` | 2026-05-01 | `biorxiv` | `pathogen_animal` | Major advance | `R4_MAJOR_MODERATE_FIRST_IN_CLASS` | Strong Experimental | https://doi.org/10.64898/2026.04.28.721327 |
| `biorxiv_10.64898_2026.01.01.696821` | 2026-01-05 | `biorxiv` | `pathogen_animal` | Major advance | `R5_MAJOR_MODERATE_BROAD_EXTENSION` | Strong Experimental | https://doi.org/10.64898/2026.01.01.696821 |
| `biorxiv_10.64898_2026.01.05.696446` | 2026-01-05 | `biorxiv` | `pathogen_animal` | Major advance | `R5_MAJOR_MODERATE_BROAD_EXTENSION` | Strong Experimental | https://doi.org/10.64898/2026.01.05.696446 |
| `biorxiv_10.64898_2025.12.02.691888` | 2025-12-02 | `biorxiv` | `pathogen_animal` | Major advance | `R4_MAJOR_MODERATE_FIRST_IN_CLASS` | Strong Experimental | https://doi.org/10.64898/2025.12.02.691888 |
| `biorxiv_10.1101_2025.10.30.685657` | 2025-10-30 | `biorxiv` | `pathogen_animal` | Major advance | `R4_MAJOR_MODERATE_FIRST_IN_CLASS` | Focused / Mechanistic | https://doi.org/10.1101/2025.10.30.685657 |
| `biorxiv_10.1101_2025.08.19.669813` | 2025-08-19 | `biorxiv` | `pathogen_animal` | Major advance | `R5_MAJOR_MODERATE_BROAD_EXTENSION` | Strong Experimental | https://doi.org/10.1101/2025.08.19.669813 |
| `biorxiv_10.1101_2025.01.08.631959` | 2025-01-08 | `biorxiv` | `pathogen_animal` | Major advance | `R4_MAJOR_MODERATE_FIRST_IN_CLASS` | Strong Experimental | https://doi.org/10.1101/2025.01.08.631959 |
| `biorxiv_10.1101_2024.04.11.589074` | 2024-04-14 | `biorxiv` | `pathogen_plant` | Major advance | `R5_MAJOR_MODERATE_BROAD_EXTENSION` | Strong Experimental | https://doi.org/10.1101/2024.04.11.589074 |

## Published-in-Journal Archive (12)

| Preprint ID | v1 Date | Published Date | Published DOI | Match Source |
| --- | --- | --- | --- | --- |
| `biorxiv_10.64898_2026.08.23.746126` | 2026-08-24 | 2026-12-17 | https://doi.org/10.1093/plcell/koag394 | `europepmc_not_ppr` |
| `biorxiv_10.64898_2026.03.09.710543` | 2026-03-11 | 2026-11-04 | https://doi.org/10.1126/sciadv.aei5129 | `europepmc_not_ppr` |
| `biorxiv_10.64898_2026.02.25.707193` | 2026-02-25 |  | https://doi.org/10.1073/pnas.2609106123 | `biorxiv_api_details` |
| `research_square_10.21203_rs.3.rs-5679948_v1` | 2025-01-16 | 2025-09-04 | https://doi.org/10.1038/s41467-025-63223-6 | `crossref_relation_is_preprint_of` |
| `research_square_10.21203_rs.3.rs-5246079_v1` | 2024-10-23 | 2025-04-01 | https://doi.org/10.1038/s41467-025-58432-y | `crossref_relation_is_preprint_of` |
| `biorxiv_10.64898_2026.06.02.729563` | 2026-06-03 | 2026-11-11 | https://doi.org/10.1128/mbio.01984-26 | `crossref_relation_is_preprint_of` |
| `biorxiv_10.64898_2026.05.18.725929` | 2026-05-20 | 2026-09-30 | https://doi.org/10.1371/journal.pcbi.1014344 | `crossref_relation_is_preprint_of` |
| `biorxiv_10.64898_2026.01.07.697569` | 2026-01-07 | 2026-08-08 | https://doi.org/10.1038/s41598-026-65480-x | `crossref_relation_is_preprint_of` |
| `biorxiv_10.1101_2024.06.07.597943` | 2024-06-09 | 2025-01-14 | https://doi.org/10.1038/s41467-025-55926-7 | `crossref_relation_is_preprint_of` |
| `biorxiv_10.64898_2026.02.05.703958` | 2026-02-09 | 2026-08-04 | https://doi.org/10.1128/spectrum.00500-26 | `crossref_relation_is_preprint_of` |
| `preprints_org_10.20944_preprints202405.0436.v1` | 2024-05-08 | 2024-06-05 | https://doi.org/10.3390/biology13060415 | `crossref_relation_is_preprint_of` |
| `research_square_10.21203_rs.3.rs-3787233_v1` | 2024-01-04 | 2024-07-07 | https://doi.org/10.1186/s13099-024-00626-8 | `europepmc_not_ppr` |

## Total Excluded Records (Discovery + Full-Text E2-E7): 564
