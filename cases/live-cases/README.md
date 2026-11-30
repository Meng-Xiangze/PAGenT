# Live cases

This folder is the archive of end-to-end PAGenT agent runs kept in the repository: **82 consecutive cases, `01` through `82`**. Each folder keeps the prompt and a `verified-run.json` record. A submitted pathway also keeps `result.json.gz` and `mechanism.html`.

These 82 runs are the published record for all 54 cells of the polymer × degradation-mode matrix. Six of those cells are negative, control, or boundary records: `54`, `56`, `66`, `67`, `68`, and `69`. Cases `54`, `56`, `66`, and `68` store no elementary pathway. Cases `67` and `69` store a graph that does not carry out the acid chemistry named in the prompt; the notes below record what each graph contains. The remaining runs store a replayed pathway (`generation_reviewed`). Some cells have more than one archived run. This list is separate from the scenario question list in `../scenarios.md` and from the earlier catalog in `../deepseek-cases.md`.

A pathway folder contains `README.md`, `verified-run.json`, `result.json.gz`, and `mechanism.html`. Cases `54`, `56`, and `66` contain `README.md` and `verified-run.json` only. Case `68` contains `README.md`, `verified-run.json`, and `result.json.gz`, and it has no `mechanism.html`.

## Grey cells

`54` ends `not_achievable`: oxygen-free PVC pyrolysis does not reach free phosgene. `56` is the dry BPA-polycarbonate photo-Fries control and ends `no_hit` (no proton source, no accepted pathway). `66` ends `not_achievable`: saturated polyethylene in aqueous base, in the dark and without oxygen, has no alkaline hydrolytic scission. The published polycarbonate records in this archive are `23` (alkaline hydrolysis), `55` (photo-Fries with a proton source), and `56` (dry photo-Fries control).

`67-pe-acid-autocatalytic-infeasible` asked for acid-autocatalytic backbone scission of saturated polyethylene with a trace of acetic acid or HCl, in the dark, under anaerobic conditions, at mild to moderate temperature. The stored graph is an unflagged 5-step thermal radical cascade: `radical.sigma_homolysis`, `radical.H_atom_abstraction`, `radical.acyloxy_decarboxylation`, `radical.H_atom_abstraction`, `radical.beta_scission` (three polymer-window expansions sit beside those steps). The stored net bond-enthalpy change is +333 kJ/mol (`net_dH_bond_kJ_mol` and `net_dH_state_aware_kJ_mol`; no DFT). Photons are 0. Acetic acid is consumed and is absent at the end. HCl takes no chemical step and is still present at the end. Run status is `generation_reviewed`. The exported report notes that initiation is high-barrier homolysis rather than an acid-catalysed event, that HCl has no acid-specific step, and that the acid is not restored. It does not call the cascade unrealistic, and it does not close the case as infeasible.

`68-pbd-alkaline-hydrolysis-infeasible` is a clean negative. Run status is `reported`. The verified-run step list is empty (0 elementary steps). `result.json.gz` has 0 paths and stopped on `wall_time_budget`. There is no `mechanism.html`. The written report concludes that a 1,4-polybutadiene backbone of only C–C and C=C bonds cannot undergo alkaline hydrolytic scission to alcohol or carboxylate ends under aqueous base, in the dark, without oxygen, at mild hydrolysis temperature. The verification replay covers the search dump (1202 events, 0 paths), not an accepted mechanism.

`69-pbd-acid-autocatalytic-control` is a report-versus-graph mismatch. The written report says the chain cut would be β-scission of a backbone carbenium ion, that this step is not in the built-in library, and that thermal σ-homolysis is not acid-catalysed and was not the route used. The stored graph is a 2-step thermal radical scission: `radical.sigma_homolysis`, then `radical.H_atom_abstraction` (three window expansions sit beside those steps). The stored net bond-enthalpy change is +348 kJ/mol. Photons are 0. HCl is idle: it takes no chemical step and is still present at the end. Run status is `generation_reviewed`.

## Disulfide photohomolysis

