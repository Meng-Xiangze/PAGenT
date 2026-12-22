# 58 · Methyl methacrylate release from irradiated PMMA

[All cases](../README.md)  ·  [Operation record](record.json)  ·  [← 57](../57/README.md)  ·  [59 →](../59/README.md)

**Answered** · declared target matched · 13 requests

## Original question

Consider poly(methyl methacrylate) (PMMA) irradiated in the absence of oxygen. Propose a plausible sequence of elementary reactions that releases a free, neutral methyl methacrylate (MMA) molecule.

## Retained pathway

![Retained events in sequence](path.svg)

Brackets with ‡ show proposed bond changes. Electronic labels describe the proposed states.

## First answer

A plausible mechanism is **photochemical initiation followed by backbone β-scission and radical depolymerization (unzipping)**. In the absence of oxygen, the carbon-centered radicals can undergo fragmentation without being trapped by molecular oxygen.

The PMMA repeating unit is

$$
\left[-\mathrm{CH_2-C(CH_3)(COOCH_3)-}\right]_n
$$

For simplicity, let $`X=\mathrm{COOCH_3}`$, and let $`P`$ and $`Q`$ denote the remaining polymer segments.

### Step 1. Photoexcitation of the ester carbonyl

Assuming irradiation at a suitable UV wavelength, an ester carbonyl absorbs a photon and undergoes an $`n\rightarrow\pi^*`$ transition.

$$
\mathrm{PMMA}\xrightarrow{h\nu}\mathrm{PMMA}^{*}
$$

This produces an electronically excited polymer without initially breaking a σ bond.

### Step 2. Photochemical α-cleavage (radical initiation)

The excited ester undergoes a Norrish type I-like cleavage of the bond connecting its carbonyl carbon to the polymer backbone.

$$
\begin{aligned}
&\mathrm{P-CH_2-C(CH_3)(COOCH_3)-Q}^{*}\\
&\quad\longrightarrow
\mathrm{P-CH_2-C^{\bullet}(CH_3)-Q}
+\mathrm{{}^{\bullet}C(=O)OCH_3}
\end{aligned}
$$

This produces:

- A tertiary carbon-centered macroradical.
- A methoxycarbonyl radical.

### Step 3. Backbone β-scission

The macroradical undergoes β-scission, forming a carbon–carbon double bond and generating a new chain-end radical on the neighboring intact repeat unit.

$$
\begin{aligned}
&\mathrm{P-CH_2-C(CH_3)(X)-CH_2-C^{\bullet}(CH_3)-Q}\\
&\quad\longrightarrow
\mathrm{P-CH_2-C^{\bullet}(CH_3)(X)}
+\mathrm{CH_2=C(CH_3)-Q}
\end{aligned}
$$

The newly formed chain-end radical is stabilized by the adjacent ester carbonyl and is suitable for depolymerization.

### Step 4. Radical unzipping — release of MMA

The chain-end radical undergoes another β-scission, corresponding to the reverse of radical polymerization propagation.

$$
\begin{aligned}
&\mathrm{P-CH_2-C(CH_3)(X)-CH_2-C^{\bullet}(CH_3)(X)}\\
&\quad\longrightarrow
\mathrm{P-CH_2-C^{\bullet}(CH_3)(X)}
+\boxed{\mathrm{CH_2=C(CH_3)COOCH_3}}
\end{aligned}
$$

The boxed product is **free, neutral methyl methacrylate (MMA)**.

The radical remains on the shortened polymer chain, allowing further unzipping:

$$
\mathrm{PMMA}_n^{\bullet}
\longrightarrow
\mathrm{PMMA}_{n-1}^{\bullet}+\mathrm{MMA}
$$

### Mechanism verification

The four-step pathway was structurally verified, including the release of one independent MMA molecule.

| Property | Verified result |
|---|---|
| Molecular formula | $`\mathrm{C_5H_8O_2}`$ |
| Product SMILES | `C=C(C)C(=O)OC` |
| Formal charge | 0 |
| Unpaired electrons on MMA | 0 |
| Attachment to polymer | None |
| Oxygen consumption | None |
| Photons recorded | 1 |

The key event is **the final radical β-scission**, which simultaneously breaks an inter-unit C–C bond and restores the vinyl double bond of MMA. No hydrogen donation or radical termination is required to produce the neutral monomer.

This is a chemically plausible, atom- and electron-balanced pathway. Its actual efficiency depends on the irradiation wavelength, temperature, excited-state dynamics, and competition with radical recombination and other degradation reactions; those kinetics have not been established here.

<details>
<summary>Starting pool, declared endpoint and event ledger</summary>

### Starting pool

Submitted SMILES · `*CC(C)(C(=O)OC)*`

Mapped structures in the initial material pool

`*[CH2:1][C:2](*)([CH3:3])[C:4](=[O:5])[O:6][CH3:7]`

### Modelling assumptions

Head-to-tail PMMA with unspecified tacticity.

Irradiation is energetic enough to induce chain scission.

### Declared endpoint

- free · `C=C(C)C(=O)OC`

### Event ledger

1. **hν · Absorption · n→π*** · ground → S* · 5, 4
2. **Radical 3-centre relay** · Excitation from step 1 · Break C2–C4 · C4–O5 1→2 · C2 unpaired e⁻ 0→1 · O5 unpaired e⁻ 1→0
3. **Radical 3-centre relay** · C1–C2 1→2 · Break C1–C12 · C2 unpaired e⁻ 1→0 · C12 unpaired e⁻ 0→1
4. **Radical 3-centre relay** · C12–C14 1→2 · Break C14–C19 · C12 unpaired e⁻ 1→0 · C19 unpaired e⁻ 0→1

</details>
