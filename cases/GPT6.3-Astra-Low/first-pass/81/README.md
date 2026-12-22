# 81 · Hydroxyl radical scission of PET in air

[All cases](../README.md)  ·  [Operation record](record.json)  ·  [← 80](../80/README.md)  ·  [82 →](../82/README.md)

**Answered** · declared target matched · 11 requests

## Original question

Poly(ethylene terephthalate) (PET), repeating unit –O–CH2CH2–O–C(=O)–C6H4–C(=O)–, is exposed to hydroxyl radicals (HO•) in air. The hydroxyl radicals are in unlimited supply. Propose a plausible elementary pathway, initiated by HO•, that leads to oxidative chain scission and forms a carboxylic acid chain end on the PET fragments.

## Retained pathway

![Retained events in sequence](path.svg)

Brackets with ‡ show proposed bond changes. Electronic labels describe the proposed states.

## First answer

A plausible pathway is **hydroxyl-radical-induced oxidation of the ethylene glycol segment, followed by fragmentation of an α-hydroxy ester intermediate**. This produces a carboxylic acid chain end and an aldehyde chain end.

Let $`P`$ and $`P'`$ represent the remaining PET chains, and let $`\mathrm{Ar}=p\text{-}\mathrm{C_6H_4}`$.

## Step 1 — Hydrogen abstraction (initiation)

A hydroxyl radical abstracts a hydrogen atom from a methylene group adjacent to an ester oxygen.

$$
\begin{aligned}
&\mathrm{P{-}O{-}CH_2{-}CH_2{-}O{-}C(=O){-}Ar{-}P'}
+\mathrm{HO^\bullet}\\
&\quad\longrightarrow
\mathrm{P{-}O{-}CH_2{-}CH^\bullet{-}O{-}C(=O){-}Ar{-}P'}
+\mathrm{H_2O}
\end{aligned}
$$

This generates a carbon-centered polymer radical, stabilized to some extent by the adjacent oxygen atom.

## Step 2 — Hydroxyl radical recombination

Given the unlimited supply of hydroxyl radicals, a second $`\mathrm{HO^\bullet}`$ can recombine with the carbon-centered radical.

$$
\begin{aligned}
&\mathrm{P{-}O{-}CH_2{-}CH^\bullet{-}O{-}C(=O){-}Ar{-}P'}
+\mathrm{HO^\bullet}\\
&\quad\longrightarrow
\mathrm{P{-}O{-}CH_2{-}CH(OH){-}O{-}C(=O){-}Ar{-}P'}
\end{aligned}
$$

The resulting intermediate is an **α-hydroxy ester (hemiacetal ester)**, susceptible to fragmentation.

## Step 3 — Water-assisted oxidative chain scission

The water molecule generated in Step 1 can act as a proton shuttle, facilitating fragmentation through a six-center concerted proton-transfer arrangement.

$$
\begin{aligned}
&\mathrm{P{-}O{-}CH_2{-}CH(OH){-}O{-}C(=O){-}Ar{-}P'}\\
&\quad\xrightarrow{\mathrm{H_2O}}
\underbrace{\mathrm{P{-}O{-}CH_2{-}CHO}}_{\text{Aldehyde chain end}}
+
\underbrace{\mathrm{HO{-}C(=O){-}Ar{-}P'}}_{\text{Carboxylic acid chain end}}
\end{aligned}
$$

The following changes occur simultaneously:

- The hydroxyl-bearing carbon forms a carbonyl group.
- The backbone alkyl–oxygen bond breaks.
- The departing ester oxygen accepts a proton from water.
- Water accepts the proton from the hydroxyl group and is regenerated.

**This is the chain-scission step.**

## Overall reaction

$$
\boxed{
\begin{aligned}
&\mathrm{P{-}O{-}CH_2{-}CH_2{-}O{-}C(=O){-}Ar{-}P'}
+2\mathrm{HO^\bullet}\\
&\quad\longrightarrow
\mathrm{P{-}O{-}CH_2{-}CHO}\\
&\qquad+\mathrm{HOOC{-}Ar{-}P'}+\mathrm{H_2O}
\end{aligned}
}
$$

| Result | Outcome |
|---|---|
| Hydroxyl radicals consumed | 2 |
| Backbone bonds cleaved | 1 |
| Carboxylic acid chain ends formed | 1 |
| Aldehyde chain ends formed | 1 |
| Net water molecules produced | 1 |

### Role of atmospheric oxygen

In air, molecular oxygen can compete with the second hydroxyl radical for capture of the carbon-centered radical, leading to peroxyl radical chemistry. The proposed pathway exploits the stipulated unlimited hydroxyl radical supply and does not require molecular oxygen consumption. It is a plausible branch, rather than a claim that it is kinetically dominant in air.

**Verification:** All three elementary steps were structurally verified for atom balance, electron bookkeeping, backbone cleavage and formation of a polymer-bound carboxylic acid group. The activation barriers, radical-pair spin compatibility and relative reaction rates remain unverified.

<details>
<summary>Starting pool, declared endpoint and event ledger</summary>

### Starting pool

Submitted SMILES · `*OCCOC(=O)c1ccc(C(=O)*)cc1.[OH].O=O`

Mapped structures in the initial material pool

`*[O:1][CH2:2][CH2:3][O:4][C:5](=[O:6])[c:7]1[cH:8][cH:9][c:10]([C:11](*)=[O:12])[cH:13][cH:14]1`

`[O:15][H:18]`

`[O:16]=[O:17]` · X3Sigma_g-

### Modelling assumptions

Air supplies molecular oxygen; no bulk water is assumed.

Scission can occur at any PET backbone linkage.

### Declared endpoint

- cleaved · `[O:1]-[CH2:2]-[CH2:3]-[O:4]-[C:5](=O)-[c:6]1ccc([C:7](=O)-[O:8])cc1`
- chain · `[#6]-[CX3](=[O])-[OH1+0]`

### Event ledger

1. **Radical 3-centre relay** · Form O15–H33 · C3 implicit H 2→1 · C3 unpaired e⁻ 0→1 · O15 unpaired e⁻ 1→0
2. **Homolysis ↔ recombination** · Form C3–O34 · C3 unpaired e⁻ 1→0 · O34 unpaired e⁻ 1→0
3. **6-centre cyclic concerted** · Break C3–O4 · C3–O34 1→2 · Form O4–H33 · Break O15–H33 · Form O15–H35 · Break O34–H35

</details>
