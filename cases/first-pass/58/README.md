# Case 58

[All questions](../README.md) · [Operation record](record.json)

**reported** · declared target matched · 10 requests

## Original question

Consider poly(methyl methacrylate) (PMMA) irradiated in the absence of oxygen. Propose a plausible sequence of elementary reactions that releases a free, neutral methyl methacrylate (MMA) molecule.

## Starting pool

Submitted SMILES · `[*:1][CH2:1][C:2]([CH3:3])([C:4](=[O:5])[O:6][CH3:7])[*:2]`

Mapped structures in the initial material pool

`*[CH2:1][C:2](*)([CH3:3])[C:4](=[O:5])[O:6][CH3:7]`

### Modelling assumptions

The PMMA is a regular head-to-tail linear bulk polymer; one full repeat unit is shown with open continuation sites.

Irradiation is represented as an unspecified photon dose (photons = null); no oxygen-containing supply is present.

The ester remains the ordinary methyl ester, and neutral free MMA is the requested net product.

## Retained pathway

![Retained steps](path.svg)

Each row shows the participating species. The engine checked these edits against the material pool. It did not establish kinetics, chemical preference or agreement with the original question.

1. **Homolysis ↔ recombination** · Break C1–C12 · C1 unpaired e⁻ 0→1 · C12 unpaired e⁻ 0→1

2. **Radical 3-centre relay** · C1–C2 1→2 · Break C2–C21 · C1 unpaired e⁻ 1→0 · C21 unpaired e⁻ 0→1

### Declared endpoint

- free · `COC(=O)C(=C)C`
- cleaved · `[CH2:1][C:2]([CH3])([C](=O)OC)`

## Computation

no new calculation

## First answer

A two-step radical sequence releases neutral MMA, requiring no oxygen.

**Step 1 — backbone homolysis.**\
One absorbed photon is recorded for homolysis of the backbone bond C1–C12:

\[
\mathrm{\sim C12-C1H_2-C2(Q)\sim \;\longrightarrow\; \sim C12^{\bullet}\;+\;{}^{\bullet}CH_2-C2(Q)\sim}
\]

The engine accepted `primitive.homolysis_recombination` with atom roles a = C1, b = C12. It changed C1–C12 from order 1 to 0 and created one unpaired electron on each carbon. No electronic rearrangement was needed. This step is a hypothesis for the damaging effect of ionizing/high-energy irradiation: an ordinary saturated C–C bond does not absorb near-UV/sunlight.

**Step 2 — β-scission / depolymerization by one unit.**\
The C1 radical attacks the adjacent C1–C2 bond to form a π bond while cleaving C2–C21:

\[
\mathrm{{}^{\bullet}CH_2-C2(Q)-C21H_2\sim \;\longrightarrow\; CH_2=C2(Q)\;+\;{}^{\bullet}C21H_2\sim}
\]

Here Q is C2’s CH₃ and COOCH₃ substituents. The engine accepted `primitive.radical_3center_relay` with roles a = C1, b = C2, c = C21. It changed C1–C2 from order 1 to 2 and C2–C21 from order 1 to 0, transferring the unpaired electron from C1 to C21. No further rearrangement was needed.

**Verified outcome.**\
The central unit becomes free neutral MMA, `C=C(C)C(=O)OC` (mol_4), with C1=C2 double bond and no open sites. The two polymer fragments remain as radicals: C12• on one fragment and C21• on the other. `confirm_path` succeeded, confirming the cleaved original connection C1–C12 and the appearance of one free MMA molecule.

**Checks and limits.**\
The recorded operations are two accepted elementary steps, two chain expansions, zero supplements and zero withdrawals; no step check was rejected. The light record is one hypothesized absorbed photon with no dose cap, but photon absorption, excited-state accessibility, radical-pair spin coupling and surface crossing are not verified by the engine. The result establishes bond and electron bookkeeping for this proposed route, not a barrier or exclusion of other degradation routes.
