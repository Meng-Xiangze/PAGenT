# 78 · Hydroxyl radical attack on PEO

[All cases](../README.md)  ·  [Operation record](record.json)  ·  [← 77](../77/README.md)  ·  [79 →](../79/README.md)

**Answered** · declared target matched · 10 requests

## Original question

Poly(ethylene oxide) (PEO), repeating unit –CH2CH2–O–, is exposed to hydroxyl radicals (HO•) in air. The hydroxyl radicals are in unlimited supply. Propose a plausible elementary pathway, initiated by HO•, that forms a backbone α-ether hydroperoxide (–CH(OOH)–O–) on the PEO chain. The hydroperoxide must still be on the polymer at the end.

## Retained pathway

![Retained events in sequence](path.svg)

Brackets with ‡ show proposed bond changes. Electronic labels describe the proposed states.

## First answer

A plausible pathway is **hydroxyl-radical-initiated autoxidation of PEO**, consisting of three elementary radical reactions: hydrogen abstraction, oxygen addition, and hydrogen abstraction by the resulting peroxyl radical.

## Step 1 — Initiation: hydrogen abstraction by HO•

The hydroxyl radical abstracts a hydrogen atom from a backbone methylene group adjacent to an ether oxygen.

$$
\mathrm{
{-}CH_2{-}CH_2{-}O{-} + HO^\bullet
\longrightarrow
{-}CH_2{-}CH^\bullet{-}O{-} + H_2O
}
$$

This produces a **carbon-centered α-ether radical**, stabilized by the adjacent ether oxygen.

## Step 2 — Oxygen addition: peroxyl radical formation

The carbon-centered radical reacts with molecular oxygen from air.

$$
\mathrm{
{-}CH_2{-}CH^\bullet{-}O{-} + O_2
\longrightarrow
{-}CH_2{-}CH(OO^\bullet){-}O{-}
}
$$

This forms a polymer-bound **peroxyl radical**. Both oxygen atoms of the eventual hydroperoxide originate from molecular oxygen.

## Step 3 — Propagation: hydroperoxide formation

The peroxyl radical abstracts a hydrogen atom from an α-ether methylene group on a neighboring PEO chain.

$$
\begin{aligned}
&\mathrm{{-}CH_2{-}CH(OO^\bullet){-}O{-}}\\
&\quad+\mathrm{{-}CH_2{-}CH_2{-}O{-}}\\
&\longrightarrow
\mathrm{{-}CH_2{-}CH(OOH){-}O{-}}\\
&\quad+\mathrm{{-}CH_2{-}CH^\bullet{-}O{-}}
\end{aligned}
$$

This produces the desired **backbone α-ether hydroperoxide** and generates another carbon-centered polymer radical capable of continuing the oxidation chain reaction.

## Overall mechanistic sequence

$$
\boxed{
\begin{aligned}
&\mathrm{{-}CH_2{-}CH_2{-}O{-}}\\
&\quad\downarrow\ \mathrm{HO^\bullet,\;-H_2O}\\
&\mathrm{{-}CH_2{-}CH^\bullet{-}O{-}}\\
&\quad\downarrow\ \mathrm{+O_2}\\
&\mathrm{{-}CH_2{-}CH(OO^\bullet){-}O{-}}\\
&\quad\downarrow\ \mathrm{H\ abstraction\ from\ PEO}\\
&\mathrm{{-}CH_2{-}CH(OOH){-}O{-}}
\end{aligned}
}
$$

## Final product and verification

```text
             O–O–H
             |
   –CH₂–CH–O–CH₂–CH₂–O–
```

| Requirement | Result |
|---|---|
| Initiated by HO• | ✓ |
| Uses molecular oxygen from air | ✓ |
| Forms an α-ether hydroperoxide | ✓ |
| Hydroperoxide remains covalently attached to PEO | ✓ |
| Polymer backbone remains intact | ✓ |
| Atom and charge balance | ✓ |
| Number of elementary steps | 3 |
| Structural endpoint | Confirmed |

All three elementary steps were accepted and the requested structural endpoint was verified.

**The pathway stops at hydroperoxide formation.** No subsequent O–O homolysis, alkoxyl radical formation, or backbone scission is included. Although further oxidation is possible under continued exposure to HO•, the proposed pathway retains the requested hydroperoxide at its endpoint. The mechanism is chemically plausible, but its kinetic dominance and the hydroperoxide's lifetime have not been established.

<details>
<summary>Starting pool, declared endpoint and event ledger</summary>

### Starting pool

Submitted SMILES · `*CCO*.[OH].O=O`

Mapped structures in the initial material pool

`*[CH2:1][CH2:2][O:3]*`

`[O:4][H:7]`

`[O:5]=[O:6]` · X3Sigma_g-

### Modelling assumptions

Air supplies molecular oxygen; no added hydrogen donor is assumed.

### Declared endpoint

- chain · `[CH2]-[CH]([OH0+0]-[OH1+0])-[OH0+0]`

### Event ledger

1. **Radical 3-centre relay** · Form O4–H8 · C2 implicit H 2→1 · C2 unpaired e⁻ 0→1 · O4 unpaired e⁻ 1→0
2. **Homolysis ↔ recombination** · Form C2–O5 · O5–O6 2→1 · C2 unpaired e⁻ 1→0 · O6 unpaired e⁻ 0→1 · O5–O6 triplet→∅
3. **Radical 3-centre relay** · Form O6–H12 · O6 unpaired e⁻ 1→0 · C10 implicit H 2→1 · C10 unpaired e⁻ 0→1

</details>