`78-polydisulfide-photo-homolysis` (archived run `aade2bd9fe0d`, commit `563c274`) passed cleanly in one step after the S–S photohomolysis chromophore rule was added. The stored step is `photo.absorption.disulfide` (`photon_absorption`), with `photons=1` and 0 `verify_step` rejections. One `submit_mechanism` was accepted.

## Cellulose repeat

Cases `64`, `80`, `81`, and `82` use the β-(1→4) D-glucopyranose repeat `OC[C@H]1O[C@@H](O[*:1])[C@H](O)[C@@H](O)C1[*:2]`. Case `52` uses the same β-(1→4) connectivity with stereochemistry left unspecified: `OCC1OC(O[*:1])C(O)C(O)C1[*:2]`. Case `64` is inert thermal 1,2-dehydration across C5–C6 on the stereospecific repeat. The verified alkene is the exocyclic `C5=CH2` on that ring, and water is released.

## Catalog

| # | Folder | Subject |
| --- | --- | --- |
| 01 | [01-pe-radical-co2](01-pe-radical-co2/) | CO₂ from an internal polyethylene radical in the dark |
| 02 | [02-ipp-ketone-end](02-ipp-ketone-end/) | Thermal oxidation of isotactic polypropylene |
| 03 | [03-ps-styrene](03-ps-styrene/) | Thermal release of styrene from polystyrene |
| 04 | [04-plla-lactide](04-plla-lactide/) | Stepwise thermal release of (S,S)-L-lactide from PLLA |
| 05 | [05-pet-terephthalic-acid](05-pet-terephthalic-acid/) | Photo-oxidative release of terephthalic acid from PET |
| 06 | [06-pe-backbone-alkene](06-pe-backbone-alkene/) | Thermal formation of a backbone double bond in polyethylene |
| 07 | [07-pp-backbone-alkene](07-pp-backbone-alkene/) | Thermal formation of a backbone double bond in polypropylene |
| 08 | [08-pmma-mma](08-pmma-mma/) | Thermal release of methyl methacrylate from PMMA |
| 09 | [09-pmma-radical-mma](09-pmma-radical-mma/) | Thermal backbone cleavage of PMMA and release of MMA |
| 10 | [10-pvc-hcl](10-pvc-hcl/) | Thermal dehydrochlorination of PVC releasing HCl |
| 11 | [11-ptfe-tfe](11-ptfe-tfe/) | Thermal depolymerization of PTFE releasing tetrafluoroethylene |
| 12 | [12-disulfide-ss](12-disulfide-ss/) | Thermal cleavage of a backbone disulfide to thiyl radicals |
| 13 | [13-pe-hydroperoxide](13-pe-hydroperoxide/) | Thermo-oxidative formation of a backbone hydroperoxide on polyethylene |
| 14 | [14-pdms-formaldehyde](14-pdms-formaldehyde/) | Thermo-oxidative release of formaldehyde from poly(dimethylsiloxane) |
| 15 | [15-pmma-photo-mma](15-pmma-photo-mma/) | Photochemical release of methyl methacrylate from poly(methyl methacrylate) |
| 16 | [16-pet-photo-tpa](16-pet-photo-tpa/) | Photo-oxidative release of terephthalic acid from poly(ethylene terephthalate) |
| 17 | [17-pla-acid-hydrolysis](17-pla-acid-hydrolysis/) | Acid-catalyzed hydrolysis of poly(lactic acid) to free lactic acid |
| 18 | [18-pa6-acid-hydrolysis](18-pa6-acid-hydrolysis/) | Acid-catalyzed hydrolysis of nylon 6 (PA6) to carboxylic acid and ammonium termini |
| 19 | [19-pu-acid-hydrolysis](19-pu-acid-hydrolysis/) | Acid-catalyzed hydrolysis of a polyurethane (PU) urethane linkage to a hydroxyl terminus |
| 20 | [20-pdms-acid-hydrolysis](20-pdms-acid-hydrolysis/) | Re-run against a stricter silanol-terminus predicate |
| 21 | [21-pla-alkaline-hydrolysis](21-pla-alkaline-hydrolysis/) | Alkaline hydrolysis of poly(lactic acid) to free lactate |
| 22 | [22-pet-alkaline-hydrolysis](22-pet-alkaline-hydrolysis/) | Alkaline hydrolysis of poly(ethylene terephthalate) to free terephthalate |
| 23 | [23-bpa-pc-alkaline-hydrolysis](23-bpa-pc-alkaline-hydrolysis/) | Alkaline hydrolysis of bisphenol-A polycarbonate to a phenoxide terminus |
| 24 | [24-pbat-alkaline-hydrolysis](24-pbat-alkaline-hydrolysis/) | Alkaline hydrolysis of a PBAT backbone ester to a carboxylate terminus and a hydroxyl terminus |
| 25 | [25-pbd-singlet-oxygen-hydroperoxide](25-pbd-singlet-oxygen-hydroperoxide/) | Singlet-oxygen ene reaction on a polybutadiene chain to a chain-bound allylic hydroperoxide |
| 26 | [26-diene-singlet-oxygen-endoperoxide](26-diene-singlet-oxygen-endoperoxide/) | Cyclic endoperoxide from singlet oxygen and a conjugated diene |
| 27 | [27-pvc-moist-dehydrochlorination](27-pvc-moist-dehydrochlorination/) | Release of HCl or a backbone double bond from moist, alkaline PVC |
| 28 | [28-pvac-acetic-acid](28-pvac-acetic-acid/) | Thermal release of acetic acid from poly(vinyl acetate) |
| 29 | [29-pe-ketone-norrish-ii-scission](29-pe-ketone-norrish-ii-scission/) | Norrish type II scission of a polyethylene ketone |
| 30 | [30-pdms-alkaline-hydrolysis](30-pdms-alkaline-hydrolysis/) | Alkaline hydrolysis of PDMS to silanolate or silanol chain ends |
| 31 | [31-thioether-singlet-oxygen-sulfoxide](31-thioether-singlet-oxygen-sulfoxide/) | Singlet-oxygen oxidation of a backbone thioether to a sulfoxide |
| 32 | [32-pe-humid-air-carboxylic-acid](32-pe-humid-air-carboxylic-acid/) | Carboxylic acid from hydroperoxidized polyethylene in humid air |
| 33 | [33-polyene-ring-or-h2](33-polyene-ring-or-h2/) | Ring closure or hydrogen release from a conjugated polyene |
| 34 | [34-pe-ketone-norrish-i-scission](34-pe-ketone-norrish-i-scission/) | Norrish type I scission of a polyethylene ketone |
| 35 | [35-pvc-hcl-autocatalytic-zip](35-pvc-hcl-autocatalytic-zip/) | Hydrogen chloride lengthening a conjugated polyene on PVC |
| 36 | [36-cellulose-acetate-vinegar-syndrome](36-cellulose-acetate-vinegar-syndrome/) | Acetic acid cleaving another acetate group on cellulose acetate |
| 37 | [37-pet-carboxyl-autocatalytic-hydrolysis](37-pet-carboxyl-autocatalytic-hydrolysis/) | PET ester cleavage led by an existing carboxylic-acid end |
| 38 | [38-pe-infectious-hydroperoxide](38-pe-infectious-hydroperoxide/) | A polyethylene hydroperoxide formed beside a small-molecule hydroperoxide |
| 39 | [39-nylon6-acetic-acid-cross-infection](39-nylon6-acetic-acid-cross-infection/) | Acetic-acid cleavage of a nylon-6 amide in moist air |
| 40 | [40-pbd-ozone-aldehyde-end](40-pbd-ozone-aldehyde-end/) | Ozone cleavage of polybutadiene to an aldehyde chain end |
| 41 | [41-pom-acid-formaldehyde](41-pom-acid-formaldehyde/) | Acid-catalyzed release of formaldehyde from a polyoxymethylene hemiacetal end |
| 42 | [42-pp-thermo-oxidation-tertiary-hydroperoxide](42-pp-thermo-oxidation-tertiary-hydroperoxide/) | Thermo-oxidative formation of a tertiary hydroperoxide on polypropylene |
| 43 | [43-ps-photo-oxidation-benzylic-hydroperoxide](43-ps-photo-oxidation-benzylic-hydroperoxide/) | Photo-oxidative formation of a benzylic hydroperoxide on polystyrene |
| 44 | [44-pva-thermal-dehydration](44-pva-thermal-dehydration/) | Thermal dehydration of poly(vinyl alcohol) |
| 45 | [45-nr-thermo-oxidation-allylic-hydroperoxide](45-nr-thermo-oxidation-allylic-hydroperoxide/) | Thermo-oxidative formation of an allylic hydroperoxide on natural rubber |
| 46 | [46-peo-thermo-oxidation-alpha-alkoxy-hydroperoxide](46-peo-thermo-oxidation-alpha-alkoxy-hydroperoxide/) | Thermo-oxidative formation of an α-alkoxy hydroperoxide on poly(ethylene oxide) |
| 47 | [47-pla-thermo-oxidation-methine-hydroperoxide](47-pla-thermo-oxidation-methine-hydroperoxide/) | Thermo-oxidative formation of a methine hydroperoxide on PLA |
| 48 | [48-pa66-alkaline-hydrolysis](48-pa66-alkaline-hydrolysis/) | Alkaline hydrolysis of nylon 6,6 to a carboxylate chain end |
| 49 | [49-pet-thermal-vinyl-ester-end](49-pet-thermal-vinyl-ester-end/) | Anaerobic thermal scission of PET to a vinyl ester end and a carboxylic acid end |
| 50 | [50-pu-thermal-isocyanate-release](50-pu-thermal-isocyanate-release/) | Thermal dissociation of a polyurethane linkage to isocyanate and alcohol ends |
| 51 | [51-pmma-alkaline-hydrolysis-methanol](51-pmma-alkaline-hydrolysis-methanol/) | Alkaline hydrolysis of PMMA side-chain esters to methanol |
| 52 | [52-cellulose-acid-glycosidic-hydrolysis](52-cellulose-acid-glycosidic-hydrolysis/) | Acid hydrolysis of a cellulose glycosidic bond |
| 53 | [53-pp-hydroxyl-radical-scission](53-pp-hydroxyl-radical-scission/) | Hydroxyl-radical attack on polypropylene leading to chain scission |
| 54 | [54-pvc-anaerobic-phosgene-infeasible](54-pvc-anaerobic-phosgene-infeasible/) | No route from oxygen-free PVC pyrolysis to phosgene |
| 55 | [55-bpa-pc-photo-fries-acidic-water](55-bpa-pc-photo-fries-acidic-water/) | Photo-Fries rearrangement of BPA polycarbonate with a proton source present |
| 56 | [56-bpa-pc-photo-fries-dry-control](56-bpa-pc-photo-fries-dry-control/) | Photo-Fries rearrangement of dry BPA polycarbonate with no proton source (control) |
| 57 | [57-pvdf-thermal-hf](57-pvdf-thermal-hf/) | Thermal release of hydrogen fluoride from PVDF |
| 58 | [58-pan-ia-thermal-nitrile-cyclization](58-pan-ia-thermal-nitrile-cyclization/) | Itaconic acid-initiated nitrile cyclization in an acrylonitrile–itaconic acid copolymer |
| 59 | [59-pvc-thermo-oxidation-hydroperoxide](59-pvc-thermo-oxidation-hydroperoxide/) | Thermo-oxidative formation of a backbone hydroperoxide on PVC |
| 60 | [60-pa6-thermo-oxidation-hydroperoxide](60-pa6-thermo-oxidation-hydroperoxide/) | Thermo-oxidative formation of an N-vicinal hydroperoxide on polyamide 6 |
| 61 | [61-pmma-thermo-oxidation-hydroperoxide](61-pmma-thermo-oxidation-hydroperoxide/) | Thermo-oxidative formation of a hydroperoxide on PMMA |
| 62 | [62-pet-hydroxyl-radical-scission](62-pet-hydroxyl-radical-scission/) | Hydroxyl-radical-initiated oxidative chain scission of PET |
| 63 | [63-peo-thermal-scission](63-peo-thermal-scission/) | Inert thermal radical chain scission of poly(ethylene oxide) |
| 64 | [64-cellulose-thermal-dehydration](64-cellulose-thermal-dehydration/) | Inert thermal dehydration of β-(1→4)-cellulose to an unsaturated anhydroglucose ring |
| 65 | [65-nr-photo-oxidation-hydroperoxide](65-nr-photo-oxidation-hydroperoxide/) | Photo-oxidative formation of an allylic hydroperoxide on natural rubber |
| 66 | [66-pe-alkaline-hydrolysis-infeasible](66-pe-alkaline-hydrolysis-infeasible/) | Negative control: alkaline hydrolytic chain scission of saturated polyethylene |
| 67 | [67-pe-acid-autocatalytic-infeasible](67-pe-acid-autocatalytic-infeasible/) | Acid-autocatalytic backbone scission of saturated polyethylene |
| 68 | [68-pbd-alkaline-hydrolysis-infeasible](68-pbd-alkaline-hydrolysis-infeasible/) | Alkaline hydrolytic backbone scission of 1,4-polybutadiene |
| 69 | [69-pbd-acid-autocatalytic-control](69-pbd-acid-autocatalytic-control/) | Acid-autocatalytic degradation of 1,4-polybutadiene |
| 70 | [70-pvc-photo-dehydrochlorination](70-pvc-photo-dehydrochlorination/) | UV photolysis of PVC to HCl and a backbone alkene |
| 71 | [71-pvc-hydroxyl-radical-oxidation](71-pvc-hydroxyl-radical-oxidation/) | Hydroxyl-radical oxidation of PVC to a backbone hydroperoxide |
| 72 | [72-pvac-acetic-acid-autocatalysis](72-pvac-acetic-acid-autocatalysis/) | Acetic-acid-assisted deacetylation of PVAc |
| 73 | [73-pmma-hydroxyl-radical-scission](73-pmma-hydroxyl-radical-scission/) | Hydroxyl-radical oxidation or scission of PMMA |
| 74 | [74-pa6-hydroxyl-radical-oxidation](74-pa6-hydroxyl-radical-oxidation/) | Hydroxyl-radical formation of an N-vicinal hydroperoxide on PA6 |
| 75 | [75-peo-photo-oxidation-hydroperoxide](75-peo-photo-oxidation-hydroperoxide/) | Photo-oxidative formation of an α-ether hydroperoxide on PEO |
| 76 | [76-pom-acid-hydrolysis-formaldehyde](76-pom-acid-hydrolysis-formaldehyde/) | Acid hydrolysis of POM to free formaldehyde |
| 77 | [77-peo-hydroxyl-radical-scission](77-peo-hydroxyl-radical-scission/) | Hydroxyl-radical oxidation or scission of PEO |
| 78 | [78-polydisulfide-photo-homolysis](78-polydisulfide-photo-homolysis/) | UV photohomolysis of an aliphatic polydisulfide to thiyl ends |
| 79 | [79-pdms-acid-autocatalytic-cleavage](79-pdms-acid-autocatalytic-cleavage/) | Acid-catalyzed siloxane cleavage of PDMS with catalyst regeneration |
| 80 | [80-cellulose-thermo-oxidation-hydroperoxide](80-cellulose-thermo-oxidation-hydroperoxide/) | Thermo-oxidative formation of a ring-carbon hydroperoxide on β-(1→4)-cellulose |
| 81 | [81-cellulose-photo-oxidation-hydroperoxide](81-cellulose-photo-oxidation-hydroperoxide/) | Photo-oxidative formation of a ring-carbon hydroperoxide on β-(1→4)-cellulose |
| 82 | [82-cellulose-hydroxyl-radical-oxidation](82-cellulose-hydroxyl-radical-oxidation/) | Hydroxyl-radical oxidation of β-(1→4)-cellulose |
