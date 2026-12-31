# T3Epedia Data Sources & Provenance Manifest

This corpus was discovered and compiled from scratch using four public scholarly APIs (zero legacy lists or external clustering anchors):
- **Europe PMC** (https://europepmc.org/) — peer-reviewed open-access VoRs (`NOT SRC:PPR`)
- **PubMed / NCBI E-utilities** (https://pubmed.ncbi.nlm.nih.gov/) — journal article indexing and metadata
- **OpenAlex** (https://openalex.org/) — open-access `type:article` works and OA metadata
- **CrossRef** (https://www.crossref.org/) — `type:journal-article` DOI metadata

> Please verify the license of each individual paper before downstream reuse. Licensing details are extracted on a best-effort basis from download metadata.

## Discovery Summary
- Date window: `2018-01-01` to `2026-12-30`
- Raw API rows: `{'europepmc': 3065, 'pubmed': 583, 'openalex': 460, 'crossref': 600}`
- Deduplicated unique records: `2783`
- Kept VoR pool: `487`
- Excluded non-VoR/preprints: `855`

## Curated Versions of Record (98 papers)

| Paper ID | Year | Interaction Mode | Bacterial Species | Effector(s) | Claims | License / OA | URL |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `PMC5862521` | 2018 | `pathogen_animal` | Salmonella enterica subsp. enterica serovar T | SipA, SopA, SopB, SopE2 | 5 | CC BY (gold) | https://doi.org/10.1371/journal.ppat.1006925 |
| `PMC5928783` | 2018 | `pathogen_animal` | Chlamydia trachomatis serovar L2 LGV 434 | Tarp | 5 | TDM (bronze) | https://doi.org/10.1016/j.bbrc.2018.04.093 |
| `PMC5962693` | 2018 | `pathogen_animal` | Chlamydia trachomatis serovar D/UW-3/CX | CCA00015, CPn0728, CT622, CTL0886 | 5 | CC BY (gold) | https://doi.org/10.3389/fcimb.2018.00145 |
| `PMC6105885` | 2018 | `pathogen_animal` | Edwardsiella piscicida EIB202 | EseK | 5 | check source (bronze) | https://doi.org/10.1128/iai.00233-18 |
| `PMC6107295` | 2018 | `pathogen_animal` | Salmonella enterica serovar Typhimurium NCTC1 | SseI | 5 | CC BY (gold) | https://doi.org/10.1371/journal.ppat.1007248 |
| `PMC5805367` | 2018 | `pathogen_plant` | Xanthomonas euvesicatoria strain 85-10 | XopAU | 5 | CC BY (gold) | https://doi.org/10.1371/journal.ppat.1006880 |
| `PMC5809446` | 2018 | `pathogen_plant` | Erwinia amylovora Ea1189 | DspE, Eop1, Eop3, Eop4 | 5 | CC BY (gold) | https://doi.org/10.3389/fmicb.2018.00146 |
| `PMC6638172` | 2018 | `pathogen_plant` | Ralstonia pseudosolanacearum strain GMI1000 | RipAX2 | 5 | check source (bronze) | https://doi.org/10.1111/mpp.12724 |
| `PMC6081438` | 2018 | `symbiont_mutualist` | Bradyrhizobium diazoefficiens strain USDA 122 | NopP | 5 | CC BY (gold) | https://doi.org/10.1038/s41467-018-05663-x |
| `PMC6166720` | 2018 | `symbiont_mutualist` | Sinorhizobium sp. strain NGR234 | NopM | 5 | cc-by (hybrid) | https://doi.org/10.1074/jbc.ra118.004444 |
| `PMC6305347` | 2018 | `symbiont_mutualist` | Bradyrhizobium elkanii USDA61 | InnB | 5 | CC BY (gold) | https://doi.org/10.3389/fmicb.2018.03155 |
| `PMC6546311` | 2019 | `pathogen_animal` | Salmonella enterica serovar Typhimurium strai | SifA | 4 | CC BY-NC-ND (gold) | https://doi.org/10.1080/19490976.2018.1506668 |
| `PMC6682159` | 2019 | `pathogen_animal` | Salmonella enterica serovar Typhimurium strai | SL1344_1177, SopB, SopF | 5 | CC BY (gold) | https://doi.org/10.1371/journal.ppat.1007959 |
| `PMC6751064` | 2019 | `pathogen_animal` | enteropathogenic Escherichia coli (EPEC) | NleA, Tir | 5 | CC BY (gold) | https://doi.org/10.1128/mbio.02074-19 |
| `PMC6901223` | 2019 | `pathogen_animal` | Salmonella enterica serovar Typhimurium strai | SPI-2 effectors, SpvB, SpvC, SrfH | 4 | CC BY (gold) | https://doi.org/10.1371/journal.pone.0226126 |
| `PMC6918077` | 2019 | `pathogen_animal` | Vibrio parahaemolyticus strain RIMD2210633 (s | T3SS2 effectors, VopC | 5 | CC BY (gold) | https://doi.org/10.1128/mbio.02608-19 |
| `PMC6953433` | 2019 | `pathogen_animal` | Salmonella enterica serovar Typhimurium strai | SteE | 5 | cc-by (hybrid) | https://doi.org/10.1016/j.chom.2019.11.002 |
| `PMC6385969` | 2019 | `pathogen_plant` | Pseudomonas syringae (multiple pathovars: Pto | AvrE, HopAA1, HopAA1-1, HopAA1-2, HopAD1 | 5 | CC BY (gold) | https://doi.org/10.1534/g3.118.200877 |
| `PMC6715614` | 2019 | `pathogen_plant` | Ralstonia solanacearum strain RS1000 | RipAA, RipB, RipBBK, RipP1 | 5 | CC BY (gold) | https://doi.org/10.1111/mpp.12824 |
| `PMC6726739` | 2019 | `pathogen_plant` | Pseudomonas syringae pv. tomato (Pto) strain  | AvrPtoB | 5 | CC BY (gold) | https://doi.org/10.3389/fpls.2019.01027 |
| `PMC6829252` | 2019 | `pathogen_plant` | Xanthomonas axonopodis pv. citri strain XW19 | XopAI | 5 | CC BY (gold) | https://doi.org/10.3390/ijms20205085 |
| `PMC6928842` | 2019 | `pathogen_plant` | Ralstonia solanacearum strain RS1000 | RipA5, RipAC, RipAL, RipAP, RipAR, RipAU | 5 | CC BY (gold) | https://doi.org/10.3390/ijms20235992 |
| `PMC7459423` | 2020 | `pathogen_animal` | Shigella flexneri strain YSH6000 | OspC1, OspD3 | 5 | CC BY (hybrid) | https://doi.org/10.15252/embj.2020104469 |
| `PMC7526919` | 2020 | `pathogen_animal` | Chlamydia trachomatis serovar L2 (LGV 434/Bu) | TarP, TmeA | 5 | CC BY (gold) | https://doi.org/10.1371/journal.ppat.1008878 |
| `PMC7561375` | 2020 | `pathogen_animal` | Shigella flexneri strain 2a 301 | IpaH4.5 | 5 | CC BY (gold) | https://doi.org/10.3389/fcimb.2020.511798 |
| `PMC7586217` | 2020 | `pathogen_animal` | Chlamydia trachomatis serovar L2 strain L2/43 | TarP | 5 | CC BY (hybrid) | https://doi.org/10.1074/jbc.ra120.015219 |
| `PMC7156461` | 2020 | `pathogen_plant` | Pseudomonas syringae pv. tomato DC3000 | HopQ | 5 | CC BY (gold) | https://doi.org/10.1038/s41419-020-2427-y |
| `PMC7242080` | 2020 | `pathogen_plant` | Ralstonia solanacearum | AvrRps4, PopP2 | 5 | CC BY (hybrid) | https://doi.org/10.1093/jxb/erz571 |
| `PMC7548996` | 2020 | `pathogen_plant` | Pseudomonas syringae pv. actinidiae ICMP 1888 | AvrE1, HopAA1-1, HopM1, HopN1, HopR1 | 5 | CC BY-NC (gold) | https://doi.org/10.1111/mpp.12989 |
| `PMC7718035` | 2020 | `pathogen_plant` | Acidovorax citrulli strain Aac5 | AopP | 5 | CC BY (gold) | https://doi.org/10.3389/fpls.2020.579218 |
| `PMC7748017` | 2020 | `pathogen_plant` | Xanthomonas oryzae pv. oryzae strain PXO99A | iTALEs, iTal3a, iTal3b, type A iTALE, ty | 5 | CC BY-NC-ND (gold) | https://doi.org/10.1016/j.xplc.2020.100087 |
| `PMC7303141` | 2020 | `symbiont_mutualist` | Sinorhizobium fredii strain USDA257 | GunA, NopAA | 5 | CC BY (gold) | https://doi.org/10.1038/s41598-020-67069-4 |
| `PMC7382252` | 2020 | `symbiont_mutualist` | Mycetohabitans sp. B13 (endosymbiont of Rhizo | Btl19-13, btl18-14, btl19-13 | 5 | CC BY-NC-ND (hybrid) | https://doi.org/10.1073/pnas.2003857117 |
| `PMC7873081` | 2021 | `pathogen_animal` | Salmonella enterica serovar Typhimurium strai | SopE2 | 5 | CC BY (gold) | https://doi.org/10.1038/s41467-021-21186-4 |
| `PMC7883537` | 2021 | `pathogen_animal` | Vibrio parahaemolyticus strain POR3 (RIMD2210 | VopQ, VopS | 5 | CC BY (gold) | https://doi.org/10.1128/msystems.00872-20 |
| `PMC7971870` | 2021 | `pathogen_animal` | Salmonella enterica serovar Typhimurium strai | GogA, GtgA, PipA, SseK1, SseK2, SseK3, S | 5 | CC BY (gold) | https://doi.org/10.1371/journal.pone.0248975 |
| `PMC8151275` | 2021 | `pathogen_animal` | Citrobacter rodentium (strain not specified i | GogA, GtgA, NleC, NleD, PipA | 4 | CC BY (gold) | https://doi.org/10.3390/pathogens10050589 |
| `PMC8552654` | 2021 | `pathogen_animal` | Yersinia enterocolitica strain W22703 and Yer | YopB, YopJ | 5 | CC BY (gold) | https://doi.org/10.1128/spectrum.00496-21 |
| `PMC7865085` | 2021 | `pathogen_plant` | Ralstonia solanacearum strain Pe_26 (phylotyp | RipAZ1 | 5 | CC BY-NC (gold) | https://doi.org/10.1111/mpp.13030 |
| `PMC8249405` | 2021 | `pathogen_plant` | Xanthomonas campestris pv. campestris strain  | XopR | 5 | CC BY (gold) | https://doi.org/10.1038/s41467-021-24375-3 |
| `PMC8339923` | 2021 | `pathogen_plant` | Ralstonia solanacearum strain UW551 (race 3 b | RipS1, RipU, RipW | 5 | CC BY (gold) | https://doi.org/10.3389/fpls.2021.705717 |
| `PMC9298051` | 2021 | `pathogen_plant` | Pseudomonas syringae pv. tomato strain DC3000 | HopAM1 | 5 | CC BY (hybrid) | https://doi.org/10.1111/nph.17805 |
| `PMC8215712` | 2021 | `symbiont_mutualist` | Bradyrhizobium elkanii strain USDA61 | Bel2-5, XopD | 5 | CC BY (gold) | https://doi.org/10.3389/fpls.2021.689064 |
| `PMC8367979` | 2021 | `symbiont_mutualist` | Bradyrhizobium diazoefficiens USDA110 | NopE1, NopE2 | 5 | CC BY (gold) | https://doi.org/10.1038/s41598-021-95925-4 |
| `PMC8811161` | 2022 | `pathogen_animal` | Salmonella enterica serovar Typhimurium strai | SseK1, SseK2, SseK3 | 5 | CC BY (gold) | https://doi.org/10.3389/fmicb.2021.825743 |
| `PMC9239218` | 2022 | `pathogen_animal` | Shigella flexneri | OspB | 5 | CC BY (gold) | https://doi.org/10.1128/mbio.01270-22 |
| `PMC9239266` | 2022 | `pathogen_animal` | Chromobacterium violaceum strain 12472 | CopC | 5 | CC BY (gold) | https://doi.org/10.1128/mbio.00690-22 |
| `PMC9323599` | 2022 | `pathogen_animal` | Edwardsiella ictaluri strain 93-146 | EseN | 5 | CC BY (gold) | https://doi.org/10.3390/microorganisms10071334 |
| `PMC9407544` | 2022 | `pathogen_animal` | Escherichia coli O127:H6 strain E2348/69 | NleH1, NleH2 | 5 | CC BY-NC-ND (hybrid) | https://doi.org/10.1073/pnas.2204332119 |
| `PMC8745740` | 2022 | `pathogen_plant` | Pseudomonas syringae pv. actinidiae strain M2 | HopAU1 | 5 | CC BY (gold) | https://doi.org/10.3390/ijms23010508 |
| `PMC8995061` | 2022 | `pathogen_plant` | Xanthomonas oryzae pv. oryzae BXO43 | AvrBs2, XopG, XopP, XopQ, XopU, XopV, Xo | 5 | CC BY-NC (gold) | https://doi.org/10.1111/mpp.13184 |
| `PMC9048924` | 2022 | `pathogen_plant` | Xanthomonas campestris pv. vesicatoria 85-10 | XopS | 5 | CC BY (hybrid) | https://doi.org/10.1093/plcell/koac032 |
| `PMC9135338` | 2022 | `pathogen_plant` | Pseudomonas syringae pv. maculicola ES4326 | AvrE1aa, AvrE1o, AvrE1x, AvrPto1, AvrPto | 5 | CC BY (gold) | https://doi.org/10.1371/journal.ppat.1010541 |
| `PMC9184740` | 2022 | `symbiont_mutualist` | Sinorhizobium fredii strain HH103 | NopAA | 5 | CC BY (gold) | https://doi.org/10.3389/fgene.2022.889795 |
| `PMC9343005` | 2022 | `symbiont_mutualist` | Sinorhizobium sp. NGR234 | NopT | 5 | check source (bronze) | https://doi.org/10.1093/plphys/kiac205 |
| `PMC10193975` | 2023 | `pathogen_animal` | Chlamydia trachomatis serovar L2 (LGV 434/Bu) | CT105, CTL0360, CteG | 5 | CC BY (hybrid) | https://doi.org/10.1073/pnas.2303487120 |
| `PMC10239501` | 2023 | `pathogen_animal` | Salmonella enterica serovar Typhimurium ATCC  | SseK1 | 5 | CC BY (gold) | https://doi.org/10.1038/s41598-023-36057-9 |
| `PMC10353436` | 2023 | `pathogen_animal` | Chlamydia trachomatis serovar L2 (LGV 434/Bu) | CT131, CT149, CT392, CT460, CT537, CT584 | 5 | check source (green) | https://doi.org/10.1128/iai.00491-22 |
| `PMC10714789` | 2023 | `pathogen_animal` | Edwardsiella ictaluri WT strain 93–146 | EseN | 5 | CC BY (gold) | https://doi.org/10.1128/spectrum.03003-23 |
| `PMC9980482` | 2023 | `pathogen_animal` | Salmonella enterica serovar Typhimurium strai | SopF | 5 | CC BY (gold) | https://doi.org/10.1080/19490976.2023.2180315 |
| `PMC10232776` | 2023 | `pathogen_plant` | Ralstonia solanacearum GMI1000 | RipAA | 4 | CC BY (gold) | https://doi.org/10.3389/fmicb.2023.1179824 |
| `PMC10273071` | 2023 | `pathogen_plant` | Ralstonia solanacearum strain UW551 | RipAS | 5 | CC BY (gold) | https://doi.org/10.1093/hr/uhad087 |
| `PMC10423332` | 2023 | `pathogen_plant` | Ralstonia solanacearum strain GMI1000 | RipD, RipE1 | 5 | CC BY-NC (gold) | https://doi.org/10.1111/mpp.13360 |
| `PMC10779406` | 2023 | `pathogen_plant` | Ralstonia solanacearum strain GMI1000 | RipAW | 5 | CC BY (gold) | https://doi.org/10.3390/ijms25010183 |
| `PMC10517198` | 2023 | `symbiont_mutualist` | Mesorhizobium huakuii strain 7653R | NopP | 5 | CC BY (hybrid) | https://doi.org/10.1093/plphys/kiad318 |
| `PMC10671193` | 2023 | `symbiont_mutualist` | Sinorhizobium fredii HH103 | NopC, NopL, NopT | 4 | CC BY (gold) | https://doi.org/10.3390/ijms242216521 |
| `PMC10877990` | 2024 | `pathogen_animal` | Salmonella enterica serovar Typhimurium strai | SipA | 5 | CC BY (gold) | https://doi.org/10.1080/19490976.2024.2316932 |
| `PMC11021425` | 2024 | `pathogen_animal` | Salmonella enterica serovar Typhimurium strai | SteC | 5 | CC BY (gold) | https://doi.org/10.1038/s44318-024-00076-7 |
| `PMC11253597` | 2024 | `pathogen_animal` | Salmonella enterica serovar Enteritidis strai | D24359_01053, STM2779, SseM, SseMSEN | 5 | CC BY (gold) | https://doi.org/10.1128/mbio.01128-24 |
| `PMC11591379` | 2024 | `pathogen_animal` | Vibrio alginolyticus strain HY9901 | VopS | 5 | CC BY (gold) | https://doi.org/10.3390/ani14223250 |
| `PMC11633230` | 2024 | `pathogen_animal` | Bordetella bronchiseptica strain RB50; Bordet | BteA | 5 | CC BY (gold) | https://doi.org/10.1128/mbio.01925-24 |
| `PMC10909901` | 2024 | `pathogen_plant` | Xanthomonas campestris pv. campestris strain  | XopJ6, XopJ6CN13 | 5 | CC BY-NC-ND (gold) | https://doi.org/10.1016/j.isci.2024.109224 |
| `PMC11298624` | 2024 | `pathogen_plant` | Ralstonia solanacearum strain FJ1003 | RipAF1 | 5 | CC BY (gold) | https://doi.org/10.1093/hr/uhae162 |
| `PMC11321762` | 2024 | `pathogen_plant` | Xanthomonas citri subsp. citri strain 29-1 | PthA4 | 5 | CC BY (gold) | https://doi.org/10.7554/elife.91684 |
| `PMC11723619` | 2024 | `pathogen_plant` | Ralstonia solanacearum strain K60 | RipU, RipUK60 | 5 | CC0 (gold) | https://doi.org/10.1371/journal.ppat.1012814 |
| `PMC11239682` | 2024 | `symbiont_mutualist` | Sinorhizobium fredii strain HH103 | NopL | 5 | CC BY (gold) | https://doi.org/10.1038/s41467-024-50228-w |
| `PMC11685577` | 2024 | `symbiont_mutualist` | Bradyrhizobium sp. DOA9 | SkP48, p0490, p0871, p0903 | 5 | CC BY-NC-ND (gold) | https://doi.org/10.1038/s41598-024-78913-2 |
| `PMC11796264` | 2025 | `pathogen_animal` | Lawsonia intracellularis | LI0758 | 5 | CC BY (gold) | https://doi.org/10.1186/s13567-025-01461-8 |
| `PMC11898728` | 2025 | `pathogen_animal` | Vibrio cholerae O39 serogroup strain AM-19226 | VopX | 5 | CC BY (gold) | https://doi.org/10.1128/mbio.03018-24 |
| `PMC12494976` | 2025 | `pathogen_animal` | Edwardsiella piscicida strain PPD130/91 | EseJ | 5 | CC BY-NC-ND (gold) | https://doi.org/10.1038/s42003-025-08823-0 |
| `PMC12537862` | 2025 | `pathogen_animal` | Bordetella bronchiseptica strain RB50 | BteA | 5 | CC BY (gold) | https://doi.org/10.1038/s42003-025-08884-1 |
| `PMC12688225` | 2025 | `pathogen_animal` | Escherichia coli O127:H6 strain E2348/69 (EPE | EspH | 4 | CC BY (gold) | https://doi.org/10.1080/19490976.2025.2595775 |
| `PMC12724140` | 2025 | `pathogen_animal` | Edwardsiella piscicida strain PPD130/91 | EseQ, Orf2873 | 5 | CC BY (gold) | https://doi.org/10.1128/msphere.00520-25 |
| `PMC11771917` | 2025 | `pathogen_plant` | Ralstonia solanacearum strain GMI1000 | RipE1 | 5 | CC BY (gold) | https://doi.org/10.1371/journal.ppat.1012882 |
| `PMC12071340` | 2025 | `pathogen_plant` | Ralstonia solanacearum strain GMI1000 | PopP2 | 5 | CC BY (hybrid) | https://doi.org/10.1111/tpj.70205 |
| `PMC12411717` | 2025 | `pathogen_plant` | Pseudomonas syringae pv. tomato strain DC3000 | AvrPtoB, HopN1 | 5 | CC BY-NC (gold) | https://doi.org/10.1177/25152564251376890 |
| `PMC12774368` | 2025 | `pathogen_plant` | Pseudomonas syringae pv. tomato strain DC3000 | AvrE, HopAA1-2, HopAF1, HopAM1, HopH1, H | 4 | CC BY (gold) | https://doi.org/10.1371/journal.ppat.1013376 |
| `PMC11970910` | 2025 | `symbiont_mutualist` | Sinorhizobium fredii strain NGR234 | NopT | 5 | CC BY (gold) | https://doi.org/10.7554/elife.97196 |
| `PMC12818434` | 2026 | `pathogen_animal` | Shigella flexneri serovar 2a strain 2457T (mT | IpaH1.4, IpaH7.8, IpaH9.8, OspC3, OspF,  | 5 | CC BY (hybrid) | https://doi.org/10.1073/pnas.2510950123 |
| `PMC13092808` | 2026 | `pathogen_animal` | Pseudomonas aeruginosa (15,305 T3SS-positive  | ExoS, ExoT, ExoU, ExsD, ExsE, PopN | 4 | CC BY (hybrid) | https://doi.org/10.1002/pro.70551 |
| `PMC13355344` | 2026 | `pathogen_animal` | Edwardsiella piscicida strain PPD130/91 | EthA | 5 | CC BY (gold) | https://doi.org/10.1186/s13567-026-01814-x |
| `PMC13577494` | 2026 | `pathogen_animal` | Edwardsiella piscicida strain PPD130/91 | EseJ | 5 | CC BY (gold) | https://doi.org/10.1371/journal.ppat.1014260 |
| `PMC13805963` | 2026 | `pathogen_animal` | Chlamydia trachomatis LGV type II strain L2/4 | IncD | 5 | CC BY (gold) | https://doi.org/10.1371/journal.ppat.1014820 |
| `PMC13055249` | 2026 | `pathogen_invertebrate` | Xenorhabdus stockiae strain HN_xs01 | XopA | 5 | CC BY (gold) | https://doi.org/10.1128/spectrum.03871-25 |
| `PMC13276277` | 2026 | `pathogen_plant` | Xanthomonas oryzae pv. oryzicola strain GX01 | XopN | 5 | CC BY-NC (gold) | https://doi.org/10.1111/mpp.70300 |
| `PMC13647096` | 2026 | `pathogen_plant` | Ralstonia solanacearum strain NB-1 | RipAD | 5 | CC BY (hybrid) | https://doi.org/10.1111/tpj.71111 |
| `PMC13804577` | 2026 | `pathogen_plant` | Xanthomonas hortorum pv. cynarae strain CFBP  | ORF474, ORF510, XopAZ | 5 | CC BY (gold) | https://doi.org/10.3390/ijms272210456 |
| `PMC13721975` | 2026 | `symbiont_mutualist` | Sinorhizobium fredii strain HH103 | NopD | 5 | cc-by-nc-nd (hybrid) | https://doi.org/10.1021/acs.jafc.6c07326 |
