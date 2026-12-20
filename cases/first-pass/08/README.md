# Case 08

[All questions](../README.md) · [Operation record](record.json)

**reported** · declared target matched · 9 requests

## Original question

Consider poly(methyl methacrylate) (PMMA) heated in the dark without oxygen. Propose a plausible sequence of elementary reactions that releases a free, neutral methyl methacrylate (MMA) molecule.

## Starting pool

Submitted SMILES · `[*:1]CC([*:2])(C)C(=O)OC`

Mapped structures in the initial material pool

`*[CH2:1][C:2](*)([CH3:3])[C:4](=[O:5])[O:6][CH3:7]`

### Modelling assumptions

PMMA is represented by one regular linear repeat period, -CH2-C(CH3)(COOCH3)-, with open continuations at both ends.

No oxygen, initiator, catalyst, or other additive is present; the stated conditions are thermal heating in the dark.

The proposed sequence is mechanistic and need not specify a stoichiometric net equation for the whole polymer.

## Retained pathway

![Retained steps](path.svg)

Each row shows the participating species. The engine checked these edits against the material pool. It did not establish kinetics, chemical preference or agreement with the original question.

1. **Homolysis ↔ recombination** · Break C1–C12 · C1 unpaired e⁻ 0→1 · C12 unpaired e⁻ 0→1

2. **Radical 3-centre relay** · C1–C2 1→2 · Break C2–C21 · C1 unpaired e⁻ 1→0 · C21 unpaired e⁻ 0→1

### Declared endpoint

- free · `CC(=C)C(=O)OC`

## Computation

no new calculation

## First answer

A plausible dark, oxygen-free thermal route is backbone homolysis followed by radical β-scission (unzipping). The verified sequence released one free neutral MMA molecule, `C=C(C)C(=O)OC`.

1. **Initiation by backbone homolysis.**\
   The inter-unit bond between the target unit’s CH₂ carbon (atom 1) and the preceding quaternary backbone carbon (atom 12) breaks:
   \[
   \ce{C1-C12 ->[heat] C1^. + ^.C12}
   \]
   Atom 1 gains one unpaired electron and atom 12 gains one; formal charges remain zero. This splits the modeled PMMA segment into two radical-bearing fragments.

2. **Radical β-scission releasing MMA.**\
   The radical at atom 1 undergoes a three-centre β-scission: the C1–C2 single bond becomes a C1=C2 double bond, while the C2–C21 backbone bond breaks and the radical moves to atom 21:
   \[
   \ce{^.CH2-C(CH3)(CO2Me)-CH2~ -> CH2=C(CH3)CO2Me + ^.CH2~}
   \]
   The released product, atoms 1–7, is neutral and has no unpaired electrons: it is MMA. The remaining fragment retains the radical at atom 21, so further unzipping could continue, though that is not needed for the requested single release.

**Verification and scope:** 2 elementary steps and 2 chain expansions were used, with 0 supplies, 0 withdrawals, and 0 rejected step checks. `confirm_path` verified the free MMA product as a net new species. The engine checked bond, atom, charge, and unpaired-electron bookkeeping; it did not calculate a thermal homolysis barrier, radical-pair spin/cage behavior, or the rate of competing PMMA side-group chemistry. Thus this is a plausible elementary sequence under the stated conditions, not a kinetic claim that every heated PMMA chain follows it.
