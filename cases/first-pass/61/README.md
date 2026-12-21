# Case 61

[All questions](../README.md) · [Operation record](record.json)

**reported** · declared target matched · 5 requests

## Original question

An aliphatic polydisulfide with the backbone repeat –CH2CH2–S–S– is irradiated with UV light under nitrogen, with no O2. Propose a plausible elementary pathway in which a backbone S–S bond is cleaved and forms sulfur-centered radical chain ends.

## Starting pool

Submitted SMILES · `[*:1]CCSS[*:2]`

Mapped structures in the initial material pool

`*[CH2:1][CH2:2][S:3][S:4]*`

### Modelling assumptions

The material is a regular linear chain whose backbone consists only of the -CH2CH2-S-S- repeat; each actual sulfur is divalent, bonded to one carbon and one sulfur.

The sample is under nitrogen with no O2, and the stated UV irradiation is treated as illumination of unspecified dose (homolytic photolysis of the S-S bond).

Only the backbone S-S homolysis is considered; no chain scission of any other bond and no radical termination chemistry is assumed.

## Retained pathway

![Retained steps](path.svg)

Each row shows the participating species. The engine checked these edits against the material pool. It did not establish kinetics, chemical preference or agreement with the original question.

1. **Homolysis ↔ recombination** · Break S3–S4 · S3 unpaired e⁻ 0→1 · S4 unpaired e⁻ 0→1

### Declared endpoint

- cleaved · `[S:1]-[S:2]`
- chain · `[S;D1]`

## Computation

no new calculation

## First answer

The proposed elementary pathway is UV-induced homolysis of a backbone disulfide bond.

- **Initiation:** Absorption of UV light excites the weak backbone S–S σ bond into a dissociative σ\* state.
- **Elementary step:** The S3–S4 bond breaks homolytically. Its bond order changes from 1 to 0, and each sulfur acquires one unpaired electron while remaining neutral.
- **Result:** The polymer backbone is split into two fragments, each terminated by a divalent, sulfur-centered radical, –CH₂CH₂–S• (or the corresponding chain fragment).

The engine confirmed the recorded path:

- One elementary step was committed; there were **0 expansions, 0 supplemental supplies, 0 withdrawals, and 0 rejected step checks**.
- The required cleavage matched atoms **S3–S4**, with S3–S4 changing from a single bond to no bond.
- The required radical chain-end motif matched atom **S3** as a degree-one sulfur; the updated pool also shows atom **S4** with one unpaired electron.
- The product was verified as two molecular fragments, both neutral, with two sulfur radicals generated overall.

Limitations of what was checked: the engine verified connectivity, bond cleavage, and electron bookkeeping, but did **not** establish photon absorption, excited-state dynamics, or the spin coupling of the resulting radical pair. The nitrogen/no-O₂ condition prevents immediate oxygen trapping and is consistent with persistent sulfur-centered radicals, though their lifetime and termination pathways were not modeled.
