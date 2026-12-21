# Case 52

[All questions](../README.md) · [Operation record](record.json)

**reported** · declared target matched · 12 requests

## Original question

Poly(methyl methacrylate) (PMMA), repeating unit –CH2–C(CH3)(COOCH3)–, undergoes thermo-oxidative aging in air in the dark, with no irradiation. Propose a plausible elementary pathway that forms a hydroperoxide group (C–OOH) on the PMMA backbone. The hydroperoxide must still be on the polymer at the end.

## Starting pool

Submitted SMILES · `[*:1]CC(C)(C(=O)OC)[*:2].O=O`

Mapped structures in the initial material pool

`*[CH2:1][C:2](*)([CH3:3])[C:4](=[O:5])[O:6][CH3:7]`

`[O:8]=[O:9]` · X3Sigma_g-

### Modelling assumptions

The PMMA repeat –CH2–C(CH3)(COOCH3)– is written as one periodic unit with two open continuation sites; the junction between periods is the backbone C–C bond.

Air is treated as a supply of ground-state triplet O2 only; no water or other medium component is included.

Thermal (dark) initiation by trace radicals/hydroperoxides is assumed; the elementary steps are backbone C–H abstraction by oxygen/alkoxyl-type radicals, O2 addition to the resulting backbone secondary radical to give a peroxyl radical, and H transfer to give the backbone hydroperoxide.

The hydroperoxide is a secondary C–OOH on a backbone –CH2– carbon (the quaternary backbone carbon bears no H), so the motif requires one H on that carbon.

Bulk polymer, no solvent; one O2 molecule participates per addition step, further O2 being available from the air supply.

## Retained pathway

![Retained steps](path.svg)

Each row shows the participating species. The engine checked these edits against the material pool. It did not establish kinetics, chemical preference or agreement with the original question.

1. **Radical 3-centre relay** · O8–O9 2→1 · Form O8–H19 · C1 implicit H 2→1 · C1 unpaired e⁻ 0→1 · O9 unpaired e⁻ 0→1 · O8–O9 triplet→∅

2. **Homolysis ↔ recombination** · Form C1–O17 · O17–O18 2→1 · C1 unpaired e⁻ 1→0 · O18 unpaired e⁻ 0→1 · O17–O18 triplet→∅

3. **Radical 3-centre relay** · Form O18–H27 · C16 implicit H 2→1 · C16 unpaired e⁻ 0→1 · O18 unpaired e⁻ 1→0

### Declared endpoint

- chain · `[C&H1](-O-[O&H1])(-C)-C`

## Computation

no new calculation

## First answer

A verified three-step radical pathway forms a polymer-bound backbone hydroperoxide under dark thermal conditions; no photons are used.

**Elementary steps**

1. **Initiation/H abstraction by ground-state O₂**\
   One O atom (O8) of triplet O₂ abstracts a hydrogen (H19) from the PMMA backbone CH₂ carbon C1.\
   - Broken: C1–H19\
   - Formed: O8–H19\
   - Products: a backbone radical at C1 and hydroperoxyl radical HOO• (O8–H, O9•).\
   This is the slow thermal initiation step; it is not barrierless. No DFT barrier was computed.

2. **O₂ capture by the backbone radical**\
   A second triplet O₂ molecule adds at the radical carbon C1: C1–O17 forms and the terminal oxygen O18 remains a radical.\
   - Product: polymer-bound peroxyl radical, C1–O17–O18•.

3. **Hydrogen transfer to the peroxyl radical**\
   The terminal peroxyl oxygen O18 abstracts H27 from the adjacent backbone CH₂ carbon C16.\
   - Broken: C16–H27\
   - Formed: O18–H27\
   - Products: C1–O17–O18–H (the required hydroperoxide) and a radical at C16.

**Verified outcome**

The final PMMA chain contains the backbone motif confirmed by the engine:

`[C&H1](-O-[O&H1])(-C)-C`

The matching atoms are C1, C2, O17, O18, and C24. Thus the original backbone –CH₂– carbon C1 has become –CH(OOH)– and remains bonded to both polymer-backbone neighbours, so the hydroperoxide has not been released from the polymer. C16 still bears a radical, and a separate HOO• molecule remains from initiation.

**Operation record:** 3 accepted elementary steps, 2 chain expansions, 1 oxygen supplement, 0 withdrawals, 0 rejected step checks. The endpoint was confirmed with all three steps linked to the hydroperoxide-containing product.

**Limits:** the engine verified connectivity, bond order, atom counts, and electron bookkeeping. It did not establish a barrier, radical-pair spin coupling, or which initiation route dominates. The third-step distance sampling gave C16···O18 distances of 3.21/3.95 Å, which is geometric information only. Dark thermal oxidation of PMMA may proceed from trace hydroperoxide/radical initiation rather than directly from triplet O₂, so this pathway should be read as a plausible elementary sequence, not as a proven lowest-energy mechanism.
