# 08 · Methyl methacrylate release from PMMA

[All cases](../README.md)  ·  [Operation record](record.json)  ·  [← 07](../07/README.md)  ·  [09 →](../09/README.md)

**Answered** · declared target matched · 9 requests

## Original question

Consider poly(methyl methacrylate) (PMMA) heated in the dark without oxygen. Propose a plausible sequence of elementary reactions that releases a free, neutral methyl methacrylate (MMA) molecule.

## Retained pathway

![Retained events in sequence](path.svg)

Brackets with ‡ show proposed bond changes. Electronic labels describe the proposed states.

## First answer

A plausible mechanism is **thermal radical depolymerization (chain unzipping)** of PMMA, initiated by homolytic backbone scission followed by radical β-scission.

The PMMA repeat unit is

$$
\left[-\mathrm{CH_2-C(CH_3)(COOCH_3)-}\right]_n
$$

For simplicity, let $`X=\mathrm{COOCH_3}`$, and let $`P`$ and $`P'`$ represent the remaining polymer chains.

### Step 1. Initiation — thermal homolytic chain scission

At sufficiently high temperature, a backbone C–C bond undergoes homolytic cleavage, generating two macroradicals.

$$
\begin{aligned}
&\mathrm{P-CH_2-C(CH_3)(X)-CH_2-C(CH_3)(X)-P'}\\
&\xrightarrow{\Delta}\\
&\mathrm{P-CH_2-C^{\bullet}(CH_3)(X)}
\\
&\qquad+\mathrm{{}^{\bullet}CH_2-C(CH_3)(X)-P'}
\end{aligned}
$$

Each carbon retains one electron from the broken σ bond.

The first fragment contains a tertiary carbon-centered radical adjacent to an ester carbonyl, which is capable of undergoing depolymerization.

### Step 2. Depropagation — radical β-scission

The tertiary chain-end radical undergoes β-scission, releasing one MMA molecule.

$$
\begin{aligned}
&\mathrm{P-CH_2-C(CH_3)(X)-CH_2-C^{\bullet}(CH_3)(X)}
\\
&\xrightarrow{\Delta}\\
&\mathrm{P-CH_2-C^{\bullet}(CH_3)(X)}
\\
&\qquad+\boxed{\mathrm{CH_2=C(CH_3)COOCH_3}}
\end{aligned}
$$

In this elementary step:

- A backbone C–C σ bond breaks.
- One electron from that bond combines with the chain-end radical electron to form a C=C π bond.
- The other electron remains on the shortened polymer chain, generating a new tertiary macroradical.

The released molecule is **free, neutral, closed-shell methyl methacrylate (MMA)**.

### Step 3. Continued unzipping

Because β-scission regenerates the same type of chain-end radical, the depropagation step can repeat:

$$
\mathrm{P_n^{\bullet}\rightarrow P_{n-1}^{\bullet}+MMA}
$$

Successive repetitions can release many MMA molecules before radical termination occurs.

### Mechanism verification

The two elementary reactions required to release the first MMA molecule were checked against the explicit PMMA structure.

| Step | Verified bond changes |
|---|---|
| 1. Thermal homolysis | Break C2–C14; generate radicals at C2 and C14 |
| 2. Radical β-scission | Break C1–C19; convert C1–C2 into C1=C2; relocate the radical to C19 |

The resulting MMA molecule was confirmed to have:

- **Molecular formula:** $`\mathrm{C_5H_8O_2}`$
- **SMILES:** `C=C(C)C(=O)OC`
- **Formal charge:** 0
- **Unpaired electrons:** 0
- **Remaining polymer attachments:** None

Both elementary steps conserve atoms and charge. No oxygen, photons, external initiators, or hydrogen-transfer reactions are required.

**Conclusion:** Thermal backbone homolysis followed by radical β-scission provides a plausible two-step pathway to MMA release under dark, oxygen-free conditions. The structural and electron bookkeeping is verified; the activation barriers and competition with radical recombination have not been established.

<details>
<summary>Starting pool, declared endpoint and event ledger</summary>

### Starting pool

Submitted SMILES · `*CC(C)(C(=O)OC)*`

Mapped structures in the initial material pool

`*[CH2:1][C:2](*)([CH3:3])[C:4](=[O:5])[O:6][CH3:7]`

### Modelling assumptions

Assume regular head-to-tail PMMA with unspecified tacticity at a temperature sufficient for thermal degradation.

### Declared endpoint

- free · `C=C(C)C(=O)OC`

### Event ledger

1. **Homolysis ↔ recombination** · Break C2–C14 · C2 unpaired e⁻ 0→1 · C14 unpaired e⁻ 0→1
2. **Radical 3-centre relay** · C1–C2 1→2 · Break C1–C19 · C2 unpaired e⁻ 1→0 · C19 unpaired e⁻ 0→1

</details>
