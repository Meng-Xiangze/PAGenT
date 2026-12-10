# Live cases

This catalog lists 89 cases, numbered `01` through `89`, grouped into eight mechanism blocks.

Each archived case folder holds only `session.json` and `decisions.jsonl`.

On 2026-12-07 a serial run used model DeepSeek-V4.1-Flash, with thinking enabled and reasoning effort Low. The archive is under `deepseek-v4.1-flash_low/`. That batch still used the pre-superoxide 86-case numbering, so its stabilizer cases (then `82`–`86`) are stored here as `85`–`89`. Status counts below use the batch's own numbers. `reported` means only that the model submitted a pathway, not that the chemistry was judged correct.

- reported: 72 from the serial batch, plus five replacement runs for `47`, `49`, `51`, `55`, `68` (see below), plus superoxide cases `82`–`84` (see below), plus the Denney two-step rerun of archive `87` (see below)
- not_achievable: 7 — run `06`, `12`, `26`, `40`, `41`, `42`, `43`; stored as produced
- waiting_user: 1 — run `10`; stored as produced

Later on 2026-12-07 the five Connection-error cases from the serial batch (`47`, `49`, `51`, `55`, `68`) were fully rerun from new sessions under the same model DeepSeek-V4.1-Flash, thinking on, reasoning effort Low. Their folders under `deepseek-v4.1-flash_low/` now hold those new runs (`session.json`, `decisions.jsonl` only). All five ended as reported.

Later on 2026-12-07, after that 86-case serial batch finished, superoxide cases `82`–`84` were run from new sessions under the same model DeepSeek-V4.1-Flash, thinking on, reasoning effort Low. Their folders under `deepseek-v4.1-flash_low/` hold those runs (`session.json`, `decisions.jsonl` only). All three ended as reported.

Later on 2026-12-07, after the phosphite + ROOH card was split into the two Denney elementary steps (`phosphite_hydroperoxide_ion_pair` then `hydroxyphosphonium_alkoxide_proton_transfer`), archive case `87` was rerun from a new session under the same model DeepSeek-V4.1-Flash, thinking on, reasoning effort Low. That run ended as reported, using those two elementary steps. On 2026-12-08, archive `87` under `deepseek-v4.1-flash_low/` was replaced with that rerun (`session.json`, `decisions.jsonl` only); the original serial-batch not_achievable run was deleted.

Later on 2026-12-07 a serial run used model DeepSeek-V4-Pro, with thinking enabled and reasoning effort Max. The archive is under `deepseek-v4-pro_max/`. All 89 cases are stored there (`session.json`, `decisions.jsonl` only). `reported` means only that the model submitted a pathway, not that the chemistry was judged correct.

- reported: 84
- not_achievable: 4 — `06`, `40`, `41`, `42`; stored as produced
- waiting_user: 1 — `43`; stored as produced

The case `03` folder holds the original finished run only; a later follow-up dialogue in that session is not archived.

On 2026-12-08 a trial run used model GLM-5.3-Flash, with thinking enabled and reasoning effort max. The archive is under `glm-5.3-flash_max/`. All 89 cases are stored there (`session.json`, `decisions.jsonl` only). `reported` means only that the model submitted a pathway, not that the chemistry was judged correct.

- reported: 82
- needs_attention: 2 — `04`, `55`; the model returned no content after a single reasoning stream; stored as produced
- timeout: 1 — `43`; stopped at the one-hour limit while the model was still reasoning; stored as produced
- not_achievable: 3 — `40`, `41`, `42`; stored as produced
- waiting_user: 1 — `06`; stored as produced

Cases `20` and `64` were rerun from new sessions under the same model and settings; their folders hold the new runs, and both ended as reported. The earlier attempts were deleted.

On 2026-12-09 a trial run used model qwen3.8-flash, with thinking enabled and reasoning effort xhigh. The archive is under `qwen3.8-flash_xhigh/`. All 89 cases are stored there (`session.json`, `decisions.jsonl` only). `reported` means only that the model submitted a pathway, not that the chemistry was judged correct.

- reported: 75
- needs_attention: 9 — `04`, `07`, `08`, `09`, `19`, `34`, `46`, `49`, `85`; repeated tool calls failed and the run stopped; stored as produced
- not_achievable: 5 — `06`, `40`, `41`, `42`, `43`; stored as produced

Case `28` ended as needs_attention with a connection error. It was deleted and rerun from a new session under the same model and settings. The folder holds that rerun, which ended as reported.

On 2026-12-09 and 2026-12-10 a serial run used model Doubao-Seed-2.1-turbo, with thinking enabled and reasoning effort high. The archive is under `doubao-seed-2.1-turbo_high/`. All 89 cases are stored there (`session.json`, `decisions.jsonl` only). `reported` means only that the model submitted a pathway, not that the chemistry was judged correct.

- reported: 81
- needs_attention: 2 — `56`, `64`; the model returned no content; stored as produced
- timeout: 1 — `19`; stopped at the one-hour limit while the model was still working; stored as produced
- not_achievable: 5 — `06`, `40`, `41`, `42`, `43`; stored as produced

Cases `10`, `19`, `24`, `25` and `68` were rerun from new sessions under the same model and settings; their folders hold the new runs, and the earlier attempts are not archived.



