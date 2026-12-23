# 94 · Backbone scission of aqueous poly(ethylene oxide)

[All cases](../README.md)  ·  [Operation record](record.json)  ·  [← 93](../93/README.md)  ·  [95 →](../95/README.md)

**Answered** · declared target matched · 26 requests

## Original question

A dilute, aerated aqueous solution of poly(ethylene oxide) is exposed to a short pulse of X-rays. Most energy is deposited in the solvent. Propose a plausible pathway to polymer backbone scission. Account for the transient hydrated electron observed during the pulse.

## Retained pathway

![Retained events in sequence](path.svg)

Brackets with ‡ show proposed bond changes. Electronic labels describe the proposed states.

## First answer

The most plausible starting point is **indirect radiation-induced oxidative degradation of poly(ethylene oxide) (PEO)**. Because the solution is dilute, most X-ray energy is absorbed by water rather than by the polymer itself.

The resulting water-radiolysis products initiate polymer oxidation and ultimately backbone scission.

## 1. Radiolysis of water

X-rays ionize water, producing a water radical cation and an electron:

$$
\mathrm{H_2O \xrightarrow{X-rays} H_2O^{\bullet+}+e^-}
$$

The radical cation rapidly transfers a proton to another water molecule:

$$
\mathrm{H_2O^{\bullet+}+H_2O
\rightarrow {}^\bullet OH+H_3O^+}
$$

Meanwhile, the ejected electron loses kinetic energy and becomes solvated:

$$
\mathrm{e^-\xrightarrow{thermalization,\ hydration}e^-_{aq}}
$$

This accounts for the **transient hydrated electron** observed during the radiation pulse.

In aerated solution, dissolved oxygen rapidly scavenges the hydrated electron:

$$
\boxed{\mathrm{e^-_{aq}+O_2\rightarrow O_2^{\bullet-}}}
$$

Thus, its transient appearance and subsequent disappearance are consistent with water radiolysis followed by oxygen scavenging.

## 2. Hydrogen abstraction from PEO

The hydroxyl radical is a powerful oxidant and abstracts a hydrogen atom from a methylene group adjacent to an ether oxygen.

Let $`P`$ and $`P'`$ represent the remaining polymer chains.

