# 91 · Photosensitized oxidation of polybutadiene

[All cases](../README.md)  ·  [Operation record](record.json)  ·  [← 90](../90/README.md)  ·  [92 →](../92/README.md)

**Answered** · declared target matched · 11 requests

## Original question

Consider cis-1,4-polybutadiene in air in the presence of methylene blue under visible-light irradiation. Propose a plausible reaction pathway for the formation of a hydroperoxide group on the polymer via singlet oxygen.

## Retained pathway

![Retained events in sequence](path.svg)

Brackets with ‡ show proposed bond changes. Electronic labels describe the proposed states.

## First answer

A plausible pathway is **Type II photosensitized oxidation**, in which methylene blue generates singlet oxygen ($`{}^{1}O_2`$), followed by an **ene reaction (Schenck ene reaction)** with the double bond of cis-1,4-polybutadiene.

### Step 1. Photoexcitation of methylene blue

Methylene blue (MB) absorbs visible light and is promoted to an excited singlet state.

$$
{}^{1}\mathrm{MB}+h\nu
\longrightarrow {}^{1}\mathrm{MB}^{*}
$$

### Step 2. Intersystem crossing (ISC)

The excited singlet state undergoes intersystem crossing to form the longer-lived excited triplet state.

$$
{}^{1}\mathrm{MB}^{*}
\xrightarrow{\mathrm{ISC}}
{}^{3}\mathrm{MB}^{*}
$$

### Step 3. Generation of singlet oxygen

The triplet excited methylene blue transfers its energy to ground-state triplet oxygen from air, producing singlet oxygen and regenerating the photosensitizer.

$$
{}^{3}\mathrm{MB}^{*}+{}^{3}\mathrm{O_2}
\longrightarrow
{}^{1}\mathrm{MB}+{}^{1}\mathrm{O_2}
$$

### Step 4. Hydroperoxide formation via the ene reaction

Singlet oxygen reacts with a double bond and an adjacent allylic hydrogen of cis-1,4-polybutadiene.

$$
\begin{aligned}
&\mathrm{-CH_2-CH{=}CH-CH_2-}+{}^{1}\mathrm{O_2}\\
&\qquad\quad\downarrow\ \text{Ene reaction}\\
&\mathrm{-CH{=}CH-CH(OOH)-CH_2-}
\end{aligned}
$$

The reaction can be represented through a six-centred cyclic arrangement involving:

- Transfer of an allylic hydrogen to one oxygen atom.
- Formation of a C–O bond between the other oxygen atom and an original alkene carbon.
- Migration of the carbon–carbon double bond by one position.
- Retention of the O–O bond to form the **hydroperoxide group (–OOH)**.

### Overall reaction

$$
\boxed{
\mathrm{-CH_2-CH{=}CH-CH_2-}
\xrightarrow[\mathrm{O_2,\ methylene\ blue}]{h\nu\ (\mathrm{visible})}
\mathrm{-CH{=}CH-CH(OOH)-CH_2-}
}
$$

The resulting product is an **allylic hydroperoxide** on the polymer backbone. The polymer chain remains intact, and methylene blue is regenerated.

This four-step pathway is atom- and charge-balanced and has been structurally verified. The precise excited-state dynamics and transition-state energetics have not been independently established. Unlike conventional free-radical autoxidation, this proposed pathway does not require a free polymer radical intermediate.

<details>
<summary>Starting pool, declared endpoint and event ledger</summary>

### Starting pool

Submitted SMILES · `*C/C=C\C*.O=O.CN(C)c1ccc2nc3ccc(=[N+](C)C)cc-3sc2c1.[Cl-]`

Mapped structures in the initial material pool

`*[CH2:1]/[CH:2]=[CH:3]\[CH2:4]*`

`[O:5]=[O:6]` · X3Sigma_g-

`[CH3:7][N:8]([CH3:9])[c:10]1[cH:11][cH:12][c:13]2[n:14][c:15]3[cH:16][cH:17][c:18](=[N+:19]([CH3:20])[CH3:21])[cH:22][c:23]-3[s:24][c:25]2[cH:26]1`

`[Cl-:27]`

### Modelling assumptions

Methylene blue is the chloride salt.

Air supplies ground-state oxygen; singlet oxygen is generated in situ.

### Declared endpoint

- chain · `C-[OH0+0]-[OH1+0]`

### Event ledger

1. **hν · Absorption · π→π*** · ground → S* · 16, 17
2. **Intersystem crossing · π→π*** · S* → T* · 16, 17
3. **Energy transfer (spin flip)** · Excitation from step 1 · C16–C17 1→2 · C16 unpaired e⁻ 1→0 · C17 unpaired e⁻ 1→0 · O5–O6 triplet→a1Delta_g
4. **6-centre cyclic concerted** · C1–C2 1→2 · C2–C3 2→1 · Form C3–O5 · O5–O6 2→1 · Form O6–H28 · C1 implicit H 2→1 · O5–O6 a1Delta_g→∅

</details>
