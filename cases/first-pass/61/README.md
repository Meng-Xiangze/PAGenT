# Case 61

[All questions](../README.md) · [Operation record](record.json)

**reported** · declared target matched · 5 requests

## Original question

An aliphatic polydisulfide with the backbone repeat –CH2CH2–S–S– is irradiated with UV light under nitrogen, with no O2. Propose a plausible elementary pathway in which a backbone S–S bond is cleaved and forms sulfur-centered radical chain ends.

## Starting pool

Submitted SMILES · `[*:1][CH2:1][CH2:2][S:3][S:4][CH2:5][CH2:6][S:7][S:8][*:2]`

Mapped structures in the initial material pool

`*[CH2:1][CH2:2][S:3][S:4][CH2:5][CH2:6][S:7][S:8]*`

### Modelling assumptions

The material is a regular linear aliphatic polydisulfide; a two-repeat-unit window is the smallest segment containing one intact backbone S-S bond with both chain continuations, which are kept as open ports s1 and s2.

The UV irradiation supplies photons without a stated finite dose, so the photon count is not fixed; nitrogen is an inert atmosphere only and contributes no species.

Only homolytic cleavage of the backbone S-S bond is proposed; no C-S bond cleavage, no oxidation, and no chain-end chemistry beyond radical formation is assumed.

## Retained pathway

![Retained steps](path.svg)

Each row shows the participating species. The engine checked these edits against the material pool. It did not establish kinetics, chemical preference or agreement with the original question.

1. **Homolysis ↔ recombination** · Break S3–S4 · S3 unpaired e⁻ 0→1 · S4 unpaired e⁻ 0→1

### Declared endpoint

- cleaved · `[CH2][S:1]-[S:2][CH2]`
- chain · `[C&H2]-[S&D1&H0]`

## Computation

no new calculation

## First answer

**Plausible elementary pathway**

UV irradiation excites the aliphatic polydisulfide, and the backbone disulfide bond undergoes **homolytic cleavage**:

\[
\sim\mathrm{CH_2CH_2-S-S-CH_2CH_2}\sim
\;\xrightarrow{h\nu}\;
\sim\mathrm{CH_2CH_2-S^\bullet}
\;+\;
{}^\bullet\mathrm{S-CH_2CH_2}\sim
\]

Under nitrogen and with no O₂ present, there is no competing oxygen trapping step.

**What the verified step changed**

- One elementary step was committed: `primitive.homolysis_recombination` acting on pool atoms **S3–S4**.
- Bond order of **S3–S4 changed from 1 to 0**; no other bond was edited.
- **S3** and **S4** each gained one unpaired electron, giving two sulfur-centered radicals.
- Formal charges remained zero, and all C–S bonds were retained.
- The original chain split into two polymer fragments: one ending in radical **S3**, the other beginning with radical **S4**.
- One photon was recorded at the absorption/cleavage event. The photon cap was unrestricted.

**Path verification**

`confirm_path` confirmed both requested structural requirements:

- Cleavage of the marked backbone `[CH2][S:1]-[S:2][CH2]` motif—matched at S3–S4.
- Formation of a `[C&H2]-[S&D1&H0]` sulfur-centered radical chain end—matched at C2–S3; the corresponding radical terminus on S4 is also generated in the product pool.

Operation count: **1 step, 0 expansions, 0 supplements, 0 withdrawals, 0 rejected step checks**.

**Scope and unresolved points**

The engine verified connectivity, bond change, unpaired-electron/charge bookkeeping and the declared product motifs. It did **not** verify the excited-state absorption pathway, the S–S σ* population, spin coupling between the two radical centers, or any barrier/kinetics. The photon record is therefore an accounting assignment, not a verified excited-state calculation. No alternative elementary routes were tested or excluded.