$$
\begin{aligned}
&\mathrm{P{-}O{-}CH_2{-}CH_2{-}O{-}P'
+{}^\bullet OH}\\
&\quad\rightarrow
\mathrm{P{-}O{-}\dot CH{-}CH_2{-}O{-}P'+H_2O}
\end{aligned}
$$

This generates a carbon-centred macroradical stabilized by the adjacent ether oxygen.

## 3. Oxygen addition

Dissolved oxygen traps the carbon-centred radical, producing a polymer peroxyl radical:

$$
\begin{aligned}
&\mathrm{P{-}O{-}\dot CH{-}CH_2{-}O{-}P'+O_2}\\
&\quad\rightarrow
\mathrm{P{-}O{-}CH(OO^\bullet){-}CH_2{-}O{-}P'}
\end{aligned}
$$

This is an important consequence of conducting the irradiation under aerated conditions.

## 4. Hydroperoxide formation

One possible pathway involves reduction of the polymer peroxyl radical by the superoxide generated earlier.

Using $`\mathrm{ROO^\bullet}`$ to denote the polymer peroxyl radical:

$$
\mathrm{ROO^\bullet+O_2^{\bullet-}
\rightarrow ROO^-+O_2}
$$

Followed by protonation:

$$
\mathrm{ROO^-+H_3O^+\rightarrow ROOH+H_2O}
$$

The resulting polymer hydroperoxide is:

$$
\mathrm{P{-}O{-}CH(OOH){-}CH_2{-}O{-}P'}
$$

This branch connects the hydrated electron chemistry to oxidative polymer degradation.

## 5. Hydroperoxide decomposition

Homolytic cleavage of the relatively weak peroxide bond produces an alkoxyl radical:

$$
\begin{aligned}
&\mathrm{P{-}O{-}CH(OOH){-}CH_2{-}O{-}P'}\\
&\quad\rightarrow
\mathrm{P{-}O{-}CH(O^\bullet){-}CH_2{-}O{-}P'}
+\mathrm{{}^\bullet OH}
\end{aligned}
$$

This decomposition may occur after the radiation pulse; rapid thermal decomposition during the pulse is not assumed.

## 6. Backbone scission by β-scission

The alkoxyl radical undergoes β-scission, forming a carbonyl group while breaking the adjacent backbone C–C bond:

$$
\boxed{
\begin{aligned}
&\mathrm{P{-}O{-}CH(O^\bullet){-}CH_2{-}O{-}P'}\\
&\quad\longrightarrow
\mathrm{P{-}O{-}C(=O)H}\\
&\qquad+\mathrm{{}^\bullet CH_2{-}O{-}P'}
\end{aligned}
}
$$

The products are:

- A polymer fragment bearing a **formate ester end group**.
- A second polymer fragment bearing a **carbon-centred radical end group**, which can undergo further oxidation.

The original polymer chain has now been divided into two shorter chains, decreasing its molecular weight.

## Overall mechanism

$$
\boxed{
\begin{array}{c}
\text{X-ray irradiation}\\
\downarrow\\
\text{Water radiolysis}\\
\downarrow\\
{}^\bullet\mathrm{OH}+e^-_{aq}\\
\downarrow\\
\text{PEO hydrogen abstraction and oxygen trapping}\\
\downarrow\\
\text{Polymer peroxyl radical}\\
\downarrow\\
\text{Polymer hydroperoxide}\\
\downarrow\\
\text{Polymer alkoxyl radical}\\
\downarrow\ \beta\text{-scission}\\
\text{Two shorter polymer chains}
\end{array}
}
$$

**Mechanistic verification:** The nine-step pathway was checked for atom balance, charge balance, electron bookkeeping and actual backbone cleavage. The C–C bond between polymer atoms C2 and C3 was successfully broken, and the electron released by water ionization was consumed by oxygen capture.

The pathway is structurally consistent, although the relative importance of superoxide-mediated peroxyl reduction, hydroperoxide decomposition kinetics and radical spin branching remains unquantified. The hydrated electron is a primary product of solvent radiolysis; direct electron-induced cleavage of PEO is not required to explain the observation.

<details>
<summary>Starting pool, declared endpoint and event ledger</summary>

### Starting pool

Submitted SMILES · `*OCC*.O.O.O=O`

Mapped structures in the initial material pool

`*[O:1][CH2:2][CH2:3]*`

`[O:4]([H:8])[H:9]`

`[O:5]([H:10])[H:11]`

`[O:6]=[O:7]` · X3Sigma_g-

### Modelling assumptions

Two explicit water molecules represent the solvent; dissolved oxygen is available from air.

### Declared endpoint

- cleaved · `[O:1]-[CH2:2]-[CH2:3]-[O:4]`

### Event ledger

1. **Ionization · e⁻ out** · O4 charge 0→1 · O4 unpaired e⁻ 0→1
2. **Closed-shell 3-centre relay** · Break O4–H8 · Form O5–H8 · O4 charge 1→0 · O5 charge 0→1
3. **Electron capture · e⁻ in** · Electron from step 1 · O6–O7 2→1 · O6 charge 0→-1 · O7 unpaired e⁻ 0→1 · O6–O7 triplet→∅
4. **Radical 3-centre relay** · Form O4–H15 · C2 implicit H 2→1 · C2 unpaired e⁻ 0→1 · O4 unpaired e⁻ 1→0
5. **Homolysis ↔ recombination** · Form C2–O16 · O16–O17 2→1 · C2 unpaired e⁻ 1→0 · O17 unpaired e⁻ 0→1 · O16–O17 triplet→∅
6. **Single-electron transfer** · O6–O7 1→2 · O6 charge -1→0 · O7 unpaired e⁻ 1→0 · O17 charge 0→-1 · O17 unpaired e⁻ 1→0
7. **Closed-shell 3-centre relay** · Break O5–H8 · Form H8–O17 · O5 charge 1→0 · O17 charge -1→0
8. **Homolysis ↔ recombination** · Break O16–O17 · O16 unpaired e⁻ 0→1 · O17 unpaired e⁻ 0→1
9. **Radical 3-centre relay** · Break C2–C3 · C2–O16 1→2 · C3 unpaired e⁻ 0→1 · O16 unpaired e⁻ 1→0

</details>