The blocks follow eight mechanism classes. Inert thermal chemistry in the dark, without oxygen and without added water, acid, or base as the driving medium, comes first. Thermo-oxidative auto-oxidation in air in the dark is next, then hydrolysis and acid- or base-promoted non-oxidative cleavage, then light-driven chemistry including photo-oxidation, then reactions caused directly by singlet oxygen, ozone, hydroxyl radical, or superoxide anion. The last three blocks are initiating species; de-excitation, energy transfer and electron transfer; and stabilization.

Functional groups already on the chain are not treated as a separate initiating source. Initiating species are small-molecule or added species (for example already-formed HCl or acetic acid, or tert-butyl hydroperoxide used as an initiator), not substituents or end groups that are already part of the polymer chain. Case `37` therefore remains in water, acid, and base, because the acid is a chain-end group. Case `66` remains in photodegradation, because the starting hydroperoxide is already on the chain. Case `69` remains in photodegradation, because the asked reaction is photo-Fries even though water and acetic acid are present.

Within each block, cases keep their original numbers. Related polymers or related reactions are kept together where the class membership allows.

## The eight blocks

**1. Inert thermal** (纯热) (`01`–`03`, `05`–`19`, 18 cases)
Thermal chemistry in the dark, without oxygen and without added water, acid, or base as the driving medium: scission, depolymerization, eliminations, and cyclization. Case `04` is placed with initiating species.

**2. Thermo-oxidative** (热氧) (`44`, `46`–`54`, `56`, `57`, 12 cases)
Auto-oxidation in air, in the dark, forming chain hydroperoxides or later oxygenated products. Case `45` is placed with initiating species; case `55` is placed with water, acid, and base.

**3. Water, acid, and base** (水、酸、碱) (`20`–`35`, `37`, `40`–`43`, `55`, 22 cases)
Hydrolysis and acid- or base-promoted non-oxidative cleavage, including moist-air cases driven by a chain-end acid (`37`) and the humid-dark conversion of a chain hydroperoxide to a carboxylic acid (`55`). Controls `40`–`43` stay here. Cases `36`, `38`, and `39` are placed with initiating species.

**4. Photodegradation and photo-oxidation** (光（含光氧）) (`58`–`66`, `69`, `70`, 11 cases)
Light-driven chemistry, including photo-oxidation to a hydroperoxide and photo-Fries. Case `66` stays here because the starting hydroperoxide is already on the chain. Case `69` stays here because the asked reaction is photo-Fries even though water and acetic acid are present. Cases `67` and `68` are placed with initiating species.

**5. Singlet oxygen, ozone, hydroxyl radical and superoxide anion** (¹O₂、O₃、HO•、O₂•⁻) (`71`–`81`, `83`, `84`, 13 cases)
Reactions caused directly by these species, rather than ordinary thermo-oxidation or sunlight-driven auto-oxidation. Case `82` is placed with de-excitation, energy transfer and electron transfer.

**6. Initiating species** (引发物种) (`04`, `36`, `38`, `39`, `45`, `67`, `68`, 7 cases)
Small-molecule or added initiating species, not substituents or end groups already part of the polymer chain: already-present HCl extending a PVC polyene (`04`); already-formed acetic acid cleaving another acetate (`36`), a nylon-6 amide (`38`), or promoting PVAc thermal elimination (`39`); unlimited tert-butyl hydroperoxide leading to a PE chain hydroperoxide in heated air (`45`); and discrete tert-butyl hydroperoxide as a peroxide photoinitiator (`67`, `68`).

**7. De-excitation, energy transfer and electron transfer** (退激发、能量转移与电子转移) (`82`, `89`, 2 cases)
An excited in-chain ketone transfers an electron to O₂, forming O₂•⁻ (`82`). 2-Hydroxybenzophenone absorbs a photon and returns to the ground state with no chemical change (`89`).

**8. Stabilization** (稳定化) (`85`–`88`, 4 cases)
Antioxidants: a hindered phenol (`85`), a nitroxyl/HAS stabilizer (`86`), a phosphite (`87`), and a thioether (`88`). Case `89` is placed with de-excitation, energy transfer and electron transfer.

## Cases

### 1. Inert thermal (纯热) (`01`–`03`, `05`–`19`)

Thermal chemistry in the dark, without oxygen and without added water, acid, or base as the driving medium: scission, depolymerization, eliminations, and cyclization.

#### 01

Consider polyethylene (PE) undergoing thermal degradation in the dark without oxygen. Propose a plausible sequence of elementary reactions that forms a carbon–carbon double bond on the polymer backbone.

#### 02

Consider polypropylene (PP) undergoing thermal degradation in the dark without oxygen. Propose a plausible sequence of elementary reactions that forms a carbon–carbon double bond on the polymer backbone.

#### 03

Consider poly(vinyl chloride) (PVC) heated in the dark without oxygen. Propose a plausible elementary pathway that releases hydrogen chloride (HCl) and leaves a C=C bond on the polymer backbone.

#### 05

Poly(vinylidene fluoride) is heated in the dark without oxygen. Propose a plausible elementary pathway that releases a free hydrogen fluoride molecule and leaves a carbon–carbon double bond in the polymer backbone. Free hydrogen fluoride must be present at the end.

