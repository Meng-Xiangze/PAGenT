# Case 24

[All questions](../README.md) · [Operation record](record.json)

**reported** · declared target matched · 14 requests

## Original question

A cellulose chain composed of β-1,4-linked glucopyranosyl units, each bearing hydroxyl groups at C2, C3 and C6, is in contact with aqueous acid. Propose a plausible elementary pathway by which a backbone β-1,4-glycosidic bond is cleaved and forms a new hemiacetal (reducing) chain end and a new hydroxyl chain end.

## Starting pool

Submitted SMILES · `[*:1]O[C@@H]1O[C@H](CO)[C@H]([*:2])[C@H](O)[C@H]1O`

Mapped structures in the initial material pool

`*[O:1][C@@H:2]1[O:3][C@H:4]([CH2:5][O:6][H:12])[C@H:7](*)[C@H:8]([O:9][H:13])[C@H:10]1[O:11][H:14]`

### Modelling assumptions

The written mapped_smiles is one anhydroglucose period of a regular linear beta-1,4-glucan, with open ports at the C1 glycosidic oxygen and C4; the chain is not capped or truncated.

The aqueous acid is treated as a Brønsted acid in water; water/hydronium are supplied by the medium and are not separately drawn as reactants.

The requested cleavage may occur at any backbone beta-1,4-glycosidic bond of the cellulose chain.

## Retained pathway

![Retained steps](path.svg)

Each row shows the participating species. The engine checked these edits against the material pool. It did not establish kinetics, chemical preference or agreement with the original question.

1. **Closed-shell 3-centre relay** · Form O1–H30 · Break O29–H30 · O1 charge 0→1 · O29 charge 1→0

2. **Heterolysis ↔ coordination** · Break O1–C2 · O1 charge 1→0 · C2 charge 0→1

3. **Heterolysis ↔ coordination** · Form C2–O33 · C2 charge 1→0 · O33 charge 0→1

4. **Closed-shell 3-centre relay** · Form O29–H34 · Break O33–H34 · O29 charge 0→1 · O33 charge 1→0

### Declared endpoint

- cleaved · `[C:1]([O:2])O`
- chain · `[C;H1]([OH])[O]`
- chain · `[C][OH]`

## Computation

no new calculation

## First answer

The exploration is complete and the path is confirmed (`path_id a89ac195b5ff`).

## The pathway that was executed

Pool: one β-1,4-linked glucan window (mol_1 per repeat `OC[C@H]1O[C@@H](O[*:1])…[*:2]`, junction O–C, both C2/C3/C6-OH present), expanded once at the C1 glycosidic oxygen so that a real glycosidic bridge O1 (atom 1) between C1 of one unit (atom 2) and C4′ of the next unit (atom 25) exists; medium water, plus two explicit supplies added to the pool: one hydronium (atoms 29, 31, 32) and one water (atoms 33–35).

1. **Step 1 — protonation of the glycosidic oxygen** (closed-shell 3-centre relay): H30 moves from hydronium O29 to the bridging O1. New O1–H30, broken O29–H30; O1 0→+1, O29 +1→0. Products: a gem-like dialkyl oxonium at the glycosidic oxygen (the acid's proton is now on the leaving group) and a neutral water molecule.
2. **Step 2 — cleavage of the backbone bond** (heterolysis): C1(atom 2)–O1 bond broken. C2 0→+1, O1 +1→0. This is the actual scission of the β-1,4 linkage: it separates mol_7 (glycosyl oxocarbenium, C1 three-coordinate with ring O3 and C2, one ring still intact) from mol_6, whose C4′ (atom 25) now carries O1–H30 — **the new hydroxyl chain end**.
3. **Step 3 — nucleophilic capture by water** (reverse role of the same heterolysis rule, i.e. coordination): water O33 donates its lone pair to C1(atom 2). New C2–O33 bond; C2 +1→0, O33 0→+1. The oxocarbenium is quenched to a C1-hydroxy-oxonium.
4. **Step 4 — deprotonation to the hemiacetal** (closed-shell 3-centre relay): H34 moves from O33 to a bulk water O29. O29 0→+1, O33 +1→0. This gives the **hemiacetal (reducing) chain end** — C1 (atom 2) now bears H13, the ring oxygen O3, and the new OH (O33–H35) — and regenerates hydronium.

Every step is a closed-shell, radical-free elementary step; no unpaired electrons appear at any point, and the net charge is +1 throughout (catalytic acid: one hydronium in, one hydronium out; one water consumed into the hemiacetal OH, one water deprotonates it).

## What the engine verified

- `confirm_path`: confirmed, endpoint verified — the cleavage `[C:1]([O:2])O` matched with broken bond **1–2** at step 2, the hemiacetal `[C;H1]([OH])[O]` matched at atoms **2, 3, 33**, and `[C][OH]` matched at atoms **1, 25**. Both chain motifs are fed by the products of step 2, and all four committed steps lie on the product path (`product_steps [1,2,3,4]`, `unlinked_cleavages []`).
- Operation counts: 4 committed steps, 1 chain expansion, 2 pool supplies, 0 withdrawals, 0 rejected step checks.

## Assumptions and things that remain unchecked

- I had to enter water and hydronium explicitly as pool species (2 supplies), although the recorded assumption text said they would be supplied by the medium rather than drawn. That is a bookkeeping deviation from the assumption wording, not a change of conditions: the medium is water and the acid is Brønsted.
- The drawn oxocarbenium carries the positive charge on C1 only; ring-oxygen (O5) π participation / resonance stabilisation is not represented in the pool (the Lewis structure edit was not applied). This does not affect atom mapping, but real stabilisation involves O5.
- Stereochemistry: the pool records the β-D configuration of the ring; the anomeric configuration of the new hemiacetal (α/β) is not set by these steps and would equilibrate by mutarotation in aqueous acid. The engine checks bonds, electron bookkeeping and the declared targets, not stereo- or regio-facial selectivity.
- No barriers were computed. Alternatives not tested include a concerted water-attack/proton-transfer (e.g. a six-centre water relay as in precedent H1), a pathway with ring-O5 protonation leading to a 1,2-anhydro species or ring opening, and (in a real crystal) neighbouring-chain participation in proton shuttling. Their exclusion is not claimed — the engine only confirmed that the executed four-step sequence is internally consistent and reaches the requested endpoints.
- There is no evidence here about rate, equilibrium position, or whether a fully concerted single-step hydrolysis could compete; the sequence given is the standard step-wise (protonate O_glyc → oxocarbenium → water capture → deprotonate) acid-catalysed glycoside hydrolysis, consistent with precedent H2 (protonation of the leaving atom precedes C–O cleavage).
