# Case 50

[All questions](../README.md) · [Operation record](record.json)

**reported** · declared target matched · 9 requests

## Original question

Poly(vinyl chloride), repeating unit –CH2–CHCl–, undergoes thermo-oxidative aging in air in the dark, with no irradiation. Propose a plausible elementary pathway that forms a hydroperoxide group (C–OOH) on the PVC backbone. The hydroperoxide must still be on the polymer chain at the end.

## Starting pool

Submitted SMILES · `[*:1][CH2:2][CH:3]([Cl:4])[*:2].[O:5]=[O:6]`

Mapped structures in the initial material pool

`*[CH2:2][CH:3](*)[Cl:4]`

`[O:5]=[O:6]` · X3Sigma_g-

### Modelling assumptions

No initiator, catalyst, or defect structure is stated, so initiation is assumed to occur from a minor thermally labile/radical defect or trace radical in the dark.

Dioxygen is supplied by air and is treated as the ground-state triplet species O=O.

The pathway is a plausible elementary sequence, not a claim that it is the exclusive PVC aging route.

The hydroperoxide-bearing carbon may be either the chlorinated backbone carbon after H abstraction or a methylene carbon after H abstraction; the endpoint requires only a backbone C-OOH group.

## Retained pathway

![Retained steps](path.svg)

Each row shows the participating species. The engine checked these edits against the material pool. It did not establish kinetics, chemical preference or agreement with the original question.

1. **Homolysis ↔ recombination** · Break C3–Cl4 · C3 unpaired e⁻ 0→1 · Cl4 unpaired e⁻ 0→1

2. **Homolysis ↔ recombination** · Form C3–O5 · O5–O6 2→1 · C3 unpaired e⁻ 1→0 · O6 unpaired e⁻ 0→1 · O5–O6 triplet→∅

3. **Radical 3-centre relay** · Form O6–H7 · C2 implicit H 2→1 · C2 unpaired e⁻ 0→1 · O6 unpaired e⁻ 1→0

### Declared endpoint

- chain · `[CX4]-[OX2H0]-[OX2H1]`

## Computation

no new calculation

## First answer

The pathway was completed and the declared endpoint was confirmed.

### Elementary sequence
Using the numbered pool from the PVC repeat unit and triplet O₂:

1. **C3–Cl4 homolysis**\
   The backbone C–Cl bond breaks, giving a backbone carbon radical at C3 and a chlorine radical at Cl4.

2. **O₂ capture by the backbone radical**\
   C3 combines with O5 of triplet O₂. The O5–O6 π bond becomes a single bond, giving the backbone peroxyl radical C3–O5–O6•. This is a radical recombination, not free superoxide formation.

3. **Intramolecular H transfer to the terminal peroxyl oxygen**\
   A hydrogen on the adjacent backbone carbon C2 is transferred to O6. The C2–H bond is lost, O6–H is formed, and the unpaired electron moves to C2.

The resulting chain contains **C3–O5–O6–H7**, i.e. a backbone **C–OOH** group, while the polymer connectivity through C2–C3 is retained.

### Verification
- Confirmed endpoint: `[CX4]-[OX2H0]-[OX2H1]`
- Matched atoms: **C3, O5, O6**
- Steps accepted: **3**
- Chain expansions: **0**
- Added supplies: **0**
- Withdrawals: **0**
- Rejected step checks: **0**
- Light condition: **dark**, with **0 photons** used

### Qualifications
The engine verified bond changes, valences, radical counts, charge balance and retention of the hydroperoxide on the chain. It does **not** establish that C–Cl homolysis has a low enough barrier under a particular dark thermal-aging temperature. In ordinary PVC this would require a thermally labile defect or trace radical source; that initiation assumption remains unverified here. Other possible initiation routes and subsequent propagation or termination steps were not tested and are not excluded. The immediate product shown still has a backbone radical at C2 and a chlorine radical, so further radical chemistry would normally follow.
