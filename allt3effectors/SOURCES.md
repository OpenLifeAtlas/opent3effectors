# AllT3Effectors Data Sources (Phase 4)

Populated read-only from the sibling `t3e_refseq_pangenome` RefSeq pangenome harvest (`mode=ro&immutable=1`; source database untouched).

## Headline Counts
- RefSeq assemblies harvested: **49,933** (`47,318` with hits; **`223,530,287`** total proteins scanned)
- Unique effector protein IDs: **82,959** (`82,842` distinct AA sequences)
- T3SS-backed effectors exported: **55,435** (`47,641` novel vs. initial reference DB; catalog: `allt3effectors_t3ss_backed.tsv.gz`, sequences: `allt3effectors_t3ss_backed.faa.gz`)
- MMseqs2 90% sequence clusters: **21,198**
- External links: **51,915** rows (`6,723` UniProtKB, `3,605` AFDB models)
- Structural domain annotations: **3,034** AFDB models → **5,204** domains → **789** Foldseek clusters (`347` novel vs. PDB)
- Families: **193** | T3SS-backed genera: **208**

## Top 15 T3SS-Backed Genera

| Genus | T3SS-Backed | Novel | 90% Clusters | Families | AFDB Models | Host Categories |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| *Pseudomonas* | 11,758 | 10,287 | 4,613 | 94 | 376 | animal, other, plant |
| *Xanthomonas* | 10,180 | 9,502 | 1,344 | 73 | 286 | plant |
| *Escherichia* | 4,372 | 4,294 | 462 | 63 | 182 | animal |
| *Salmonella* | 3,925 | 3,893 | 271 | 46 | 150 | animal |
| *Bradyrhizobium* | 3,653 | 2,642 | 1,655 | 28 | 281 | symbiont |
| *Ralstonia* | 2,965 | 2,715 | 546 | 49 | 77 | animal, plant |
| *Burkholderia* | 2,250 | 1,956 | 311 | 51 | 156 | animal, other, plant |
| *Vibrio* | 2,212 | 1,952 | 805 | 50 | 251 | animal |
| *Paraburkholderia* | 1,019 | 693 | 324 | 48 | 180 | other, symbiont |
| *Yersinia* | 952 | 791 | 265 | 45 | 69 | animal |
| *Chlamydia* | 920 | 743 | 267 | 6 | 168 | animal |
| *Mesorhizobium* | 798 | 407 | 444 | 24 | 92 | symbiont |
| *Shigella* | 703 | 657 | 146 | 34 | 111 | animal |
| *Chromobacterium* | 678 | 556 | 184 | 30 | 36 | other |
| *Paracidovorax* | 616 | 436 | 235 | 48 | 78 | plant |
