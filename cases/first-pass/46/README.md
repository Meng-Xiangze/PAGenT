# Case 46

[All questions](../README.md) · [Operation record](record.json)

**reported** · declared target matched · 11 requests

## Original question

Isotactic polypropylene undergoes thermo-oxidative aging in air, in the dark. Propose a plausible elementary pathway that forms a tertiary hydroperoxide group (C–OOH) on a backbone carbon that bears a methyl group. The hydroperoxide must still be on the polypropylene chain at the end.

## Starting pool

Submitted SMILES · `[*:1]C[C@H](C)[*:2].O=O`

Mapped structures in the initial material pool

`*[CH2:1][C@@H:2](*)[CH3:3]`

`[O:4]=[O:5]` · X3Sigma_g-

### Modelling assumptions

Air is represented by its O2 component as a triplet oxygen molecule; nitrogen and other air components are omitted.

The isotactic polymer is represented by one regular stereochemical repeat [-CH2-CH(CH3)-] with open sites at both ends.

No initiator, catalyst, or additional reagent was stated, so none is supplied at the outset.

## Retained pathway

![Retained steps](path.svg)

Each row shows the participating species. The engine checked these edits against the material pool. It did not establish kinetics, chemical preference or agreement with the original question.

1. **Radical 3-centre relay** · O4–O5 2→1 · Form O4–H14 · C2 implicit H 1→0 · C2 unpaired e⁻ 0→1 · O5 unpaired e⁻ 0→1 · O4–O5 triplet→∅

2. **Homolysis ↔ recombination** · Form C2–O9 · O9–O10 2→1 · C2 unpaired e⁻ 1→0 · O10 unpaired e⁻ 0→1 · O9–O10 triplet→∅

3. **Radical 3-centre relay** · Form O10–H15 · O10 unpaired e⁻ 1→0 · C12 implicit H 1→0 · C12 unpaired e⁻ 0→1

### Declared endpoint

- chain · `[C&H0](-[C&H3])-[O&H0]-[O&H1]`

## Computation

no new calculation

## First answer

A verified radical-chain route was constructed for dark thermo-oxidative aging in air.

**Elementary steps (all checked and committed)**

1. **Slow initiation by O₂ H-abstraction.**\
   Triplet O₂ (O4–O5) abstracts the tertiary backbone hydrogen H14 from C2 of the polypropylene repeat. This converts C2 into a tertiary macro-radical and leaves HOO• (H14–O4–O5•).\
   Atom changes: C2–H14 breaks; O4–H14 forms; the O4–O5 bond is reduced as the O₂ π interaction is broken.

2. **O₂ capture by the macro-radical.**\
   The tertiary radical C2 adds a second O₂ molecule (O9–O10). The C2–O9 bond forms and the remaining unpaired electron resides on terminal O10, giving the tertiary polypropylene peroxyl radical C2–O9–O10•.\
   Chain attachment is retained: C2 remains bonded to the backbone carbons C1 and C8 and to the methyl carbon C3.

3. **Propagation to the hydroperoxide.**\
   Terminal O10 abstracts a tertiary hydrogen H15 from C12 of a second polypropylene chain. O10–H15 forms, C12–H15 breaks, and the second chain carries the new radical. The first chain now contains the tertiary hydroperoxide:
   **C2(–CH₃)(backbone)–O9–O10–H15**, with C2 having no hydrogen.

**What was verified**

- Endpoint confirmed: the motif `[C&H0](-[C&H3])-[O&H0]-[O&H1]` matches atoms **C2, C3, O9, O10** on the polymer chain.
- Operations: **3 committed steps, 1 chain expansion, 2 supply additions, 0 withdrawals, 0 rejected step checks**. The two additions supplied a second O₂ and the second polymer chain needed as the propagating H donor; they are not reaction steps.
- The hydroperoxide remains covalently attached to the polypropylene chain; only C2–H was replaced by C2–OOH.
- Dark conditions were respected: no photon absorption was used.

**Qualifications**

The engine checks connectivity, atom/electron bookkeeping and the declared endpoint; it does not establish a barrier or prove that direct triplet-O₂ H abstraction is fast. Step 1 is best viewed as a slow initiation channel. Other dark initiation routes—thermal homolysis, pre-existing hydroperoxides or impurities—are plausible alternatives and were not tested here. Spin coupling and radical-cage behavior were also not verified by the engine.
