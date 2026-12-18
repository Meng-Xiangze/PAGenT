# Case 53

[All questions](../README.md) · [Operation record](record.json)

**reported** · declared target matched · 10 requests

## Original question

A cellulose chain composed of β-1,4-linked glucopyranosyl units, each bearing hydroxyl groups at C2, C3 and C6, undergoes thermo-oxidative aging in air in the dark, with no irradiation. Propose a plausible elementary pathway that forms a hydroperoxide group (C–OOH) on a ring carbon of the sugar unit. The hydroperoxide must still be on the cellulose chain at the end.

## Starting pool

Submitted SMILES · `[*:1][C@@H]1[C@H](O)[C@@H](O)[C@@H](O[*:2])[C@H](CO)O1.O=O`

Mapped structures in the initial material pool

`*[C@@H:1]1[C@H:2]([O:3][H:14])[C@@H:4]([O:5][H:15])[C@@H:6]([O:7]*)[C@H:8]([CH2:9][O:10][H:16])[O:11]1`

`[O:12]=[O:13]` · X3Sigma_g-

### Modelling assumptions

The cellulose is represented by its regular beta-(1->4)-D-glucopyranosyl repeat, with hydroxyls at C2, C3 and C6 and continuation ports at C1 and O4.

Air is represented by O2 alone; nitrogen and other air components are treated as inert and omitted.

The starting cellulose is pristine closed-shell material without pre-existing radicals or hydroperoxides.

The ring carbon bearing the hydroperoxide is not fixed; any ring C-H position of a glucopyranosyl unit is allowed.

The hydroperoxide oxygen atoms are assumed to derive from supplied O2 and abstractable H, not from a separately specified reagent.

## Retained pathway

![Retained steps](path.svg)

Each row shows the participating species. The engine checked these edits against the material pool. It did not establish kinetics, chemical preference or agreement with the original question.

1. **Radical 3-centre relay** · O12–O13 2→1 · Form O12–H19 · C2 implicit H 1→0 · C2 unpaired e⁻ 0→1 · O13 unpaired e⁻ 0→1 · O12–O13 triplet→∅

2. **Homolysis ↔ recombination** · Form C2–O17 · O17–O18 2→1 · C2 unpaired e⁻ 1→0 · O18 unpaired e⁻ 0→1 · O17–O18 triplet→∅

3. **Radical 3-centre relay** · Form O18–H20 · C1 implicit H 1→0 · C1 unpaired e⁻ 0→1 · O18 unpaired e⁻ 1→0

### Declared endpoint

- chain · `[C;R;H0]-[O;H0]-[OH]`

## Computation

no new calculation

## First answer

A plausible dark, thermo-oxidative route was verified on the cellulose repeat. It produces a hydroperoxide at ring carbon C2, and that hydroperoxide remains attached to the chain. No light is used.

**Verified elementary steps**

1. **Initiation by H abstraction from C2–H**
   - Triplet O₂ (O12–O13) abstracts the C2 hydrogen (H19) of the glucose ring.
   - Electron bookkeeping: O12–O13 double bond → single bond; O12–H19 forms; C2–H19 breaks.
   - Products: a C2 carbon radical (C2•) on the cellulose and a hydroperoxyl radical (H–O12–O13•).
   - Accepted as radical relay, with no additional rearrangement.

2. **O₂ capture at C2**
   - The C2 radical combines with the terminal oxygen O17 of a second triplet O₂ molecule (O17–O18).
   - C2–O17 forms and O17–O18 becomes a single bond, leaving O18•.
   - Product: a cellulose-bound C2-peroxyl radical, C2–O17–O18•.

3. **Intramolecular H transfer to make C–OOH**
   - The terminal peroxyl oxygen O18 abstracts the adjacent anomeric C1–H (H20) of the same cellulose repeat.
   - O18–H20 forms and C1–H20 breaks, shifting the radical to C1.
   - Product: C2–O17–O18–H20, i.e. a cellulose-bound C2 hydroperoxide, plus a C1 radical. Ring connectivity and both chain continuation sites remain intact.

The engine accepted these three steps. It recorded **steps = 3, expansions = 0, supplements = 1, withdrawals = 0, rejected step checks = 0**. The endpoint check matched the required ring-carbon hydroperoxide pattern `[C;R;H0]–[O;H0]–[OH]` to atoms **C2–O17–O18**, confirming that the hydroperoxide is still on the cellulose chain.

**Qualification**

This is a connectivity- and electron-bookkeeping-verified pathway, not a barrier calculation. In particular, direct H abstraction from a sugar C–H by triplet O₂ is a demanding initiation step in the dark; it is plausible as a slow thermo-oxidative initiation event, but its rate and barrier were not checked. Spin coupling, radical cage effects, the fate of the residual C1 and HOO• radicals, and possible subsequent hydroperoxide decomposition were also not tested. No claim is made that other initiation routes are excluded.