#### 06

Poly(vinyl chloride) is heated in the dark without oxygen and without water. Propose a plausible elementary pathway that releases free phosgene (COCl2). Free phosgene must be present at the end.

#### 07

Polystyrene is heated in the dark without oxygen. Propose a plausible reaction pathway that releases styrene.

#### 08

Consider poly(methyl methacrylate) (PMMA) heated in the dark without oxygen. Propose a plausible sequence of elementary reactions that releases a free, neutral methyl methacrylate (MMA) molecule.

#### 09

Consider poly(tetrafluoroethylene) (PTFE) heated in the dark without oxygen. Propose a plausible sequence of elementary reactions that releases a free tetrafluoroethylene (CF₂=CF₂) molecule.

#### 10

A hydroxyl-terminated polylactic acid chain undergoes thermal depolymerization without added reagents. Propose a plausible reaction pathway that releases lactide.

#### 11

Poly(ethylene terephthalate) is heated in the dark without oxygen. Propose a plausible elementary pathway by which a backbone ester linkage is cleaved, giving a vinyl ester chain end and a carboxylic acid chain end.

#### 12

A linear polyurethane made from hexamethylene diisocyanate and 1,4-butanediol is heated in the dark without oxygen. Propose a plausible elementary pathway by which a urethane linkage dissociates into an isocyanate chain end (–N=C=O) and a hydroxyl chain end.

#### 13

Consider poly(vinyl acetate) (PVAc) heated in the dark without oxygen or added reagents. Propose a plausible elementary pathway that releases a free, closed-shell acetic acid molecule and leaves an unsaturation on the polymer backbone.

#### 14

Poly(vinyl alcohol) is heated in the dark without oxygen. Propose a plausible elementary pathway that eliminates a water molecule from the backbone and leaves a carbon–carbon double bond in the main chain. Free water must be present at the end.

#### 15

A cellulose chain composed of β-1,4-linked glucopyranosyl units, each bearing hydroxyl groups at C2, C3 and C6, undergoes inert thermal pyrolysis under nitrogen, with no O2 and no irradiation. Propose a plausible elementary pathway that thermally eliminates water from a glucose unit, losing the C6 hydroxyl and forming a carbon–carbon double bond between C5 and C6. Water must be released as a product, and the double bond must remain on the polymer.

#### 16

Poly(ethylene oxide) (PEO), repeating unit –CH2CH2–O–, undergoes inert thermal pyrolysis under nitrogen, with no O2 and no irradiation. Propose a plausible elementary pathway that leads to chain scission and forms an aldehyde chain end on the PEO fragments.

#### 17

An aliphatic polydisulfide with the backbone repeat –CH2CH2–S–S– is heated in the dark without oxygen. Propose a plausible elementary pathway in which a backbone S–S bond is cleaved to give sulfur-centered radicals.

#### 18

Consider a polyethylene chain containing one conjugated triene unit, –CH2–CH=CH–CH=CH–CH=CH–CH2–, in its backbone, heated in the dark without oxygen. Propose a plausible elementary pathway that forms a six-membered ring from that unit.

#### 19

A copolymer of acrylonitrile and itaconic acid, with one itaconic acid unit followed by two acrylonitrile units along the chain, is heated in the dark without oxygen. Propose a plausible elementary pathway in which the carboxylic acid group of the itaconic acid unit reacts with the nitrile group of the neighbouring acrylonitrile unit and forms a six-membered ring that contains a C=N bond. The six-membered ring with the C=N bond must still be in the polymer at the end.

### 2. Thermo-oxidative (热氧) (`44`, `46`–`54`, `56`, `57`)

Auto-oxidation in air, in the dark, forming chain hydroperoxides or later oxygenated products.

#### 44

Consider polyethylene (PE) heated in air without irradiation. Propose a plausible sequence of elementary reactions that forms a hydroperoxide group (–OOH) on the polymer.

#### 46

Isotactic polypropylene undergoes thermo-oxidative aging in air, in the dark. Propose a plausible elementary pathway that forms a tertiary hydroperoxide group (C–OOH) on a backbone carbon that bears a methyl group. The hydroperoxide must still be on the polypropylene chain at the end.

#### 47

Natural rubber, that is polyisoprene, with the repeating unit –CH2–C(CH3)=CH–CH2–, undergoes thermo-oxidative aging in air, in the dark. Propose a plausible elementary pathway that forms an allylic hydroperoxide group (C–OOH) on an allylic carbon of a backbone methylene. The hydroperoxide must still be on the polyisoprene chain at the end.

#### 48

Poly(ethylene oxide), with the repeating unit –CH2CH2–O–, undergoes thermo-oxidative aging in air, in the dark. Propose a plausible elementary pathway that forms a hydroperoxide group (C–OOH) on a CH2 carbon next to an ether oxygen. The hydroperoxide must still be on the poly(ethylene oxide) chain at the end.

#### 49

Polylactic acid undergoes thermo-oxidative aging in air, in the dark. Propose a plausible elementary pathway that forms a hydroperoxide group (C–OOH) on a backbone methine carbon. The hydroperoxide must still be on the polymer chain at the end.

#### 50

