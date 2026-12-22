# 17 · Thermal disulfide cleavage

[All cases](../README.md)  ·  [Operation record](record.json)  ·  [← 16](../16/README.md)  ·  [18 →](../18/README.md)

**Answered** · declared target matched · 6 requests

## Original question

An aliphatic polydisulfide with the backbone repeat –CH2CH2–S–S– is heated in the dark without oxygen. Propose a plausible elementary pathway in which a backbone S–S bond is cleaved to give sulfur-centered radicals.

## Retained pathway

![Retained events in sequence](path.svg)

Brackets with ‡ show proposed bond changes. Electronic labels describe the proposed states.

## First answer

A plausible elementary initiation step is **thermal homolysis of the backbone S–S bond**:

$$
\sim\mathrm{CH_2CH_2-S-S-CH_2CH_2}\sim
\;\longrightarrow\;
\sim\mathrm{CH_2CH_2-S^\bullet}
\;+\;
{}^\bullet\mathrm{S-CH_2CH_2}\sim
$$

**Verified atom changes**

- The regular poly(ethylene disulfide) period was expanded once at its open chain end to show a neighboring repeat; expansion is a geometric pool operation, not a chemical step.
- In the single checked and committed step, the S3–S4 bond of order 1 was broken to order 0.
- S3 and S4 each changed from 0 to 1 unpaired electron while remaining neutral and retaining their carbon bonds. Thus the products are two chain-bound, sulfur-centered thiyl radicals.
- The element count was conserved (4 C, 8 H, 4 S), formal charge remained 0 overall, and the polymer connectivity on either side was retained.
- No photons were used, consistent with the dark conditions; no oxygen was introduced.

The path was confirmed: the required S–S cleavage and the appearance of sulfur-centered radical sites were both matched to step 1. The recorded exploration used **1 accepted step, 1 expansion, 0 supplements, 0 withdrawals, and 0 rejected checks**.

The engine verifies connectivity, bond changes, and electron bookkeeping. It does not establish the actual S–S bond-dissociation barrier under the heating conditions, the spin coupling/fate of the radical pair in the cage, or whether subsequent recombination or chain-transfer dominates; those remain unchecked.

<details>
<summary>Starting pool, declared endpoint and event ledger</summary>

### Starting pool

Submitted SMILES · `[*:1]CCSS[*:2]`

Mapped structures in the initial material pool

`*[CH2:1][CH2:2][S:3][S:4]*`

### Modelling assumptions

The polymer is modeled as a regular linear aliphatic polydisulfide with the stated repeat –CH2CH2–S–S– and unspecified end groups; one complete period contains C2S2 with the inter-repeat junction S–C.

Heating supplies thermal energy for homolytic backbone S–S scission; the system is dark and oxygen-free, so photochemical or oxidative initiation is excluded.

The requested sulfur-centered radicals are chain-bound thiyl radicals formed directly by S–S homolysis; no chain-transfer or recombination products are required.

### Declared endpoint

- cleaved · `[S:1]-[S:2]`
- chain · `[S&X1&H0]`

### Event ledger

1. **Homolysis ↔ recombination** · Break S3–S4 · S3 unpaired e⁻ 0→1 · S4 unpaired e⁻ 0→1

</details>
