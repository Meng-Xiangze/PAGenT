# 17 · Thermal disulfide cleavage

[All cases](../README.md)  ·  [Operation record](record.json)  ·  [← 16](../16/README.md)  ·  [18 →](../18/README.md)

**Answered** · declared target matched · 5 requests

## Original question

An aliphatic polydisulfide with the backbone repeat –CH2CH2–S–S– is heated in the dark without oxygen. Propose a plausible elementary pathway in which a backbone S–S bond is cleaved to give sulfur-centered radicals.

## Retained pathway

![Retained events in sequence](path.svg)

Brackets with ‡ show proposed bond changes. Electronic labels describe the proposed states.

## First answer

A plausible elementary pathway is **thermal homolytic cleavage of the backbone disulfide (S–S) bond**, producing two sulfur-centered thiyl radicals.

### Elementary reaction

$$
\begin{aligned}
&\mathrm{\sim CH_2CH_2-S-S-CH_2CH_2\sim}\\
&\quad\xrightarrow{\Delta\,,\;\text{dark},\;\mathrm{O_2\!-\!free}}\\
&\mathrm{\sim CH_2CH_2-S^{\bullet}}
+
\mathrm{{}^{\bullet}S-CH_2CH_2\sim}
\end{aligned}
$$

Here, $`\sim`$ represents the continuation of the polymer chain.

### Mechanism

- Thermal energy promotes homolytic dissociation of the relatively weak S–S bond.
- Each sulfur atom retains one electron from the original two-electron σ bond.
- Two electrically neutral, sulfur-centered macroradicals are generated, resulting in backbone chain scission.

In curved-arrow notation, draw **two single-headed (fishhook) arrows** originating from the S–S bond, one pointing toward each sulfur atom.

### Elementary-step verification

| Property | Before | After |
|---|---|---|
| S–S bond order | 1 | 0 |
| Unpaired electrons on each sulfur | 0 | 1 |
| Total formal charge | 0 | 0 |
| Polymer fragments | 1 | 2 |

The pathway was verified as a single elementary step with conservation of atoms and charge. Neither oxygen nor photoexcitation is required.

The resulting thiyl radicals may subsequently recombine or undergo other radical reactions. The actual cleavage rate depends on temperature and the polymer environment; the activation barrier has not been established here.

<details>
<summary>Starting pool, declared endpoint and event ledger</summary>

### Starting pool

Submitted SMILES · `*CSSC*`

Mapped structures in the initial material pool

`*[CH2:1][S:2][S:3][CH2:4]*`

### Modelling assumptions

Heating is sufficient to allow thermal initiation in the dark without oxygen.

### Declared endpoint

- cleaved · `[S:1]-[S:2]`
- chain · `[CH2]-[S+0;H0;D1]`
- chain · `[CH2]-[S+0;H0;D1]`

### Event ledger

1. **Homolysis ↔ recombination** · Break S2–S3 · S2 unpaired e⁻ 0→1 · S3 unpaired e⁻ 0→1

</details>
