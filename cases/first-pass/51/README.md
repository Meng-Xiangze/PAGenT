# Case 51

[All questions](../README.md) · [Operation record](record.json)

**reported** · declared target matched · 7 requests

## Original question

Polyamide 6 (PA6, nylon 6), repeating unit –(CH2)5–C(=O)–NH–, undergoes thermo-oxidative aging in air in the dark, with no irradiation. Propose a plausible elementary pathway that forms an N-vicinal backbone hydroperoxide, that is a –CH(OOH)–NH–C(=O)– group on the polyamide chain. The hydroperoxide must still be on the PA6 chain at the end.

## Starting pool

Submitted SMILES · `[*:1]NCCCCCC(=O)[*:2].O=O`

Mapped structures in the initial material pool

`*[N:1]([CH2:2][CH2:3][CH2:4][CH2:5][CH2:6][C:7](*)=[O:8])[H:11]`

`[O:9]=[O:10]` · X3Sigma_g-

### Modelling assumptions

Air is modeled as molecular oxygen (O=O), with no water, initiator, catalyst, or other additive supplied.

The PA6 chain is represented by one periodic repeat with open continuation sites; six carbons are five methylene carbons plus the amide carbonyl carbon.

Thermo-oxidative initiation is thermal and proceeds without photon absorption because the process is specified as dark.

## Retained pathway

![Retained steps](path.svg)

Each row shows the participating species. The engine checked these edits against the material pool. It did not establish kinetics, chemical preference or agreement with the original question.

1. **Radical 3-centre relay** · O9–O10 2→1 · Form O9–H12 · C2 implicit H 2→1 · C2 unpaired e⁻ 0→1 · O10 unpaired e⁻ 0→1 · O9–O10 triplet→∅

2. **Homolysis ↔ recombination** · Form C2–O10 · C2 unpaired e⁻ 1→0 · O10 unpaired e⁻ 1→0

### Declared endpoint

- chain · `[C&H1](-[N&H1]-C=O)-[O&X2]-[O&H1]`

## Computation

no new calculation

## First answer

**Proposed two-step elementary pathway**

The engine confirms a two-step path from chain repeat `[*:1]NCCCCCC(=O)[*:2]` plus triplet O₂ (dark, zero photons) to a chain-retained N-vicinal hydroperoxide. No expansion, supply addition, withdrawal, or rejected step was made.

1. **Thermal initiation by H abstraction from the N-vicinal carbon**
   - Triplet O₂, atoms O9–O10, abstracts the hydrogen H12 from carbon C2, the methylene carbon adjacent to amide nitrogen N1.
   - Changes: C2–H12 breaks; O9–H12 forms; O9–O10 order decreases from 2 to 1.
   - Products: a PA6 chain radical at C2 and a hydroperoxyl radical, HOO•, with the unpaired electron on O10.
   - In the numbered pool: C2 becomes a carbon radical and O10 is the oxygen radical of HOO•.

2. **Radical recombination to the chain-bound hydroperoxide**
   - The C2 radical and O10 of HOO• form the C2–O10 bond.
   - Changes: C2–O10 forms; the unpaired electrons on C2 and O10 disappear.
   - Product: PA6–C2(H)(O10–O9–H12)–N1(H)–C(=O)–. Thus the OOH group is attached to the carbon vicinal to the amide nitrogen and remains part of the PA6 chain.

**Confirmed structural match**

The confirmed endpoint is the motif

`–CH(OOH)–NH–C(=O)–`

matched at N1–C2–O10–O9, with O9 bearing H12. The endpoint check used atoms [1,2,9,10], and the path contained two elementary steps with no chain cleavage. The hydroperoxide is therefore on the polymer backbone rather than released as a small molecule.

**Unresolved requirements and uncertainty**

The engine verified connectivity, charge, radical bookkeeping, and the declared endpoint, but not barriers, spin dynamics, or polymer-phase mobility. Step 1 is the uncertain one: direct H abstraction from a saturated α-amino C–H bond by triplet O₂ may have a substantial barrier; real dark thermal aging could instead be initiated by trace hydroperoxides or impurities not included in the supplied pool. The radical pair after step 1 has unassigned spin coupling, and formation of closed-shell hydroperoxide requires the radicals to meet on a singlet surface—this is not checked. The calculation used a gas-phase simplification; cage recombination and diffusion in solid/molten PA6 are also unverified. No alternative pathway is claimed to have been excluded.