Poly(vinyl chloride), repeating unit –CH2–CHCl–, undergoes thermo-oxidative aging in air in the dark, with no irradiation. Propose a plausible elementary pathway that forms a hydroperoxide group (C–OOH) on the PVC backbone. The hydroperoxide must still be on the polymer chain at the end.

#### 51

Polyamide 6 (PA6, nylon 6), repeating unit –(CH2)5–C(=O)–NH–, undergoes thermo-oxidative aging in air in the dark, with no irradiation. Propose a plausible elementary pathway that forms an N-vicinal backbone hydroperoxide, that is a –CH(OOH)–NH–C(=O)– group on the polyamide chain. The hydroperoxide must still be on the PA6 chain at the end.

#### 52

Poly(methyl methacrylate) (PMMA), repeating unit –CH2–C(CH3)(COOCH3)–, undergoes thermo-oxidative aging in air in the dark, with no irradiation. Propose a plausible elementary pathway that forms a hydroperoxide group (C–OOH) on the PMMA backbone. The hydroperoxide must still be on the polymer at the end.

#### 53

A cellulose chain composed of β-1,4-linked glucopyranosyl units, each bearing hydroxyl groups at C2, C3 and C6, undergoes thermo-oxidative aging in air in the dark, with no irradiation. Propose a plausible elementary pathway that forms a hydroperoxide group (C–OOH) on a ring carbon of the sugar unit. The hydroperoxide must still be on the cellulose chain at the end.

#### 54

Consider isotactic polypropylene heated in air, without irradiation. Propose a plausible reaction pathway in which the polymer backbone breaks and forms a ketone end group.

#### 56

Consider polyethylene (PE) in air, without irradiation. Assume a carbon-centered radical is already present at an internal site on the PE backbone. Starting from that radical, propose a plausible reaction pathway that ultimately releases carbon dioxide (CO₂).

#### 57

Consider poly(dimethylsiloxane) (PDMS) heated in air without irradiation. Propose a plausible sequence of elementary reactions that releases free formaldehyde (CH₂O).

### 3. Water, acid, and base (水、酸、碱) (`20`–`35`, `37`, `40`–`43`, `55`)

Hydrolysis and acid- or base-promoted non-oxidative cleavage, including moist-air cases driven by a chain-end acid (`37`) and the humid-dark conversion of a chain hydroperoxide to a carboxylic acid (`55`). Controls `40`–`43` stay here.

#### 20

Consider poly(lactic acid) (PLA) undergoing hydrolysis in acidic aqueous solution. Propose a plausible sequence of elementary reactions that releases free lactic acid.

#### 21

Consider nylon 6 (PA6) undergoing hydrolysis in acidic aqueous solution. Propose a plausible sequence of elementary reactions that cleaves a backbone amide bond.

#### 22

Consider a polyurethane made from 4,4′-methylene diphenyl diisocyanate (MDI) and 1,4-butanediol undergoing hydrolysis in acidic aqueous solution. Propose a plausible sequence of elementary reactions that cleaves a urethane linkage.

#### 23

Consider poly(dimethylsiloxane) (PDMS) undergoing hydrolysis in acidic aqueous solution. Propose a plausible sequence of elementary reactions that cleaves a backbone Si–O bond.

#### 24

A cellulose chain composed of β-1,4-linked glucopyranosyl units, each bearing hydroxyl groups at C2, C3 and C6, is in contact with aqueous acid. Propose a plausible elementary pathway by which a backbone β-1,4-glycosidic bond is cleaved and forms a new hemiacetal (reducing) chain end and a new hydroxyl chain end.

#### 25

A polyoxymethylene chain ends in a hemiacetal –CH2OH group and is in contact with a trace of acid and water. Propose a plausible elementary pathway by which this chain end releases formaldehyde.

#### 26

Polyoxymethylene (POM), repeating unit –CH2–O–, is placed in aqueous acid (water and hydronium) in the dark, under anaerobic conditions. Propose a plausible elementary pathway that releases a free formaldehyde molecule.

#### 27

Poly(dimethylsiloxane) (PDMS), repeating unit –Si(CH3)2–O–, is in contact with a trace of acid and water (hydronium and water) in the dark, under anaerobic conditions. Propose a plausible elementary pathway that cleaves a siloxane (Si–O) linkage, forms silanol chain ends, and leaves the acid still present at the end.

#### 28

Consider poly(lactic acid) (PLA) undergoing hydrolysis in alkaline aqueous solution. Propose a plausible sequence of elementary reactions that releases free lactate.

#### 29

Consider poly(ethylene terephthalate) (PET) undergoing hydrolysis in alkaline aqueous solution. Propose a plausible sequence of elementary reactions that releases free terephthalate.

#### 30

Consider bisphenol-A polycarbonate undergoing hydrolysis in alkaline aqueous solution. Propose a plausible sequence of elementary reactions that cleaves a carbonate linkage and gives a polymer fragment bearing a phenoxide terminus.

#### 31

Consider poly(butylene adipate-co-terephthalate) (PBAT) undergoing hydrolysis in alkaline aqueous solution. Propose a plausible sequence of elementary reactions that cleaves one backbone ester linkage.

#### 32

