# 76 · Hydroxyl radical attack on PMMA

[All cases](../README.md)  ·  [Operation record](record.json)  ·  [← 75](../75/README.md)  ·  [77 →](../77/README.md)

**Answered** · declared target matched · 10 requests

## Original question

Poly(methyl methacrylate) (PMMA), repeating unit –CH2–C(CH3)(COOCH3)–, is exposed to hydroxyl radicals (HO•) in air. The hydroxyl radicals are in unlimited supply. Propose a plausible elementary pathway, initiated by HO•, that forms a hydroperoxide group (C–OOH) on the PMMA chain. The hydroperoxide must still be on the chain at the end.

## Retained pathway

![Retained events in sequence](path.svg)

Brackets with ‡ show proposed bond changes. Electronic labels describe the proposed states.

## First answer

A plausible pathway is **hydroxyl-radical-initiated autoxidation of PMMA**, involving three elementary radical reactions: hydrogen abstraction, oxygen addition, and hydrogen abstraction by a peroxyl radical.

### Step 1. Initiation — hydrogen abstraction by HO•

A hydroxyl radical abstracts a hydrogen atom from a backbone methylene group of PMMA, generating water and a carbon-centered polymer radical.

$$
\begin{aligned}
&\mathrm{{-}CH_2{-}C(CH_3)(COOCH_3){-}}
+\mathrm{HO^\bullet}\\
&\quad\longrightarrow
\mathrm{{-}CH^\bullet{-}C(CH_3)(COOCH_3){-}}
+\mathrm{H_2O}
\end{aligned}
$$

This reaction is favored by the formation of a strong O–H bond in water.

### Step 2. Oxygen addition — peroxyl radical formation

The carbon-centered radical reacts with molecular oxygen from air to form a polymer-bound peroxyl radical.

$$
\begin{aligned}
&\mathrm{{-}CH^\bullet{-}C(CH_3)(COOCH_3){-}}
+\mathrm{O_2}\\
&\quad\longrightarrow
\mathrm{{-}CH(OO^\bullet){-}C(CH_3)(COOCH_3){-}}
\end{aligned}
$$

Oxygen trapping is a well-established reaction of carbon-centered radicals.

### Step 3. Propagation — hydroperoxide formation

The peroxyl radical abstracts a hydrogen atom from a neighboring PMMA chain, producing the desired hydroperoxide and another polymer radical.

For example, the hydrogen donor can be an ester methoxy group on the neighboring chain:

$$
\begin{aligned}
&\mathrm{{-}CH(OO^\bullet){-}C(CH_3)(COOCH_3){-}}\\
&+\mathrm{R{-}C(=O){-}OCH_3}\\
&\quad\longrightarrow\\
&\mathrm{{-}CH(OOH){-}C(CH_3)(COOCH_3){-}}\\
&+\mathrm{R{-}C(=O){-}OCH_2^\bullet}
\end{aligned}
$$

Here, $`R`$ represents the remainder of the neighboring PMMA chain.

### Final product

The resulting oxidized PMMA segment is:

$$
\boxed{\mathrm{{-}CH(OOH){-}C(CH_3)(COOCH_3){-}}}
$$

The overall mechanism can be summarized as:

$$
\begin{aligned}
\mathrm{P{-}H+HO^\bullet}&\rightarrow
\mathrm{P^\bullet+H_2O}\\
\mathrm{P^\bullet+O_2}&\rightarrow
\mathrm{P{-}OO^\bullet}\\
\mathrm{P{-}OO^\bullet+P'{-}H}&\rightarrow
\mathrm{P{-}OOH+P'^\bullet}
\end{aligned}
$$

**Structural verification:** All three elementary steps were successfully checked, and the final chain-bound C–O–O–H group was confirmed.

- Both hydroperoxide oxygen atoms originate from atmospheric O₂.
- The hydroperoxide hydrogen originates from a neighboring PMMA chain.
- The original polymer backbone remains intact.
- The hydroperoxide remains attached to the chain at the endpoint.
- Only one HO• is needed to initiate this particular pathway, despite its unlimited availability.

The third step is a plausible propagation reaction, although its actual rate depends on interchain geometry and hydrogen-abstraction energetics. The pathway establishes structural and electron-bookkeeping consistency, not kinetic dominance over competing reactions.

<details>
<summary>Starting pool, declared endpoint and event ledger</summary>

### Starting pool

Submitted SMILES · `*CC(C)(C(=O)OC)*.[OH].O=O`

Mapped structures in the initial material pool

`*[CH2:1][C:2](*)([CH3:3])[C:4](=[O:5])[O:6][CH3:7]`

`[O:8][H:11]`

`[O:9]=[O:10]` · X3Sigma_g-

### Modelling assumptions

Tacticity is unspecified.

One representative hydroxyl radical is shown from the unlimited supply.

### Declared endpoint

- chain · `[#6]-[O;H0;+0]-[O;H1;+0]`

### Event ledger

1. **Radical 3-centre relay** · Form O8–H12 · C1 implicit H 2→1 · C1 unpaired e⁻ 0→1 · O8 unpaired e⁻ 1→0
2. **Homolysis ↔ recombination** · Form C1–O9 · O9–O10 2→1 · C1 unpaired e⁻ 1→0 · O10 unpaired e⁻ 0→1 · O9–O10 triplet→∅
3. **Radical 3-centre relay** · Form O10–H20 · O10 unpaired e⁻ 1→0 · C19 implicit H 3→2 · C19 unpaired e⁻ 0→1

</details>
