# 45 · PE oxidation initiated by tert-butyl hydroperoxide

[All cases](../README.md)  ·  [Operation record](record.json)  ·  [← 44](../44/README.md)  ·  [46 →](../46/README.md)

**Answered** · declared target matched · 14 requests

## Original question

An unoxidized polyethylene article is kept in heated air next to an unlimited supply of tert-butyl hydroperoxide. Propose a plausible elementary pathway by which tert-butyl hydroperoxide leads to a hydroperoxide group on the polyethylene chain.

## Retained pathway

![Retained events in sequence](path.svg)

Brackets with ‡ show proposed bond changes. Electronic labels describe the proposed states.

## First answer

A plausible chain pathway was assembled and **confirmed** by the mechanism engine (`path_id 0710b4cf60b8`). The verified endpoint is a secondary polyethylene hydroperoxide motif, `[C&H2]-[C&H1](-[C&H2])-[O&H0]-[O&H1]`, on the retained PE chain.

### Four elementary steps

1. **Thermal initiation — O–O homolysis**\
   Tert-butyl hydroperoxide O7–O8 cleaves:\
   `t-BuO–OH → t-BuO• + •OH`\
   Both O atoms become radical centres. This is the thermally plausible initiation step under heated conditions.

2. **Backbone H abstraction**\
   The tert-butoxy radical O7 abstracts an implicit hydrogen from PE carbon C1:\
   `C1–H + t-BuO• → C1• + t-BuOH`\
   C1 loses one H, becoming a secondary backbone radical; O7 gains that H and becomes tert-butanol.

3. **O₂ capture**\
   Triplet O₂ adds to the backbone radical at C1:\
   `PE• + O2 → PE–O–O•`\
   A C1–O9 bond forms, while O9–O10 decreases from double to single bond. O10 carries the resulting peroxyl radical.

4. **Hydroperoxide H transfer from a second peroxide**\
   The terminal PE-peroxyl radical O10 abstracts the O–H hydrogen H20 from a second tert-butyl hydroperoxide:\
   `PE–OO• + t-BuOOH → PE–OOH + t-BuOO•`\
   This forms O10–H20 and breaks O19–H20. O19 becomes the tert-butylperoxyl radical.

### Material accounting and checks

- **Committed steps:** 4\
- **Chain expansions:** 1\
- **Additional peroxide supplies:** 1\
- **Withdrawals:** 0; **rejected step checks:** 0\
- Final PE hydroperoxide is retained in one molecule containing atoms **C1, C2, C9, O10, C12** and the other chain segments.
- Unchanged PE carbons remain saturated; only C1 is now `CH(OOH)` with two carbon neighbours.
- Byproducts retained in the pool include **t-BuOH** (O7–H21), **•OH** (O8–H11), and **t-BuOO•** (O19 radical). The hydroxyl radical was not needed in the chosen pathway.

### Qualifications

This is a plausible, atom-balanced radical-chain mechanism, not a computed energetic ranking. The check verifies bond changes, electron bookkeeping and the declared endpoint; it does not provide barriers, cage-escape yields, or spin-conversion probabilities. Alternative initiation/H-transfer choices—such as using •OH for the initial PE H abstraction—were not tested and are not excluded. No local DFT or barrier calculation was performed.

<details>
<summary>Starting pool, declared endpoint and event ledger</summary>

### Starting pool

Submitted SMILES · `[*:1]CC[*:2].CC(C)(C)OO.O=O`

Mapped structures in the initial material pool

`*[CH2:1][CH2:2]*`

`[CH3:3][C:4]([CH3:5])([CH3:6])[O:7][O:8][H:11]`

`[O:9]=[O:10]` · X3Sigma_g-

### Modelling assumptions

Polyethylene is represented as a regular linear -CH2-CH2- chain with open continuation sites at both ends.

A single tert-butyl hydroperoxide molecule is included as the representative oxidant, with the stated unlimited supply understood as replenishable excess.

Heated air is represented by O2; no particular excited oxygen state is specified.

The requested hydroperoxide is assumed to occur on a secondary backbone carbon of the polyethylene chain; no particular chain position or named product is requested.

### Declared endpoint

- chain · `[C&H2]-[C&H1](-[C&H2])-[O&H0]-[O&H1]`

### Event ledger

1. **Homolysis ↔ recombination** · Break O7–O8 · O7 unpaired e⁻ 0→1 · O8 unpaired e⁻ 0→1
2. **Radical 3-centre relay** · Form O7–H21 · C1 implicit H 2→1 · C1 unpaired e⁻ 0→1 · O7 unpaired e⁻ 1→0
3. **Homolysis ↔ recombination** · Form C1–O9 · O9–O10 2→1 · C1 unpaired e⁻ 1→0 · O10 unpaired e⁻ 0→1 · O9–O10 triplet→∅
4. **Radical 3-centre relay** · Form O10–H20 · Break O19–H20 · O10 unpaired e⁻ 1→0 · O19 unpaired e⁻ 0→1

</details>
