# Case 79

[All questions](../README.md) · [Operation record](record.json)

**reported** · declared target matched · 9 requests

## Original question

A cellulose chain composed of β-1,4-linked glucopyranosyl units, each bearing hydroxyl groups at C2, C3 and C6, is exposed to hydroxyl radicals (HO•) in air. The hydroxyl radicals are in unlimited supply. Propose a plausible elementary pathway, initiated by HO•, that forms a hydroperoxide group (C–OOH) on a ring carbon of the sugar unit. The hydroperoxide must still be on the cellulose chain at the end.

## Starting pool

Submitted SMILES · `OC[C@@H]1[C@H](O[*:2])[C@@H](O)[C@H](O)[C@@H]([*:1])O1.[OH].O=O`

Mapped structures in the initial material pool

`*[O:5][C@H:4]1[C@@H:3]([CH2:2][O:1][H:15])[O:11][C@H:10](*)[C@@H:8]([O:9][H:17])[C@@H:6]1[O:7][H:16]`

`[O:12][H:18]`

`[O:13]=[O:14]` · X3Sigma_g-

### Modelling assumptions

The drawn window is one anhydroglucose residue of a regular beta-1,4-linked cellulose chain; the two open sites are the C1-side and O4-side polymer continuations.

The hydroxyl radical is represented as neutral [OH] and is assumed to be available repeatedly, as stated by unlimited supply.

Air is represented by triplet O2 (O=O); no water, light, or other coreactant was stated.

## Retained pathway

![Retained steps](path.svg)

Each row shows the participating species. The engine checked these edits against the material pool. It did not establish kinetics, chemical preference or agreement with the original question.

1. **Radical 3-centre relay** · Form O12–H19 · C6 implicit H 1→0 · C6 unpaired e⁻ 0→1 · O12 unpaired e⁻ 1→0

2. **Homolysis ↔ recombination** · Form C6–O13 · O13–O14 2→1 · C6 unpaired e⁻ 1→0 · O14 unpaired e⁻ 0→1 · O13–O14 triplet→∅

3. **Radical 3-centre relay** · Form O14–H20 · C8 implicit H 1→0 · C8 unpaired e⁻ 0→1 · O14 unpaired e⁻ 1→0

### Declared endpoint

- chain · `[C&R]-[O&H0]-[O&H1]`

## Computation

no new calculation

## First answer

A verified three-step radical pathway is:

1. **Initiation by HO•.** The hydroxyl radical O12–H18 abstracts a ring C–H hydrogen from atom 6 of the glucopyranosyl residue. This forms water O12(H18)(H19) and a ring-carbon radical at C6. No glycosidic or ring bond is broken.

2. **O₂ capture.** Triplet O₂ (O13=O14, represented as •O–O• in the radical bookkeeping) adds at the C6 radical. A C6–O13 bond forms, the O13–O14 bond becomes single, and an O14 peroxyl radical is produced: cellulose–C6–O13–O14•.

3. **Hydroperoxide formation by H transfer.** The peroxyl radical O14 abstracts a hydrogen from a second ring C–H, at C8. This forms O14–H20, giving the cellulose-bound hydroperoxide C6–O13–O14–H, and leaves a new carbon radical at C8.

The final product therefore contains a hydroperoxide attached to a ring carbon of the same cellulose residue: **C6–OOH**. Both polymer continuation sites remain present, so the hydroperoxide remains on the cellulose chain. The endpoint check matched atoms **[6, 13, 14]** to `[C&R]-[O&H0]-[O&H1]`.

The pathway was confirmed with **3 accepted elementary steps, 0 expansions, 0 supplements and 0 withdrawals**; all three steps are linked to the verified product. The engine checked connectivity, atom balance and radical/charge bookkeeping. It did not calculate activation barriers, spin-crossing probabilities, or competing reactions—for example, further O₂ capture or quenching of the residual C8 radical—so the relative importance of this route remains unquantified.
