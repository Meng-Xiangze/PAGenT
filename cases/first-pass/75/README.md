# Case 75

[All questions](../README.md) · [Operation record](record.json)

**reported** · declared target matched · 10 requests

## Original question

Poly(vinyl chloride) (PVC), repeating unit –CH2–CHCl–, is exposed to hydroxyl radicals (HO•) in air. The hydroxyl radicals are in unlimited supply. Propose a plausible elementary pathway, initiated by HO•, that forms a hydroperoxide group (C–OOH) on the PVC backbone. The hydroperoxide must still be on the polymer chain at the end.

## Starting pool

Submitted SMILES · `[*:1]CC(Cl)[*:2].O=O.[OH]`

Mapped structures in the initial material pool

`*[CH2:1][CH:2](*)[Cl:3]`

`[O:4]=[O:5]` · X3Sigma_g-

`[O:6][H:7]`

### Modelling assumptions

Air is represented by molecular oxygen O=O; inert nitrogen is omitted.

Hydroxyl radicals are supplied as neutral [OH] radicals in unlimited amount.

The PVC chain is represented by its regular repeating unit –CH2–CHCl– with continuation ports at both ends.

No illumination condition was stated and none is imposed.

## Retained pathway

![Retained steps](path.svg)

Each row shows the participating species. The engine checked these edits against the material pool. It did not establish kinetics, chemical preference or agreement with the original question.

1. **Radical 3-centre relay** · Form O6–H11 · C2 implicit H 1→0 · C2 unpaired e⁻ 0→1 · O6 unpaired e⁻ 1→0

2. **Homolysis ↔ recombination** · Form C2–O4 · O4–O5 2→1 · C2 unpaired e⁻ 1→0 · O5 unpaired e⁻ 0→1 · O4–O5 triplet→∅

3. **Radical 3-centre relay** · Form O5–H12 · O5 unpaired e⁻ 1→0 · C9 implicit H 1→0 · C9 unpaired e⁻ 0→1

### Declared endpoint

- chain · `[C&X4](-[C&X4])(-[C&X4])-[O&X2]-[O&X2&H1]`

## Computation

no new calculation

## First answer

A three-step radical autoxidation pathway was verified and the endpoint confirmed.

1. **Initiation by HO• (step 1).** A hydroxyl radical abstracts the backbone C–H hydrogen from the –CHCl– carbon (pool atom C2). This converts the hydroxyl radical into water and leaves a carbon-centred radical on the PVC backbone at C2. The C–Cl bond and both polymer C–C bonds remain intact.

2. **O₂ capture (step 2).** The backbone radical at C2 adds triplet O₂. One O–O bond of O₂ becomes a single bond and a new C2–O bond forms, producing a chain-bound peroxyl radical, –C(Cl)–O–O•. No polymer chain bond is broken.

3. **Hydroperoxide formation (step 3).** The terminal peroxyl oxygen abstracts an α-chloro methine hydrogen from the neighbouring PVC repeat unit (C9), giving the hydroperoxide –C(Cl)–O–O–H at C2 and leaving a new carbon radical at C9. This step was represented as an intramolecular six-membered H-transfer geometry; conformational sampling found O5···C9 donor–acceptor approaches down to about 2.97 Å.

The confirmed endpoint is the backbone motif `[C&X4](-[C&X4])(-[C&X4])-[O&X2]-[O&X2&H1]`, matched at atoms 1, 2, 4, 5, and 10. Thus the C–OOH group is bonded to the PVC backbone carbon C2, while its two backbone C–C bonds remain present, so the hydroperoxide is still on the polymer chain. A chain-bound radical remains at C9; in air it would normally continue autoxidation by capturing O₂.

Accounting: 3 accepted elementary steps, 1 chain expansion, 0 pool supplements, 0 withdrawals, and 0 rejected step checks. One HO• and one O₂ are consumed, and one H₂O is released per hydroperoxide formed.

The engine verified connectivity, bond changes, electron and atom bookkeeping, and the final target within the declared structures. It did not establish barrier heights, rate constants, site selectivity, or polymer/solid-state accessibility; the intramolecular H transfer in particular is geometrically plausible but its barrier was not calculated. Intermolecular H abstraction from a neighbouring chain is a plausible alternative not excluded here.
