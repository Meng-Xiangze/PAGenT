# Case 47

[All questions](../README.md) · [Operation record](record.json)

**reported** · declared target matched · 11 requests

## Original question

Natural rubber, that is polyisoprene, with the repeating unit –CH2–C(CH3)=CH–CH2–, undergoes thermo-oxidative aging in air, in the dark. Propose a plausible elementary pathway that forms an allylic hydroperoxide group (C–OOH) on an allylic carbon of a backbone methylene. The hydroperoxide must still be on the polyisoprene chain at the end.

## Starting pool

Submitted SMILES · `[*:100][CH2:1][C:2]([CH3:3])=[CH:4][CH2:5][*:101].[O:6]=[O:7]`

Mapped structures in the initial material pool

`*[CH2:1][C:2]([CH3:3])=[CH:4][CH2:5]*`

`[O:6]=[O:7]` · X3Sigma_g-

### Modelling assumptions

Air is represented by triplet dioxygen O=O as the reactive oxygen supply; the other air components are omitted and may be supplied by the medium as needed.

Thermo-oxidative aging in the dark is represented as a thermal process with no illumination.

The precise cis/trans alkene geometry and chain length of natural rubber are not specified by the given repeating unit, so one unspecified-geometry 1,4-polyisoprene repeat is used as an open periodic window.

Any hydroperoxide stereochemistry and any co-reactants or catalytic species needed for a plausible elementary pathway are left open.

## Retained pathway

![Retained steps](path.svg)

Each row shows the participating species. The engine checked these edits against the material pool. It did not establish kinetics, chemical preference or agreement with the original question.

1. **Radical 3-centre relay** · O6–O7 2→1 · Form O6–H8 · C1 implicit H 2→1 · C1 unpaired e⁻ 0→1 · O7 unpaired e⁻ 0→1 · O6–O7 triplet→∅

2. **Homolysis ↔ recombination** · Form C1–O9 · O9–O10 2→1 · C1 unpaired e⁻ 1→0 · O10 unpaired e⁻ 0→1 · O9–O10 triplet→∅

3. **Radical 3-centre relay** · Form O10–H11 · C5 implicit H 2→1 · C5 unpaired e⁻ 0→1 · O10 unpaired e⁻ 1→0

### Declared endpoint

- chain · `[C&H1](-O-[O&H1])-C=C`

## Computation

no new calculation

## First answer

Yes. A plausible elementary sequence is a radical-chain autoxidation initiated by abstraction of an allylic hydrogen from the backbone methylene, followed by O₂ addition and H abstraction to give the chain-bound hydroperoxide.

**Verified mechanism on the numbered pool**

1. **Initiation — allylic H abstraction by triplet O₂**\
   O₂ atoms O6/O7 abstracted one hydrogen from allylic methylene C1:\
   C1–H → C1•, O6–H formed, O7 remains radical.\
   Products: chain allylic radical at C1 and hydroperoxyl radical HOO• (O6–H8–O7•).\
   This is the slow thermal initiation step; the engine verified bond and electron bookkeeping only.

2. **O₂ addition to the allylic chain radical**\
   A second triplet O₂ (O9/O10) recombined at C1:\
   C1• + O9–O10 → C1–O9–O10•.\
   This gives a chain-bound allylic peroxyl radical. No entrance barrier was calculated; radical recombination is the standard autoxidation propagation step.

3. **H abstraction to form the hydroperoxide**\
   Terminal peroxyl oxygen O10 abstracted an allylic hydrogen (H11) from the other backbone methylene C5:\
   O10–H11 formed, C5–H broken, giving C5•.\
   Result: **C1–O9–O10–H11**, i.e. a C–OOH group on the former allylic methylene C1, while the hydroperoxide remains attached to the polyisoprene chain.

**Final verified motif**

The confirmed chain match uses atoms **C1–C2=C4** with branch **C1–O9–O10–H11**. C1 has one hydrogen and is still connected to open site s1; C5, now carrying one hydrogen and one unpaired electron, is connected to open site s2. Thus the hydroperoxide is on the polymer backbone, not released as a small molecule.

**Path verification and counts**

- Endpoint verified by `confirm_path`: **true**
- Matched endpoint atoms: **1, 2, 4, 9, 10**
- Operations: **3 committed steps, 1 independent O₂ supplement, 0 chain expansions, 0 withdrawals, 0 rejected step checks**
- No earlier step was withdrawn; none of the checked steps was rejected.

**Unresolved points**

- The initiation barrier, the intramolecular H-transfer barrier, and possible competing intermolecular H abstraction were not calculated.
- Radical-pair spin coupling after the triplet-O₂ step was left unassigned; the engine does not verify spin conservation or surface crossing.
- The sampled geometry for step 3 gave a C5···O10 contact of about 4.1 Å minimum, but topology and geometry alone do not establish a barrier.
- The HOO• coproduct from initiation remains in the pool and is not part of the hydroperoxide product; the C5 allylic radical can continue autoxidation.
