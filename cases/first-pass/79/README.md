# Case 79

[All questions](../README.md) · [Operation record](record.json)

**reported** · declared target matched · 9 requests

## Original question

A cellulose chain composed of β-1,4-linked glucopyranosyl units, each bearing hydroxyl groups at C2, C3 and C6, is exposed to hydroxyl radicals (HO•) in air. The hydroxyl radicals are in unlimited supply. Propose a plausible elementary pathway, initiated by HO•, that forms a hydroperoxide group (C–OOH) on a ring carbon of the sugar unit. The hydroperoxide must still be on the cellulose chain at the end.

## Starting pool

Submitted SMILES · `[*:1]O[C@H]1[C@@H](O)[C@H](O)[C@@H]([*:2])[C@H](CO)O1.O=O.[OH]`

Mapped structures in the initial material pool

`*[O:1][C@H:2]1[C@@H:3]([O:4][H:15])[C@H:5]([O:6][H:16])[C@@H:7](*)[C@H:8]([CH2:9][O:10][H:17])[O:11]1`

`[O:12]=[O:13]` · X3Sigma_g-

`[O:14][H:18]`

### Modelling assumptions

Cellulose is represented by one β-1,4-linked D-glucopyranosyl repeat with intact C2, C3 and C6 hydroxyls and open continuations at the glycosidic oxygen and C4.

Air is represented by triplet O2, and the stated unlimited hydroxyl-radical supply is represented by [OH].

A representative ring C–H bond is the site of initial attack; the exact ring carbon and any new stereochemistry of the hydroperoxide are not specified.

The stated exposure is treated as a gas-phase/surface-like aerobic radical exposure; no bulk water or illumination is added.

## Retained pathway

![Retained steps](path.svg)

Each row shows the participating species. The engine checked these edits against the material pool. It did not establish kinetics, chemical preference or agreement with the original question.

1. **Radical 3-centre relay** · Form O14–H19 · C2 implicit H 1→0 · C2 unpaired e⁻ 0→1 · O14 unpaired e⁻ 1→0

2. **Homolysis ↔ recombination** · Form C2–O12 · O12–O13 2→1 · C2 unpaired e⁻ 1→0 · O13 unpaired e⁻ 0→1 · O12–O13 triplet→∅

3. **Radical 3-centre relay** · Break O4–H15 · Form O13–H15 · O4 unpaired e⁻ 0→1 · O13 unpaired e⁻ 1→0

### Declared endpoint

- chain · `[C&R&H0]-[O&H0]-[O&H1]`

## Computation

no new calculation

## First answer

## Plausible pathway: HO•-initiated hydroperoxidation of cellulose

The exploration confirmed a three-step radical route that leaves the hydroperoxide attached to the cellulose repeat. The engine records **3 accepted elementary steps, 0 chain expansions, 0 withdrawn steps, and 0 rejected step checks**.

1. **Initiation by H-atom abstraction**
   - HO• (atom 14) abstracts a ring C–H hydrogen (H19) from ring carbon C2 (atom 2).
   - Products: H₂O (atoms 14, 18, 19) and a carbon-centered radical at C2.
   - Verified change: O14–H19 formed; C2–H19 broken; the unpaired electron moves from O14 to C2.

2. **Oxygen capture**
   - Triplet O₂ (atoms 12–13) adds at the C2 radical.
   - Verified change: C2–O12 formed, O12–O13 double bond becomes single, and the unpaired electron remains on terminal oxygen O13.
   - Product: a cellulose-bound peroxyl radical, C2–O12–O13•.

3. **Conversion of the peroxyl radical to hydroperoxide**
   - O13 abstracts H15 from the neighboring C3 hydroxyl oxygen O4 on the same sugar unit.
   - Verified change: O13–H15 formed and O4–H15 broken.
   - Product: C2–O12–O13–H15, i.e. a ring-carbon hydroperoxide, together with an alkoxyl radical at O4.

## Confirmed target and chain retention

The endpoint check matched the motif **[C&R&H0]–[O&H0]–[O&H1]** at atoms **2–12–13**. Both open cellulose continuation sites remain present: **s1 at atom 1** and **s2 at atom 7**. Thus the hydroperoxide is on the sugar ring and the cellulose chain is retained; no glycosidic bond was edited.

## Caveats

- The engine verified connectivity, electron bookkeeping and the declared target, not kinetic barriers or transition-state accessibility.
- The exact ring carbon and hydroperoxide stereochemistry were chosen as a representative site.
- Radical-pair spin and cage branching were not verified.
- Competing reactions such as further oxidation, β-scission, or radical recombination were not excluded.
- The medium was recorded as gas-phase/surface-like aerobic exposure, with triplet O₂ as the air model.
