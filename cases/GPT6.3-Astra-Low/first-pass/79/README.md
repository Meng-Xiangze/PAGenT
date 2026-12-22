# 79 · Hydroxyl radical attack on cellulose

[All cases](../README.md)  ·  [Operation record](record.json)  ·  [← 78](../78/README.md)  ·  [80 →](../80/README.md)

**Answered** · declared target matched · 10 requests

## Original question

A cellulose chain composed of β-1,4-linked glucopyranosyl units, each bearing hydroxyl groups at C2, C3 and C6, is exposed to hydroxyl radicals (HO•) in air. The hydroxyl radicals are in unlimited supply. Propose a plausible elementary pathway, initiated by HO•, that forms a hydroperoxide group (C–OOH) on a ring carbon of the sugar unit. The hydroperoxide must still be on the cellulose chain at the end.

## Retained pathway

![Retained events in sequence](path.svg)

Brackets with ‡ show proposed bond changes. Electronic labels describe the proposed states.

## First answer

A plausible pathway is **hydroxyl-radical-initiated autoxidation of cellulose**, involving hydrogen abstraction, molecular oxygen addition and subsequent hydrogen atom transfer.

Choose **C5 of the glucopyranosyl ring** as the oxidation site. This carbon bears a hydrogen and is adjacent to the ring oxygen, which can stabilize the resulting carbon-centred radical.

### Step 1 — Initiation: hydrogen abstraction by HO•

A hydroxyl radical abstracts the hydrogen atom attached to C5, producing water and a cellulose-bound carbon-centred radical.

$$
\mathrm{Cell{-}C_5H + HO^\bullet
\longrightarrow Cell{-}C_5^\bullet + H_2O}
$$

The glucopyranosyl ring and the β-1,4-glycosidic linkages remain intact.

### Step 2 — Addition of molecular oxygen

The carbon-centred radical reacts with molecular oxygen from air, forming a cellulose-bound peroxyl radical.

$$
\mathrm{Cell{-}C_5^\bullet + O_2
\longrightarrow Cell{-}C_5{-}OO^\bullet}
$$

Both oxygen atoms of the eventual hydroperoxide originate from atmospheric oxygen.

### Step 3 — Propagation: hydroperoxide formation

The peroxyl radical abstracts a hydrogen atom from a neighbouring cellulose chain, for example from its anomeric C1–H position.

$$
\begin{aligned}
&\mathrm{Cell{-}C_5{-}OO^\bullet + Cell'{-}C_1H}\\
&\quad\longrightarrow
\mathrm{Cell{-}C_5{-}OOH + Cell'{-}C_1^\bullet}
\end{aligned}
$$

This produces the desired hydroperoxide and a new carbon-centred radical capable of propagating oxidation.

### Overall reaction

$$
\boxed{
\begin{aligned}
&\mathrm{Cell{-}C_5H + HO^\bullet + O_2 + Cell'{-}C_1H}\\
&\quad\longrightarrow
\mathrm{Cell{-}C_5{-}OOH + H_2O + Cell'{-}C_1^\bullet}
\end{aligned}
}
$$

### Final product

The local structural transformation at C5 is:

$$
\underbrace{\mathrm{-C(H)(CH_2OH)-O-}}_{\text{Original ring segment}}
\quad\longrightarrow\quad
\underbrace{\mathrm{-C(OOH)(CH_2OH)-O-}}_{\text{Oxidized ring segment}}
$$

**The three-step pathway has been structurally verified** to satisfy the requested endpoint:

- A genuine **C–O–O–H** group is formed on a ring carbon.
- The hydroperoxide remains covalently attached to cellulose.
- The six-membered glucopyranosyl ring remains intact.
- No glycosidic bond or cellulose backbone bond is cleaved.
- All three original hydroxyl groups at C2, C3 and C6 are retained.
- Atom and radical bookkeeping is balanced.

This is a plausible propagation pathway, rather than a claim that C5 oxidation is necessarily dominant. The hydrogen-transfer kinetics, accessibility of neighbouring chains and subsequent stability of the hydroperoxide under continued HO• exposure remain unverified.

<details>
<summary>Starting pool, declared endpoint and event ledger</summary>

### Starting pool

Submitted SMILES · `OC[C@H]1O[C@H](O*)[C@@H](O)[C@H](O)[C@@H]1*.[OH].O=O`

Mapped structures in the initial material pool

`*[O:6][C@H:5]1[O:4][C@H:3]([CH2:2][O:1][H:15])[C@@H:11](*)[C@@H:9]([O:10][H:17])[C@@H:7]1[O:8][H:16]`

`[O:12][H:18]`

`[O:13]=[O:14]` · X3Sigma_g-

### Modelling assumptions

The residues are β-D-glucopyranosyl units.

One hydroxyl radical represents the unlimited supply.

### Declared endpoint

- chain · `[C;r6]-[O;H0;+0]-[O;H1;+0]`

### Event ledger

1. **Radical 3-centre relay** · Form O12–H19 · C3 implicit H 1→0 · C3 unpaired e⁻ 0→1 · O12 unpaired e⁻ 1→0
2. **Homolysis ↔ recombination** · Form C3–O13 · O13–O14 2→1 · C3 unpaired e⁻ 1→0 · O14 unpaired e⁻ 0→1 · O13–O14 triplet→∅
3. **Radical 3-centre relay** · Form O14–H34 · O14 unpaired e⁻ 1→0 · C24 implicit H 1→0 · C24 unpaired e⁻ 0→1

</details>