Nylon 6,6 is immersed in aqueous sodium hydroxide. Propose a plausible elementary pathway by which hydroxide cleaves a backbone amide bond and forms a carboxylate chain end and an amine chain end. Both chain ends must be present at the end.

#### 33

Poly(methyl methacrylate) is immersed in aqueous sodium hydroxide. Propose a plausible elementary pathway by which hydroxide hydrolyzes a methyl ester side group and releases free methanol, leaving a carboxylate group on the polymer. Free methanol must be present at the end.

#### 34

Consider poly(dimethylsiloxane) (PDMS) in contact with aqueous base, without light. Water and hydroxide are in unlimited supply. Propose a plausible elementary pathway that cleaves a siloxane linkage and leaves silanolate chain ends.

#### 35

Consider poly(vinyl chloride) (PVC) in contact with moist, alkaline water in the dark, without added oxidants or light. Water and hydroxide are in unlimited supply. Propose a plausible elementary pathway that leaves a C=C bond on the polymer backbone.

#### 37

A PET chain that already has a carboxylic-acid end is kept in moist air. Propose a plausible elementary pathway in which that acid end leads to cleavage of a backbone ester.

#### 40

Saturated polyethylene (PE), repeating unit –CH2CH2–, is placed in an aqueous alkaline medium. Water and hydroxide are in unlimited supply. The sample is kept in the dark, without oxygen. Propose a plausible elementary pathway for alkaline hydrolytic chain scission of the PE backbone that forms an alcohol chain end.

#### 41

Saturated polyethylene (PE), repeating unit –CH2CH2–, is in contact with a trace of acetic acid, in the dark, under anaerobic conditions. Propose a plausible elementary pathway in which acetic acid catalyzes backbone chain scission of the polyethylene chain.

#### 42

1,4-Polybutadiene, repeating unit –CH2–CH=CH–CH2–, is placed in an aqueous alkaline medium. Water and hydroxide are in unlimited supply. The sample is kept in the dark, without oxygen. Propose a plausible elementary pathway for alkaline hydrolytic backbone scission that forms an alcohol chain end on the polybutadiene fragments.

#### 43

1,4-Polybutadiene, repeating unit –CH2–CH=CH–CH2–, is in contact with a trace of acetic acid, in the dark, under anaerobic conditions. Propose a plausible elementary pathway in which acetic acid catalyzes chain scission of the polybutadiene backbone.

#### 55

Consider a polyethylene chain carrying one secondary hydroperoxide group, –CH2–CH(OOH)–CH2–, heated in humid air in the dark. Propose a plausible elementary pathway that forms a carboxylic acid group on the chain.

### 4. Photodegradation and photo-oxidation (光（含光氧）) (`58`–`66`, `69`, `70`)

Light-driven chemistry, including photo-oxidation to a hydroperoxide and photo-Fries. Case `66` stays here because the starting hydroperoxide is already on the chain. Case `69` stays here because the asked reaction is photo-Fries even though water and acetic acid are present.

#### 58

Consider poly(methyl methacrylate) (PMMA) irradiated in the absence of oxygen. Propose a plausible sequence of elementary reactions that releases a free, neutral methyl methacrylate (MMA) molecule.

#### 59

A polyethylene chain containing one ketone group, –CH2–C(=O)–CH2–, in its backbone is left in sunlight. Propose a plausible elementary pathway by which the chain breaks at that ketone, giving a methyl-ketone chain end on one fragment and a vinyl chain end on the other.

#### 60

Consider a polyethylene chain containing one ketone group, –CH2–C(=O)–CH2–, in its backbone, exposed to sunlight. Propose a plausible elementary pathway that cleaves the chain at that ketone, leaving a chain-end acyl radical on one fragment and an alkyl radical end on the other.

#### 61

An aliphatic polydisulfide with the backbone repeat –CH2CH2–S–S– is irradiated with UV light under nitrogen, with no O2. Propose a plausible elementary pathway in which a backbone S–S bond is cleaved and forms sulfur-centered radical chain ends.

#### 62

Poly(vinyl chloride) (PVC), repeating unit –CH2–CHCl–, is irradiated with UV light under nitrogen, with no O2. Propose a plausible elementary pathway that releases hydrogen chloride (HCl) and leaves a C=C bond on the PVC backbone.

#### 63

Consider poly(ethylene terephthalate) (PET) exposed to light in air. Propose a plausible reaction pathway that releases terephthalic acid.

#### 64

Consider poly(ethylene terephthalate) (PET) exposed to light in air. Propose a plausible sequence of elementary reactions that releases free terephthalic acid. The pathway must include a Norrish type I cleavage.

#### 65

Polystyrene is exposed to sunlight in air. Propose a plausible elementary pathway that forms a hydroperoxide group (C–OOH) on a backbone benzylic carbon, the carbon that carries the phenyl ring. The hydroperoxide must still be on the polystyrene chain at the end.

#### 66

Polyisoprene, repeating unit –CH2–C(CH3)=CH–CH2–, undergoes photo-oxidation under UV light in air. A hydroperoxide group is already present on the chain as the starting point for the photochemistry. Propose a plausible elementary pathway that forms an allylic hydroperoxide group (C–OOH) on the polyisoprene chain. The hydroperoxide must still be on the chain at the end.

