# 15 · Cellulose dehydration at C6

[All cases](../README.md)  ·  [Operation record](record.json)  ·  [← 14](../14/README.md)  ·  [16 →](../16/README.md)

**Answered** · declared target matched · 9 requests

## Original question

A cellulose chain composed of β-1,4-linked glucopyranosyl units, each bearing hydroxyl groups at C2, C3 and C6, undergoes inert thermal pyrolysis under nitrogen, with no O2 and no irradiation. Propose a plausible elementary pathway that thermally eliminates water from a glucose unit, losing the C6 hydroxyl and forming a carbon–carbon double bond between C5 and C6. Water must be released as a product, and the double bond must remain on the polymer.

## Retained pathway

![Retained events in sequence](path.svg)

Brackets with ‡ show proposed bond changes. Electronic labels describe the proposed states.

## First answer

The engine confirmed a three-step radical pathway (`path_id: dbc7dd14e8c4`) producing exactly the requested dehydration while retaining the cellulose-chain connections.

1. **C6–OH homolysis:** break O1–C2, the exocyclic C6–OH bond (atom 1 is the C6 hydroxyl oxygen; atom 2 is C6). This gives a polymer-bound C6 carbon radical and a hydroxyl radical `•OH`.
2. **C5 hydrogen abstraction:** the hydroxyl radical abstracts the C5 hydrogen (H15 from atom 3) by a three-centre radical relay. This forms O1–H15, so O1 now bears two hydrogens (H12 and H15) and is released as neutral water, while C5 becomes a polymer-bound radical.
3. **C5=C6 formation:** the adjacent C5 and C6 radicals pair as the reverse of homolytic π-cleavage, raising the C2–C3 bond order from 1 to 2. In residue numbering, this is the C5=C6 double bond.

The confirmed endpoint shows:
- cleavage of the C6–OH bond `[1,2]`;
- a retained polymer unit containing the C5=C6 double bond, matched through atoms `[2,3,4,11]`;
- one free water molecule containing O1 with H12 and H15;
- both polymer continuation sites retained, so the double bond stays on the polymer.

The run used three accepted elementary steps, with no expansions, added supplies, withdrawals, or rejected step checks.

This is a plausible thermal radical proposal, not a calculated minimum-energy pathway. The engine verified bond changes, electron bookkeeping, and structural targets, but it did not determine absolute barriers, radical-pair spin/cage behavior, or whether a concerted or ionic alternative could compete.

<details>
<summary>Starting pool, declared endpoint and event ledger</summary>

### Starting pool

Submitted SMILES · `OC[C@H]1O[C@@H]([O][*:2])[C@H](O)[C@@H](O)[C@@H]1[*:1]`

Mapped structures in the initial material pool

`*[O:6][C@@H:5]1[O:4][C@H:3]([CH2:2][O:1][H:12])[C@@H:11](*)[C@H:9]([O:10][H:14])[C@H:7]1[O:8][H:13]`

### Modelling assumptions

The polymer is modeled as an infinite regular beta-1,4-glucan with one anhydroglucose residue as the chemical repeat; one glycosidic oxygen is retained on the C1 side and the C4 open site joins it.

The conditions are an inert nitrogen atmosphere with thermal energy only, no O2, no irradiation, and no added catalyst or water.

The requested event is treated as one local dehydration on one glucopyranosyl residue; other unspecified pyrolytic reactions are outside the locked endpoint.

### Declared endpoint

- cleaved · `[CH2:1][OH:2]`
- chain · `[C&H0](=[C&H2])(-[O&H0])-C`
- free · `O`

### Event ledger

1. **Homolysis ↔ recombination** · Break O1–C2 · O1 unpaired e⁻ 0→1 · C2 unpaired e⁻ 0→1
2. **Radical 3-centre relay** · Form O1–H15 · O1 unpaired e⁻ 1→0 · C3 implicit H 1→0 · C3 unpaired e⁻ 0→1
3. **Homolysis ↔ recombination** · C2–C3 1→2 · C2 unpaired e⁻ 1→0 · C3 unpaired e⁻ 1→0

</details>
