# Case 47

[All questions](../README.md) · [Operation record](record.json)

**reported** · declared target matched · 7 requests

## Original question

Natural rubber, that is polyisoprene, with the repeating unit –CH2–C(CH3)=CH–CH2–, undergoes thermo-oxidative aging in air, in the dark. Propose a plausible elementary pathway that forms an allylic hydroperoxide group (C–OOH) on an allylic carbon of a backbone methylene. The hydroperoxide must still be on the polyisoprene chain at the end.

## Starting pool

Submitted SMILES · `[*:1]C/C(C)=C\C[*:2].O=O`

Mapped structures in the initial material pool

`*[CH2:1][C:2]([CH3:3])=[CH:4][CH2:5]*`

`[O:6]=[O:7]` · X3Sigma_g-

### Modelling assumptions

Natural rubber is taken as cis-1,4-polyisoprene with an open-ended linear chain; one repeat unit is shown and the C-C junction connects successive repeat units.

Air is represented by triplet dioxygen only; no water or other medium component is added.

Thermal initiation is assumed to form a trace allylic backbone radical capable of initiating autoxidation.

## Retained pathway

![Retained steps](path.svg)

Each row shows the participating species. The engine checked these edits against the material pool. It did not establish kinetics, chemical preference or agreement with the original question.

1. **Radical 3-centre relay** · O6–O7 2→1 · Form O6–H8 · C1 implicit H 2→1 · C1 unpaired e⁻ 0→1 · O7 unpaired e⁻ 0→1 · O6–O7 triplet→∅

2. **Homolysis ↔ recombination** · Form C1–O7 · C1 unpaired e⁻ 1→0 · O7 unpaired e⁻ 1→0

### Declared endpoint

- chain · `[*][C;H1]([O][OH])C=C[*]`

## Computation

no new calculation

## First answer

A two-step dark radical pathway was verified and the endpoint confirmed. It forms the hydroperoxide on the same polyisoprene backbone carbon that originally bore the allylic methylene hydrogens, with no chain scission.

### Elementary steps

1. **Allylic H abstraction by triplet O₂**\
   The triplet dioxygen `O6–O7` acts as a radical H acceptor at the allylic backbone methylene `C1`. The C1–H bond breaks, O6–H forms, and the two unpaired electrons end up on C1 and O7:
   - broken: C1–H
   - formed: O6–H
   - radicals: allylic C1• and hydroperoxyl O7•\

2. **Radical recombination**\
   The allylic chain radical C1• and the terminal O7• of •OOH pair to form the C1–O7 sigma bond:
   - formed: C1–O7
   - unpaired electrons consumed on C1 and O7\
   The resulting group is `C1–O7–O6–H`, i.e. a neutral `C–OOH` hydroperoxide attached to the chain.

The confirmed motif is `[*][C;H1]([O][OH])C=C[*]`, matched across the polyisoprene repeat, with no net chain cutting.

### Accounting and qualifications

- Operations recorded: **2 accepted steps, 0 expansions, 0 supplements, 0 withdrawals, 0 rejected step checks**.
- Conditions: **dark, gas phase, no photons used**; one dioxygen molecule supplies both hydroperoxide oxygens.
- The engine verified bond/electron bookkeeping and the declared endpoint only.
- It did **not** establish a barrier, rate, cage-recombination probability, or spin-surface accessibility. In real thermo-oxidative aging, direct triplet-O₂ allylic H abstraction is slow and initiation may instead involve trace radicals or pre-existing hydroperoxide decomposition; that alternative is not excluded.
