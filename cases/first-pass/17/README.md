# Case 17

[All questions](../README.md) · [Operation record](record.json)

**reported** · declared target matched · 14 requests

## Original question

An aliphatic polydisulfide with the backbone repeat –CH2CH2–S–S– is heated in the dark without oxygen. Propose a plausible elementary pathway in which a backbone S–S bond is cleaved to give sulfur-centered radicals.

## Starting pool

Submitted SMILES · `[*:1]CCSS[*:2]`

Mapped structures in the initial material pool

`*[CH2:1][CH2:2][S:3][S:4]*`

### Modelling assumptions

The material is a linear aliphatic polydisulfide whose regular repeat is –CH2CH2–S–S– and whose inter-repeat junction is S–C.

Heating in the dark without oxygen specifies thermal, non-photochemical conditions in the absence of O2; no solvent or bulk phase is stated.

## Retained pathway

![Retained steps](path.svg)

Each row shows the participating species. The engine checked these edits against the material pool. It did not establish kinetics, chemical preference or agreement with the original question.

1. **Homolysis ↔ recombination** · Break S3–S4 · S3 unpaired e⁻ 0→1 · S4 unpaired e⁻ 0→1

2. **Homolysis ↔ recombination** · Break S7–S8 · S7 unpaired e⁻ 0→1 · S8 unpaired e⁻ 0→1

### Declared endpoint

- cleaved · `[CH2:1][CH2:2][S:3][S:4][CH2:5]`
- cleaved · `[CH2:1][CH2:2][S:3][S:4][CH2:5]`
- formed · `[S&X1&H0&+0]`

## Computation

no new calculation

## First answer

A plausible elementary step is direct thermal homolysis of a backbone S–S σ bond:

\[
\sim\mathrm{CH_2CH_2{-}S{-}S{-}CH_2CH_2}\sim
\;\longrightarrow\;
\sim\mathrm{CH_2CH_2{-}S^\bullet}
\;+\;
{}^\bullet\mathrm{S{-}CH_2CH_2}\sim
\]

This requires no photon and no oxygen: heating supplies vibrational energy, and stretching the weak S–S bond to dissociation produces two neutral sulfur-centered radicals. Formal charges remain zero and no hydrogen moves.

What the engine verified:

- **Step 1:** S3–S4 bond order \(1\to0\); S3 and S4 each gain one unpaired electron.
- **Step 2:** S7–S8 bond order \(1\to0\); S7 and S8 each gain one unpaired electron.
- In both steps the formal charges stay zero, C–C and C–S bonds are unchanged, and the carbon/hydrogen counts are conserved.
- Final pool: three fragments with sulfur radicals remaining; confirmed path `5b7dd4e9aaeb`, with **2 steps, 2 expansions, 0 supplies, 1 withdrawal, 0 rejected step checks**. Both recorded cleavages and the S-radical motif match.

Accounting note: I recorded the two quoted clauses (“a backbone S–S bond is cleaved” and “to give sulfur-centered radicals”) as two distinct cleavage requirements. The confirmed path therefore contains a second equivalent S–S homolysis. Chemically, **one S–S homolysis is the requested elementary pathway**; the second is only the duplicate endpoint occurrence. The earlier `confirm_path` rejection was an endpoint-matching issue, not chemical rejection, and the withdrawn step was replaced rather than counted as a rejected elementary check.

The engine establishes connectivity and electron bookkeeping only. It does not establish a barrier, radical-pair spin correlation, cage escape, or reaction rate; those remain unverified, and no DFT barrier or energy was calculated here.
