# 16 · PEO pyrolysis to an aldehyde end

[All cases](../README.md)  ·  [Operation record](record.json)  ·  [← 15](../15/README.md)  ·  [17 →](../17/README.md)

**Answered** · declared target matched · 13 requests

## Original question

Poly(ethylene oxide) (PEO), repeating unit –CH2CH2–O–, undergoes inert thermal pyrolysis under nitrogen, with no O2 and no irradiation. Propose a plausible elementary pathway that leads to chain scission and forms an aldehyde chain end on the PEO fragments.

## Retained pathway

![Retained events in sequence](path.svg)

Brackets with ‡ show proposed bond changes. Electronic labels describe the proposed states.

## First answer

A plausible inert-pyrolysis radical pathway is:

$$
\sim\mathrm{CH_2CH_2{-}O{-}CH_2CH_2{-}O}\sim
$$

1. **Thermal backbone C–O homolysis.** Choosing a representative interior PEO linkage, O6–C11 is broken homolytically, giving two chains and complementary radicals: a chain-end alkoxy radical at O6 and a carbon radical at C11. This is the verified chain-scission event.
2. **Radical disproportionation by H transfer.** C11• abstracts a hydrogen from C4, the α-alkoxy carbon on the complementary fragment. This makes C11–H and moves the radical to C4, while O6 remains a radical. The two fragments must remain close enough for this transfer, as expected in a pyrolysis cage.
3. **Carbonyl formation.** The proximate C4• and O6• pair recombine as a π bond, increasing C4–O6 from single to double and leaving no unpaired electrons. This converts the left fragment into a PEO chain bearing the verified aldehyde end
   $$
   \sim\mathrm{O{-}CH_2{-}CH{=}O}
   $$
   while the other fragment acquires a saturated $`\mathrm{CH_3CH_2O{-}}`$ end.

The verified edits were: O6–C11 $`1\to0`$; C4–H $`1\to0`$ and C11–H $`0\to1`$; C4–O6 $`1\to2`$. The confirmed path contains **three accepted steps, three chain expansions, no added supplies, no withdrawals, and no rejected step checks**. `confirm_path` matched the required C–O cleavage at step 1 and the aldehyde motif through atoms 3–6; it found no unlinked cleavage or photon step. Thus no O₂ or light is part of this pathway.

This is a structural/electron-bookkeeping demonstration, not a calculated kinetic preference. The engine did not compute a barrier, and radical-pair spin coupling is unassigned in the returned states. Whether homolysis, cage escape, or competing PEO pyrolysis channels dominate at a given temperature remains an energetic and experimental question.

<details>
<summary>Starting pool, declared endpoint and event ledger</summary>

### Starting pool

Submitted SMILES · `[*:1]CCO[*:2]`

Mapped structures in the initial material pool

`*[CH2:1][CH2:2][O:3]*`

### Modelling assumptions

PEO is taken as a linear regular chain with unspecified end groups; the written repeat is the shortest complete –CH2CH2O– period.

A representative interior backbone C–O bond is chosen for the requested chain scission.

The requested aldehyde chain end is represented as a terminal –O–CH2–CHO PEO fragment end.

Heat supplies the pyrolysis energy; no O2, air, or photochemical excitation participates.

Any formaldehyde/formyl-radical intermediates used to explain the radical pathway are inferred and are not locked as required endpoints.

### Declared endpoint

- cleaved · `[CH2:1][O:2]`
- chain · `O-[C&H2]-[C&H1]=O`

### Event ledger

1. **Homolysis ↔ recombination** · Break O6–C11 · O6 unpaired e⁻ 0→1 · C11 unpaired e⁻ 0→1
2. **Radical 3-centre relay** · Form C11–H13 · C4 implicit H 2→1 · C4 unpaired e⁻ 0→1 · C11 unpaired e⁻ 1→0
3. **Homolysis ↔ recombination** · C4–O6 1→2 · C4 unpaired e⁻ 1→0 · O6 unpaired e⁻ 1→0

</details>
