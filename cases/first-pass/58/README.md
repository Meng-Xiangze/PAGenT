# Case 58

[All questions](../README.md) · [Operation record](record.json)

**reported** · declared target matched · 9 requests

## Original question

Consider poly(methyl methacrylate) (PMMA) irradiated in the absence of oxygen. Propose a plausible sequence of elementary reactions that releases a free, neutral methyl methacrylate (MMA) molecule.

## Starting pool

Submitted SMILES · `[*:1]CC(C)(C(=O)OC)[*:2]`

Mapped structures in the initial material pool

`*[CH2:1][C:2](*)([CH3:3])[C:4](=[O:5])[O:6][CH3:7]`

### Modelling assumptions

PMMA is represented as a regular head-to-tail chain; tacticity is not specified and is therefore left unspecified.

Ionizing irradiation is modeled as homolytic backbone C-C scission; no oxygen, oxygen-derived radicals, or oxygenated products are included.

The methyl ester side groups remain intact during the depicted depolymerization sequence.

Temperature, dose rate, and the identity of the incident irradiation are not stated and are not imposed as additional conditions.

## Retained pathway

![Retained steps](path.svg)

Each row shows the participating species. The engine checked these edits against the material pool. It did not establish kinetics, chemical preference or agreement with the original question.

1. **Homolysis ↔ recombination** · Break C2–C21 · C2 unpaired e⁻ 0→1 · C21 unpaired e⁻ 0→1

2. **Radical 3-centre relay** · C1–C2 1→2 · Break C1–C12 · C2 unpaired e⁻ 1→0 · C12 unpaired e⁻ 0→1

### Declared endpoint

- free · `COC(=O)C(=C)C`
- cleaved · `[C:1](C)(C(=O)OC)-[CH2:2]`

## Computation

no new calculation

## First answer

A plausible oxygen-free radiolysis route is a two-step radical unzipping sequence:

1. **Main-chain homolysis.** Ionizing irradiation cleaves a backbone C–C bond, numbered here as **C2–C21**, producing two neutral carbon radicals:
   - a chain-end radical at the substituted backbone carbon **C2**,
   - a radical at the methylene carbon **C21** on the detached chain fragment.

2. **β-Scission / unzipping to release MMA.** The radical at **C2** undergoes a three-centre β-scission with the adjacent **C1–C2** bond and the **C1–C12** backbone bond:
   - **C1–C2** increases from single to double,
   - **C1–C12** is broken,
   - the unpaired electron moves from **C2** to **C12**.

   This converts the terminal repeat into free, neutral methyl methacrylate, **CH₂=C(CH₃)–C(=O)OCH₃**, and leaves a new chain-end radical at **C12**, which can propagate sequential unzipping of further MMA units.

The engine confirmed the declared endpoint: one free MMA molecule was produced and the required backbone bond was cleaved. The recorded path has **2 accepted elementary steps, 2 chain expansions, 0 added supplies, 0 withdrawals, and 0 rejected step checks**.

This is a radical mechanism requiring no oxygen, water, or proton relay. Tacticity, dose rate, temperature, radical-pair spin correlation, cage recombination, and actual rate/yield were not determined; the engine verifies connectivity and electron bookkeeping, not barriers or excited-state/surface-crossing accessibility.
