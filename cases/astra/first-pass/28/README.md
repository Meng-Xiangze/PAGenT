# 28 · Lactate release from PLA in base

[All cases](../README.md)  ·  [Operation record](record.json)  ·  [← 27](../27/README.md)  ·  [29 →](../29/README.md)

**Answered** · declared target matched · 8 requests

## Original question

Consider poly(lactic acid) (PLA) undergoing hydrolysis in alkaline aqueous solution. Propose a plausible sequence of elementary reactions that releases free lactate.

## Retained pathway

![Retained events in sequence](path.svg)

Brackets with ‡ show proposed bond changes. Electronic labels describe the proposed states.

## First answer

A plausible mechanism for the alkaline hydrolysis of poly(lactic acid) (PLA) is **base-promoted ester hydrolysis (saponification)** through a tetrahedral intermediate, followed by water-assisted chain cleavage.

To release free lactate directly, consider hydrolysis of the ester bond adjacent to the hydroxyl-terminated end of PLA.

### 1. Nucleophilic attack by hydroxide

Hydroxide attacks the electrophilic carbonyl carbon of the terminal ester group. The carbonyl π electrons shift onto oxygen, forming a tetrahedral oxyanion intermediate.

$$
\begin{aligned}
&\mathrm{HO{-}CH(CH_3){-}C(=O){-}O{-}P + OH^-}\\
&\qquad\longrightarrow\\
&\mathrm{HO{-}CH(CH_3){-}C(O^-)(OH){-}O{-}P}
\end{aligned}
$$

Here, $`\mathrm{P}`$ represents the remaining PLA chain.

### 2. Water-assisted collapse of the tetrahedral intermediate

A neighboring water molecule facilitates proton transfer through a six-center transition-state arrangement. In this elementary step:

- The carbonyl double bond is restored.
- The ester acyl–oxygen bond is cleaved.
- Water transfers a proton to the departing polymer oxygen.
- Water accepts a proton from the tetrahedral hydroxyl group, regenerating water.

$$
\begin{aligned}
&\mathrm{HO{-}CH(CH_3){-}C(O^-)(OH){-}O{-}P}\\
&\qquad\xrightarrow{\mathrm{H_2O}}\\
&\underbrace{\mathrm{CH_3CH(OH)COO^-}}_{\text{Free lactate}}
+
\underbrace{\mathrm{HO{-}P}}_{\text{Shortened PLA chain}}
\end{aligned}
$$

### Overall reaction

$$
\boxed{
\mathrm{HO{-}CH(CH_3){-}COO{-}P + OH^-
\longrightarrow CH_3CH(OH)COO^- + HO{-}P}
}
$$

The newly generated hydroxyl-terminated PLA chain can undergo further hydrolysis, releasing additional lactate molecules.

### Why this mechanism is plausible

- **Nucleophilicity:** Hydroxide readily attacks ester carbonyl groups.
- **Solvent assistance:** Water can facilitate proton transfer during intermediate collapse, avoiding the need for a discrete polymer alkoxide intermediate.
- **Product stability:** The resonance-stabilized carboxylate is favored under alkaline conditions. Consequently, lactate rather than neutral lactic acid is released.
- **Chain scission:** Cleavage of the ester linkage reduces the polymer's molecular weight.

Internal ester bonds can also undergo alkaline hydrolysis, initially producing shorter oligomers that subsequently hydrolyze to lactate.

**Mechanism verification:** The proposed two-elementary-step pathway was structurally confirmed, including atom and charge conservation, ester-bond cleavage, and formation of one independent lactate anion. The water-assisted transition state is chemically plausible, although its activation barrier and kinetic preference for PLA have not been established here.

<details>
<summary>Starting pool, declared endpoint and event ledger</summary>

### Starting pool

Submitted SMILES · `OC(C)C(=O)*.[OH-].O`

Mapped structures in the initial material pool

`*[C:4]([CH:2]([O:1][H:8])[CH3:3])=[O:5]`

`[O-:6][H:9]`

`[O:7]([H:10])[H:11]`

### Modelling assumptions

Choose a free hydroxyl chain end with its carbonyl esterified to the next residue.

Omit spectator counterions and leave stereochemistry unspecified.

### Declared endpoint

- free · `CC(O)C(=O)[O-]`

### Event ledger

1. **Closed-shell 3-centre relay** · C4–O5 2→1 · Form C4–O6 · O5 charge 0→-1 · O6 charge -1→0
2. **6-centre cyclic concerted** · C4–O6 1→2 · Break C4–O14 · Break O6–H9 · Form O7–H9 · Break O7–H10 · Form H10–O14

</details>
