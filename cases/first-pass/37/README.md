# Case 37

[All questions](../README.md) · [Operation record](record.json)

**reported** · declared target matched · 22 requests

## Original question

A PET chain that already has a carboxylic-acid end is kept in moist air. Propose a plausible elementary pathway in which that acid end leads to cleavage of a backbone ester.

## Starting pool

Submitted SMILES · `[*:1]OCCOC(=O)c1ccc(C(=O)O)cc1.O=O.O`

Mapped structures in the initial material pool

`*[O:1][CH2:2][CH2:3][O:4][C:5](=[O:6])[c:7]1[cH:8][cH:9][c:10]([C:11](=[O:12])[O:13][H:19])[cH:14][cH:15]1`

`[O:16]=[O:17]` · X3Sigma_g-

`[O:18]([H:20])[H:21]`

### Modelling assumptions

The carboxylic-acid end is a terephthalic-acid end group, HOOC-C6H4-C(=O)-O-, on a PET chain.

The polymer continuation is represented by one open site on the glycol oxygen at the left end of the smallest PET window.

The target backbone ester is the terephthaloyl-glycol ester adjacent to the acid-ended terephthalate unit.

Moist air is represented by triplet dioxygen and water vapor; no bulk liquid water, added catalyst, light, or other species is assumed.

## Retained pathway

![Retained steps](path.svg)

Each row shows the participating species. The engine checked these edits against the material pool. It did not establish kinetics, chemical preference or agreement with the original question.

1. **Closed-shell 3-centre relay** · Break O13–H19 · Form O18–H19 · O13 charge 0→-1 · O18 charge 0→1

2. **Closed-shell 3-centre relay** · Form O6–H19 · Break O18–H19 · O6 charge 0→1 · O18 charge 1→0

3. **Closed-shell 3-centre relay** · C5–O6 2→1 · Form C5–O18 · O6 charge 1→0 · O18 charge 0→1

4. **Closed-shell 3-centre relay** · Form O4–H20 · Break O18–H20 · O4 charge 0→1 · O18 charge 1→0

5. **Closed-shell 3-centre relay** · Break O4–C5 · C5–O6 1→2 · O4 charge 1→0 · O6 charge 0→1

6. **Closed-shell 3-centre relay** · Break O6–H19 · Form H19–O22 · O6 charge 1→0 · O22 charge 0→1

7. **Closed-shell 3-centre relay** · Form O13–H19 · Break H19–O22 · O13 charge -1→0 · O22 charge 1→0

### Declared endpoint

- cleaved · `[O:1]=[C:2]([c]1ccc(C(=O)O)cc1)[O:3][C]`

## Computation

no new calculation

## First answer

## Plausible acid-end-mediated ester cleavage pathway

The engine accepted and confirmed a **7-step acidic hydrolysis pathway**. `confirm_path` verified the required backbone-ester cleavage: **bond [4,5], O4–C5, is absent** in the final pool.

### Verified atom changes

Starting PET acid-end fragment: `[*:1]O1–CH2(2)–CH2(3)–O4–C5(=O6)–C6H4–C11(=O12)–O13–H19`, plus triplet O₂ (16–17) and water O18.

1. **Acid proton shuttle to water** — O13–H19 breaks and O18–H19 forms. O13 becomes the para carboxylate; O18 becomes hydronium. This avoids demanding a direct transfer from the para acid to the backbone carbonyl.
2. **Protonation of the backbone ester carbonyl** — O18–H19 breaks and O6–H19 forms. O6 is the protonated ester carbonyl; water O18 is regenerated.
3. **Water addition to the protonated carbonyl** — O18 attacks C5 and C5=O6 drops from order 2 to 1. This gives a tetrahedral intermediate with protonated O18, neutral O6–H19, and the para carboxylate O13 as counterion.
4. **Proton transfer to the ester leaving oxygen** — O18–H20 breaks and O4–H20 forms, making O4 a protonated oxonium. The sampled O4···O18 distance was about 2.2 Å; this is a geometrically reasonable intramolecular relay.
5. **Ester collapse and actual backbone cleavage** — C5–O4 breaks while C5–O6 rises from single to double. O4 retains H20 and becomes the alcohol end `O4–H20` on the glycol fragment; C5 becomes a protonated carboxylic acid. This is the verified cleavage event.
6. **Deprotonation to a second water** — O6–H19 breaks and O22–H19 forms, giving neutral C5=O6 and hydronium O22. A second water was added as another allowed moist-air molecule to avoid a remote O6···O13 transfer across the para-substituted ring.
7. **Regeneration of the terminal acid** — O13–H19 forms and O22–H19 breaks; water O22 is regenerated and both carboxyl groups are neutral.

### Final products in the pool

- Chain glycol fragment: `O1–CH2(2)–CH2(3)–O4–H20`, still carrying open site s1 at O1.
- Terephthalic-acid-ended fragment: `C5(=O6)(O18–H21)–C6H4–C11(=O12)–O13–H19`.
- Regenerated water O22 and unchanged triplet O₂ (atoms 16,17).

Thus the acid end participates through proton shuttling and is regenerated, while the backbone ester **C5–O4** is hydrolytically cleaved.

### Scope and operation counts

- **7 accepted steps**, **1 added water supply**, **0 chain expansions**, **2 withdrawals**, **0 rejected step checks**.
- The two withdrawals were uncommitted proposals—an initial direct proton-transfer attempt and a concerted 5-center water-addition/acid-proton-transfer attempt—discarded before commitment; they are not engine rejections and are not part of the pathway.
- No local DFT calculation was run. The engine verified connectivity, electron bookkeeping, and the declared cleavage, but barriers, ion-pair lifetimes, and solvent stabilization were not computed. Because the medium is moist air rather than bulk liquid water, the carboxylate/hydronium steps are treated as contact, water-associated ion pairs; separated gas-phase ions would be energetically costly.
- Triplet O₂ was not consumed or converted; oxidative/radical alternatives were not tested and are not excluded.
