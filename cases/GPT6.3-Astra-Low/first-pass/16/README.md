# 16 · PEO pyrolysis to an aldehyde end

[All cases](../README.md)  ·  [Operation record](record.json)  ·  [← 15](../15/README.md)  ·  [17 →](../17/README.md)

**Answered** · declared target matched · 8 requests

## Original question

Poly(ethylene oxide) (PEO), repeating unit –CH2CH2–O–, undergoes inert thermal pyrolysis under nitrogen, with no O2 and no irradiation. Propose a plausible elementary pathway that leads to chain scission and forms an aldehyde chain end on the PEO fragments.

## Retained pathway

![Retained events in sequence](path.svg)

Brackets with ‡ show proposed bond changes. Electronic labels describe the proposed states.

## First answer

A plausible pathway is **thermal C–O bond homolysis followed by radical disproportionation**, producing an aldehyde-terminated PEO fragment without requiring molecular oxygen.

Let $`P`$ and $`P'`$ represent the remaining portions of the PEO chain.

### Step 1. Thermal initiation — homolytic chain scission

At sufficiently high temperature, an ether C–O bond undergoes homolytic cleavage:

$$
\mathrm{P{-}CH_2{-}CH_2{-}O{-}CH_2{-}CH_2{-}O{-}P'}
$$

$$
\xrightarrow{\Delta}
\mathrm{P{-}CH_2{-}CH_2{-}O^{\bullet}}
+
\mathrm{{}^{\bullet}CH_2{-}CH_2{-}O{-}P'}
$$

This generates two macroradicals:

- An **alkoxy radical** ($`\mathrm{-CH_2O^{\bullet}}`$).
- A **carbon-centred radical** ($`\mathrm{{}^{\bullet}CH_2-}`$).

The polymer backbone is now severed.

### Step 2. Radical disproportionation — aldehyde formation

The carbon-centred radical abstracts a hydrogen atom from the carbon directly bonded to the alkoxy radical oxygen. Concurrently, the C–O bond becomes a carbonyl double bond.

$$
\begin{aligned}
&\mathrm{P{-}CH_2{-}CH_2{-}O^{\bullet}}\\
&\quad+\mathrm{{}^{\bullet}CH_2{-}CH_2{-}O{-}P'}\\
&\longrightarrow
\mathrm{P{-}CH_2{-}CHO}\\
&\quad+\mathrm{CH_3{-}CH_2{-}O{-}P'}
\end{aligned}
$$

This disproportionation terminates both radicals and produces:

- An **aldehyde-terminated PEO fragment** ($`\mathrm{-CH_2{-}CHO}`$).
- An ethyl ether-terminated PEO fragment ($`\mathrm{-O{-}CH_2{-}CH_3}`$).

### Overall reaction

$$
\boxed{
\begin{aligned}
&\mathrm{P{-}CH_2CH_2{-}O{-}CH_2CH_2{-}O{-}P'}\\
&\xrightarrow{\Delta,\;\mathrm{N_2}}
\mathrm{P{-}CH_2{-}CHO}
+\mathrm{CH_3CH_2{-}O{-}P'}
\end{aligned}
}
$$

### Mechanistic justification

- **No external oxygen is required:** the aldehyde oxygen originates from the original PEO ether linkage.
- **No irradiation is required:** thermal energy initiates homolysis.
- **Carbonyl formation** provides a thermodynamic driving force for disproportionation.
- **Atom and charge balance are conserved**, and both final fragments are closed-shell species.

The two-step pathway has been structurally verified for backbone scission and formation of a polymer-bound aldehyde chain end. Its kinetic dominance remains unestablished; radical recombination, hydrogen abstraction and competing alkoxy-radical fragmentation are also possible during PEO pyrolysis.

<details>
<summary>Starting pool, declared endpoint and event ledger</summary>

### Starting pool

Submitted SMILES · `*CCO*`

Mapped structures in the initial material pool

`*[CH2:1][CH2:2][O:3]*`

### Modelling assumptions

Nitrogen acts as an inert atmosphere, not a reactant.

### Declared endpoint

- cleaved · `[C:1]-[C,O:2]`
- chain · `C-[CH1;+0]=[O;+0]`

### Event ledger

1. **Homolysis ↔ recombination** · Break O3–C5 · O3 unpaired e⁻ 0→1 · C5 unpaired e⁻ 0→1
2. **Radical 3-centre relay** · C2–O3 1→2 · Form C5–H7 · C2 implicit H 2→1 · O3 unpaired e⁻ 1→0 · C5 unpaired e⁻ 1→0

</details>
