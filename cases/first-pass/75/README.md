# Case 75

[All questions](../README.md) · [Operation record](record.json)

**reported** · declared target matched · 11 requests

## Original question

Poly(vinyl chloride) (PVC), repeating unit –CH2–CHCl–, is exposed to hydroxyl radicals (HO•) in air. The hydroxyl radicals are in unlimited supply. Propose a plausible elementary pathway, initiated by HO•, that forms a hydroperoxide group (C–OOH) on the PVC backbone. The hydroperoxide must still be on the polymer chain at the end.

## Starting pool

Submitted SMILES · `[*:1]CC(Cl)[*:2].O=O.[OH]`

Mapped structures in the initial material pool

`*[CH2:1][CH:2](*)[Cl:3]`

`[O:4]=[O:5]` · X3Sigma_g-

`[O:6][H:7]`

### Modelling assumptions

Air is represented by molecular oxygen, written O=O and therefore taken as ground-state triplet dioxygen.

One hydroxyl radical is included in the starting pool as the representative reagent; its stated unlimited supply allows further HO• to be used in the mechanism.

The PVC chain is represented by its shortest regular repeat unit with open continuation sites.

No light, solvent, temperature, stereochemistry, or tacticity was specified and none is assumed.

## Retained pathway

![Retained steps](path.svg)

Each row shows the participating species. The engine checked these edits against the material pool. It did not establish kinetics, chemical preference or agreement with the original question.

1. **Radical 3-centre relay** · Form O6–H14 · C2 implicit H 1→0 · C2 unpaired e⁻ 0→1 · O6 unpaired e⁻ 1→0

2. **Homolysis ↔ recombination** · Form C2–O4 · O4–O5 2→1 · C2 unpaired e⁻ 1→0 · O5 unpaired e⁻ 0→1 · O4–O5 triplet→∅

3. **Radical 3-centre relay** · Form O5–H15 · O5 unpaired e⁻ 1→0 · C9 implicit H 1→0 · C9 unpaired e⁻ 0→1

### Declared endpoint

- chain · `[CX4]-[OX2]-[OX2H1]`

## Computation

no new calculation

## First answer

A verified three-step elementary pathway is:

1. **Initiation by HO• — backbone H abstraction.**\
   Hydroxyl radical O6 abstracts the tertiary chlorine-bearing backbone hydrogen H14 from carbon C2 (the –CHCl– carbon).\
   - Broken: C2–H14\
   - Formed: O6–H14\
   - Products: water (H–O–H) and a PVC backbone radical at C2.\
   This is chemically reasonable because the C–H bond on the chlorine-substituted backbone carbon is the more activated PVC site.

2. **O2 capture — formation of a backbone peroxyl radical.**\
   Triplet dioxygen adds to the C2 radical: C2• + •O–O• → C2–O4–O5•.\
   - Formed: C2–O4\
   - The unpaired electron moves to terminal oxygen O5.\
   The result is a polymer-bound peroxyl radical, with the O–O bond retained.

3. **Hydroperoxide formation — H abstraction by the peroxyl radical.**\
   Terminal peroxyl oxygen O5 abstracts H15 from the neighboring chlorine-bearing backbone carbon C9. This closes a six-membered pseudo-ring in the hydrogen-transfer geometry.\
   - Formed: O5–H15\
   - Broken: C9–H15\
   - Products: C2–O4–O5–H hydroperoxide on the PVC backbone, plus a radical at C9.\

The hydroperoxide remains attached to the backbone at C2 as **–C(Cl)–OOH**, and the polymer chain is retained through both continuation sites. The final radical at C9 could continue autoxidation in air, but it is not needed for the requested hydroperoxide endpoint.

**Verification record:** endpoint motif `[CX4]-[OX2]-[OX2H1]` matched polymer atoms 2–4–5. Operations: 3 accepted steps, 2 chain expansions, 0 additional supplies, 0 withdrawals, and 0 rejected step checks. No transcription refinement was needed.

The engine verified connectivity, electron bookkeeping, triplet-O2 input, and the declared endpoint. It does not establish activation barriers, conformational accessibility, cage effects, or whether competing HO• additions occur; the six-membered hydrogen-transfer geometry is a plausibility clue rather than proof of the lowest-energy route.
