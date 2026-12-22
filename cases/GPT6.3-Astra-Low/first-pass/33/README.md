# 33 · PMMA side-chain saponification

[All cases](../README.md)  ·  [Operation record](record.json)  ·  [← 32](../32/README.md)  ·  [34 →](../34/README.md)

**Answered** · declared target matched · 7 requests

## Original question

Poly(methyl methacrylate) is immersed in aqueous sodium hydroxide. Propose a plausible elementary pathway by which hydroxide hydrolyzes a methyl ester side group and releases free methanol, leaving a carboxylate group on the polymer. Free methanol must be present at the end.

## Retained pathway

![Retained events in sequence](path.svg)

Brackets with ‡ show proposed bond changes. Electronic labels describe the proposed states.

## First answer

The reaction is **base-promoted ester hydrolysis (saponification)** of a pendant methyl ester group in poly(methyl methacrylate) (PMMA). A plausible pathway consists of two elementary steps, with water assisting proton transfer.

## Overall reaction

$$
\begin{aligned}
&\mathrm{-CH_2-C(CH_3)(COOCH_3)- + OH^-}\\
&\qquad\longrightarrow
\mathrm{-CH_2-C(CH_3)(COO^-)- + CH_3OH}
\end{aligned}
$$

Sodium ions act as counterions, and the polymer backbone remains intact.

## Step 1 — Nucleophilic addition of hydroxide

Hydroxide attacks the electrophilic carbonyl carbon of the methyl ester side group. The carbonyl π electrons move onto the carbonyl oxygen, producing a **tetrahedral oxyanion intermediate**.

$$
\mathrm{
P-C(=O)-OCH_3 + OH^-
\longrightarrow
P-C(O^-)(OH)-OCH_3
}
$$

Here, $`\mathrm{P}`$ represents the polymer framework attached to the carbonyl carbon.

**Electron movement:**
- A lone pair on hydroxide oxygen attacks the carbonyl carbon.
- The carbonyl π-electron pair moves onto the original carbonyl oxygen.

The aqueous medium helps stabilize the negatively charged intermediate.

## Step 2 — Water-assisted elimination of methanol

The tetrahedral intermediate collapses through a **six-centre, water-assisted proton-transfer transition state**.

$$
\mathrm{
P-C(O^-)(OH)-OCH_3 + H_2O
\longrightarrow
P-C(=O)O^- + CH_3OH + H_2O
}
$$

The following changes occur concertedly:

1. A water molecule accepts a proton from the newly introduced hydroxyl group.
2. The same water molecule donates a proton to the ester methoxy oxygen.
3. The hydroxyl oxygen forms a carbonyl double bond.
4. The acyl–oxygen bond to the methoxy group breaks, releasing neutral methanol.

Water is regenerated, while the polymer-bound carboxylate is stabilized by resonance.

This proton relay avoids a strained direct proton transfer and allows methanol to leave as a neutral molecule rather than requiring a separate free-methoxide intermediate.

## Final products

| Species | Final state |
|---|---|
| Polymer side group | $`\mathrm{-C(=O)O^-}`$ |
| Methanol | Free, neutral $`\mathrm{CH_3OH}`$ |
| Sodium ion | $`\mathrm{Na^+}`$, counterion |
| Water | Regenerated |
| Polymer backbone | Intact |

## Mechanism verification

The two-step pathway was successfully checked against the requested structural outcomes.

- ✓ Original ester acyl–oxygen bond cleaved.
- ✓ Carboxylate group retained on the polymer.
- ✓ **One free methanol molecule produced and present at the end.**
- ✓ Atom and charge balance conserved.
- ✓ No polymer backbone scission.

The water-assisted pathway is chemically plausible by analogy with computational studies of aqueous alkaline methyl acetate hydrolysis. The structural verification establishes the bond changes and products, but does not establish the activation barrier or reaction rate in PMMA, where steric accessibility and hydroxide diffusion may influence hydrolysis.

<details>
<summary>Starting pool, declared endpoint and event ledger</summary>

### Starting pool

Submitted SMILES · `*CC(C)(C(=O)OC)*.[Na+].[OH-].O`

Mapped structures in the initial material pool

`*[CH2:1][C:2](*)([CH3:3])[C:4](=[O:5])[O:6][CH3:7]`

`[Na+:8]`

`[O-:9][H:11]`

`[O:10]([H:12])[H:13]`

### Modelling assumptions

One accessible ester is modeled with dissociated NaOH and one explicit solvent water; tacticity is unspecified.

### Declared endpoint

- cleaved · `[C:1](=O)-[O:2]-[CH3]`
- chain · `C-C(=O)[O-]`
- free · `CO`

### Event ledger

1. **Closed-shell 3-centre relay** · C4–O5 2→1 · Form C4–O9 · O5 charge 0→-1 · O9 charge -1→0
2. **6-centre cyclic concerted** · Break C4–O6 · C4–O9 1→2 · Form O6–H12 · Break O9–H11 · Form O10–H11 · Break O10–H12

</details>
