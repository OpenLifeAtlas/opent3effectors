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

## Curated Versions of Record (193 papers)

| Paper ID | Year | Interaction Mode | Bacterial Species | Effector(s) | Claims | License / OA | URL |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `PMC2151192` | 1999 | `pathogen_animal` | Shigella flexneri strain M90T | IpaA, IpaB, IpaC, IpaD, IpgD | 5 | CC BY-NC-SA (green) | https://doi.org/10.1083/jcb.147.3.683 |
| `PMC2195683` | 1999 | `pathogen_animal` | Yersinia pseudotuberculosis | YopH | 4 | CC BY-NC-SA (bronze) | https://doi.org/10.1084/jem.190.9.1343 |
| `PMC59585` | 2001 | `pathogen_animal` | Yersinia pseudotuberculosis YPIII/pIBlEG (yop | Yop effectors, YopB, YopE, YopH, YopJ | 5 | check source (gold) | https://doi.org/10.1186/1471-2180-1-22 |
| `PMC204495` | 2003 | `pathogen_animal` | Salmonella enterica serovar Typhimurium strai | SseG, SseI, SseJ | 5 | check source (green) | https://doi.org/10.1093/emboj/cdg517 |
| `PMC2172230` | 2004 | `pathogen_animal` | Escherichia coli EPEC O127:H6 strain JPN15/pM | Tir | 5 | CC BY-NC-SA (green) | https://doi.org/10.1083/jcb.200306032 |
| `PMC2212976` | 2005 | `pathogen_animal` | Yersinia pseudotuberculosis | YopJ | 5 | CC BY-NC-SA (bronze) | https://doi.org/10.1084/jem.20051194 |
| `PMC1797620` | 2007 | `pathogen_animal` | Shigella flexneri serotype 2a strain 2457T | OspF | 5 | cc-by (gold) | https://doi.org/10.1371/journal.ppat.0030021 |
| `PMC1885946` | 2007 | `pathogen_animal` | Salmonella enterica serovar Typhimurium | PipB2, SifA, SipA | 5 | cc-by (hybrid) | https://doi.org/10.1016/j.chom.2007.02.001 |
| `PMC2064658` | 2007 | `pathogen_animal` | enteropathogenic Escherichia coli (EPEC) stra | EspF | 5 | CC BY-NC-SA (green) | https://doi.org/10.1083/jcb.200705021 |
| `PMC2147050` | 2008 | `pathogen_animal` | Yersinia | YopJ | 5 | CC BY (gold) | https://doi.org/10.1371/journal.pone.0001375 |
| `PMC2211553` | 2008 | `pathogen_animal` | Shigella flexneri serotype 2a strain 2457T | IcsA, IcsB, IpaJ, IpgB1, IpgB2, IpgD, Os | 5 | cc-by (gold) | https://doi.org/10.1371/journal.ppat.0040009 |
| `PMC2253691` | 2008 | `pathogen_animal` | Salmonella enterica serovar Typhimurium strai | SteC | 5 | CC BY (bronze) | https://doi.org/10.1111/j.1462-5822.2007.01010.x |
| `PMC2268955` | 2008 | `pathogen_animal` | Salmonella enterica serovar Typhimurium strai | SpvC | 5 | CC BY (hybrid) | https://doi.org/10.1111/j.1365-2958.2008.06134.x |
| `PMC2279300` | 2008 | `pathogen_animal` | Chlamydia trachomatis serovar L2 strain LGV-4 | TARP | 5 | CC BY (gold) | https://doi.org/10.1371/journal.ppat.1000014 |
| `PMC2361194` | 2008 | `pathogen_animal` | Yersinia pseudotuberculosis strain IP2666; Ye | YopJ, YopP | 5 | CC BY (gold) | https://doi.org/10.1371/journal.ppat.1000067 |
| `PMC2518712` | 2008 | `pathogen_animal` | Salmonella enterica serovar Typhimurium strai | SopB | 5 | CC BY-NC-SA (hybrid) | https://doi.org/10.1083/jcb.200804131 |
| `PMC2654923` | 2009 | `multi_kingdom_or_general` | Yersinia pseudotuberculosis strain YPIII; Bur | CifBp, CifEc, CifPa, CifPl, CifYp | 5 | CC BY (gold) | https://doi.org/10.1371/journal.pone.0004855 |
| `PMC2686095` | 2009 | `multi_kingdom_or_general` | Vibrio parahaemolyticus | AvrB, VopS | 5 | CC BY (gold) | https://doi.org/10.1371/journal.pone.0005818 |
| `PMC2621354` | 2009 | `pathogen_animal` | Shigella flexneri serotype 5 strain M90T | IpaA, IpaB, IpaC, IpgB1, IpgB2, IpgD | 5 | CC BY (gold) | https://doi.org/10.1371/journal.ppat.1000271 |
| `PMC2637541` | 2009 | `pathogen_animal` | Yersinia pestis | YopH | 5 | CC BY (gold) | https://doi.org/10.1371/journal.pone.0004431 |
| `PMC2724381` | 2009 | `pathogen_animal` | Yersinia pseudotuberculosis strain YPIII | YopE, YopH, YopJ, YopM | 5 | CC BY (gold) | https://doi.org/10.1186/1471-2180-9-138 |
| `PMC2738681` | 2009 | `pathogen_animal` | Yersinia pestis biovar Microtus strain 201 | YopJ, YpkA | 5 | CC BY (gold) | https://doi.org/10.1186/1471-2180-9-178 |
| `PMC2777311` | 2009 | `pathogen_animal` | Salmonella enterica serovar Typhimurium strai | SseI | 5 | CC BY (gold) | https://doi.org/10.1371/journal.ppat.1000671 |
| `PMC2788067` | 2009 | `pathogen_animal` | Bordetella bronchiseptica strain RB50; Bordet | BteA, Plu3217, Plu4750 | 5 | CC BY (bronze) | https://doi.org/10.1111/j.1462-5822.2009.01361.x |
| `PMC2806459` | 2009 | `pathogen_animal` | Bordetella bronchiseptica strain S798 | BopC, BopN | 5 | CC BY-NC-SA (green) | https://doi.org/10.1084/jem.20090494 |
| `PMC2813277` | 2010 | `pathogen_animal` | Enteropathogenic Escherichia coli (EPEC) stra | NleB, NleE | 5 | CC BY (gold) | https://doi.org/10.1371/journal.ppat.1000743 |
| `PMC2869321` | 2010 | `pathogen_animal` | Escherichia coli EPEC O127:H6 strain E2348/69 | NleB, NleE, OspZ | 5 | CC BY (gold) | https://doi.org/10.1371/journal.ppat.1000898 |
| `PMC2888404` | 2010 | `pathogen_animal` | Yersinia pestis / Yersinia pseudotuberculosis | AvrA, YopJ | 5 | CC BY-NC (hybrid) | https://doi.org/10.1074/jbc.m110.126581 |
| `PMC2947998` | 2010 | `pathogen_animal` | Escherichia coli serotype O103:H2 strain E22  | Cif, CifBp | 5 | CC BY (gold) | https://doi.org/10.1371/journal.ppat.1001128 |
| `PMC3002990` | 2010 | `pathogen_animal` | Escherichia coli O157:H7 strain Sakai (EHEC)  | NleC, NleE | 5 | CC BY (gold) | https://doi.org/10.1371/journal.ppat.1001231 |
| `PMC2840663` | 2010 | `pathogen_plant` | Pseudomonas syringae | AvrRpm1, AvrRps4 | 5 | CC BY-NC (hybrid) | https://doi.org/10.1007/s00425-010-1105-1 |
| `PMC2848558` | 2010 | `pathogen_plant` | Pseudomonas syringae pv. syringae A2 (deliver | AvrRps4, AvrRpt2, HopZ1a, HopZ1b | 5 | CC BY (gold) | https://doi.org/10.1371/journal.pgen.1000894 |
| `PMC2987829` | 2010 | `pathogen_plant` | Ralstonia solanacearum strain GMI1000 (ΔpopP2 | PopP2 | 5 | CC BY (gold) | https://doi.org/10.1371/journal.ppat.1001202 |
| `PMC3121800` | 2011 | `pathogen_animal` | Chlamydia trachomatis L2/434/Bu | IncA, IncD, IncE, IncF | 5 | CC BY (gold) | https://doi.org/10.1371/journal.ppat.1002092 |
| `PMC3228805` | 2011 | `pathogen_plant` | Xanthomonas euvesicatoria (Xe) | AvrBs1, AvrBs2, AvrBs3, XopX | 5 | CC BY (gold) | https://doi.org/10.1371/journal.ppat.1002408 |
| `PMC3338577` | 2012 | `pathogen_animal` | Yersinia pestis KIM5 | YopJ, YopP | 5 | CC BY (gold) | https://doi.org/10.1371/journal.pone.0036019 |
| `PMC3372540` | 2012 | `pathogen_animal` | Bordetella bronchiseptica S798 | BspR | 5 | CC BY (gold) | https://doi.org/10.1371/journal.pone.0038925 |
| `PMC3375275` | 2012 | `pathogen_animal` | Salmonella enterica serovar Typhimurium | SifA, SseJ, SseL | 5 | CC BY (gold) | https://doi.org/10.1371/journal.ppat.1002743 |
| `PMC3386239` | 2012 | `pathogen_animal` | Salmonella enterica serovar Typhimurium strai | GogB | 5 | CC BY (gold) | https://doi.org/10.1371/journal.ppat.1002773 |
| `PMC3412798` | 2012 | `pathogen_plant` | Pseudomonas syringae pv. maculicola strain M6 | AvrRpm1, AvrRpt2 | 5 | CC BY (gold) | https://doi.org/10.1371/journal.pone.0042633 |
| `PMC3355095` | 2012 | `symbiont_mutualist` | Rhizobium sp. strain NGR234 | NopM | 5 | CC BY (gold) | https://doi.org/10.1371/journal.ppat.1002707 |
| `PMC3597564` | 2013 | `pathogen_animal` | Escherichia coli O157:H7 strain Sakai | NleF | 5 | CC BY (gold) | https://doi.org/10.1371/journal.pone.0058937 |
| `PMC3723637` | 2013 | `pathogen_animal` | Salmonella enterica serovar Typhimurium strai | SspH2 | 5 | CC BY (gold) | https://doi.org/10.1371/journal.ppat.1003518 |
| `PMC3836246` | 2013 | `pathogen_animal` | Escherichia coli EPEC strain E2348/69 | NleB, NleB1, NleB2 | 5 | TDM (green) | https://doi.org/10.1038/nature12524 |
| `PMC3877132` | 2013 | `pathogen_animal` | Chlamydia trachomatis serovar L2 strain 434/B | IncA | 4 | CC BY (gold) | https://doi.org/10.1371/journal.pone.0083989 |
| `PMC3597551` | 2013 | `pathogen_plant` | Xanthomonas oryzae pv. oryzae strain PXO86 | AvrXa10, AvrXa7, Hax2, PthXo1, PthXo3, P | 5 | CC BY (gold) | https://doi.org/10.1371/journal.pcbi.1002962 |
| `PMC3670860` | 2013 | `pathogen_plant` | Pectobacterium carotovorum subsp. carotovorum | DspE | 5 | CC0 (gold) | https://doi.org/10.1371/journal.pone.0065534 |
| `PMC3681735` | 2013 | `pathogen_plant` | Xanthomonas campestris pv. vesicatoria strain | XopJ | 5 | CC BY (gold) | https://doi.org/10.1371/journal.ppat.1003427 |
| `PMC3760130` | 2013 | `pathogen_plant` | Xanthomonas campestris | AvrBs3 | 5 | CC BY (hybrid) | https://doi.org/10.1107/s0907444913016429 |
| `PMC3784402` | 2013 | `pathogen_plant` | Xanthomonas oryzae pv. oryzae strain BXO1 (ri | XopN, XopQ, XopX, XopZ | 5 | CC BY (gold) | https://doi.org/10.1371/journal.pone.0075867 |
| `PMC3878972` | 2013 | `pathogen_plant` | Ralstonia solanacearum species complex (11 re | RipA1-RipA5, RipAA, RipAJ, RipAM, RipAP, | 5 | CC BY (gold) | https://doi.org/10.1186/1471-2164-14-859 |
| `PMC4239114` | 2014 | `pathogen_animal` | Enteropathogenic Escherichia coli (EPEC) 2348 | NleE | 5 | CC BY (gold) | https://doi.org/10.1371/journal.ppat.1004522 |
| `PMC3937315` | 2014 | `pathogen_plant` | Xanthomonas oryzae pv. oryzicola strain BLS25 | PthXo1, PthXo6, PthXo7, TAL effectors, T | 5 | CC0 (gold) | https://doi.org/10.1371/journal.ppat.1003972 |
| `PMC4110037` | 2014 | `pathogen_plant` | Pseudomonas syringae pv. tomato DC3000 | AvrPtoB | 5 | CC BY (gold) | https://doi.org/10.1371/journal.ppat.1004227 |
| `PMC4211712` | 2014 | `pathogen_plant` | Pseudomonas syringae pv. tomato | AvrPto | 4 | CC BY (gold) | https://doi.org/10.1371/journal.pone.0110807 |
| `PMC4230166` | 2014 | `pathogen_plant` | Pseudomonas syringae pv. tomato DC3000 | AvrRpm1 | 5 | CC BY (gold) | https://doi.org/10.3389/fpls.2014.00639 |
| `PMC4447254` | 2015 | `pathogen_animal` | Shigella flexneri 5a strain M90T-Sm | IcsB, VirA | 5 | CC BY-NC-SA (gold) | https://doi.org/10.1128/mbio.02567-14 |
| `PMC4447348` | 2015 | `pathogen_animal` | Pseudomonas aeruginosa strain PA103 | ExoT | 5 | CC BY (gold) | https://doi.org/10.1371/journal.ppat.1004934 |
| `PMC4474835` | 2015 | `pathogen_animal` | Pseudomonas aeruginosa strain PA99 (PA99Sbla  | ExoS, ExoT | 5 | CC BY (gold) | https://doi.org/10.1371/journal.ppat.1004945 |
| `PMC4527748` | 2015 | `pathogen_animal` | Bordetella bronchiseptica strain S798 ΔbteA Δ | BspR | 5 | CC BY (gold) | https://doi.org/10.1371/journal.pone.0135140 |
| `PMC4363659` | 2015 | `pathogen_plant` | Xanthomonas campestris pv. vesicatoria strain | AvrBs3 | 5 | CC BY (gold) | https://doi.org/10.1371/journal.pone.0120214 |
| `PMC4449550` | 2015 | `pathogen_plant` | Xanthomonas campestris pv. vesicatoria | AvrBsT | 5 | CC BY (hybrid) | https://doi.org/10.1093/jxb/erv147 |
| `PMC4646503` | 2015 | `symbiont_mutualist` | Sinorhizobium (Ensifer) fredii HH103 RifR | NopA, NopB, NopC, NopP, NopX | 5 | CC BY (gold) | https://doi.org/10.1371/journal.pone.0142866 |
| `PMC4825927` | 2016 | `pathogen_animal` | Salmonella enterica serovar Typhimurium strai | SopA | 5 | CC BY (gold) | https://doi.org/10.1371/journal.ppat.1005552 |
| `PMC5135138` | 2016 | `pathogen_animal` | Yersinia pestis strain KIM5 | YopE, YopJ, YopK, YopM | 5 | CC0 (gold) | https://doi.org/10.1371/journal.ppat.1006035 |
| `PMC4871590` | 2016 | `pathogen_plant` | Pantoea stewartii subsp. stewartii | AvrE1, HopM1, WtsE | 5 | CC BY (gold) | https://doi.org/10.1371/journal.ppat.1005609 |
| `PMC4938570` | 2016 | `pathogen_plant` | Xanthomonas oryzae pv. oryzicola strain BLS25 | Arc1, Arc1-Cf, AvrRxo1, AvrRxo1-Cf | 5 | CC BY (gold) | https://doi.org/10.1371/journal.pone.0158856 |
| `PMC5087710` | 2016 | `pathogen_plant` | Xanthomonas oryzae pv. oryzicola | AvrRxo1, AvrRxo2 | 5 | CC BY (hybrid) | https://doi.org/10.1074/jbc.m116.751297 |
| `PMC5127841` | 2016 | `pathogen_plant` | Xanthomonas campestris pv. vesicatoria strain | AvrBsT, AvrRxv, XopC, XopE1, XopG, XopL, | 5 | CC BY (gold) | https://doi.org/10.3389/fpls.2016.01796 |
| `PMC5225938` | 2016 | `pathogen_plant` | Pseudomonas syringae pv. tomato | AaAvrRpt2, AvrRpt2, BpAvrRpt2, CfAvrRpt2 | 5 | CC BY-NC-ND (hybrid) | https://doi.org/10.1080/15592324.2016.1257456 |
| `PMC5241803` | 2017 | `pathogen_animal` | Salmonella enterica serovar Typhimurium strai | SopA | 5 | CC BY (gold) | https://doi.org/10.1038/ncomms14004 |
| `PMC5644667` | 2017 | `pathogen_animal` | Shigella flexneri strain M90T | IpaH9.8 | 5 | CC BY (hybrid) | https://doi.org/10.1016/j.chom.2017.09.007 |
| `PMC5458083` | 2017 | `pathogen_plant` | Xanthomonas citri subsp. malvacearum strains  | AvrB101, AvrB102, AvrB103, AvrB104, AvrB | 5 | CC BY (gold) | https://doi.org/10.1038/ncomms15588 |
| `PMC5491322` | 2017 | `pathogen_plant` | Xanthomonas oryzae pv. oryzicola strain BLS25 | AvrRxo1 | 5 | CC BY (gold) | https://doi.org/10.1371/journal.ppat.1006442 |
| `PMC5539180` | 2017 | `pathogen_plant` | Ralstonia solanacearum (Korean field isolates | PopP2, PopP2Pe_1, PopP2Pe_13, PopP2Pe_2 | 5 | CC BY (gold) | https://doi.org/10.3389/fpls.2017.01330 |
| `PMC5684485` | 2017 | `pathogen_plant` | Xanthomonas campestris pv. vesicatoria strain | AvrBs3, dTALE-2 | 5 | CC BY (gold) | https://doi.org/10.3389/fmicb.2017.02180 |
| `PMC5862521` | 2018 | `pathogen_animal` | Salmonella enterica subsp. enterica serovar T | SipA, SopA, SopB, SopE2 | 5 | CC BY (gold) | https://doi.org/10.1371/journal.ppat.1006925 |
| `PMC5928783` | 2018 | `pathogen_animal` | Chlamydia trachomatis serovar L2 LGV 434 | Tarp | 5 | TDM (bronze) | https://doi.org/10.1016/j.bbrc.2018.04.093 |
| `PMC5962693` | 2018 | `pathogen_animal` | Chlamydia trachomatis serovar D/UW-3/CX | CCA00015, CPn0728, CT622, CTL0886 | 5 | CC BY (gold) | https://doi.org/10.3389/fcimb.2018.00145 |
| `PMC6105885` | 2018 | `pathogen_animal` | Edwardsiella piscicida EIB202 | EseK | 5 | check source (bronze) | https://doi.org/10.1128/iai.00233-18 |
| `PMC6107295` | 2018 | `pathogen_animal` | Salmonella enterica serovar Typhimurium NCTC1 | SseI | 5 | CC BY (gold) | https://doi.org/10.1371/journal.ppat.1007248 |
| `PMC6141617` | 2018 | `pathogen_animal` | Pseudomonas aeruginosa | ExoS, ExoT | 5 | CC BY (gold) | https://doi.org/10.1038/s41467-018-06194-1 |
| `PMC6145893` | 2018 | `pathogen_animal` | Pseudomonas aeruginosa strain PA103ΔUΔT | ExoS | 5 | CC BY (gold) | https://doi.org/10.1038/s41598-018-32491-2 |
| `PMC5805367` | 2018 | `pathogen_plant` | Xanthomonas euvesicatoria strain 85-10 | XopAU | 5 | CC BY (gold) | https://doi.org/10.1371/journal.ppat.1006880 |
| `PMC5809446` | 2018 | `pathogen_plant` | Erwinia amylovora Ea1189 | DspE, Eop1, Eop3, Eop4 | 5 | CC BY (gold) | https://doi.org/10.3389/fmicb.2018.00146 |
| `PMC6243234` | 2018 | `pathogen_plant` | Xanthomonas euvesicatoria; Xanthomonas gardne | AvrBs2, HopQ1, XopQ | 5 | CC BY-NC-ND (hybrid) | https://doi.org/10.1073/pnas.1814856115 |
| `PMC6638172` | 2018 | `pathogen_plant` | Ralstonia pseudosolanacearum strain GMI1000 | RipAX2 | 5 | check source (bronze) | https://doi.org/10.1111/mpp.12724 |
| `PMC6081438` | 2018 | `symbiont_mutualist` | Bradyrhizobium diazoefficiens strain USDA 122 | NopP | 5 | CC BY (gold) | https://doi.org/10.1038/s41467-018-05663-x |
| `PMC6166720` | 2018 | `symbiont_mutualist` | Sinorhizobium sp. strain NGR234 | NopM | 5 | cc-by (hybrid) | https://doi.org/10.1074/jbc.ra118.004444 |
| `PMC6305347` | 2018 | `symbiont_mutualist` | Bradyrhizobium elkanii USDA61 | InnB | 5 | CC BY (gold) | https://doi.org/10.3389/fmicb.2018.03155 |
| `PMC6483047` | 2019 | `pathogen_animal` | Bordetella bronchiseptica strains RB50 and S7 | BspR, BtrA, T3SS-secreted effectors | 5 | CC BY (gold) | https://doi.org/10.1128/msphere.00093-19 |
| `PMC6546311` | 2019 | `pathogen_animal` | Salmonella enterica serovar Typhimurium strai | SifA | 4 | CC BY-NC-ND (gold) | https://doi.org/10.1080/19490976.2018.1506668 |
| `PMC6682159` | 2019 | `pathogen_animal` | Salmonella enterica serovar Typhimurium strai | SL1344_1177, SopB, SopF | 5 | CC BY (gold) | https://doi.org/10.1371/journal.ppat.1007959 |
| `PMC6690169` | 2019 | `pathogen_animal` | Pseudomonas aeruginosa (739 clinical and envi | exoS, exoU, spcS, spcU | 5 | CC BY (gold) | https://doi.org/10.1093/gbe/evz119 |
| `PMC6751064` | 2019 | `pathogen_animal` | enteropathogenic Escherichia coli (EPEC) | NleA, Tir | 5 | CC BY (gold) | https://doi.org/10.1128/mbio.02074-19 |
| `PMC6901223` | 2019 | `pathogen_animal` | Salmonella enterica serovar Typhimurium strai | SPI-2 effectors, SpvB, SpvC, SrfH | 4 | CC BY (gold) | https://doi.org/10.1371/journal.pone.0226126 |
| `PMC6918077` | 2019 | `pathogen_animal` | Vibrio parahaemolyticus strain RIMD2210633 (s | T3SS2 effectors, VopC | 5 | CC BY (gold) | https://doi.org/10.1128/mbio.02608-19 |
| `PMC6953433` | 2019 | `pathogen_animal` | Salmonella enterica serovar Typhimurium strai | SteE | 5 | cc-by (hybrid) | https://doi.org/10.1016/j.chom.2019.11.002 |
| `PMC6385969` | 2019 | `pathogen_plant` | Pseudomonas syringae (multiple pathovars: Pto | AvrE, HopAA1, HopAA1-1, HopAA1-2, HopAD1 | 5 | CC BY (gold) | https://doi.org/10.1534/g3.118.200877 |
| `PMC6715614` | 2019 | `pathogen_plant` | Ralstonia solanacearum strain RS1000 | RipAA, RipB, RipBBK, RipP1 | 5 | CC BY (gold) | https://doi.org/10.1111/mpp.12824 |
| `PMC6726739` | 2019 | `pathogen_plant` | Pseudomonas syringae pv. tomato (Pto) strain  | AvrPtoB | 5 | CC BY (gold) | https://doi.org/10.3389/fpls.2019.01027 |
| `PMC6829252` | 2019 | `pathogen_plant` | Xanthomonas axonopodis pv. citri strain XW19 | XopAI | 5 | CC BY (gold) | https://doi.org/10.3390/ijms20205085 |
| `PMC6856769` | 2019 | `pathogen_plant` | Xanthomonas oryzae pv. oryzae strain BXO43 | XopQ | 5 | CC BY (gold) | https://doi.org/10.1111/mpp.12807 |
| `PMC6928842` | 2019 | `pathogen_plant` | Ralstonia solanacearum strain RS1000 | RipA5, RipAC, RipAL, RipAP, RipAR, RipAU | 5 | CC BY (gold) | https://doi.org/10.3390/ijms20235992 |
| `PMC6978387` | 2020 | `pathogen_animal` | Citrobacter rodentium strain DBS100; Escheric | NleB, NleB1, NleB2, SseK1, SseK2, SseK3 | 5 | CC BY (gold) | https://doi.org/10.1038/s41598-020-58062-y |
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
| `PMC8062453` | 2021 | `pathogen_plant` | Erwinia amylovora strain Ea1189 | AvrRpt2EA | 4 | CC BY (gold) | https://doi.org/10.1038/s41598-021-88032-x |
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
| `PMC9728880` | 2022 | `pathogen_animal` | Salmonella enterica serovar Pullorum strain C | IpaJ | 5 | CC BY (gold) | https://doi.org/10.1371/journal.ppat.1011005 |
| `PMC8745740` | 2022 | `pathogen_plant` | Pseudomonas syringae pv. actinidiae strain M2 | HopAU1 | 5 | CC BY (gold) | https://doi.org/10.3390/ijms23010508 |
| `PMC8995061` | 2022 | `pathogen_plant` | Xanthomonas oryzae pv. oryzae BXO43 | AvrBs2, XopG, XopP, XopQ, XopU, XopV, Xo | 5 | CC BY-NC (gold) | https://doi.org/10.1111/mpp.13184 |
| `PMC9048924` | 2022 | `pathogen_plant` | Xanthomonas campestris pv. vesicatoria 85-10 | XopS | 5 | CC BY (hybrid) | https://doi.org/10.1093/plcell/koac032 |
| `PMC9135338` | 2022 | `pathogen_plant` | Pseudomonas syringae pv. maculicola ES4326 | AvrE1aa, AvrE1o, AvrE1x, AvrPto1, AvrPto | 5 | CC BY (gold) | https://doi.org/10.1371/journal.ppat.1010541 |
| `PMC9251433` | 2022 | `pathogen_plant` | Xanthomonas oryzae pv. oryzicola strain RS105 | AvrRxo1 | 5 | CC BY-NC-ND (gold) | https://doi.org/10.1016/j.xplc.2022.100324 |
| `PMC9184740` | 2022 | `symbiont_mutualist` | Sinorhizobium fredii strain HH103 | NopAA | 5 | CC BY (gold) | https://doi.org/10.3389/fgene.2022.889795 |
| `PMC9343005` | 2022 | `symbiont_mutualist` | Sinorhizobium sp. NGR234 | NopT | 5 | check source (bronze) | https://doi.org/10.1093/plphys/kiac205 |
| `PMC10115629` | 2023 | `pathogen_animal` | Shigella flexneri | IpaH7.8 | 5 | CC BY (hybrid) | https://doi.org/10.1038/s41586-023-05832-z |
| `PMC10193975` | 2023 | `pathogen_animal` | Chlamydia trachomatis serovar L2 (LGV 434/Bu) | CT105, CTL0360, CteG | 5 | CC BY (hybrid) | https://doi.org/10.1073/pnas.2303487120 |
| `PMC10239501` | 2023 | `pathogen_animal` | Salmonella enterica serovar Typhimurium ATCC  | SseK1 | 5 | CC BY (gold) | https://doi.org/10.1038/s41598-023-36057-9 |
| `PMC10353436` | 2023 | `pathogen_animal` | Chlamydia trachomatis serovar L2 (LGV 434/Bu) | CT131, CT149, CT392, CT460, CT537, CT584 | 5 | check source (green) | https://doi.org/10.1128/iai.00491-22 |
| `PMC10714789` | 2023 | `pathogen_animal` | Edwardsiella ictaluri WT strain 93–146 | EseN | 5 | CC BY (gold) | https://doi.org/10.1128/spectrum.03003-23 |
| `PMC9813358` | 2023 | `pathogen_animal` | Shigella flexneri M90T | IpaH7.8 | 5 | CC BY (gold) | https://doi.org/10.1038/s41467-022-35725-0 |
| `PMC9980482` | 2023 | `pathogen_animal` | Salmonella enterica serovar Typhimurium strai | SopF | 5 | CC BY (gold) | https://doi.org/10.1080/19490976.2023.2180315 |
| `PMC10232776` | 2023 | `pathogen_plant` | Ralstonia solanacearum GMI1000 | RipAA | 4 | CC BY (gold) | https://doi.org/10.3389/fmicb.2023.1179824 |
| `PMC10273071` | 2023 | `pathogen_plant` | Ralstonia solanacearum strain UW551 | RipAS | 5 | CC BY (gold) | https://doi.org/10.1093/hr/uhad087 |
| `PMC10423332` | 2023 | `pathogen_plant` | Ralstonia solanacearum strain GMI1000 | RipD, RipE1 | 5 | CC BY-NC (gold) | https://doi.org/10.1111/mpp.13360 |
| `PMC10511319` | 2023 | `pathogen_plant` | Erwinia amylovora strain Ea273; Pseudomonas s | AvrE, DspE, WtsE | 5 | CC BY (hybrid) | https://doi.org/10.1038/s41586-023-06531-5 |
| `PMC10779406` | 2023 | `pathogen_plant` | Ralstonia solanacearum strain GMI1000 | RipAW | 5 | CC BY (gold) | https://doi.org/10.3390/ijms25010183 |
| `PMC9806647` | 2023 | `pathogen_plant` | Xanthomonas campestris pv. vesicatoria strain | XopQ | 5 | CC BY-NC-ND (hybrid) | https://doi.org/10.1093/plphys/kiac481 |
| `PMC10517198` | 2023 | `symbiont_mutualist` | Mesorhizobium huakuii strain 7653R | NopP | 5 | CC BY (hybrid) | https://doi.org/10.1093/plphys/kiad318 |
| `PMC10671193` | 2023 | `symbiont_mutualist` | Sinorhizobium fredii HH103 | NopC, NopL, NopT | 4 | CC BY (gold) | https://doi.org/10.3390/ijms242216521 |
| `PMC10877990` | 2024 | `pathogen_animal` | Salmonella enterica serovar Typhimurium strai | SipA | 5 | CC BY (gold) | https://doi.org/10.1080/19490976.2024.2316932 |
| `PMC11021425` | 2024 | `pathogen_animal` | Salmonella enterica serovar Typhimurium strai | SteC | 5 | CC BY (gold) | https://doi.org/10.1038/s44318-024-00076-7 |
| `PMC11253597` | 2024 | `pathogen_animal` | Salmonella enterica serovar Enteritidis strai | D24359_01053, STM2779, SseM, SseMSEN | 5 | CC BY (gold) | https://doi.org/10.1128/mbio.01128-24 |
| `PMC11591379` | 2024 | `pathogen_animal` | Vibrio alginolyticus strain HY9901 | VopS | 5 | CC BY (gold) | https://doi.org/10.3390/ani14223250 |
| `PMC11633230` | 2024 | `pathogen_animal` | Bordetella bronchiseptica strain RB50; Bordet | BteA | 5 | CC BY (gold) | https://doi.org/10.1128/mbio.01925-24 |
| `PMC10866546` | 2024 | `pathogen_plant` | Pseudomonas syringae | AvrB | 5 | CC BY (gold) | https://doi.org/10.1126/sciadv.add5108 |
| `PMC10909901` | 2024 | `pathogen_plant` | Xanthomonas campestris pv. campestris strain  | XopJ6, XopJ6CN13 | 5 | CC BY-NC-ND (gold) | https://doi.org/10.1016/j.isci.2024.109224 |
| `PMC11050401` | 2024 | `pathogen_plant` | Pseudomonas syringae pv. tomato strain DC3000 | AvrRpm1 | 4 | CC BY (gold) | https://doi.org/10.3390/genes15040499 |
| `PMC11298624` | 2024 | `pathogen_plant` | Ralstonia solanacearum strain FJ1003 | RipAF1 | 5 | CC BY (gold) | https://doi.org/10.1093/hr/uhae162 |
| `PMC11321762` | 2024 | `pathogen_plant` | Xanthomonas citri subsp. citri strain 29-1 | PthA4 | 5 | CC BY (gold) | https://doi.org/10.7554/elife.91684 |
| `PMC11723619` | 2024 | `pathogen_plant` | Ralstonia solanacearum strain K60 | RipU, RipUK60 | 5 | CC0 (gold) | https://doi.org/10.1371/journal.ppat.1012814 |
| `PMC11239682` | 2024 | `symbiont_mutualist` | Sinorhizobium fredii strain HH103 | NopL | 5 | CC BY (gold) | https://doi.org/10.1038/s41467-024-50228-w |
| `PMC11261895` | 2024 | `symbiont_mutualist` | Mycetohabitans spp. (M. rhizoxinica B1, B12,  | AvrBs3, AvrBs4, AvrXa10, Brg11, Btl, Btl | 5 | CC BY (gold) | https://doi.org/10.1099/mgen.0.001261 |
| `PMC11685577` | 2024 | `symbiont_mutualist` | Bradyrhizobium sp. DOA9 | SkP48, p0490, p0871, p0903 | 5 | CC BY-NC-ND (gold) | https://doi.org/10.1038/s41598-024-78913-2 |
| `PMC11796264` | 2025 | `pathogen_animal` | Lawsonia intracellularis | LI0758 | 5 | CC BY (gold) | https://doi.org/10.1186/s13567-025-01461-8 |
| `PMC11898728` | 2025 | `pathogen_animal` | Vibrio cholerae O39 serogroup strain AM-19226 | VopX | 5 | CC BY (gold) | https://doi.org/10.1128/mbio.03018-24 |
| `PMC12494976` | 2025 | `pathogen_animal` | Edwardsiella piscicida strain PPD130/91 | EseJ | 5 | CC BY-NC-ND (gold) | https://doi.org/10.1038/s42003-025-08823-0 |
| `PMC12537862` | 2025 | `pathogen_animal` | Bordetella bronchiseptica strain RB50 | BteA | 5 | CC BY (gold) | https://doi.org/10.1038/s42003-025-08884-1 |
| `PMC12688225` | 2025 | `pathogen_animal` | Escherichia coli O127:H6 strain E2348/69 (EPE | EspH | 4 | CC BY (gold) | https://doi.org/10.1080/19490976.2025.2595775 |
| `PMC12724140` | 2025 | `pathogen_animal` | Edwardsiella piscicida strain PPD130/91 | EseQ, Orf2873 | 5 | CC BY (gold) | https://doi.org/10.1128/msphere.00520-25 |
| `PMC11771917` | 2025 | `pathogen_plant` | Ralstonia solanacearum strain GMI1000 | RipE1 | 5 | CC BY (gold) | https://doi.org/10.1371/journal.ppat.1012882 |
| `PMC12071340` | 2025 | `pathogen_plant` | Ralstonia solanacearum strain GMI1000 | PopP2 | 5 | CC BY (hybrid) | https://doi.org/10.1111/tpj.70205 |
| `PMC12341878` | 2025 | `pathogen_plant` | Pseudomonas syringae pv. tomato strain DC3000 | AvrPto | 5 | CC BY (gold) | https://doi.org/10.1093/ismejo/wraf145 |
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
| `PMC13378167` | 2026 | `pathogen_plant` | Pseudomonas syringae | AvrRpt2 | 5 | CC BY (hybrid) | https://doi.org/10.1093/plcell/koag204 |
| `PMC13647096` | 2026 | `pathogen_plant` | Ralstonia solanacearum strain NB-1 | RipAD | 5 | CC BY (hybrid) | https://doi.org/10.1111/tpj.71111 |
| `PMC13804577` | 2026 | `pathogen_plant` | Xanthomonas hortorum pv. cynarae strain CFBP  | ORF474, ORF510, XopAZ | 5 | CC BY (gold) | https://doi.org/10.3390/ijms272210456 |
| `PMC13721975` | 2026 | `symbiont_mutualist` | Sinorhizobium fredii strain HH103 | NopD | 5 | cc-by-nc-nd (hybrid) | https://doi.org/10.1021/acs.jafc.6c07326 |
