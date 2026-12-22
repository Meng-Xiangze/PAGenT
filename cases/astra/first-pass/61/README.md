# 61 · Photolysis of a backbone disulfide

[All cases](../README.md)  ·  [Operation record](record.json)  ·  [← 60](../60/README.md)  ·  [62 →](../62/README.md)

**Answered** · declared target matched · 8 requests

## Original question

An aliphatic polydisulfide with the backbone repeat –CH2CH2–S–S– is irradiated with UV light under nitrogen, with no O2. Propose a plausible elementary pathway in which a backbone S–S bond is cleaved and forms sulfur-centered radical chain ends.

## Retained pathway

![Retained events in sequence](path.svg)

Brackets with ‡ show proposed bond changes. Electronic labels describe the proposed states.

## First answer

A plausible pathway is **direct photochemical homolysis of the backbone disulfide bond (S–S)**, producing two sulfur-centered macroradicals (thiyl radicals).

### Step 1. UV photoexcitation

The disulfide linkage absorbs a UV photon, promoting a sulfur lone-pair electron into the S–S antibonding orbital ($`n\rightarrow\sigma^*`$).

$$
\begin{aligned}
&\mathrm{\sim CH_2CH_2{-}S{-}S{-}CH_2CH_2\sim}\\
&\quad\xrightarrow{h\nu}
\mathrm{[\sim CH_2CH_2{-}S{-}S{-}CH_2CH_2\sim]^*}
\end{aligned}
$$

Population of the antibonding orbital weakens the S–S bond without initially changing molecular connectivity.

### Step 2. Homolytic S–S bond cleavage

The excited disulfide undergoes homolytic dissociation, leaving one unpaired electron on each sulfur atom.

$$
\begin{aligned}
&\mathrm{[\sim CH_2CH_2{-}S{-}S{-}CH_2CH_2\sim]^*}\\
&\quad\longrightarrow
\mathrm{\sim CH_2CH_2{-}S^{\bullet}}
+
\mathrm{{}^{\bullet}S{-}CH_2CH_2\sim}
\end{aligned}
$$

### Net reaction

$$
\boxed{
\mathrm{P{-}S{-}S{-}P'
\xrightarrow[\mathrm{N_2}]{h\nu}
P{-}S^{\bullet}+{}^{\bullet}S{-}P'}
}
$$

Here, $`P`$ and $`P'`$ represent the remaining polymer chain segments.

### Mechanistic consequences

- **Chain scission:** One backbone S–S bond is broken.
- **Radical formation:** Two electrically neutral, sulfur-centered radical chain ends are generated.
- **C–S bond retention:** Both adjacent carbon–sulfur bonds remain intact.
- **Oxygen-independent mechanism:** No oxygen, peroxyl radicals, or hydroperoxide intermediates are required.
- **Possible reversibility:** The two thiyl radicals may recombine, particularly if they remain within the same local polymer cage.

**Verification:** The two-step pathway was structurally confirmed with one photon absorption, one S–S bond cleavage, and two sulfur-centered radical products. Atom and charge balances are conserved. The precise excitation wavelength, excited-state dynamics, radical-pair spin coupling, and probability of permanent chain scission remain unverified.

<details>
<summary>Starting pool, declared endpoint and event ledger</summary>

### Starting pool

Submitted SMILES · `*CSSC*`

Mapped structures in the initial material pool

`*[CH2:1][S:2][S:3][CH2:4]*`

### Modelling assumptions

Nitrogen is an inert atmosphere.

### Declared endpoint

- cleaved · `[S:1]-[S:2]`
- chain · `[CH2]-[S+0;H0;X1]`
- chain · `[CH2]-[S+0;H0;X1]`

### Event ledger

1. **hν · Absorption · n→σ*** · ground → S* · 2, 3
2. **Homolysis ↔ recombination** · Excitation from step 1 · Break S2–S3 · S2 unpaired e⁻ 0→1 · S3 unpaired e⁻ 0→1

</details>
