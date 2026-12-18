# Case 62

[All questions](../README.md) · [Operation record](record.json)

**reported** · declared target matched · 12 requests

## Original question

Poly(vinyl chloride) (PVC), repeating unit –CH2–CHCl–, is irradiated with UV light under nitrogen, with no O2. Propose a plausible elementary pathway that releases hydrogen chloride (HCl) and leaves a C=C bond on the PVC backbone.

## Starting pool

Submitted SMILES · `[*:1][CH2][CH](Cl)[*:2].N#N`

Mapped structures in the initial material pool

`*[CH2:1][CH:2](*)[Cl:3]`

`[N:4]#[N:5]`

### Modelling assumptions

PVC is represented as a regular linear –(CH2–CHCl)– chain with open continuations; its chain length and tacticity are unspecified.

Nitrogen is present as an inert N2 atmosphere and does not enter the bond changes.

The UV dose is unspecified and no oxygen-containing species are present.

## Retained pathway

![Retained steps](path.svg)

Each row shows the participating species. The engine checked these edits against the material pool. It did not establish kinetics, chemical preference or agreement with the original question.

1. **Homolysis ↔ recombination** · Break C2–Cl3 · C2 unpaired e⁻ 0→1 · Cl3 unpaired e⁻ 0→1

2. **Radical 3-centre relay** · C1–C2 1→2 · Form Cl3–H6 · C1 implicit H 2→1 · C2 unpaired e⁻ 1→0 · Cl3 unpaired e⁻ 1→0

### Declared endpoint

- cleaved · `[CH1:101][Cl:102]`
- chain · `[CH1]=[CH1]`
- free · `[H]Cl`

## Computation

no new calculation

## First answer

## Verified pathway

Three species were in the pool from the start: the –(CH₂–CHCl)– repeat fragment with both continuations open, and an inert N₂ molecule. The endpoint confirmed is: bond Cl–C cleaved, a backbone **C=C** formed between atoms 1 and 2, and one free **HCl**.

**Step 1 — UV excitation of the C–Cl chromophore and homolysis** (`homolysis_recombination`, atoms C2, Cl3; one photon declared)
- C2–Cl3 sigma bond 1 → 0
- C2: paired → one unpaired electron (backbone macroradical, –CH₂–CH•–)
- Cl3: paired → one unpaired electron (Cl•)
- No charge is created; all atoms stay neutral.

**Step 2 — β-H abstraction by Cl• coupled to spin-pairing** (`radical_3center_relay`, then committed with an electron rearrangement)
- Cl3• attacks H6 on the neighbouring backbone CH₂ (atom 1): C1–H6 1 → 0, Cl3–H6 0 → 1. This makes HCl and moves the unpaired electron from Cl3 onto C1, giving a pair of adjacent backbone radicals on C1 and C2.
- Rearrangement inside the same committed step: the two adjacent unpaired electrons pair up and raise C1–C2 from order 1 to 2 — the π bond. Atoms C1 and C2 each end as CH with no unpaired electrons.
- Net result of the step: C1–C2 1 → 2; C1–H 1 → 0; Cl–H 0 → 1; unpaired electrons 2 → 0.

**Final pool:** –CH=CH– backbone segment (atoms 1, 2, bond order 2), a free H–Cl molecule (atoms 3, 6), and the untouched N₂. Element counts C₂H₃Cl are conserved at every step.

## What the engine did and did not check

- Operations: 3 steps counted (2 committed chemical steps), 0 additional expansions, 0 supplied molecules, 2 withdrawals of my own, **0 rejected step checks**. Both withdrawals were my own design corrections, not engine rejections: I first proposed pairing the two radicals with the rule *as written forward*, which the engine implemented as C1–C2 bond scission into two carbons; I discarded that pending proposal, undid the committed relay step, and re-submitted it carrying the spin-pairing as the electron rearrangement so the π bond forms with no backbone break.
- The photon count (1) is a recorded hypothesis about where light is absorbed; the engine reports absorption and electronic evolution as unverified, and no barrier was computed. Choosing C–Cl as the photolysable chromophore under UV (rather than a C–H or C–C bond) is a chemical judgment, not an engine result.
- Spin coupling of the geminal radical pairs is left unassigned by the engine at each intermediate; the two radicals in step 1 are formally unspecified in spin, and in a real glassy polymer much of this chemistry happens in a solvent/nitrile cage, which the pool does not represent.
- Also unchecked: whether the abstraction occurs at the same repeat unit's CH₂ or the CH₂ on the other side of the chain (geometrically equivalent, both are β to the radical), tacticity/configurational effects, and the subsequent "zipper" of further HCl loss that would build a polyene — only one C=C and one HCl are declared here, because that is what was asked.
- No O₂ was present, so no peroxyl/alkoxyl chemistry enters; the whole route is oxygen-free photo-dehydrochlorination. No outside numbers, barriers or literature values are claimed.
