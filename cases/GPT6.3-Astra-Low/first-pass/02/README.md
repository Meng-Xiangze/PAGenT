# 02 · PP pyrolysis to a backbone alkene

[All cases](../README.md)  ·  [Operation record](record.json)  ·  [← 01](../01/README.md)  ·  [03 →](../03/README.md)

**Answered** · declared target matched · 8 requests

## Original question

Consider polypropylene (PP) undergoing thermal degradation in the dark without oxygen. Propose a plausible sequence of elementary reactions that forms a carbon–carbon double bond on the polymer backbone.

## Retained pathway

![Retained events in sequence](path.svg)

Brackets with ‡ show proposed bond changes. Electronic labels describe the proposed states.

## First answer

A plausible mechanism is **thermal homolytic chain scission followed by radical disproportionation**. This pathway requires neither oxygen nor light.

The repeating unit of polypropylene (PP) is:

$$
\mathrm{[-CH_2-CH(CH_3)-]_n}
$$

Let $`P`$ and $`P'`$ represent the remaining polymer chains.

### Step 1. Thermal initiation — homolytic chain scission

At sufficiently high temperatures, a backbone C–C bond undergoes homolytic cleavage, producing two carbon-centered macroradicals.

$$
\begin{aligned}
&\mathrm{P-CH_2-CH(CH_3)-CH_2-CH(CH_3)-P'}\\
&\xrightarrow{\Delta}
\mathrm{P-CH_2^{\bullet}}
+
\mathrm{{}^{\bullet}CH(CH_3)-CH_2-CH(CH_3)-P'}
\end{aligned}
$$

Each carbon retains one electron from the broken C–C bond.

### Step 2. Radical termination — disproportionation

The primary macroradical abstracts a hydrogen atom from the backbone methylene group adjacent to the second radical center. Simultaneously, a π bond forms between the two adjacent backbone carbons.

$$
\begin{aligned}
&\mathrm{P-CH_2^{\bullet}}
+
\mathrm{{}^{\bullet}CH(CH_3)-CH_2-CH(CH_3)-P'}\\
&\longrightarrow
\mathrm{P-CH_3}
+
\mathrm{CH_3-CH{=}CH-CH(CH_3)-P'}
\end{aligned}
$$

Both radicals are consumed, producing one saturated and one unsaturated polymer fragment.

### Overall result

$$
\boxed{
\mathrm{
P-CH_2-CH(CH_3)-CH_2-CH(CH_3)-P'
\xrightarrow{\Delta}
P-CH_3
+
CH_3-CH{=}CH-CH(CH_3)-P'
}
}
$$

This mechanism produces:

- **A carbon–carbon double bond (C=C)** between two original polymer backbone carbons.
- A reduction in polymer molecular weight due to chain scission.
- No oxygen-containing functional groups.
- No requirement for photochemical excitation.

The two elementary steps have been structurally verified for atom conservation, electron bookkeeping, and formation of the requested backbone double bond. This is a plausible pathway, although its kinetic preference over competing reactions such as radical recombination and β-scission has not been established.

<details>
<summary>Starting pool, declared endpoint and event ledger</summary>

### Starting pool

Submitted SMILES · `*CC(C)*`

Mapped structures in the initial material pool

`*[CH2:1][CH:2](*)[CH3:3]`

### Modelling assumptions

Head-to-tail PP with unspecified tacticity.

An internal backbone alkene qualifies.

### Declared endpoint

- chain · `C-C=C-C`

### Event ledger

1. **Homolysis ↔ recombination** · Break C1–C2 · C1 unpaired e⁻ 0→1 · C2 unpaired e⁻ 0→1
2. **Radical 3-centre relay** · Form C1–H7 · C2–C6 1→2 · C1 unpaired e⁻ 1→0 · C2 unpaired e⁻ 1→0 · C6 implicit H 2→1

</details>
