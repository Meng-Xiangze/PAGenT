# Case 53

[All questions](../README.md) · [Operation record](record.json)

**reported** · declared target matched · 10 requests

## Original question

A cellulose chain composed of β-1,4-linked glucopyranosyl units, each bearing hydroxyl groups at C2, C3 and C6, undergoes thermo-oxidative aging in air in the dark, with no irradiation. Propose a plausible elementary pathway that forms a hydroperoxide group (C–OOH) on a ring carbon of the sugar unit. The hydroperoxide must still be on the cellulose chain at the end.

## Starting pool

Submitted SMILES · `[*:1]O[C@H]1O[C@H](CO)[C@@H]([*:2])[C@H](O)[C@H]1O.O=O`

Mapped structures in the initial material pool

`*[O:1][C@H:2]1[O:3][C@H:4]([CH2:5][O:6][H:14])[C@@H:7](*)[C@H:8]([O:9][H:15])[C@H:10]1[O:11][H:16]`

`[O:12]=[O:13]` · X3Sigma_g-

### Modelling assumptions

The cellulose chain is represented by one regular beta-1,4-D-glucopyranosyl repeat; the * ports mark continuation of the real polymer chain, not end groups.

Air is modeled as triplet O2 written as O=O; no water or other medium is included because none was stated.

Dark aging means no photons, so photons is set to 0.

No radical initiator or trace co-oxidant was specified; the proposed elementary pathway is an autoxidation sequence initiated thermally or by trace radicals.

Only the requested hydroperoxide on a ring carbon still attached to the cellulose chain is locked; other oxidation products and byproducts are not required.

## Retained pathway

![Retained steps](path.svg)

Each row shows the participating species. The engine checked these edits against the material pool. It did not establish kinetics, chemical preference or agreement with the original question.

1. **Radical 3-centre relay** · O12–O13 2→1 · Form O12–H19 · C4 implicit H 1→0 · C4 unpaired e⁻ 0→1 · O13 unpaired e⁻ 0→1 · O12–O13 triplet→∅

2. **Homolysis ↔ recombination** · Form C4–O17 · O17–O18 2→1 · C4 unpaired e⁻ 1→0 · O18 unpaired e⁻ 0→1 · O17–O18 triplet→∅

3. **Radical 3-centre relay** · Form O18–H20 · C8 implicit H 1→0 · C8 unpaired e⁻ 0→1 · O18 unpaired e⁻ 1→0

### Declared endpoint

- chain · `[C&R&X4]-[O&H0]-[O&H1]`

## Computation

no new calculation

## First answer

A confirmed three-step elementary autoxidation sequence forms a cellulose-bound hydroperoxide.

### Mechanism

1. **Dark thermal initiation — H abstraction by triplet O₂**\
   One triplet O₂ molecule (O12–O13) abstracts the ring C4 hydrogen H19 through a three-centre O–H–C relay:
   - O12–H19 forms,
   - O12–O13 becomes a single bond,
   - C4 loses H and becomes a carbon radical,
   - the oxygen molecule becomes HO₂•, with the radical on O13.

2. **O₂ capture — formation of a chain-bound peroxyl radical**\
   The C4 radical combines with one oxygen of a second triplet O₂ molecule (O17–O18):
   - C4–O17 forms,
   - O17–O18 remains a single bond,
   - the unpaired electron is now on terminal O18.\
   The resulting group is the cellulose-bound peroxyl radical C4–O17–O18•.

3. **Hydrogen transfer — formation of C4–OOH**\
   Terminal O18 abstracts H20 from the neighbouring ring C8:
   - O18–H20 forms,
   - C8–H20 breaks, leaving a C8 radical,
   - the C4 group becomes C4–O17–O18–H, i.e. C4–OOH.

### Verified endpoint

`confirm_path` succeeded for path `38f3e4b3b77b`. The required chain motif

`[C&R&X4]-[O&H0]-[O&H1]`

matched atoms **[4,17,18]**: C4 is a ring carbon with no remaining hydrogen, bonded to O17 bearing no hydrogen, which is bonded to O18 bearing H20. Both polymer continuation sites remain present, so the hydroperoxide is still on the cellulose chain. No chain scission was introduced.

Operation counts: **3 accepted elementary steps, 1 added O₂ supply, 0 chain expansions, 0 withdrawals, 0 rejected step checks**. All three steps feed the confirmed product.

This is a structurally verified pathway, not a kinetic proof. In particular, direct abstraction of a C–H bond by triplet O₂ is a high-barrier thermal initiation; in real dark aging the initiating radical could instead come from trace impurities or pre-existing oxidation. The engine did not test that alternative, and radical-pair spin coupling and barriers remain unverified. The residual C8 radical could continue propagation in subsequent chemistry, but further products were not required for this endpoint.
