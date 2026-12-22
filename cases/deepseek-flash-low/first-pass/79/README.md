# 79 · Hydroxyl radical attack on cellulose

[All cases](../README.md)  ·  [Operation record](record.json)  ·  [← 78](../78/README.md)  ·  [80 →](../80/README.md)

**Answered** · declared target matched · 13 requests

## Original question

A cellulose chain composed of β-1,4-linked glucopyranosyl units, each bearing hydroxyl groups at C2, C3 and C6, is exposed to hydroxyl radicals (HO•) in air. The hydroxyl radicals are in unlimited supply. Propose a plausible elementary pathway, initiated by HO•, that forms a hydroperoxide group (C–OOH) on a ring carbon of the sugar unit. The hydroperoxide must still be on the cellulose chain at the end.

## Retained pathway

![Retained events in sequence](path.svg)

Brackets with ‡ show proposed bond changes. Electronic labels describe the proposed states.

## First answer

The verified pathway forms a cellulose-bound hydroperoxide at ring carbon C6 in four accepted elementary steps, using a second HO• to terminate the resulting ring radical.

### Elementary steps

1. **Hydrogen abstraction by HO•**\
   The first hydroxyl radical (O12–H18, one unpaired electron) abstracts H21 from ring carbon C6.\
   - Formed O12–H21, breaking C6–H21.\
   - Products: H₂O (O12 with H18 and H21) and a C6-centred cellulose radical.

2. **O₂ addition to the carbon radical**\
   The C6 radical combines with triplet O₂ (O13–O14).\
   - Formed C6–O13.\
   - O13–O14 is reduced to a single bond, leaving the terminal unpaired electron on O14.\
   - Product: cellulose–C6–O13–O14•, a cellulose-bound peroxyl radical.

3. **Intramolecular hydrogen abstraction to give C–OOH**\
   The terminal peroxyl radical O14• abstracts H22 from the adjacent ring carbon C8.\
   - Formed O14–H22 and broke C8–H22.\
   - Product: cellulose–C6–O13–O14–H22, i.e. a C6–OOH hydroperoxide on the ring, plus a C8 radical.

4. **Radical termination with a second HO•**\
   A second hydroxyl radical (O19–H20) combines with the C8 radical.\
   - Formed C8–O19.\
   - Both unpaired electrons are quenched, giving a second hydroxyl group on C8.\
   - The C6 hydroperoxide and both cellulose open sites, s1 at atom 5 and s2 at atom 11, remain intact.

### Verified outcome

- `confirm_path` confirmed path `fb8ba9af3f63`.
- The hydroperoxide target matched atoms **C6–O13–O14(H)**: `[C&R]-[O&X2]-[O&X2&H1]`.
- Product steps feeding the endpoint: **1, 2, 3**; step 4 terminates the radical without changing the hydroperoxide.
- Operations: **4 accepted steps**, **1 supply addition** (second HO•), **0 chain expansions**, **0 withdrawals**, and **0 rejected step checks**.

### Qualifications

The calculation was performed for the stated gas-phase conditions and does not establish absolute barriers for steps 1 or 3. The final radical recombination had unassigned spin coupling before the step; spin conservation was not independently checked. No local DFT or excited-state calculation was used, so feasibility rests on the elementary-step bookkeeping and geometric/topological checks rather than on a computed barrier.

<details>
<summary>Starting pool, declared endpoint and event ledger</summary>

### Starting pool

Submitted SMILES · `OC[C@H]1O[C@@H]([*:1])[C@H](O)[C@@H](O)[C@@H]1O[*:2].[OH].O=O`

Mapped structures in the initial material pool

`*[C@@H:5]1[O:4][C@H:3]([CH2:2][O:1][H:15])[C@@H:10]([O:11]*)[C@H:8]([O:9][H:17])[C@H:6]1[O:7][H:16]`

`[O:12][H:18]`

`[O:13]=[O:14]` · X3Sigma_g-

### Modelling assumptions

Cellulose is modeled as a regular β-(1→4)-D-glucopyranose chain with one anhydroglucose repeat (C6H10O5).

The hydroperoxide is introduced by replacing a ring carbon C–H hydrogen with C–OOH while preserving the cellulose backbone.

Hydroxyl radicals are the neutral HO• radical and are available in excess; O2 from air is triplet dioxygen.

Water is not added as a solvent or coreactant unless formed in the elementary steps; air supplies O2, not H2O.

### Declared endpoint

- chain · `[C&R]-[O&X2]-[O&X2&H1]`

### Event ledger

1. **Radical 3-centre relay** · Form O12–H21 · C6 implicit H 1→0 · C6 unpaired e⁻ 0→1 · O12 unpaired e⁻ 1→0
2. **Homolysis ↔ recombination** · Form C6–O13 · O13–O14 2→1 · C6 unpaired e⁻ 1→0 · O14 unpaired e⁻ 0→1 · O13–O14 triplet→∅
3. **Radical 3-centre relay** · Form O14–H22 · C8 implicit H 1→0 · C8 unpaired e⁻ 0→1 · O14 unpaired e⁻ 1→0
4. **Homolysis ↔ recombination** · Form C8–O19 · C8 unpaired e⁻ 1→0 · O19 unpaired e⁻ 1→0

</details>
