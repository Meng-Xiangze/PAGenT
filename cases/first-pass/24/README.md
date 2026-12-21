# Case 24

[All questions](../README.md) · [Operation record](record.json)

**reported** · declared target matched · 13 requests

## Original question

A cellulose chain composed of β-1,4-linked glucopyranosyl units, each bearing hydroxyl groups at C2, C3 and C6, is in contact with aqueous acid. Propose a plausible elementary pathway by which a backbone β-1,4-glycosidic bond is cleaved and forms a new hemiacetal (reducing) chain end and a new hydroxyl chain end.

## Starting pool

Submitted SMILES · `[*:1][C@@H]1O[C@H](CO)[C@@H](O)[C@H](O)[C@H]1O[*:2]`

Mapped structures in the initial material pool

`*[C@@H:1]1[O:2][C@H:3]([CH2:4][O:5][H:12])[C@@H:6]([O:7][H:13])[C@H:8]([O:9][H:14])[C@H:10]1[O:11]*`

### Modelling assumptions

The cellulose is treated as a regular linear beta-1,4-glucan; the periodic repeat is one anhydroglucose residue with open sites at C1 and O4.

The aqueous acid supplies hydronium/protons and water; only the acid-catalyzed cleavage of one inter-unit C1-O4 glycosidic bond is considered.

Stereochemistry at all surviving glucopyranosyl centers is retained unless cleavage at the anomeric center necessarily generates the reducing-end hemiacetal.

## Retained pathway

![Retained steps](path.svg)

Each row shows the participating species. The engine checked these edits against the material pool. It did not establish kinetics, chemical preference or agreement with the original question.

1. **Closed-shell 3-centre relay** · Form O21–H30 · Break O29–H30 · O21 charge 0→1 · O29 charge 1→0

2. **Heterolysis ↔ coordination** · Break C1–O21 · C1 charge 0→1 · O21 charge 1→0

3. **Heterolysis ↔ coordination** · Form C1–O33 · C1 charge 1→0 · O33 charge 0→1

4. **Closed-shell 3-centre relay** · Form O29–H34 · Break O33–H34 · O29 charge 0→1 · O33 charge 1→0

### Declared endpoint

- cleaved · `[C;H1:1][O;H0:2]`
- chain · `[C&H1](-[O&H1])-O`
- chain · `[OH1][C]`

## Computation

no new calculation

## First answer

A verified four-step acid-catalyzed hydrolysis pathway was executed on one expanded inter-unit β-1,4-glycosidic linkage.

**Elementary steps**
1. **Protonation of the glycosidic oxygen.** Hydronium O29 transfers H30 to the inter-unit oxygen O21 (3-centre proton relay). O21 becomes the protonated glycosidic oxonium ion; O29 becomes water.
2. **Glycosidic C–O cleavage.** The C1–O21 bond breaks heterolytically. C1 becomes the anomeric oxocarbenium ion, and O21 becomes a neutral O–H on the neighbouring residue—this is the new hydroxyl chain end (O21–C20, with H30).
3. **Water attack at the anomeric centre.** Water O33 forms a C1–O33 bond, giving the protonated hemiacetal at C1.
4. **Deprotonation to the hemiacetal.** Water O29 removes H34 from O33. This gives the neutral reducing-end hemiacetal C1–O33–H and regenerates hydronium.

**Checked outcomes**
- `confirm_path` returned `confirmed: true` with `endpoint_verified: true`.
- The glycosidic cleavage was matched to broken bond **C1–O21** in step 2.
- The new hemiacetal motif was matched at **atoms 1, 2, 33**.
- A hydroxyl-on-carbon motif was also matched (`atoms 1, 33`); separately, the final pool explicitly contains the new O21–H30 hydroxyl on C20 of the released chain.
- Operations: **4 accepted steps, 1 chain expansion, 2 supply additions, 0 withdrawals, 0 rejected step checks**.

**Qualifications**
The engine verified bond changes, electron/charge bookkeeping and the declared structural endpoints. It did **not** calculate barriers or exclude alternatives such as concerted water attack, and the relative importance of a discrete oxocarbenium ion versus a tightly associated water–oxocarbenium pair in aqueous acid remains a mechanistic uncertainty. The result establishes a plausible connectivity pathway, not kinetics or stereochemical outcome at the new anomeric centre.
