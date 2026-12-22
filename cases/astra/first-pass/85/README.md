# 85 · Hydrogen donation from BHT to a PE peroxyl radical

[All cases](../README.md)  ·  [Operation record](record.json)  ·  [← 84](../84/README.md)  ·  [86 →](../86/README.md)

**Answered** · declared target matched · 5 requests

## Original question

A polyethylene chain bears a secondary peroxyl radical, –CH2–CH(OO·)–CH2–, and 2,6-di-tert-butyl-4-methylphenol is present in unlimited supply, in the dark, in air. Propose a plausible elementary pathway by which the chain peroxyl radical is converted to a secondary hydroperoxide group, –CH2–CH(OOH)–CH2–, and 2,6-di-tert-butyl-4-methylphenol is converted to the corresponding phenoxyl radical.

## Retained pathway

![Retained events in sequence](path.svg)

Brackets with ‡ show proposed bond changes. Electronic labels describe the proposed states.

## First answer

## Proposed mechanism: Hydrogen atom transfer (HAT)

The reaction proceeds through a **single elementary hydrogen atom transfer** from 2,6-di-tert-butyl-4-methylphenol (BHT), a hindered phenolic antioxidant, to the polyethylene peroxyl radical.

### 1. Elementary reaction

Let $`\mathrm{ArOH}`$ represent BHT, where $`\mathrm{Ar}`$ is the 2,6-di-tert-butyl-4-methylphenyl group.

$$
\boxed{
\begin{aligned}
&\mathrm{-CH_2-CH(OO^{\bullet})-CH_2-}
+\mathrm{ArOH}\\
&\quad\longrightarrow
\mathrm{-CH_2-CH(OOH)-CH_2-}
+\mathrm{ArO^{\bullet}}
\end{aligned}
}
$$

Or, in abbreviated notation:

$$
\mathrm{POO^{\bullet}+ArOH
\longrightarrow POOH+ArO^{\bullet}}
$$

### 2. Electron movement

The terminal oxygen of the polyethylene peroxyl radical abstracts the phenolic hydrogen atom from BHT through a three-centre transition state:

$$
\mathrm{
POO^{\bullet}+H-OAr
\longrightarrow
[POO\cdots H\cdots OAr]^{\ddagger}
\longrightarrow
POOH+{}^{\bullet}OAr
}
$$

The following changes occur simultaneously:

- The phenolic O–H bond breaks homolytically.
- One electron from that bond remains on the phenolic oxygen, generating the phenoxyl radical.
- The other electron pairs with the unpaired electron on the terminal peroxyl oxygen, forming the hydroperoxide O–H bond.
- The original O–O bond and polyethylene backbone remain intact.

### 3. Why this pathway is plausible

- **Resonance stabilization:** The resulting phenoxyl radical is stabilized by delocalization of its unpaired electron over the aromatic ring.
- **Steric protection:** The two ortho tert-butyl groups shield the phenoxyl radical and reduce its reactivity toward further propagation reactions.
- **Favourable hydrogen donation:** The relatively weak phenolic O–H bond makes BHT an effective hydrogen atom donor.
- **Dark conditions:** The reaction requires no photochemical excitation.
- **Air:** Molecular oxygen is present but is not consumed in this elementary step.

### 4. Mechanism verification

The proposed pathway has been structurally verified in the material pool.

| Property | Result |
|---|---|
| Elementary steps | 1 |
| Bond broken | Phenolic O6–H24 |
| Bond formed | Peroxyl O4–H24 |
| Secondary hydroperoxide formed | Confirmed |
| BHT phenoxyl radical formed | Confirmed |
| Polymer backbone preserved | Yes |
| Net charge change | 0 |
| Photons required | 0 |
| Molecular oxygen consumed | 0 |

The verification establishes structural and electron-bookkeeping consistency, not a numerical activation barrier or reaction rate.

**Conclusion:** This is the classic chain-breaking antioxidant mechanism of BHT. It interrupts polyethylene oxidation by converting a reactive polymer peroxyl radical into a closed-shell hydroperoxide while generating a much less reactive, resonance-stabilized phenoxyl radical.

<details>
<summary>Starting pool, declared endpoint and event ledger</summary>

### Starting pool

Submitted SMILES · `*CC(O[O])C*.Oc1c(C(C)(C)C)cc(C)cc1C(C)(C)C.O=O`

Mapped structures in the initial material pool

`*[CH2:1][CH:2]([O:3][O:4])[CH2:5]*`

`[O:6]([c:7]1[c:8]([C:9]([CH3:10])([CH3:11])[CH3:12])[cH:13][c:14]([CH3:15])[cH:16][c:17]1[C:18]([CH3:19])([CH3:20])[CH3:21])[H:24]`

`[O:22]=[O:23]` · X3Sigma_g-

### Modelling assumptions

One BHT molecule represents the unlimited supply in the dark.

### Declared endpoint

- chain · `[CH2][CH]([O][OH])[CH2]`
- free · `[O]c1c(C(C)(C)C)cc(C)cc1C(C)(C)C`

### Event ledger

1. **Radical 3-centre relay** · Form O4–H24 · Break O6–H24 · O4 unpaired e⁻ 1→0 · O6 unpaired e⁻ 0→1

</details>