#### 69

Bisphenol A polycarbonate is irradiated with ultraviolet light in the absence of oxygen, in contact with liquid water that contains acetic acid. Water and acetic acid are in unlimited supply. Propose a plausible elementary pathway for the photo-Fries rearrangement that forms a phenyl salicylate unit in the polymer. The phenyl salicylate unit must still be in the polymer at the end.

#### 70

Bisphenol A polycarbonate is irradiated with ultraviolet light in the absence of oxygen. The sample is dry, and no water, acid or base is present. Propose a plausible elementary pathway for the photo-Fries rearrangement that forms a phenyl salicylate unit in the polymer. The phenyl salicylate unit must still be in the polymer at the end.

### 5. Singlet oxygen, ozone, hydroxyl radical and superoxide anion (¹O₂、O₃、HO•、O₂•⁻) (`71`–`81`, `83`, `84`)

Reactions caused directly by singlet oxygen, ozone, an external supply of hydroxyl radical, or superoxide anion, rather than ordinary thermo-oxidation or sunlight-driven auto-oxidation.

#### 71

Consider a polybutadiene chain reacting with singlet molecular oxygen (¹O₂). Singlet oxygen is in unlimited supply. Propose a plausible elementary pathway that forms an allylic hydroperoxide on the chain.

#### 72

Consider a polyethylene chain containing one conjugated diene unit, –CH2–CH=CH–CH=CH–CH2–, in its backbone, reacting with singlet molecular oxygen (¹O₂). Singlet oxygen is in unlimited supply. Propose a plausible elementary pathway that forms a cyclic endoperoxide at that unit.

#### 73

Consider a polyethylene chain containing one thioether unit, –CH2–CH2–S–CH2–CH2–, in its backbone, reacting with singlet molecular oxygen (¹O₂). Singlet oxygen is in unlimited supply. Propose a plausible elementary pathway that oxidizes that sulfide to a sulfoxide.

#### 74

A polybutadiene rubber is exposed, in the dark, to air containing a trace of ozone that is continuously replenished. Propose a plausible elementary pathway by which ozone cuts the chain and leaves an aldehyde chain end.

#### 75

Poly(vinyl chloride) (PVC), repeating unit –CH2–CHCl–, is exposed to hydroxyl radicals (HO•) in air. The hydroxyl radicals are in unlimited supply. Propose a plausible elementary pathway, initiated by HO•, that forms a hydroperoxide group (C–OOH) on the PVC backbone. The hydroperoxide must still be on the polymer chain at the end.

#### 76

Poly(methyl methacrylate) (PMMA), repeating unit –CH2–C(CH3)(COOCH3)–, is exposed to hydroxyl radicals (HO•) in air. The hydroxyl radicals are in unlimited supply. Propose a plausible elementary pathway, initiated by HO•, that forms a hydroperoxide group (C–OOH) on the PMMA chain. The hydroperoxide must still be on the chain at the end.

#### 77

Polyamide 6 (PA6, nylon 6), repeating unit –(CH2)5–C(=O)–NH–, is exposed to hydroxyl radicals (HO•) in air. The hydroxyl radicals are in unlimited supply. Propose a plausible elementary pathway, initiated by HO•, that forms an N-vicinal backbone hydroperoxide, that is a –CH(OOH)–NH–C(=O)– group on the polyamide chain. The hydroperoxide must still be on the PA6 chain at the end.

#### 78

Poly(ethylene oxide) (PEO), repeating unit –CH2CH2–O–, is exposed to hydroxyl radicals (HO•) in air. The hydroxyl radicals are in unlimited supply. Propose a plausible elementary pathway, initiated by HO•, that forms a backbone α-ether hydroperoxide (–CH(OOH)–O–) on the PEO chain. The hydroperoxide must still be on the polymer at the end.

#### 79

A cellulose chain composed of β-1,4-linked glucopyranosyl units, each bearing hydroxyl groups at C2, C3 and C6, is exposed to hydroxyl radicals (HO•) in air. The hydroxyl radicals are in unlimited supply. Propose a plausible elementary pathway, initiated by HO•, that forms a hydroperoxide group (C–OOH) on a ring carbon of the sugar unit. The hydroperoxide must still be on the cellulose chain at the end.

#### 80

Polypropylene is in contact with water containing ample hydroxyl radicals, in the dark and without oxygen. The hydroxyl radicals are in unlimited supply. Propose a plausible elementary pathway in which the chain is cut and a C=C double bond is left at one new chain end. The chain end carrying the C=C double bond must be present at the end.

#### 81

Poly(ethylene terephthalate) (PET), repeating unit –O–CH2CH2–O–C(=O)–C6H4–C(=O)–, is exposed to hydroxyl radicals (HO•) in air. The hydroxyl radicals are in unlimited supply. Propose a plausible elementary pathway, initiated by HO•, that leads to oxidative chain scission and forms a carboxylic acid chain end on the PET fragments.

#### 83

Consider a polylactic acid (PLA) chain with a carboxylic acid chain end (–COOH), in contact with superoxide anion (O₂•⁻). Superoxide anion is in unlimited supply. Propose a plausible elementary pathway that forms the hydroperoxyl radical (HOO•). The hydroperoxyl radical must be present at the end.

