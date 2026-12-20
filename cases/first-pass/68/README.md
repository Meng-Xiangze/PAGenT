# Case 68

[All questions](../README.md) · [Operation record](record.json)

**reported** · declared target matched · 11 requests

## Original question

A cellulose chain composed of β-1,4-linked glucopyranosyl units, each bearing hydroxyl groups at C2, C3 and C6, undergoes photo-oxidation under UV light in air. A discrete amount of tert-butyl hydroperoxide is already present as a peroxide photoinitiator and is not replenished. Propose a plausible elementary pathway that forms a hydroperoxide group (C–OOH) on a ring carbon of the sugar unit. The hydroperoxide must still be on the cellulose chain at the end.

## Starting pool

Submitted SMILES · `OC[C@H]1O[C@@H]([*])[C@H](O)[C@@H](O)[C@@H]1O[*].O=O.CC(C)(C)OO`

Mapped structures in the initial material pool

`*[C@@H:5]1[O:4][C@H:3]([CH2:2][O:1][H:20])[C@@H:10]([O:11]*)[C@H:8]([O:9][H:22])[C@H:6]1[O:7][H:21]`

`[O:12]=[O:13]` · X3Sigma_g-

`[CH3:14][C:15]([CH3:16])([CH3:17])[O:18][O:19][H:23]`

### Modelling assumptions

The cellulose repeat is represented as one β-D-glucopyranosyl 1,4-linked period with hydroxyl groups at C2, C3 and C6 and open glycosidic ports at C1 and O4.

One molecule of tert-butyl hydroperoxide and one molecule of triplet oxygen represent the stated peroxide charge and air supply; the peroxide is not replenished.

Ambient temperature and pressure are not specified and are not imposed as additional constraints.

## Retained pathway

![Retained steps](path.svg)

Each row shows the participating species. The engine checked these edits against the material pool. It did not establish kinetics, chemical preference or agreement with the original question.

1. **Homolysis ↔ recombination** · Break O18–O19 · O18 unpaired e⁻ 0→1 · O19 unpaired e⁻ 0→1

2. **Radical 3-centre relay** · Form O19–H24 · C3 implicit H 1→0 · C3 unpaired e⁻ 0→1 · O19 unpaired e⁻ 1→0

3. **Homolysis ↔ recombination** · Form C3–O12 · O12–O13 2→1 · C3 unpaired e⁻ 1→0 · O13 unpaired e⁻ 0→1 · O12–O13 triplet→∅

4. **Radical 3-centre relay** · Break O1–H20 · Form O13–H20 · O1 unpaired e⁻ 0→1 · O13 unpaired e⁻ 1→0

### Declared endpoint

- chain · `[C&R]-[O&X2]-[O&X2&H1]`

## Computation

no new calculation

## First answer

The engine confirmed a four-step radical photo-oxidation pathway (`path_id 53888baedc64`, endpoint verified).

**Mechanism**
1. **Photoinitiation:** UV absorption was recorded as O–O homolysis of the single tert-butyl hydroperoxide molecule (O18–O19), giving tert-butoxyl (O18•) and hydroxyl (O19•) radicals. The peroxide is consumed here and is not replenished.
2. **Hydrogen abstraction from cellulose:** Hydroxyl radical O19• abstracts a hydrogen from ring carbon C3 (the C5 ring carbon in the glucopyranosyl residue). This gives water (O19–H23–H24) and a carbon radical C3• on the cellulose chain.
3. **O₂ trapping:** Triplet oxygen (O12=O13) adds at radical C3. The product is a chain-bound peroxyl radical, C3–O12–O13•; the O12–O13 bond order decreases from 2 to 1.
4. **Hydroperoxide formation:** The terminal peroxyl oxygen O13• abstracts H20 from the cellulose C6 hydroxyl O1–H20. This forms O13–H20, giving the hydroperoxide **C3–O12–O13–H**, and leaves O1• as a cellulose alkoxyl radical.

The hydroperoxide remains attached to the cellulose ring through C3–O12; neither glycosidic open site is changed. The confirmed endpoint matched ring carbon → O → O–H on atoms **[3, 12, 13]**.

**Bookkeeping and limitations**
- Operations: 1 committed initiation step, 3 subsequent steps, 0 supplements, 0 expansions, 0 withdrawals.
- Remaining radicals include tert-butoxyl O18• and cellulose O1•; I did not invent a termination step.
- One photon was recorded at homolysis, but the engine reports that absorption and electronic evolution were not verified.
- Cage escape, radical-pair spin coupling, alternative abstraction sites and competing oxidation routes were not excluded.
