# Case 08

[All questions](../README.md) · [Operation record](record.json)

**reported** · declared target matched · 9 requests

## Original question

Consider poly(methyl methacrylate) (PMMA) heated in the dark without oxygen. Propose a plausible sequence of elementary reactions that releases a free, neutral methyl methacrylate (MMA) molecule.

## Starting pool

Submitted SMILES · `[*:101][CH2:1][C:2]([CH3:3])([C:4](=[O:5])[O:6][CH3:7])[*:102]`

Mapped structures in the initial material pool

`*[CH2:1][C:2](*)([CH3:3])[C:4](=[O:5])[O:6][CH3:7]`

### Modelling assumptions

The PMMA is represented as a regular head-to-tail vinyl polymer; chain length and stereochemical configurations are unspecified.

No oxygen participates, and thermal radical generation is inferred for decomposition in the dark.

The elementary sequence is not committed at this stage; only the material, conditions, and required released MMA are defined.

## Retained pathway

![Retained steps](path.svg)

Each row shows the participating species. The engine checked these edits against the material pool. It did not establish kinetics, chemical preference or agreement with the original question.

1. **Homolysis ↔ recombination** · Break C2–C21 · C2 unpaired e⁻ 0→1 · C21 unpaired e⁻ 0→1

2. **Radical 3-centre relay** · C1–C2 1→2 · Break C1–C12 · C2 unpaired e⁻ 1→0 · C12 unpaired e⁻ 0→1

### Declared endpoint

- free · `C=C(C)C(=O)OC`
- cleaved · `[C&H2:1]-[C:2]`

## Computation

no new calculation

## First answer

A structurally and electronically checked two-step radical depolymerization sequence releases one free, neutral MMA molecule within the recorded dark, oxygen-free model.

1. **Backbone homolysis.** The C2–C21 bond of a regular head-to-tail PMMA repeat sequence was homolytically cleaved (accepted step 1, `primitive.homolysis_recombination`). This produced one unpaired electron on C2, which is α to an ester carbonyl, and one on C21, a terminal CH₂. No charge is created.

2. **β-Scission/de-propagation.** The C2 radical underwent a three-centre radical relay (accepted step 2, `primitive.radical_3center_relay`): the existing C1–C2 single bond increased to a double bond, the C1–C12 backbone bond broke, and the radical was transferred from C2 to C12. This detached atoms 1–7 as neutral MMA, `C=C(C)C(=O)OC`, while the residual chain retained a radical at C12. The same chain-end depropagation could in principle continue, releasing further monomer units; the separately produced C21 radical remains on the other fragment.

Verification by `confirm_path` was successful (`path_id aedc6cef948e`):

- **Free MMA:** matched `C=C(C)C(=O)OC`, absent before and present once after the sequence, using atoms 1–7.
- **Required cleavage:** matched the broken C1–C12 bond in step 2.
- **Linkage to product:** `product_steps` are 1 and 2; `unlinked_cleavages` is empty.
- **Recorded operations:** 2 accepted elementary steps, 2 chain expansions to expose neighbours, 0 supply additions, 0 withdrawals, and 0 rejected step checks. Both proposed steps were checked and committed; neither was withdrawn or rejected.

This is a plausibility argument for thermal radical unzipping, not a kinetic proof. The engine checked connectivity, electron and charge bookkeeping, and the declared product, but did not calculate a barrier or establish whether this particular homolysis site dominates real PMMA pyrolysis; radical-pair spin coupling, cage effects, initiation by chain-end defects, and termination steps remain unverified.
