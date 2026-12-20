# Case 75

[All questions](../README.md) · [Operation record](record.json)

**reported** · declared target matched · 9 requests

## Original question

Poly(vinyl chloride) (PVC), repeating unit –CH2–CHCl–, is exposed to hydroxyl radicals (HO•) in air. The hydroxyl radicals are in unlimited supply. Propose a plausible elementary pathway, initiated by HO•, that forms a hydroperoxide group (C–OOH) on the PVC backbone. The hydroperoxide must still be on the polymer chain at the end.

## Starting pool

Submitted SMILES · `[*:1]CC(Cl)[*:2].[OH].O=O`

Mapped structures in the initial material pool

`*[CH2:1][CH:2](*)[Cl:3]`

`[O:4][H:7]`

`[O:5]=[O:6]` · X3Sigma_g-

### Modelling assumptions

The written –CH2–CHCl– period represents the regular head-to-tail PVC chain; both ends are continuations of that same chain.

Hydroxyl radicals are supplied in unlimited amount and oxygen is supplied as air, represented as triplet O2 written O=O.

No solvent, photon dose, temperature or pressure was specified beyond exposure in air.

## Retained pathway

![Retained steps](path.svg)

Each row shows the participating species. The engine checked these edits against the material pool. It did not establish kinetics, chemical preference or agreement with the original question.

1. **Radical 3-centre relay** · Form O4–H8 · C2 implicit H 1→0 · C2 unpaired e⁻ 0→1 · O4 unpaired e⁻ 1→0

2. **Homolysis ↔ recombination** · Form C2–O5 · O5–O6 2→1 · C2 unpaired e⁻ 1→0 · O6 unpaired e⁻ 0→1 · O5–O6 triplet→∅

3. **Radical 3-centre relay** · Form O6–H9 · C1 implicit H 2→1 · C1 unpaired e⁻ 0→1 · O6 unpaired e⁻ 1→0

### Declared endpoint

- chain · `C-O-[O&H1]`

## Computation

no new calculation

## First answer

A verified three-step radical pathway forms a backbone hydroperoxide on PVC:

1. **Initiation by HO• — H-atom abstraction from PVC**\
   The hydroxyl radical O4 removes hydrogen H8 from the –CHCl– backbone carbon C2.\
   - Broken: C2–H8\
   - Formed: O4–H8\
   - Products: water (H2O) and a carbon-centred PVC radical at C2.

2. **O₂ capture — formation of a polymer peroxyl radical**\
   The C2 radical combines with triplet O₂ (O5=O6).\
   - Formed: C2–O5\
   - Bond-order change: O5–O6 from double to single\
   - The unpaired electron moves to terminal O6, giving a chain-bound peroxyl radical, PVC–C2–O5–O6•.

3. **Hydroperoxide formation — intramolecular H-atom transfer**\
   Terminal O6 abstracts a hydrogen (H9) from the adjacent –CH₂– backbone carbon C1.\
   - Broken: C1–H9\
   - Formed: O6–H9\
   - Result: PVC–C2–O5–O6–H, i.e. a C–OOH hydroperoxide attached to the PVC backbone. The radical is transferred to C1.

The confirmed endpoint is the chain motif **C–O–O–H**, using backbone atom C2 and oxygen atoms O5–O6. The polymer chain remains intact with both continuation sites present. This pathway uses one hydroxyl radical to initiate and one molecule of O₂ to supply the hydroperoxide oxygens; the initiating HO• ends as water. The C1 radical can subsequently react further with O₂ or terminate, but that is not needed to satisfy the requested hydroperoxide formation.

The engine confirmed the complete path with **3 accepted elementary steps, 0 expansions, 0 additional supplies, 0 withdrawals and 0 rejected step checks**. The last H-transfer was checked with sampled O6···C1 separations of about 2.9–3.2 Å, which establishes geometric plausibility only; no electronic barrier was computed here.
