# 24 · Glycosidic bond hydrolysis in cellulose

[All cases](../README.md)  ·  [Operation record](record.json)  ·  [← 23](../23/README.md)  ·  [25 →](../25/README.md)

**Answered** · declared target matched · 12 requests

## Original question

A cellulose chain composed of β-1,4-linked glucopyranosyl units, each bearing hydroxyl groups at C2, C3 and C6, is in contact with aqueous acid. Propose a plausible elementary pathway by which a backbone β-1,4-glycosidic bond is cleaved and forms a new hemiacetal (reducing) chain end and a new hydroxyl chain end.

## Retained pathway

![Retained events in sequence](path.svg)

Brackets with ‡ show proposed bond changes. Electronic labels describe the proposed states.

## First answer

## Proposed elementary pathway

I treated the aqueous acid as an explicit hydronium ion and one explicit water molecule, and cleaved the anomeric **C1–O(glycosidic)** bond of the β-1,4 linkage. The glycosidic oxygen remains attached to C4 of the neighbouring glucopyranosyl unit, where it becomes the new hydroxyl chain end.

The engine accepted four elementary steps on the numbered pool:

1. **Protonation of the glycosidic oxygen (O6).**\
   H19 is transferred from hydronium O13 to the bridging glycosidic O6. This gives a protonated glycosidic oxygen (O6–H) and leaves O13 as neutral water.\
   Engine facts: O13–H19 breaks; O6–H19 forms; O13 charge +1→0; O6 charge 0→+1.

2. **Cleavage of the anomeric C1–O6 bond.**\
   The protonated glycosidic oxygen departs by heterolysis of C5–O6. C5 (the anomeric C1 carbon) becomes an oxocarbenium cation, while O6 becomes neutral and remains bonded to C32 (C4 of the neighbouring unit), giving the new C4–OH chain end.\
   Engine facts: C5–O6 breaks; C5 charge 0→+1; O6 charge +1→0. The engine matched this as the required cleavage, broken bond **[5, 6]**, at step 2.

3. **Attack of water on the oxocarbenium carbon.**\
   Water O12 attacks C5 to form a new C5–O12 bond. This produces a protonated hemiacetal at C1.\
   Engine facts: C5–O12 forms; C5 charge +1→0; O12 charge 0→+1.

4. **Deprotonation to the neutral hemiacetal and acid regeneration.**\
   H17 is transferred from the protonated hemiacetal oxygen O12 to water O13. This gives the neutral C1–OH of the reducing-end hemiacetal and regenerates hydronium at O13.\
   Engine facts: O12–H17 breaks; O13–H17 forms; O12 charge +1→0; O13 charge 0→+1.

## Net structural result

- The backbone β-1,4-glycosidic bond is cleaved at **C1–O6**.
- The C1 anomeric carbon acquires a new hydroxyl from water and is now a **hemiacetal reducing chain end** bearing both the ring oxygen O4 and the new OH O12.
- The original glycosidic oxygen O6 remains attached to C4 (atom 32) of the adjacent unit and is protonated to give the **new hydroxyl chain end**.
- The glycosidic oxygen itself is not removed from the polymer; it stays on the C4 side as OH.
- The hydronium catalyst is regenerated in step 4.

## Engine verification and scope

`confirm_path` returned **confirmed: true**, **endpoint_verified: true**, with:
- operations: **4 steps, 1 expansion, 0 supplies, 0 withdrawals, 0 rejected_step_checks**
- cleavage match: broken bond **[5, 6]** at step 2
- chain matches: **[4, 5, 12]** and **[5, 7, 9, 10, 12]**
- all four steps feed the products; no unlinked cleavages or photon steps
- scope: **declared_structures_only**

No step was withdrawn, so there is no discarded proposal to report. No step was rejected.

The engine verified connectivity, formal-charge/electron bookkeeping and the declared endpoint motifs. It did **not** calculate barriers, transition-state geometries, solvation energies or mutate the ring oxygen resonance contribution explicitly. The oxocarbenium ion is depicted in one Lewis form (C5⁺); its resonance stabilization by the ring oxygen is a chemical interpretation, not an additional engine-checked edit. The stepwise ionic route was chosen because the medium is aqueous acid and the oxocarbenium/water-addition pathway is the standard acid-glycoside hydrolysis picture; a concerted six-centre proton-relay alternative was not tested here. No conclusion is drawn about relative barrier heights.

<details>
<summary>Starting pool, declared endpoint and event ledger</summary>

### Starting pool

Submitted SMILES · `OC[C@H]1O[C@@H](O[*:1])[C@H](O)[C@@H](O)[C@@H]1[*:2].O.[OH3+]`

Mapped structures in the initial material pool

`*[O:6][C@@H:5]1[O:4][C@H:3]([CH2:2][O:1][H:14])[C@@H:11](*)[C@H:9]([O:10][H:16])[C@H:7]1[O:8][H:15]`

`[O:12]([H:17])[H:18]`

`[O+:13]([H:19])([H:20])[H:21]`

### Modelling assumptions

The aqueous acid is represented by one explicit hydronium ion; proton transfers are fast and the acid catalyst is regenerated during the mechanism.

Water is in large excess as the medium; one explicit water molecule is included as the stoichiometric nucleophile/source of the new anomeric hydroxyl.

The regular cellulose backbone is represented by one anhydroglucose repeat with the glycosidic oxygen attached to C1 (site s1) and an open C4 site (s2); periodic copies are joined C4-O-C1.

The new reducing-end hemiacetal may be alpha or beta because it mutarotates in aqueous acid; no anomeric configuration is required for the product.

The hydrolyzed C1-O(glycosidic) bond is the elementary cleavage; the glycosidic oxygen remains attached to C4 and is protonated to give the new C4 hydroxyl chain end.

### Declared endpoint

- cleaved · `[C@@H:1]([O:2])O`
- chain · `[CH]([OH])O`
- chain · `[CH]([OH])[CH](CO)`

### Event ledger

1. **Closed-shell 3-centre relay** · Form O6–H19 · Break O13–H19 · O6 charge 0→1 · O13 charge 1→0
2. **Heterolysis ↔ coordination** · Break C5–O6 · C5 charge 0→1 · O6 charge 1→0
3. **Heterolysis ↔ coordination** · Form C5–O12 · C5 charge 1→0 · O12 charge 0→1
4. **Closed-shell 3-centre relay** · Break O12–H17 · Form O13–H17 · O12 charge 1→0 · O13 charge 0→1

</details>
