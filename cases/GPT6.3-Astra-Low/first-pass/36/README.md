# 36 · Cellulose acetate deacetylation promoted by acetic acid

[All cases](../README.md)  ·  [Operation record](record.json)  ·  [← 35](../35/README.md)  ·  [37 →](../37/README.md)

**Answered** · declared target matched · 7 requests

## Original question

A cellulose acetate film is stored in moist air. Acetic acid has already formed. Propose a plausible elementary pathway by which that acetic acid leads to cleavage of another acetate side group, releasing a free acetic acid molecule and leaving a hydroxyl group on the chain.

## Retained pathway

![Retained events in sequence](path.svg)

Brackets with ‡ show proposed bond changes. Electronic labels describe the proposed states.

## First answer

A plausible pathway is **autocatalytic acid-catalysed hydrolysis of the acetate ester**, in which previously formed acetic acid acts as a proton-transfer catalyst and absorbed water acts as the nucleophile.

### Overall reaction

Let `Cell` represent the cellulose backbone.

$$
\mathrm{Cell{-}O{-}C(=O)CH_3 + H_2O
\xrightarrow{CH_3COOH}
Cell{-}OH + CH_3COOH}
$$

The original acetic acid is regenerated, while an additional molecule of acetic acid is released.

### Elementary mechanism

**Step 1 — Acetic-acid-assisted nucleophilic addition**

A water molecule and an existing acetic acid molecule hydrogen-bond to an acetate ester group.

- Water attacks the electrophilic ester carbonyl carbon.
- The carbonyl π bond opens.
- Acetic acid donates a proton to the carbonyl oxygen while accepting a proton from the attacking water.

These coupled changes occur through a six-centred proton-relay transition structure, producing a neutral tetrahedral intermediate.

$$
\mathrm{Cell{-}O{-}C(=O)CH_3 + H_2O
\xrightarrow{CH_3COOH}
Cell{-}O{-}C(OH)_2CH_3}
$$

**Step 2 — Tetrahedral intermediate collapse and deacetylation**

After rearrangement of the hydrogen-bonding geometry:

- Acetic acid transfers a proton to the ester oxygen attached to cellulose.
- The tetrahedral intermediate reforms its carbonyl bond.
- The acyl–oxygen bond breaks.
- The catalyst accepts a proton from the intermediate, regenerating acetic acid.

$$
\mathrm{Cell{-}O{-}C(OH)_2CH_3
\xrightarrow{CH_3COOH}
Cell{-}OH + CH_3COOH}
$$

This second six-centred proton relay avoids the need to release an energetically unfavorable free cellulose alkoxide.

### Mechanism verification

The two elementary steps were structurally verified using a representative locally fully acetylated cellulose repeat.

| Structural outcome | Result |
|---|---|
| Acetate ester bond cleavage (O16–C17) | Confirmed |
| New cellulose hydroxyl group (O16–H29) | Confirmed |
| Free acetic acid molecules | 1 → 2 |
| Original acetic acid catalyst | Regenerated |
| Water consumption | 1 molecule |
| Cellulose backbone | Preserved |
| Molecular oxygen | Unchanged |
| Atom and charge balance | Confirmed |

### Why the degradation is autocatalytic

Each hydrolysis event generates another acetic acid molecule capable of catalysing subsequent deacetylation:

$$
\boxed{
\text{Acetic acid accumulation}
\rightarrow
\text{Enhanced ester hydrolysis}
\rightarrow
\text{More acetic acid}
}
$$

This positive feedback contributes to the phenomenon known as **vinegar syndrome** in ageing cellulose acetate films, particularly when moisture is available and acetic acid cannot readily escape.

The proposed pathway is chemically plausible and structurally balanced. Its activation barriers, hydrogen-bonding geometry within the film, and kinetic preference over alternative water-assisted proton-transfer mechanisms remain unverified.

<details>
<summary>Starting pool, declared endpoint and event ledger</summary>

### Starting pool

Submitted SMILES · `*O[C@@H]1[C@@H](OC(C)=O)[C@H](OC(C)=O)[C@@H](*)[C@H](COC(C)=O)O1.CC(=O)O.O.O=O`

Mapped structures in the initial material pool

`*[O:1][C@@H:2]1[C@@H:3]([O:4][C:5]([CH3:6])=[O:7])[C@H:8]([O:9][C:10]([CH3:11])=[O:12])[C@@H:13](*)[C@H:14]([CH2:15][O:16][C:17]([CH3:18])=[O:19])[O:20]1`

`[CH3:21][C:22](=[O:23])[O:24][H:28]`

`[O:25]([H:29])[H:30]`

`[O:26]=[O:27]` · X3Sigma_g-

### Modelling assumptions

Use a locally fully acetylated cellulose repeat as a representative film site.

Moisture supplies sorbed water.

### Declared endpoint

- cleaved · `[C]-[O:1]-[C:2](=O)-[CH3]`
- chain · `[C]-[OH]`
- free · `CC(=O)O`

### Event ledger

1. **6-centre cyclic concerted** · C17–O19 2→1 · Form C17–O25 · Form O19–H28 · Break O24–H28 · Form O24–H29 · Break O25–H29
2. **6-centre cyclic concerted** · Break O16–C17 · Form O16–H29 · C17–O19 1→2 · Break O19–H28 · Form O24–H28 · Break O24–H29

</details>