#### 84

Poly(ethylene terephthalate) (PET), repeating unit –O–CH2CH2–O–C(=O)–C6H4–C(=O)–, is exposed to superoxide anion (O₂•⁻) in the dark. Superoxide anion is in unlimited supply. Propose a plausible elementary pathway that cleaves a backbone ester linkage and leaves a carboxylate chain end (–C(=O)O⁻). The carboxylate chain end must still be on a PET fragment at the end.

### 6. Initiating species (引发物种) (`04`, `36`, `38`, `39`, `45`, `67`, `68`)

Small-molecule or added initiating species, not substituents or end groups already part of the polymer chain: already-present hydrogen chloride, already-formed acetic acid, or tert-butyl hydroperoxide used as an initiator.

#### 04

Consider a PVC chain whose backbone contains the segment –CH=CH–CH=CH–CHCl–CH2–CHCl–, with hydrogen chloride present, kept in the dark without oxygen. Propose a plausible elementary pathway by which that hydrogen chloride leads to the release of another hydrogen chloride molecule and extends the diene to a triene.

#### 36

A cellulose acetate film is stored in moist air. Acetic acid has already formed. Propose a plausible elementary pathway by which that acetic acid leads to cleavage of another acetate side group, releasing a free acetic acid molecule and leaving a hydroxyl group on the chain.

#### 38

A nylon-6 article is stored in moist air in a closed space with a material that is giving off acetic acid. Propose a plausible elementary pathway by which that acetic acid leads to cleavage of a backbone amide bond.

#### 39

Poly(vinyl acetate) (PVAc), repeating unit –CH2–CH(OCOCH3)–, is heated under nitrogen, with no O2, in the presence of a trace of acetic acid already formed. Propose a plausible elementary pathway that forms a C=C bond on the polymer backbone and releases a free acetic acid molecule, so that acetic acid is still present at the end.

#### 45

An unoxidized polyethylene article is kept in heated air next to an unlimited supply of tert-butyl hydroperoxide. Propose a plausible elementary pathway by which tert-butyl hydroperoxide leads to a hydroperoxide group on the polyethylene chain.

#### 67

Poly(ethylene oxide) (PEO, repeating unit *CCO*) undergoes photo-oxidation under UV light in air. Assume a discrete trace of tert-butyl hydroperoxide (t-BuOOH, CC(C)(C)OO) is already present as a peroxide photoinitiator. Propose a plausible elementary pathway that forms a backbone α-ether hydroperoxide group (–CH(OOH)–O–) on the PEO chain. The hydroperoxide must still be on the polymer at the end.

#### 68

A cellulose chain composed of β-1,4-linked glucopyranosyl units, each bearing hydroxyl groups at C2, C3 and C6, undergoes photo-oxidation under UV light in air. A discrete amount of tert-butyl hydroperoxide is already present as a peroxide photoinitiator and is not replenished. Propose a plausible elementary pathway that forms a hydroperoxide group (C–OOH) on a ring carbon of the sugar unit. The hydroperoxide must still be on the cellulose chain at the end.

### 7. De-excitation, energy transfer and electron transfer (退激发、能量转移与电子转移) (`82`, `89`)

An excited in-chain ketone transfers an electron to oxygen, forming superoxide anion. A UV absorber absorbs a photon and returns to the ground state with no chemical change.

#### 82

A polyethylene chain containing one isolated in-chain ketone group, –CH2–C(=O)–CH2–, is irradiated with UV light in air. Oxygen is in unlimited supply. Propose a plausible elementary pathway that forms superoxide anion (O₂•⁻). The superoxide anion must be present at the end.

#### 89

Polyethylene is present with 2-hydroxybenzophenone in unlimited supply, under UV light, under nitrogen, without oxygen. Propose a plausible elementary pathway in which 2-hydroxybenzophenone absorbs one photon and returns to the ground state, with no chemical change to the molecule itself and no chemical change to the polyethylene chain.

### 8. Stabilization (稳定化) (`85`–`88`)

Antioxidants: a hindered phenol, a nitroxyl/HAS stabilizer, a phosphite, and a thioether.

#### 85

A polyethylene chain bears a secondary peroxyl radical, –CH2–CH(OO·)–CH2–, and 2,6-di-tert-butyl-4-methylphenol is present in unlimited supply, in the dark, in air. Propose a plausible elementary pathway by which the chain peroxyl radical is converted to a secondary hydroperoxide group, –CH2–CH(OOH)–CH2–, and 2,6-di-tert-butyl-4-methylphenol is converted to the corresponding phenoxyl radical.

#### 86

A polyethylene chain bears a secondary alkyl radical, –CH2–CH·–CH2–, and 2,2,6,6-tetramethylpiperidin-1-oxyl is present in unlimited supply, in the dark, without oxygen. Propose a plausible elementary pathway by which the radical-bearing carbon on the chain becomes bonded to the oxygen of the nitroxyl radical, giving the corresponding alkoxyamine, and the alkyl radical is consumed.

#### 87

A polyethylene chain bears a secondary hydroperoxide group, –CH2–CH(OOH)–CH2–, and triphenyl phosphite is present in unlimited supply, in the dark, without oxygen. Propose a plausible elementary pathway by which the chain hydroperoxide is converted to an alcohol group, –CH2–CH(OH)–CH2–, and triphenyl phosphite is converted to triphenyl phosphate.

