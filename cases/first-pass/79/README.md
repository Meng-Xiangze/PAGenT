# Case 79

[All questions](../README.md) · [Operation record](record.json)

**reported** · declared target matched · 9 requests

## Original question

A cellulose chain composed of β-1,4-linked glucopyranosyl units, each bearing hydroxyl groups at C2, C3 and C6, is exposed to hydroxyl radicals (HO•) in air. The hydroxyl radicals are in unlimited supply. Propose a plausible elementary pathway, initiated by HO•, that forms a hydroperoxide group (C–OOH) on a ring carbon of the sugar unit. The hydroperoxide must still be on the cellulose chain at the end.

## Starting pool

Submitted SMILES · `*[C@@H]1O[C@H](CO)[C@@H](O*)[C@H](O)[C@H]1O.[OH].O=O`

Mapped structures in the initial material pool

`*[C@@H:1]1[O:2][C@H:3]([CH2:4][O:5][H:15])[C@@H:6]([O:7]*)[C@H:8]([O:9][H:16])[C@H:10]1[O:11][H:17]`

`[O:12][H:18]`

`[O:13]=[O:14]` · X3Sigma_g-

### Modelling assumptions

Air is represented by triplet dioxygen, O=O; atmospheric water vapor, nitrogen and other gases are not included.

Hydroxyl radical is represented as neutral [OH] and may be supplied repeatedly because the user specified an unlimited supply.

The cellulose period is one beta-D-anhydroglucopyranosyl residue with open ports at C1 and at the C4 oxygen; the beta configuration at C1 is retained in the repeating structure.

The requested ring-carbon hydroperoxide is allowed to form at an oxidizable ring C-H site, most plausibly C2 or C3 bearing a hydroxyl group; this gives a geminal hydroxy hydroperoxide before any later decomposition.

## Retained pathway

![Retained steps](path.svg)

Each row shows the participating species. The engine checked these edits against the material pool. It did not establish kinetics, chemical preference or agreement with the original question.

1. **Radical 3-centre relay** · Form O12–H19 · C8 implicit H 1→0 · C8 unpaired e⁻ 0→1 · O12 unpaired e⁻ 1→0

2. **Homolysis ↔ recombination** · Form C8–O13 · O13–O14 2→1 · C8 unpaired e⁻ 1→0 · O14 unpaired e⁻ 0→1 · O13–O14 triplet→∅

3. **Radical 3-centre relay** · Form O14–H20 · C10 implicit H 1→0 · C10 unpaired e⁻ 0→1 · O14 unpaired e⁻ 1→0

### Declared endpoint

- chain · `[C;R;X4]-[O;X2;H0]-[O;X2;H1]`

## Computation

no new calculation

## First answer

A three-step elementary pathway was checked and confirmed by the engine.

### Verified pathway

1. **Hydrogen abstraction by HO•**\
   The hydroxyl radical abstracts a hydrogen from the ring carbon **C8**, giving water and a carbon-centred radical at C8:
   - O12–H19 formed
   - C8–H broken
   - unpaired electron transferred from O12 to C8

2. **Oxygen addition**\
   Triplet dioxygen adds to the C8 radical by radical recombination:
   - C8–O13 formed
   - O13–O14 remains as a single bond in the peroxyl radical
   - the remaining unpaired electron is on terminal oxygen O14

   This gives a cellulose-bound **C8–O13–O14•** peroxyl radical.

3. **Hydrogen transfer to the peroxyl radical**\
   O14 abstracts a hydrogen intramolecularly from the neighbouring ring carbon **C10**:
   - O14–H20 formed
   - C10–H broken
   - the radical centre moves to C10

The final verified motif is **C8–O13–O14–H20**, i.e. a hydroperoxide **–OOH** attached to the ring carbon C8. C8 remains tetravalent and is still part of the glucopyranose ring; the cellulose open sites s1 and s2 are retained, so the hydroperoxide remains on the polymer chain.

### Recorded operations and checks

- Accepted elementary steps: **3**
- Chain expansions: **0**
- Additional supplies: **0**
- Withdrawals: **0**
- Rejected step checks: **0**
- Endpoint match: chain motif atoms **[8, 13, 14]**, confirmed by `confirm_path`

### Limits of what was verified

The engine checked atom mapping, connectivity, bond changes, radical bookkeeping, charge balance and chain retention. It does **not** establish the activation barriers or the kinetic preference for C8/C10 over other accessible C–H sites, nor the later fate of the C10 radical. Air was represented by triplet O₂, and the calculation was in the gas phase; no explicit water vapour, surface effects, stereochemical preferences or competing termination pathways were tested. No step was withdrawn or rejected.
