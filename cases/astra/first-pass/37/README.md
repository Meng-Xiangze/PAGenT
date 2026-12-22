# 37 · PET hydrolysis assisted by a carboxylic acid end

[All cases](../README.md)  ·  [Operation record](record.json)  ·  [← 36](../36/README.md)  ·  [38 →](../38/README.md)

**Answered** · declared target matched · 8 requests

## Original question

A PET chain that already has a carboxylic-acid end is kept in moist air. Propose a plausible elementary pathway in which that acid end leads to cleavage of a backbone ester.

## Retained pathway

![Retained events in sequence](path.svg)

Brackets with ‡ show proposed bond changes. Electronic labels describe the proposed states.

## First answer

A plausible pathway is **autocatalytic hydrolysis of PET**, in which an existing carboxylic-acid end group catalyzes the cleavage of a backbone ester using water absorbed from moist air.

The acid end acts as a proton-transfer catalyst and is regenerated after chain scission.

## 1. Overall reaction

Let $`P`$, $`P'`$, and $`P''`$ represent PET chain segments. The existing acid end is $`P''{-}\mathrm{COOH}`$.

$$
\begin{aligned}
&\mathrm{P{-}C(=O){-}O{-}CH_2CH_2{-}O{-}P'}
+\mathrm{H_2O}\\
&\quad\xrightarrow{\mathrm{P''{-}COOH}}\\
&\mathrm{P{-}COOH}
+\mathrm{HO{-}CH_2CH_2{-}O{-}P'}
\end{aligned}
$$

Here, the acid end is assumed to approach an accessible ester on a neighboring PET chain.

## 2. Elementary mechanism

### Step 1 — Acid-assisted nucleophilic addition of water

The carboxylic-acid end, an absorbed water molecule, and the backbone ester form a hydrogen-bonded arrangement.

Through a concerted six-centre proton-transfer process:

- Water oxygen attacks the ester carbonyl carbon.
- The carbonyl π bond opens.
- The acid end donates its proton to the carbonyl oxygen.
- Simultaneously, the acid hydroxyl oxygen accepts a proton from the attacking water.

This produces a neutral **tetrahedral intermediate**:

$$
\mathrm{P{-}C(=O){-}OR}
+\mathrm{H_2O}
\xrightarrow{\mathrm{P''{-}COOH}}
\mathrm{P{-}C(OH)_2{-}OR}
$$

where $`\mathrm{R=CH_2CH_2{-}O{-}P'}`$.

### Step 2 — Acid-assisted elimination and chain scission

Following local reorientation, the acid end participates in a second six-centre proton relay:

- One hydroxyl group of the tetrahedral intermediate reforms the carbonyl.
- The acid end accepts the proton from that hydroxyl group.
- The acid end simultaneously donates a proton to the ester alkoxy oxygen.
- The backbone acyl–oxygen bond breaks, releasing a neutral hydroxyl-terminated chain.

$$
\mathrm{P{-}C(OH)_2{-}OR}
\xrightarrow{\mathrm{P''{-}COOH}}
\mathrm{P{-}COOH}+\mathrm{HO{-}R}
$$

The original acid catalyst is regenerated.

## 3. Verified bond changes

The two elementary steps were checked using the atom-numbered PET structures.

| Atom | Chemical role |
|---|---|
| O1 | Original carboxylic-acid hydroxyl oxygen |
| O16 | Water oxygen |
| C28 | Backbone ester carbonyl carbon |
| O29 | Ester carbonyl oxygen |
| O30 | Ester alkoxy oxygen |

| Step | Principal structural changes |
|---|---|
| 1. Water addition | C28–O16 forms; C28=O29 becomes C28–O29; coupled proton exchange occurs through O1. |
| 2. Chain scission | C28=O29 reforms; **C28–O30 breaks**; O30 is protonated; the original acid end is restored. |

The pathway passed structural, atom-balance, charge-balance and requested ester-cleavage checks in two elementary steps.

## 4. Why the degradation is autocatalytic

Each hydrolysis event produces:

- One new carboxylic-acid end group.
- One new hydroxyl end group.
- A reduction in polymer molecular weight.
- Regeneration of the original catalytic acid end.

Consequently, the concentration of potentially catalytic carboxylic-acid ends increases as degradation proceeds, allowing further hydrolysis.

**Molecular oxygen is not consumed in this pathway.** Moisture supplies the reactant, so neither radical initiation nor oxidative chemistry is required.

This is a structurally verified, plausible elementary mechanism rather than a kinetically established dominant pathway. Its actual rate will depend on water uptake, temperature, chain mobility, crystallinity, and whether the required proton-relay geometries are accessible.

<details>
<summary>Starting pool, declared endpoint and event ledger</summary>

### Starting pool

Submitted SMILES · `OC(=O)c1ccc(C(=O)OCCO*)cc1.O.O=O`

Mapped structures in the initial material pool

`*[O:13][CH2:12][CH2:11][O:10][C:8]([c:7]1[cH:6][cH:5][c:4]([C:2]([O:1][H:19])=[O:3])[cH:15][cH:14]1)=[O:9]`

`[O:16]([H:20])[H:21]`

`[O:17]=[O:18]` · X3Sigma_g-

### Modelling assumptions

Moisture supplies sorbed water at an accessible ester; no bulk solution is assumed.

### Declared endpoint

- cleaved · `c[C:1](=O)[O:2]CCO`

### Event ledger

1. **6-centre cyclic concerted** · Break O1–H19 · Form O1–H20 · Break O16–H20 · Form O16–C28 · Form H19–O29 · C28–O29 2→1
2. **6-centre cyclic concerted** · Form O1–H19 · Break O1–H20 · Break H19–O29 · Form H20–O30 · C28–O29 1→2 · Break C28–O30

</details>
