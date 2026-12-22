# 01 · PE pyrolysis to a backbone alkene

[All cases](../README.md)  ·  [Operation record](record.json)  ·  [02 →](../02/README.md)

**Answered** · declared target matched · 9 requests

## Original question

Consider polyethylene (PE) undergoing thermal degradation in the dark without oxygen. Propose a plausible sequence of elementary reactions that forms a carbon–carbon double bond on the polymer backbone.

## Retained pathway

![Retained events in sequence](path.svg)

Brackets with ‡ show proposed bond changes. Electronic labels describe the proposed states.

## First answer

A plausible mechanism is **thermal C–C bond homolysis followed by radical disproportionation**, producing a carbon–carbon double bond without requiring oxygen or light.

### Step 1: Initiation — thermal chain scission

At sufficiently high temperatures, a C–C bond in the polyethylene backbone undergoes homolytic cleavage, generating two carbon-centered macroradicals.

$$
\mathrm{
P{-}CH_2{-}CH_2{-}CH_2{-}CH_2{-}P'
\xrightarrow{\Delta}
P{-}CH_2{-}CH_2^{\bullet}
+
{}^{\bullet}CH_2{-}CH_2{-}P'
}
$$

Here, $`P`$ and $`P'`$ represent the remaining polyethylene chain segments.

### Step 2: Termination — radical disproportionation

One macroradical abstracts a hydrogen atom from the carbon adjacent to the radical center of the other macroradical. Simultaneously, a carbon–carbon π bond forms.

$$
\begin{aligned}
&\mathrm{P{-}CH_2{-}CH_2^{\bullet}
+{}^{\bullet}CH_2{-}CH_2{-}P'}\\
&\quad\longrightarrow
\mathrm{P{-}CH{=}CH_2
+CH_3{-}CH_2{-}P'}
\end{aligned}
$$

This produces:
- An **unsaturated polymer chain** with a terminal vinyl group ($`\mathrm{-CH{=}CH_2}`$).
- A saturated polymer chain with a methyl end group ($`\mathrm{-CH_3}`$).

### Overall result

$$
\boxed{
\mathrm{
P{-}(CH_2)_4{-}P'
\xrightarrow{\Delta}
P{-}CH{=}CH_2
+
CH_3{-}CH_2{-}P'
}}
$$

The two elementary steps have been verified for atom conservation, electron bookkeeping, and formation of the requested backbone C=C bond. No oxygen, photons, or additional reactants are required.

This is a plausible nonoxidative thermal degradation pathway, although its kinetic preference over competing reactions such as radical recombination and β-scission has not been established.

<details>
<summary>Starting pool, declared endpoint and event ledger</summary>

### Starting pool

Submitted SMILES · `*CC*`

Mapped structures in the initial material pool

`*[CH2:1][CH2:2]*`

### Modelling assumptions

Assume linear PE and a temperature high enough for thermal radical initiation.

### Declared endpoint

- chain · `[#6]-[CH]=[CH,CH2]`

### Event ledger

1. **Homolysis ↔ recombination** · Break C2–C3 · C2 unpaired e⁻ 0→1 · C3 unpaired e⁻ 0→1
2. **Radical 3-centre relay** · C1–C2 1→2 · Form C3–H7 · C1 implicit H 2→1 · C2 unpaired e⁻ 1→0 · C3 unpaired e⁻ 1→0

</details>
