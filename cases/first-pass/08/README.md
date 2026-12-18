# Case 08

[All questions](../README.md) · [Operation record](record.json)

**reported** · declared target matched · 9 requests

## Original question

Consider poly(methyl methacrylate) (PMMA) heated in the dark without oxygen. Propose a plausible sequence of elementary reactions that releases a free, neutral methyl methacrylate (MMA) molecule.

## Starting pool

Submitted SMILES · `[*]CC(C)(C(=O)OC)[*]`

Mapped structures in the initial material pool

`*[CH2:1][C:2](*)([CH3:3])[C:4](=[O:5])[O:6][CH3:7]`

### Modelling assumptions

The PMMA is treated as a regular linear head-to-tail chain whose unspecified end groups and tacticity do not affect the elementary depropagation step.

Heating supplies thermal activation; no light, oxygen, solvent, catalyst, or added radical initiator is present.

## Retained pathway

![Retained steps](path.svg)

Each row shows the participating species. The engine checked these edits against the material pool. It did not establish kinetics, chemical preference or agreement with the original question.

1. **Homolysis ↔ recombination** · Break C2–C14 · C2 unpaired e⁻ 0→1 · C14 unpaired e⁻ 0→1

2. **Radical 3-centre relay** · C1–C2 1→2 · Break C1–C19 · C2 unpaired e⁻ 1→0 · C19 unpaired e⁻ 0→1

### Declared endpoint

- free · `C=C(C)C(=O)OC`
- cleaved · `[CH2:1][C:2]([CH3])(C(=O)OC)`

## Computation

no new calculation

## First answer

A verified two-step sequence releases neutral methyl methacrylate (MMA) from the PMMA chain.

1. **Thermal main-chain homolysis.**\
   An inter-unit bond between the substituted quaternary carbon C2 and the neighboring methylene C14 was broken homolytically:
   \[
   \ce{C2-C14 -> C2^. + ^.C14}
   \]
   This produces a tertiary, ester-stabilized radical at C2 and a primary radical at C14. In the polymer this is an initiation event; heating supplies thermal activation, and no photons or oxygen are used.

2. **Radical β-scission / depropagation.**\
   The radical at C2 undergoes a three-centre radical relay with its adjacent methylene C1:
   - C1–C2 bond order increases from 1 to 2,
   - the C1–C19 bond to the preceding repeat unit is broken,
   - the unpaired electron moves from C2 to C19.

   Thus the unit becomes free MMA,
   \[
   \ce{CH2=C(CH3)C(=O)OCH3},
   \]
   and the radical is left on C19 of the remaining chain. That radical can, in principle, continue the unzipping chain reaction, but further propagation was not included.

**Verified endpoint.** The engine confirmed formation of one free neutral MMA molecule and cleavage of the C1–C19 bond linking it to the chain. It checked the bond changes, atom balance, charge and radical bookkeeping. The operations were 2 accepted steps and 2 chain expansions, with 0 supplies, 0 withdrawals and 0 rejected step checks.

**Limitations.** The calculation did not establish an activation barrier or a rate. In particular, homolysis of an ordinary head-to-tail C–C bond in the dark is expected to require substantial heating and may be slow compared with initiation from weak links or pre-existing radical ends. Radical-pair spin coupling, cage recombination and temperature-dependent kinetics were not verified by the engine.
