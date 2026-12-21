# Case 08

[All questions](../README.md) · [Operation record](record.json)

**reported** · declared target matched · 9 requests

## Original question

Consider poly(methyl methacrylate) (PMMA) heated in the dark without oxygen. Propose a plausible sequence of elementary reactions that releases a free, neutral methyl methacrylate (MMA) molecule.

## Starting pool

Submitted SMILES · `[*:1]CC(C)(C(=O)OC)[*:2]`

Mapped structures in the initial material pool

`*[CH2:1][C:2](*)([CH3:3])[C:4](=[O:5])[O:6][CH3:7]`

### Modelling assumptions

The polymer is treated as bulk, neat PMMA with no stated solvent or gas-phase medium.

Thermal initiation is taken to be homolysis of a backbone C-C bond, generating carbon-centered radicals; the dark, oxygen-free condition rules out photoexcitation and oxidative pathways.

The requested net outcome is one free neutral MMA molecule by radical beta-scission (unzipping) from a chain-end radical.

## Retained pathway

![Retained steps](path.svg)

Each row shows the participating species. The engine checked these edits against the material pool. It did not establish kinetics, chemical preference or agreement with the original question.

1. **Homolysis ↔ recombination** · Break C2–C21 · C2 unpaired e⁻ 0→1 · C21 unpaired e⁻ 0→1

2. **Radical 3-centre relay** · C1–C2 1→2 · Break C1–C12 · C2 unpaired e⁻ 1→0 · C12 unpaired e⁻ 0→1

### Declared endpoint

- free · `CC(=C)C(=O)OC`

## Computation

no new calculation

## First answer

A plausible oxygen-free, dark thermal route is radical “unzipping” from a chain-end backbone radical.

**Representative elementary sequence**

1. **Backbone homolysis.** A backbone C–C bond, C2–C21, breaks homolytically.\
   - C2–C21: order 1 → 0\
   - C2 and C21 each become carbon-centred radicals\
   - No charge is created. This models thermal initiation in the absence of oxygen or light; in a real PMMA sample, weak links or end groups may initiate more readily than an ideal regular backbone bond.

2. **Radical β-scission/depropagation.** The radical at C2 undergoes β-scission relative to atom C1:\
   - C1–C2: single bond → double bond\
   - C1–C12: single bond → broken\
   - C2 loses its unpaired electron; C12 becomes the new carbon-centred radical\
   This expels the complete monomer fragment C1–C7 as neutral methyl methacrylate:
   \[
   \mathrm{CH_2=C(CH_3)C(=O)OCH_3}.
   \]
   The remaining polymer fragment stays radical-bearing at C12, so the unzipping sequence could in principle continue.

**Verification status**

- The checked path is confirmed: one free neutral MMA molecule, `C=C(C)C(=O)OC`, was formed from atoms 1–7.
- Operation counts: **2 accepted steps, 2 chain expansions, 0 supplies, 0 withdrawals, 0 rejected step checks**.
- Both accepted steps lie on the product-linked path.
- The engine verified connectivity, electron and charge bookkeeping, and the declared endpoint.

This is a chemically plausible depropagation mechanism, not a claim that this exact backbone bond is the kinetically preferred initiation site. Barriers, molecular-weight dependence, and the role of actual PMMA end groups or head-to-head defects were not calculated here; no alternative route has been ruled out.