#### 88

A polyethylene chain bears a secondary hydroperoxide group, –CH2–CH(OOH)–CH2–, and dilauryl thiodipropionate is present in unlimited supply, in the dark, without oxygen. Propose a plausible elementary pathway by which the chain hydroperoxide is converted to an alcohol group, –CH2–CH(OH)–CH2–, and dilauryl thiodipropionate is oxidized to the corresponding sulfoxide.

## Mechanism × material matrix

Rows are the eight mechanism blocks above. Columns keep the nine polymer super-classes used in the earlier manuscript matrix, and add a tenth, **Stabilizers and additives**, for the additive cases `85`–`89`. Those five are set on a polyethylene segment, but the subject of the case is the additive, so they are not counted again under Polyolefins. Cases `85`–`88` sit in the stabilization block; case `89` sits in de-excitation, energy transfer and electron transfer. Polystyrene remains under Polyolefins, and siloxanes remain grouped with sulfur polymers, as in that earlier matrix. A polyethylene chain that carries one conjugated diene, one conjugated triene, or one thioether unit is classed with dienes and polyenes, or with siloxanes and sulfur polymers, following the same scheme. Functional groups already on the chain are not treated as a separate initiating source; cases driven by a small-molecule or added initiator sit in the initiating-species block. Numbers in the cells are the case numbers `01`–`89`.

| Block | Polyolefins | Dienes & polyenes | Halogenated vinyls | Polar vinyls & acrylics | Polyesters | Carbonates, urethanes & amides | Polyethers & acetals | Siloxanes & sulfur polymers | Polysaccharides | Stabilizers & additives | Row total |
|---|---|---|---|---|---|---|---|---|---|---|---:|
| 1. Inert thermal | 01, 02, 07 | 18 | 03, 05, 06, 09 | 08, 13, 14, 19 | 10, 11 | 12 | 16 | 17 | 15 | — | 18 |
| 2. Thermo-oxidative | 44, 46, 54, 56 | 47 | 50 | 52 | 49 | 51 | 48 | 57 | 53 | — | 12 |
| 3. Water, acid, and base | 40, 41, 55 | 42, 43 | 35 | 33 | 20, 28, 29, 31, 37 | 21, 22, 30, 32 | 25, 26 | 23, 27, 34 | 24 | — | 22 |
| 4. Photodegradation and photo-oxidation | 59, 60, 65 | 66 | 62 | 58 | 63, 64 | 69, 70 | — | 61 | — | — | 11 |
| 5. Singlet oxygen, ozone, hydroxyl radical and superoxide anion | 80 | 71, 72, 74 | 75 | 76 | 81, 83, 84 | 77 | 78 | 73 | 79 | — | 13 |
| 6. Initiating species | 45 | — | 04 | 39 | — | 38 | 67 | — | 36, 68 | — | 7 |
| 7. De-excitation, energy transfer and electron transfer | 82 | — | — | — | — | — | — | — | — | 89 | 2 |
| 8. Stabilization | — | — | — | — | — | — | — | — | — | 85, 86, 87, 88 | 4 |
| Column total | 16 | 8 | 9 | 9 | 13 | 10 | 6 | 7 | 6 | 5 | 89 |

Counts only (empty cells marked 0):

| Block | Polyolefins | Dienes & polyenes | Halogenated vinyls | Polar vinyls & acrylics | Polyesters | Carbonates, urethanes & amides | Polyethers & acetals | Siloxanes & sulfur polymers | Polysaccharides | Stabilizers & additives | Row total |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 1. Inert thermal | 3 | 1 | 4 | 4 | 2 | 1 | 1 | 1 | 1 | 0 | 18 |
| 2. Thermo-oxidative | 4 | 1 | 1 | 1 | 1 | 1 | 1 | 1 | 1 | 0 | 12 |
| 3. Water, acid, and base | 3 | 2 | 1 | 1 | 5 | 4 | 2 | 3 | 1 | 0 | 22 |
| 4. Photodegradation and photo-oxidation | 3 | 1 | 1 | 1 | 2 | 2 | 0 | 1 | 0 | 0 | 11 |
| 5. Singlet oxygen, ozone, hydroxyl radical and superoxide anion | 1 | 3 | 1 | 1 | 3 | 1 | 1 | 1 | 1 | 0 | 13 |
| 6. Initiating species | 1 | 0 | 1 | 1 | 0 | 1 | 1 | 0 | 2 | 0 | 7 |
| 7. De-excitation, energy transfer and electron transfer | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 1 | 2 |
| 8. Stabilization | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 4 | 4 |
| Column total | 16 | 8 | 9 | 9 | 13 | 10 | 6 | 7 | 6 | 5 | 89 |

Twenty-eight cells are empty. The first three blocks fill every polymer column and leave only the additives column empty. Photodegradation also leaves the polyethers and polysaccharides columns empty. Initiating species, de-excitation, energy transfer and electron transfer, and stabilization leave further empty cells, because those classes are smaller and, for the last of them, confined to the additives column. Thirty-four cells have only one case.
