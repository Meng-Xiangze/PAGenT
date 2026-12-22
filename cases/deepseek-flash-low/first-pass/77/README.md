# 77 · Hydroxyl radical attack on nylon 6

[All cases](../README.md)  ·  [Operation record](record.json)  ·  [← 76](../76/README.md)  ·  [78 →](../78/README.md)

**Answered** · declared target matched · 9 requests

## Original question

Polyamide 6 (PA6, nylon 6), repeating unit –(CH2)5–C(=O)–NH–, is exposed to hydroxyl radicals (HO•) in air. The hydroxyl radicals are in unlimited supply. Propose a plausible elementary pathway, initiated by HO•, that forms an N-vicinal backbone hydroperoxide, that is a –CH(OOH)–NH–C(=O)– group on the polyamide chain. The hydroperoxide must still be on the PA6 chain at the end.

## Retained pathway

![Retained events in sequence](path.svg)

Brackets with ‡ show proposed bond changes. Electronic labels describe the proposed states.

## First answer

The pathway was executed and verified: three elementary steps, zero expansions/supplies/withdrawals, and `confirm_path` matched the required backbone motif

`[C&H2]–[C&H1](–O–[O&H1])–[N&H1]–C(=O)–[C&H2]`

on the same PA6 chain (matched atoms N1, C2, C3, O10, O11).

1. **Initiation — HO• abstraction at the N-vicinal CH₂ (C2).**\
   HO• (O9) abstracts one hydrogen from the methylene carbon directly bonded to the amide nitrogen.\
   - Broken: C2–H14\
   - Formed: O9–H14, yielding water (O9 with H13 and H14)\
   - C2 becomes a chain-bound carbon radical.\
   This is the step that places the eventual hydroperoxide at the N-vicinal position.

2. **O₂ capture — peroxyl radical formation.**\
   The C2 radical combines with triplet O₂ (O10–O11) at O10.\
   - Formed: C2–O10\
   - O10–O11 remains as the O–O single bond of the peroxyl; the radical is carried to O11.\
   The product is a chain-bound `–C2–O10–O11•` peroxyl.

3. **Hydroperoxide formation — intramolecular H abstraction from C4.**\
   The terminal peroxyl oxygen O11• abstracts a hydrogen from backbone C4 (H15), not from the adjacent C3 that is part of the required motif.\
   - Formed: O11–H15\
   - Broken: C4–H15\
   - Result: C2 bears `–O10–O11–H15`, i.e. `–CH(OOH)–NH–C(=O)–`, while C4 becomes a carbon radical.\
   The sampled reactant geometry gave C4···O11 distances of 3.15/4.06 Å (min/median); this is a geometry check only, not a computed barrier.

**Final state.** The hydroperoxide is covalently attached to the PA6 chain at C2, and the C3–C2–N1–C7(=O)–C6 segment retains the required –CH(OOH)–NH–C(=O)– environment. The C4 radical remains on the chain and could continue autoxidation (e.g. further O₂ addition), which is consistent with propagation in air.

**Unresolved / not claimed:** no transition-state barrier was calculated here; the engine checked connectivity, electron bookkeeping, and the declared structural target. Competing HO• abstraction sites, alternative H-donors, and subsequent radical reactions were not tested, and the geometry result alone does not establish which route dominates.

<details>
<summary>Starting pool, declared endpoint and event ledger</summary>

### Starting pool

Submitted SMILES · `[*:1]NCCCCCC(=O)[*:2].[OH].O=O`

Mapped structures in the initial material pool

`*[N:1]([CH2:2][CH2:3][CH2:4][CH2:5][CH2:6][C:7](*)=[O:8])[H:12]`

`[O:9][H:13]`

`[O:10]=[O:11]` · X3Sigma_g-

### Modelling assumptions

The specified hydroxyl radicals are treated as an unlimited HO• supply.

Air is represented by triplet O2, written O=O, and no water-rich bulk medium is assumed.

The PA6 material is modeled as a regular linear –NH–(CH2)5–C(=O)– chain; the N-vicinal carbon is the methylene carbon directly bonded to amide N.

The required endpoint is a covalent backbone –CH(OOH)–NH–C(=O)– motif in which one H on that N-vicinal CH2 has been replaced by OOH; no chain scission or hydroperoxide release is intended.

### Declared endpoint

- chain · `[C&H2]-[C&H1](-O-[O&H1])-[N&H1]-C(=O)-[C&H2]`

### Event ledger

1. **Radical 3-centre relay** · Form O9–H14 · C2 implicit H 2→1 · C2 unpaired e⁻ 0→1 · O9 unpaired e⁻ 1→0
2. **Homolysis ↔ recombination** · Form C2–O10 · O10–O11 2→1 · C2 unpaired e⁻ 1→0 · O11 unpaired e⁻ 0→1 · O10–O11 triplet→∅
3. **Radical 3-centre relay** · Form O11–H15 · C4 implicit H 2→1 · C4 unpaired e⁻ 0→1 · O11 unpaired e⁻ 1→0

</details>
