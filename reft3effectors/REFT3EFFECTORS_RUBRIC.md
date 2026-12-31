# RefT3Effectors Experimental Validation Rubric (Phase 3)

`RefT3Effectors` is the **OpenT3Effectors** reference set of **experimentally validated bacterial Type III secretion system (T3SS) effectors**, constructed with **zero host-kingdom or lifestyle bias** across animal/human pathogens, plant pathogens, invertebrate/marine pathogens, and mutualists/symbionts.

Modeled structurally on the living-evidence reference paradigm (analogous to `RefPlantNLR` for plant NLRs, adapted specifically to bacterial T3SS effectors), every entry in `RefT3Effectors` must be a bacterial protein (non-flagellar T3SS effector, or a non-flagellar effector experimentally demonstrated to translocate via the flagellar T3SS) with **at least one** of the following **7 experimental validation criteria**:

1. **`translocation_verified`**: Direct experimental evidence of T3SS-dependent secretion or translocation into host cells (e.g., CyaA, BlaM/TEM-1, split-GFP, HiBiT/NanoLuc, HaloTag, AvrBs1/C-terminal reporter, immunoblot/mass-spec secretion with ΔT3SS/Δ*hrc*/Δ*sct* negative control).
2. **`host_virulence_or_symbiosis_phenotype`**: Genetic deletion/complementation or expression phenotype in a host virulence, colonization, disease-symptom, or mutualistic symbiosis/nodulation assay.
3. **`immune_modulation_or_recognition`**: Experimental evidence of host immune suppression, effector-triggered immunity (ETI) / NLR recognition / hypersensitive response (HR) / avirulence, inflammasome modulation, or cell-death induction/blockade.
4. **`biochemical_enzymatic_activity`**: Direct biochemical or enzymatic activity demonstrated in vitro or in planta/in cells (e.g., E3 ubiquitin ligase, protease, kinase, phosphatase, phosphothreonine lyase, acetyltransferase, ADP-ribosyltransferase/riboxanase, glycosyltransferase, NADase/TIR, GEF/GAP, SUMO protease, rhamnosyltransferase, or transcriptional DNA binding as in TALEs).
5. **`host_target_interaction`**: Direct physical or functional interaction with a host target/substrate protein, lipid, nucleic acid, or metabolite (e.g., co-IP, pull-down, Y2H, BiFC, split-LUC, cross-linking, MST/ITC/SPR, ubiquitinomics/phosphoproteomics).
6. **`experimental_structure_or_complex`**: Original experimental 3D structure (X-ray crystallography, cryo-EM, NMR, or SAXS) of the effector alone or bound to a chaperone/host target/substrate.
7. **`allelic_recognition_or_specificity_series`**: Characterized allelic series or natural/engineered effector variants showing distinct host-range, target-specificity, catalytic-active-site, or immune-recognition phenotypes.

## Sources & Independence
`RefT3Effectors` is built strictly from two independent, auditable, non-legacy sources:
1. **Modern `T3Epedia` VoRs (`2018`–`2026`)**: Every effector experimentally characterized in `t3epedia/data/t3epedia_papers.json` (provenance-verified PDF claims with `[0, 1]` bounding boxes).
2. **UniProtKB / Swiss-Prot Reviewed Bacterial T3SS Effectors**: Queried live from the official UniProt REST API (`https://rest.uniprot.org/uniprotkb/search`, `reviewed:true` + T3SS effector keywords/subcellular location `SL-0286` / `"secreted via the type III secretion system"` + experimental evidence tags `ECO:0000269` / `ECO:0000305` / `ECO:0000312` / `ECO:0007744`). Provides canonical UniProt accessions, full protein sequences, gene names, organism/taxon IDs, PDB IDs, Pfam/InterPro domains, EC numbers, and PubMed references.

## Explicit Exclusions
- Flagellar structural/assembly proteins without non-flagellar effector translocation.
- Non-T3SS secretion systems (T1SS, T2SS, T4SS, T5SS, T6SS, T7SS, T9SS) and Gram-positive toxins.
- Eukaryotic effectors (oomycete, fungal, nematode, apicomplexan).
- Purely predicted/in-silico candidates lacking any of the 7 experimental validation criteria (those belong in `AllT3Effectors`, Phase 4).
