# Case 52

[All questions](../README.md) · [Operation record](record.json)

**reported** · declared target matched · 13 requests

## Original question

Poly(methyl methacrylate) (PMMA), repeating unit –CH2–C(CH3)(COOCH3)–, undergoes thermo-oxidative aging in air in the dark, with no irradiation. Propose a plausible elementary pathway that forms a hydroperoxide group (C–OOH) on the PMMA backbone. The hydroperoxide must still be on the polymer at the end.

## Starting pool

Submitted SMILES · `[*:1]CC(C)(C(=O)OC)[*:2].O=O`

Mapped structures in the initial material pool

`*[CH2:1][C:2](*)([CH3:3])[C:4](=[O:5])[O:6][CH3:7]`

`[O:8]=[O:9]` · X3Sigma_g-

### Modelling assumptions

Air is represented by molecular oxygen, O=O, as the oxidant.

The polymer is treated as a regular head-to-tail PMMA chain; a single repeat unit is shown with open continuation sites.

The hydroperoxide may form at either backbone carbon unless a specific backbone site is specified.

No light, photoinitiator, or added catalyst is assumed.

## Retained pathway

![Retained steps](path.svg)

Each row shows the participating species. The engine checked these edits against the material pool. It did not establish kinetics, chemical preference or agreement with the original question.

1. **Radical 3-centre relay** · O8–O9 2→1 · Form O8–H10 · C1 implicit H 2→1 · C1 unpaired e⁻ 0→1 · O9 unpaired e⁻ 0→1 · O8–O9 triplet→∅

2. **Homolysis ↔ recombination** · Form C1–O11 · O11–O12 2→1 · C1 unpaired e⁻ 1→0 · O12 unpaired e⁻ 0→1 · O11–O12 triplet→∅

3. **Radical 3-centre relay** · Form O12–H20 · O12 unpaired e⁻ 1→0 · C13 implicit H 2→1 · C13 unpaired e⁻ 0→1

### Declared endpoint

- chain · `C(-C)(-C)-O-[O&H1]`

## Computation

no new calculation

## First answer

A verified three-step dark thermo-oxidative route is:

1. **Initiation by triplet O₂.** One oxygen atom of O₂ (O8) abstracts a hydrogen (H10) from the PMMA backbone CH₂ carbon C1.\
   - C1–H is broken and O8–H is formed; the O–O bond becomes single.\
   - Products: backbone radical at C1 and hydroperoxyl radical •OOH (O9–O8–H10).

2. **O₂ capture by the backbone radical.** A second triplet O₂ molecule adds to C1 through O11.\
   - Forms C1–O11 and leaves the terminal oxygen O12 as the radical center: a polymer-bound peroxyl radical, C1–O11–O12•.

3. **Intermolecular H-atom transfer.** Terminal peroxyl oxygen O12 abstracts a hydrogen (H20) from the backbone CH₂ carbon C13 of a neighboring PMMA chain.\
   - O12–H20 forms, C13–H breaks, and the radical transfers to C13.\
   - The product on the first PMMA chain is the backbone hydroperoxide C1–O11–O12–H20. The hydroperoxide remains covalently attached to the polymer.

The endpoint check confirmed the motif **C(-C)(-C)–O–O–H** at atoms [1, 2, 11, 12] across the PMMA unit, with the hydroperoxide still on the polymer.

The accepted path has **3 steps**. The recorded operations are **2 supplies** (one additional O₂ and one neighboring PMMA chain), **0 expansions**, **1 withdrawn pending proposal**, and **0 rejected step checks**. The withdrawn proposal was an intramolecular methyl H abstraction; withdrawal discarded that uncommitted proposal and did not constitute a rejection by the engine.

The remaining species include a hydroperoxyl radical and a backbone radical on the donor chain; these radicals could undergo subsequent termination or further propagation. The engine verified connectivity, electron bookkeeping and the required endpoint, but it did not establish activation barriers or exclude alternative pathways. The initial direct O₂ H-abstraction is expected to be slow in the dark; its feasibility under a particular aging temperature remains an unverified kinetic assumption.
