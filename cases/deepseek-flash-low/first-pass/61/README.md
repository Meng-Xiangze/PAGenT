# 61 · Photolysis of a backbone disulfide

[All cases](../README.md)  ·  [Operation record](record.json)  ·  [← 60](../60/README.md)  ·  [62 →](../62/README.md)

**Answered** · declared target matched · 7 requests

## Original question

An aliphatic polydisulfide with the backbone repeat –CH2CH2–S–S– is irradiated with UV light under nitrogen, with no O2. Propose a plausible elementary pathway in which a backbone S–S bond is cleaved and forms sulfur-centered radical chain ends.

## Retained pathway

![Retained events in sequence](path.svg)

Brackets with ‡ show proposed bond changes. Electronic labels describe the proposed states.

## First answer

A plausible pathway is direct UV-induced homolysis of a disulfide bond:

$$
\ce{R-CH2-S-S-CH2-R ->[h\nu] R-CH2-S^. + ^.S-CH2-R}
$$

Verified sequence in the material pool:

1. **Photon absorption:** one UV photon excites the disulfide single bond and its sulfur lone-pair manifold as an $`n\!\to\!\sigma^*`$ transition at sulfur atoms 3 and 4. Sigma connectivity is unchanged at this stage.
2. **S–S homolysis:** using that excitation, the S3–S4 single bond is broken. One unpaired electron appears on S3 and one on S4, both remain neutral, and the molecule divides into two radical-containing chain fragments.

The engine confirmed the endpoint:
- the requested S–S bond cleavage matches the loss of bond [3,4];
- a sulfur-centered radical chain end attached to carbon is present at atoms [2,3], namely $`\ce{-CH2-S^.}`$;
- the second fragment is the neutral thiyl radical at S4.

There were **2 accepted steps, 0 expansions, 0 supplements, 0 withdrawals and 0 rejected step checks**. The path was confirmed, not withdrawn.

No oxygen participates in this elementary sequence. The result depends on the usual assumption that the UV source supplies photon energy absorbed by the disulfide chromophore; the actual wavelength, extinction coefficient, excited-state lifetime and quantum yield were not calculated or verified by the engine. Radical-pair spin coupling is recorded as unassigned, so the subsequent singlet/triplet fate or cage recombination is not established here.

<details>
<summary>Starting pool, declared endpoint and event ledger</summary>

### Starting pool

Submitted SMILES · `[*:1]CCSS[*:2]`

Mapped structures in the initial material pool

`*[CH2:1][CH2:2][S:3][S:4]*`

### Modelling assumptions

The polymer is treated as a regular linear aliphatic polydisulfide whose backbone is the repeating –CH2CH2–S–S– sequence; unspecified end groups and molecular weight are ignored.

UV absorption is taken to excite the disulfide chromophore and produce homolytic S–S scission without oxygen or another reagent.

Each sulfur-centered chain end is represented as a neutral thiyl radical, R–S•, after S–S homolysis.

### Declared endpoint

- cleaved · `[S:1]-[S:2]`
- chain · `C-[S&D1&v1&H0&+0]`

### Event ledger

1. **hν · Absorption · n→σ*** · ground → S* · 3, 4
2. **Homolysis ↔ recombination** · Excitation from step 1 · Break S3–S4 · S3 unpaired e⁻ 0→1 · S4 unpaired e⁻ 0→1

</details>
