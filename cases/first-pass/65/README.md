# Case 65

[All questions](../README.md) · [Operation record](record.json)

**reported** · declared target matched · 11 requests

## Original question

Polystyrene is exposed to sunlight in air. Propose a plausible elementary pathway that forms a hydroperoxide group (C–OOH) on a backbone benzylic carbon, the carbon that carries the phenyl ring. The hydroperoxide must still be on the polystyrene chain at the end.

## Starting pool

Submitted SMILES · `[*:1]CC(c1ccccc1)[*:2].O=O`

Mapped structures in the initial material pool

`*[CH2:1][CH:2](*)[c:3]1[cH:4][cH:5][cH:6][cH:7][cH:8]1`

`[O:9]=[O:10]` · X3Sigma_g-

### Modelling assumptions

The polystyrene chain is represented by a single complete styrene repeat with open continuations; tactic stereochemistry is unspecified.

Atmospheric oxygen is represented as triplet O2, and additional O2 may be consumed from the air supply.

Sunlight is an illumination condition with no stated photon dose; no bulk solvent or gas-phase medium is assumed.

## Retained pathway

![Retained steps](path.svg)

Each row shows the participating species. The engine checked these edits against the material pool. It did not establish kinetics, chemical preference or agreement with the original question.

1. **Homolysis ↔ recombination** · C2 implicit H 1→0 · C2 unpaired e⁻ 0→1 · H27 unpaired e⁻ 0→1

2. **Homolysis ↔ recombination** · Form C2–O9 · O9–O10 2→1 · C2 unpaired e⁻ 1→0 · O10 unpaired e⁻ 0→1 · O9–O10 triplet→∅

3. **Radical 3-centre relay** · Form O10–H28 · O10 unpaired e⁻ 1→0 · C23 implicit H 1→0 · C23 unpaired e⁻ 0→1

### Declared endpoint

- chain · `[C&H2]-[C&H0](-[C&H2])(-c)-O-[O&H1]`

## Computation

no new calculation

## First answer

## Plausible elementary pathway

The engine-confirmed path has three elementary steps, one chain expansion, and one added polystyrene donor chain. The endpoint check matched the hydroperoxide-bearing repeat through atoms **1, 2, 3, 9, 10, and 16** of the product chain.

1. **Photoinduced benzylic C–H homolysis**\
   One photon is recorded at absorption. The C2–H bond on the backbone benzylic carbon breaks homolytically, giving a chain-bound benzylic radical at **C2** and a hydrogen radical **H27**. The chain remains intact.

2. **O₂ capture at the benzylic radical**\
   Triplet O₂ adds to **C2** through oxygen **O9**, forming **C2–O9**. The O–O linkage is left as a single bond with the terminal oxygen **O10** carrying the unpaired electron, i.e. a chain-bound peroxy radical **Pol–C(Ph)–OO•**. This agrees in kind with the standard barrierless alkyl-radical/O₂ capture in the cited precedent, though that precedent is not proof for the solid polymer.

3. **Hydrogen abstraction from another polystyrene chain**\
   Terminal peroxy oxygen **O10** abstracts a benzylic hydrogen **H28** from carbon **C23** of a second polystyrene chain. This forms **O10–H28**, while **C23** becomes a radical. The original chain therefore acquires **C2–O9–O10–H28**: a hydroperoxide attached at the backbone benzylic carbon, with C2 bonded to phenyl C3 and to CH₂ carbons 1 and 16 on both chain sides. The second chain remains separate, and its newly formed radical can continue the radical chain.

## Verification and limitations

- The endpoint was **confirmed**; there were **3 accepted steps, 1 expansion, 1 supply, 0 withdrawals, and 0 rejected step checks**.
- The engine verified connectivity, atom/electron bookkeeping, and the declared structural target. It did **not** verify photon absorption, excited-state evolution, radical-pair spin coupling, or kinetic barriers.
- Direct benzylic C–H photolysis by terrestrial sunlight is the weakest assumption: pure polystyrene absorbs poorly in the near-UV region available at the Earth’s surface. In real weathering, trace chromophores, impurities, or pre-existing hydroperoxides often dominate initiation.
- One hydrogen radical (H27) and the benzylic radical on the donor chain remain in the recorded pool. In air, H27 would be expected to combine rapidly with O₂ to give HO₂•; including that trapping step is not needed to establish formation or retention of the chain hydroperoxide.
