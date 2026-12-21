# Case 68

[All questions](../README.md) · [Operation record](record.json)

**reported** · declared target matched · 11 requests

## Original question

A cellulose chain composed of β-1,4-linked glucopyranosyl units, each bearing hydroxyl groups at C2, C3 and C6, undergoes photo-oxidation under UV light in air. A discrete amount of tert-butyl hydroperoxide is already present as a peroxide photoinitiator and is not replenished. Propose a plausible elementary pathway that forms a hydroperoxide group (C–OOH) on a ring carbon of the sugar unit. The hydroperoxide must still be on the cellulose chain at the end.

## Starting pool

Submitted SMILES · `[*:1]O[C@@H]1O[C@H](CO)[C@@H]([*:2])[C@H](O)[C@H]1O.CC(C)(C)OO.O=O`

Mapped structures in the initial material pool

`*[O:1][C@@H:2]1[O:3][C@H:4]([CH2:5][O:6][H:20])[C@@H:7](*)[C@H:8]([O:9][H:21])[C@H:10]1[O:11][H:22]`

`[CH3:12][C:13]([CH3:14])([CH3:15])[O:16][O:17][H:23]`

`[O:18]=[O:19]` · X3Sigma_g-

### Modelling assumptions

The cellulose is represented by one β-D-anhydroglucopyranose repeat with open C4–O glycosidic junction ports; chain length and actual end groups are unspecified.

Air oxygen is represented as triplet O2 written as O=O.

UV light is treated as illumination without a specified finite photon dose.

Only a small initiating fraction of the discrete tert-butyl hydroperoxide is expected to undergo photolysis; the requested endpoint does not require complete consumption of the initiator.

The specific ring-carbon position of the hydroperoxide is not fixed by the request; the proposed elementary route may place it at a C–H site on a glucopyranosyl ring carbon.

## Retained pathway

![Retained steps](path.svg)

Each row shows the participating species. The engine checked these edits against the material pool. It did not establish kinetics, chemical preference or agreement with the original question.

1. **Homolysis ↔ recombination** · Break O16–O17 · O16 unpaired e⁻ 0→1 · O17 unpaired e⁻ 0→1

2. **Radical 3-centre relay** · Form O17–H24 · C4 implicit H 1→0 · C4 unpaired e⁻ 0→1 · O17 unpaired e⁻ 1→0

3. **Homolysis ↔ recombination** · Form C4–O18 · O18–O19 2→1 · C4 unpaired e⁻ 1→0 · O19 unpaired e⁻ 0→1 · O18–O19 triplet→∅

4. **Radical 3-centre relay** · Form O19–H25 · C7 implicit H 1→0 · C7 unpaired e⁻ 0→1 · O19 unpaired e⁻ 1→0

### Declared endpoint

- chain · `[C&R]-[O&X2&H0]-[O&X2&H1]`

## Computation

no new calculation

## First answer

## Plausible pathway

The confirmed path (`d005efab8dff`) uses four elementary steps and places a hydroperoxide on a glucopyranosyl ring carbon that remains part of the cellulose chain.

1. **Photolytic initiation.** UV absorption breaks the O–O bond of the discrete *tert*-butyl hydroperoxide, atoms O16–O17, giving *tert*-butoxy radical `tBuO•` (O16) and hydroxyl radical `HO•` (O17). One photon was recorded for this event.
2. **Ring C–H abstraction.** O17• abstracts the hydrogen on ring carbon atom 4. This forms water from O17 and leaves carbon atom 4 as a cellulose-bound ring radical. No glycosidic link is changed.
3. **O₂ capture.** The carbon-4 radical joins one oxygen of triplet O₂, atoms O18–O19, forming C4–O18–O19•. The cellulose therefore carries a ring-bound peroxyl radical.
4. **Hydrogen transfer to give C–OOH.** Terminal O19• abstracts H25 from a neighbouring ring carbon, atom 7. This forms O19–H and gives the cellulose-bound hydroperoxide C4–O18–O19–H, while moving the radical to C7.

The verified endpoint motif is `[C&R]-[O&X2&H0]-[O&X2&H1]`, matched at atoms `[4,18,19]`. Atom 4 is still a ring carbon attached to the cellulose framework, and both open chain-continuation sites remain unchanged. The hydroperoxide is not a free fragment.

## Operation record

- Four step checks were accepted and committed.
- `confirm_path` succeeded; the chain requirement matched atoms 4, 18 and 19.
- Operations: 4 steps, 0 chain expansions, 0 pool supplements, 0 withdrawals, 0 rejected step checks.
- No peroxide was replenished. The modeled O₂ is the air-derived oxidant, and water is released from the initiating hydroxyl radical.

## Limits and unresolved points

The engine verified connectivity, atom/charge balance, electron bookkeeping and the structural endpoint, not kinetics. No barrier calculation, conformer search or local DFT was run. The intramolecular C7–H transfer was not geometry-validated; the receipt noted that reactant distances were unavailable after capping.

Spin coupling between the carbon radical and triplet O₂, possible intersystem crossing, radical-pair cage behaviour and excited-state accessibility were not verified. The light record contains one photon, but absorption and electronic evolution were explicitly marked unverified. The sequence is therefore a structurally valid, chemically plausible radical-chain proposal, not a demonstrated minimum-energy mechanism. It also leaves `tBuO•` and the C7 radical, so it is propagation rather than radical termination.
