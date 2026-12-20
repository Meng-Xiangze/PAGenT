# Case 65

[All questions](../README.md) · [Operation record](record.json)

**reported** · declared target matched · 10 requests

## Original question

Polystyrene is exposed to sunlight in air. Propose a plausible elementary pathway that forms a hydroperoxide group (C–OOH) on a backbone benzylic carbon, the carbon that carries the phenyl ring. The hydroperoxide must still be on the polystyrene chain at the end.

## Starting pool

Submitted SMILES · `[*:1][CH2:1][CH:2]([c:3]1[cH:4][cH:5][cH:6][cH:7][cH:8]1)[*:2].O=O`

Mapped structures in the initial material pool

`*[CH2:1][CH:2](*)[c:3]1[cH:4][cH:5][cH:6][cH:7][cH:8]1`

`[O:9]=[O:10]` · X3Sigma_g-

### Modelling assumptions

Ambient air is represented by supplied triplet dioxygen.

Polystyrene is represented as a regular linear chain; tacticity and molecular-weight distribution are unspecified.

Sunlight is modeled as illumination with no stated finite photon dose.

Ambient temperature is not explicitly specified.

## Retained pathway

![Retained steps](path.svg)

Each row shows the participating species. The engine checked these edits against the material pool. It did not establish kinetics, chemical preference or agreement with the original question.

1. **Radical 3-centre relay** · O9–O10 2→1 · Form O9–H11 · C2 implicit H 1→0 · C2 unpaired e⁻ 0→1 · O10 unpaired e⁻ 0→1 · O9–O10 triplet→∅

2. **Homolysis ↔ recombination** · Form C2–O12 · O12–O13 2→1 · C2 unpaired e⁻ 1→0 · O13 unpaired e⁻ 0→1 · O12–O13 triplet→∅

3. **Radical 3-centre relay** · O9–O10 1→2 · Break O9–H11 · Form H11–O13 · O10 unpaired e⁻ 1→0 · O13 unpaired e⁻ 1→0 · O9–O10 ∅→unknown

### Declared endpoint

- chain · `[C&X4]-O-O`

## Computation

no new calculation

## First answer

A three-step radical-chain pathway was verified by the engine for forming a backbone benzylic hydroperoxide.

**Verified elementary steps**

1. **Initiation at the benzylic C–H (recorded as photon-assisted).**\
   Triplet O₂ abstracts the benzylic hydrogen H11 from C2. The O9–H11 bond forms, the C2–H bond breaks, and the benzylic chain radical C2• plus hydroperoxyl radical HOO• are produced.
   - Changed atoms: C2, H11, O9, O10.
   - The engine records one absorbed photon, but it explicitly reports that absorption and electronic evolution were not verified. Thus this is a proposed photoinitiation hypothesis, not an established photochemical rate or excited-state path.

2. **O₂ capture by the chain radical.**\
   A second O₂ molecule adds to C2• through O12, forming the polymeric benzylic peroxyl radical C2–O12–O13•. The C2–O12 bond forms and the remaining radical is on O13.
   - This is the standard, essentially barrierless alkyl-radical/O₂ capture step; the cited precedents support O₂ addition to carbon radicals, not the initiation step itself.

3. **H transfer to give the hydroperoxide.**\
   The terminal peroxyl oxygen O13 abstracts H11 from HOO•. This forms O13–H11 and leaves O9=O10 as O₂.
   - The polymer now contains **C2–O12–O13–H11**, i.e. a benzylic C–OOH group.
   - The polymer backbone remains intact: C2 is still bonded to the phenyl ring (C3) and chain neighbors; the open chain sites are retained.

**Endpoint match and operation record**

- Confirmed path: `25df1bb6c89c`; endpoint matched **atoms 2–12–13** as `[C&X4]–O–O`, with H11 on O13.
- Operations: **3 committed elementary steps, 0 expansions, 1 O₂ supplement, 0 withdrawals, 0 rejected step checks**.
- Net atom accounting: the polymer gains one O–OH unit at the benzylic position; one supplied O₂ is incorporated and one O₂ is regenerated.
- The regenerated O₂ emerged with an **unknown electronic term**; it is not asserted to be triplet.

A material limitation is that direct sunlight-driven benzylic C–H abstraction by ground-state O₂ is slow because of spin and barrier constraints; real polystyrene photooxidation commonly involves trace defects, carbonyls, or other sensitizers. Those are not present in this minimal pool. The engine verifies connectivity, electron bookkeeping, and the endpoint, but not the barrier, spin history, or excited-state accessibility of the proposed initiation.
