# RefT3Effectors Data Sources (Phase 3)

Constructed independently (zero legacy lists or external clustering anchors) from:
- **UniProtKB / Swiss-Prot** (`reviewed:true`, live official REST API: https://rest.uniprot.org/uniprotkb/)
- **`T3Epedia`** (`t3epedia/data/t3epedia_papers.json`, provenance-verified modern VoRs `2018`–`2026`)
- Cross-linked read-only to **`T3Epreprints`** and **`AllT3Effectors`** (`t3e_refseq_pangenome`)

## Summary
- Total experimentally validated reference effectors: **370**
- With canonical UniProt accession & AA sequence: **186**
- With PDB structure xref: **65**
- Linked to `T3Epedia` VoRs: **206** | Linked to `T3Epreprints`: **96** | Linked to `AllT3Effectors`: **118**
- Interaction modes: `{'pathogen_animal': 226, 'pathogen_invertebrate': 2, 'pathogen_plant': 121, 'symbiont_mutualist': 21}`
- Unique bacterial genera: **28**

## Validation Criteria Coverage
- `allelic_recognition_or_specificity_series`: 72
- `biochemical_enzymatic_activity`: 180
- `experimental_structure_or_complex`: 58
- `host_target_interaction`: 134
- `host_virulence_or_symbiosis_phenotype`: 238
- `immune_modulation_or_recognition`: 148
- `translocation_verified`: 251
