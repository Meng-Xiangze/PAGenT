# 70 · Photo-Fries rearrangement in dry polycarbonate

[All cases](../README.md)  ·  [Operation record](record.json)  ·  [← 69](../69/README.md)  ·  [71 →](../71/README.md)

**Answered** · declared target matched · 12 requests

## Original question

Bisphenol A polycarbonate is irradiated with ultraviolet light in the absence of oxygen. The sample is dry, and no water, acid or base is present. Propose a plausible elementary pathway for the photo-Fries rearrangement that forms a phenyl salicylate unit in the polymer. The phenyl salicylate unit must still be in the polymer at the end.

## Retained pathway

![Retained events in sequence](path.svg)

Brackets with ‡ show proposed bond changes. Electronic labels describe the proposed states.

## First answer

A plausible pathway is a **radical-pair photo-Fries rearrangement**, involving photochemical cleavage of the carbonate linkage, ortho recombination within the polymer matrix, and rearomatization to form a polymer-bound phenyl salicylate unit.

## Overall transformation

Let $`P_L`$ and $`P_R`$ represent the continuing bisphenol A polycarbonate chains on either side of the reacting carbonate group.

$$
\begin{aligned}
& P_L{-}\mathrm{C_6H_4{-}O{-}C(=O){-}O{-}C_6H_4}{-}P_R\\
&\qquad\qquad\downarrow\,h\nu\\
& P_L{-}\mathrm{C_6H_3(OH){-}C(=O){-}O{-}C_6H_4}{-}P_R
\end{aligned}
$$

The hydroxyl group and ester carbonyl substituent are **ortho to one another** on the rearranged aromatic ring.

## Proposed elementary mechanism

### Step 1 — UV absorption

The aromatic carbonate chromophore absorbs a UV photon and enters an electronically excited state.

$$
\mathrm{Ar{-}O{-}C(=O){-}O{-}Ar'}
\xrightarrow{h\nu}
\left[\mathrm{Ar{-}O{-}C(=O){-}O{-}Ar'}\right]^*
$$

A dissociative $`n\rightarrow\sigma^*`$ excitation of the carbonate linkage is used here as a working excited-state model.

### Step 2 — Homolytic cleavage of the carbonate bond

The excited carbonate undergoes homolysis of the bond between the phenoxy oxygen and the carbonyl carbon.

$$
\left[\mathrm{Ar{-}O{-}C(=O){-}O{-}Ar'}\right]^*
\longrightarrow
\left[
\mathrm{Ar{-}O^\bullet}
\quad
\mathrm{{}^\bullet C(=O){-}O{-}Ar'}
\right]_{\mathrm{cage}}
$$

This produces two macroradicals:

- A **phenoxyl radical**, $`\mathrm{Ar{-}O^\bullet}`$.
- An **aryloxycarbonyl radical**, $`\mathrm{{}^\bullet C(=O){-}O{-}Ar'}`$.

The surrounding polymer matrix can restrict their separation, allowing geminate radical recombination.

The phenoxyl radical is resonance-delocalized, with radical character at the ortho and para ring carbons. In bisphenol A polycarbonate, the para position is already occupied by the isopropylidene bridge, making ortho recombination a natural productive pathway.

### Step 3 — Ortho radical recombination

The carbonyl-centered radical couples with an ortho carbon of the phenoxyl radical.

$$
\mathrm{{}^\bullet C(=O){-}O{-}Ar'}
+
\mathrm{(ortho\ carbon\ radical)}
\longrightarrow
\mathrm{ortho\text{-}substituted\ cyclohexadienone}
$$

A new carbon–carbon bond forms between the original carbonate carbonyl carbon and the ortho aromatic carbon.

This step:

- Consumes both radical centers.
- Reconnects the two polymer fragments.
- Produces a nonaromatic cyclohexadienone intermediate.
- Retains the $`\mathrm{-C(=O)-O-Ar'}`$ group.

### Step 4 — Hydrogen transfer and rearomatization

The hydrogen on the newly substituted ortho carbon transfers to the original phenoxy oxygen, accompanied by rearrangement of the π bonds.

$$
\mathrm{Cyclohexadienone}
\longrightarrow
\mathrm{ortho\text{-}hydroxyaryl\ ester}
$$

This restores aromaticity and produces the phenyl salicylate structural unit:

$$
\boxed{
P_L{-}\mathrm{C_6H_3(OH){-}C(=O){-}O{-}C_6H_4}{-}P_R
}
$$

Under the specified dry, catalyst-free conditions, a direct intramolecular hydrogen transfer from a vibrationally energized recombination intermediate is a possible elementary description. This is the least certain step kinetically because an unassisted four-center hydrogen transfer can have a substantial activation barrier.

## Atom-level verification

The four-step pathway was checked using two connected BPA polycarbonate repeat units.

| Step | Elementary event | Principal atom changes |
|---|---|---|
| 1 | UV excitation | Excitation at O13–C14 |
| 2 | Homolytic cleavage | Break O13–C14; represent phenoxyl radical character at C16 |
| 3 | Ortho recombination | Form C14–C16 |
| 4 | Rearomatization | Transfer H39 from C16 to O13; restore aromatic bonding |

The final structure satisfies the requested endpoint:

- **Phenolic hydroxyl group:** formed.
- **Ortho ester substituent:** formed.
- **Phenyl salicylate motif:** verified.
- **Polymer-chain connectivity:** retained.
- **Residual radicals:** none.
- **External reactants:** none.
- **Photons used in the proposed pathway:** one.

The structural and electron bookkeeping checks do not establish the actual excitation spectrum, radical-pair spin dynamics, or hydrogen-transfer activation barrier.

**Thus, the proposed pathway is a nonoxidative photo-Fries rearrangement in which the carbonate-derived aryloxycarbonyl group migrates from oxygen to an adjacent aromatic carbon, generating a phenyl salicylate unit that remains covalently incorporated into the polymer backbone.**

<details>
<summary>Starting pool, declared endpoint and event ledger</summary>

### Starting pool

Submitted SMILES · `*Oc1ccc(C(C)(C)c2ccc(OC(=O)*)cc2)cc1`

Mapped structures in the initial material pool

`*[O:1][c:2]1[cH:3][cH:4][c:5]([C:6]([CH3:7])([CH3:8])[c:9]2[cH:10][cH:11][c:12]([O:13][C:14](*)=[O:15])[cH:16][cH:17]2)[cH:18][cH:19]1`

### Modelling assumptions

An internal carbonate is considered, with no added reactants.

### Declared endpoint

- chain · `[OH]c1ccccc1C(=O)Oc2ccccc2`

### Event ledger

1. **hν · Absorption · n→σ*** · ground → S* · 13, 14
2. **Homolysis ↔ recombination** · Excitation from step 1 · C12–O13 1→2 · C12–C16 2→1 · Break O13–C14 · C14 unpaired e⁻ 0→1 · C16 unpaired e⁻ 0→1
3. **Homolysis ↔ recombination** · Form C14–C16 · C14 unpaired e⁻ 1→0 · C16 unpaired e⁻ 1→0
4. **4-centre cyclic concerted** · C12–O13 2→1 · C12–C16 1→2 · Form O13–H39 · C16 implicit H 1→0

</details>
