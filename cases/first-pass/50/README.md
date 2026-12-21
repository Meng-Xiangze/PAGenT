# Case 50

[All questions](../README.md) · [Operation record](record.json)

**reported** · declared target matched · 10 requests

## Original question

Poly(vinyl chloride), repeating unit –CH2–CHCl–, undergoes thermo-oxidative aging in air in the dark, with no irradiation. Propose a plausible elementary pathway that forms a hydroperoxide group (C–OOH) on the PVC backbone. The hydroperoxide must still be on the polymer chain at the end.

## Starting pool

Submitted SMILES · `[*:1]CC(Cl)[*:2].O=O`

Mapped structures in the initial material pool

`*[CH2:1][CH:2](*)[Cl:3]`

`[O:4]=[O:5]` · X3Sigma_g-

### Modelling assumptions

Air is represented by molecular O2, default triplet O=O, as the oxidant supply; other air components are not explicitly modeled.

PVC is treated as a regular linear polymer, with one shortest repeat shown using open continuation sites.

The stated dark, non-irradiated condition corresponds to zero supplied photons; no photochemical initiation is included.

The hydroperoxide may be placed on either available backbone carbon of PVC unless a more specific regioselectivity is requested.

## Retained pathway

![Retained steps](path.svg)

Each row shows the participating species. The engine checked these edits against the material pool. It did not establish kinetics, chemical preference or agreement with the original question.

1. **Radical 3-centre relay** · O4–O5 2→1 · Form O4–H6 · C2 implicit H 1→0 · C2 unpaired e⁻ 0→1 · O5 unpaired e⁻ 0→1 · O4–O5 triplet→∅

2. **Homolysis ↔ recombination** · Form C2–O7 · O7–O8 2→1 · C2 unpaired e⁻ 1→0 · O8 unpaired e⁻ 0→1 · O7–O8 triplet→∅

3. **Radical 3-centre relay** · Form O8–H9 · C1 implicit H 2→1 · C1 unpaired e⁻ 0→1 · O8 unpaired e⁻ 1→0

### Declared endpoint

- chain · `[#6]-[O&H0]-[O&H1]`

## Computation

no new calculation

## First answer

A plausible dark, thermal autoxidation route is a three-step radical chain sequence on the PVC backbone. The engine verified the atom changes, electron bookkeeping, and the required chain-bound hydroperoxide.

Let the PVC repeat be C1H₂–C2H(Cl), with open sites retained at both ends. The first O₂ is O4–O5; a second O₂ supplied for the addition step is O7–O8.

1. **Initiation by H abstraction from the CHCl carbon.**\
   Triplet O₂ abstracts H from C2 through a radical 3-centre relay: C2–H breaks, O4–H forms, O4–O5 order falls from 2 to 1, and radicals appear at C2 and O5.\
   Products: a backbone radical at C2 and HOO• (H–O4–O5•).

2. **O₂ addition to the backbone radical.**\
   C2 radical combines with one oxygen radical centre of the second O₂: C2–O7 forms, O7–O8 order falls from 2 to 1, C2 radical is consumed, and the remaining radical is on O8.\
   Product: a chain-bound peroxy radical, C2–O7–O8•.

3. **Intramolecular H transfer to the peroxy radical.**\
   O8• abstracts a hydrogen from the adjacent backbone CH₂ carbon C1: C1–H breaks, O8–H forms, and the radical moves to C1.\
   Final chain unit: C2–O7(O)–O8(O–H). This is the required C–OOH group, still attached to the PVC backbone. The chain radical at C1 also remains on the polymer.

The final verified chain fragment contains the hydroperoxide path **C2–O7–O8**, matched as `[#6]-[O&H0]-[O&H1]`. Both polymer open sites remain, so the hydroperoxide is on the intact chain; no backbone cleavage occurs. HOO• from the initiation step remains as a separate species.

Audit: `confirm_path` succeeded with endpoint verified, 3 accepted steps, 1 supplemental O₂ addition, 0 expansions, 0 withdrawals, and 0 rejected step checks. No photons were used, consistent with the recorded dark condition. No ionic intermediates or proton relay were involved; all species remain neutral, and the H transfers are radical relays.

Limitations: the engine checked connectivity and electron bookkeeping, not barriers. The geometry check for step 3 gave C1···O8 distances of about 2.9–3.2 Å from a force-field model, but no transition state or barrier was computed. Radical-pair spin coupling and any surface-crossing requirement were not resolved by the engine. Intermolecular H abstraction from a neighbouring repeat or chain is an untested alternative to step 3, and hydroperoxide formation at the other backbone carbon was not explored.
