# 20 · Acid hydrolysis of PLA

[All cases](../README.md)  ·  [Operation record](record.json)  ·  [← 19](../19/README.md)  ·  [21 →](../21/README.md)

**Answered** · declared target matched · 11 requests

## Original question

Consider poly(lactic acid) (PLA) undergoing hydrolysis in acidic aqueous solution. Propose a plausible sequence of elementary reactions that releases free lactic acid.

## Retained pathway

![Retained events in sequence](path.svg)

Brackets with ‡ show proposed bond changes. Electronic labels describe the proposed states.

## First answer

PLA undergoes **acid-catalyzed ester hydrolysis** through a nucleophilic addition–elimination mechanism involving a tetrahedral intermediate.

To release free lactic acid directly, consider hydrolysis of the first ester linkage at the hydroxyl-terminated end of a PLA chain.

## 1. Overall reaction

Let $`R`$ represent the remainder of the PLA chain.

$$
\underbrace{\mathrm{HO{-}CH(CH_3){-}C(=O){-}O{-}R}}_{\text{PLA chain end}}
+\mathrm{H_2O}
\xrightarrow{\mathrm{H^+}}
\underbrace{\mathrm{HO{-}CH(CH_3){-}COOH}}_{\text{Free lactic acid}}
+
\underbrace{\mathrm{HO{-}R}}_{\text{Shortened PLA chain}}
$$

## 2. Proposed elementary reaction mechanism

For simplicity, let $`A=\mathrm{HO{-}CH(CH_3){-}}`$.

### Step 1 — Protonation of the ester carbonyl

$$
\mathrm{A{-}C(=O){-}OR+H_3O^+}
\rightleftharpoons
\mathrm{A{-}C(=OH^+){-}OR+H_2O}
$$

Hydronium protonates the carbonyl oxygen, increasing the electrophilicity of the carbonyl carbon and making it more susceptible to nucleophilic attack.

### Step 2 — Nucleophilic attack by water

$$
\mathrm{A{-}C(=OH^+){-}OR+2H_2O}
\rightleftharpoons
\mathrm{A{-}C(OH)_2{-}OR+H_3O^+}
$$

A water molecule attacks the activated carbonyl carbon while a neighboring water molecule accepts a proton from the attacking water.

- A new C–O bond forms.
- The carbonyl π bond breaks.
- A **tetrahedral intermediate** forms.

### Step 3 — Protonation of the ester alkoxy oxygen

$$
\mathrm{A{-}C(OH)_2{-}OR+H_3O^+}
\rightleftharpoons
\mathrm{A{-}C(OH)_2{-}O^+(H){-}R+H_2O}
$$

Protonation of the polymer-side ester oxygen converts it into a better leaving group, allowing the shortened polymer chain to depart as a neutral alcohol.

### Step 4 — Collapse of the tetrahedral intermediate and chain scission

$$
\begin{aligned}
&\mathrm{A{-}C(OH)_2{-}O^+(H){-}R+H_2O}\\
&\quad\longrightarrow
\mathrm{A{-}C(=O){-}OH+HO{-}R+H_3O^+}
\end{aligned}
$$

The carbonyl double bond reforms, the ester C–O bond breaks, and a solvent water molecule accepts a proton, regenerating hydronium.

The resulting products are:

- **Free lactic acid:** $`\mathrm{CH_3CH(OH)COOH}`$
- **Shortened PLA chain:** $`\mathrm{HO{-}R}`$
- **Regenerated acid catalyst:** $`\mathrm{H_3O^+}`$

## 3. Mechanism summary

| Step | Elementary event | Chemical consequence |
|---|---|---|
| 1 | Carbonyl protonation | Ester activation |
| 2 | Water addition with proton transfer | Tetrahedral intermediate formation |
| 3 | Alkoxy oxygen protonation | Leaving-group activation |
| 4 | Intermediate collapse with proton transfer | Chain scission and lactic acid release |

The four-step pathway was structurally verified for atom conservation, charge balance, bond changes, and the net formation of one free lactic acid molecule. The precise timing of solvent-assisted proton transfers and the activation barriers remain unverified.

**Note:** Hydrolysis can also occur at internal ester linkages, initially producing shorter oligomers rather than free lactic acid. Repeated hydrolysis of these oligomers ultimately releases lactic acid monomers.

<details>
<summary>Starting pool, declared endpoint and event ledger</summary>

### Starting pool

Submitted SMILES · `OC(C)C(=O)OC(C)C(=O)*.O.[OH3+]`

Mapped structures in the initial material pool

`*[C:9]([CH:7]([O:6][C:4]([CH:2]([O:1][H:13])[CH3:3])=[O:5])[CH3:8])=[O:10]`

`[O:11]([H:14])[H:15]`

`[O+:12]([H:16])([H:17])[H:18]`

### Modelling assumptions

Choose a hydroxyl chain end and show the adjacent residue to expose the first ester linkage.

Hydronium represents aqueous acid; counterions are spectators.

Stereochemistry is unspecified.

### Declared endpoint

- free · `CC(O)C(=O)O`

### Event ledger

1. **Closed-shell 3-centre relay** · Form O5–H16 · Break O12–H16 · O5 charge 0→1 · O12 charge 1→0
2. **Open-chain 4-bond concerted** · C4–O5 2→1 · Form C4–O11 · Break O11–H14 · Form O12–H14 · O5 charge 1→0 · O12 charge 0→1
3. **Closed-shell 3-centre relay** · Form O6–H14 · Break O12–H14 · O6 charge 0→1 · O12 charge 1→0
4. **Open-chain 4-bond concerted** · C4–O5 1→2 · Break C4–O6 · Break O5–H16 · Form O12–H16 · O6 charge 1→0 · O12 charge 0→1

</details>
