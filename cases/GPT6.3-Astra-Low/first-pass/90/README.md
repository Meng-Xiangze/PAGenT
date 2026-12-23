# 90 · Photosensitized oxidation of cis-polyisoprene

[All cases](../README.md)  ·  [Operation record](record.json)  ·  [← 89](../89/README.md)  ·  [91 →](../91/README.md)

**Answered** · declared target matched · 11 requests

## Original question

Consider cis-1,4-polyisoprene in air in the presence of benzophenone as a photosensitizer under irradiation. Propose a plausible reaction pathway for the formation of an allylic hydroperoxide group on the polymer via singlet oxygen.

## Retained pathway

![Retained events in sequence](path.svg)

Brackets with ‡ show proposed bond changes. Electronic labels describe the proposed states.

## First answer

A plausible pathway is **Type II photosensitized oxidation**, in which benzophenone generates singlet oxygen, followed by a **Schenck ene reaction** of singlet oxygen with the double bond of cis-1,4-polyisoprene.

### Step 1. Photoexcitation of benzophenone

Benzophenone (BP) absorbs a photon and undergoes an $`n\rightarrow\pi^*`$ transition to an excited singlet state.

$$
\mathrm{Ph_2C{=}O}
\xrightarrow{h\nu}
{}^{1}\mathrm{(Ph_2C{=}O)}^{*}
$$

### Step 2. Intersystem crossing (ISC)

The excited singlet benzophenone undergoes efficient intersystem crossing to its relatively long-lived triplet excited state.

$$
{}^{1}\mathrm{BP}^{*}
\xrightarrow{\mathrm{ISC}}
{}^{3}\mathrm{BP}^{*}
$$

### Step 3. Generation of singlet oxygen

Triplet-excited benzophenone transfers its excitation energy to ground-state triplet molecular oxygen from air, producing singlet oxygen and regenerating ground-state benzophenone.

$$
{}^{3}\mathrm{BP}^{*}
+{}^{3}\mathrm{O_2}
\longrightarrow
\mathrm{BP}+{}^{1}\mathrm{O_2}
$$

The reactive oxygen species is singlet oxygen in its $`^{1}\Delta_g`$ state.

### Step 4. Formation of an allylic hydroperoxide (ene reaction)

The repeat unit of cis-1,4-polyisoprene is:

$$
\mathrm{-CH_2-C(CH_3)=CH-CH_2-}
$$

Singlet oxygen reacts with the electron-rich double bond through an ene-type reaction, represented by a six-centre cyclic arrangement.

One possible regioisomer is formed as follows:

$$
\begin{aligned}
&\mathrm{-CH_2-C(CH_3)=CH-CH_2-}\\
&\qquad\quad +{}^{1}\mathrm{O_2}\\
&\qquad\quad\big\downarrow\ \text{ene reaction}\\
&\boxed{\mathrm{-CH=C(CH_3)-CH(OOH)-CH_2-}}
\end{aligned}
$$

During this reaction:

- An allylic hydrogen is transferred from the adjacent methylene group to one oxygen atom.
- The other oxygen atom forms a C–O bond with an original alkene carbon.
- The original carbon–carbon double bond migrates by one position.
- An **allylic hydroperoxide group (–OOH)** is formed without cleavage of the polymer backbone.

### Overall reaction

$$
\boxed{
\begin{gathered}
\mathrm{-CH_2-C(CH_3)=CH-CH_2-}+\mathrm{O_2}\\
\xrightarrow[\text{benzophenone}]{h\nu}\\
\mathrm{-CH=C(CH_3)-CH(OOH)-CH_2-}
\end{gathered}
}
$$

This four-step pathway is structurally and atom-balance verified, with both oxygen atoms incorporated into the hydroperoxide and benzophenone regenerated.

**Key feature:** Unlike conventional free-radical autoxidation, this singlet-oxygen pathway does not require a polymer alkyl radical or peroxyl radical intermediate. Other hydroperoxide regioisomers and competing benzophenone-mediated radical reactions are possible; the proposed pathway establishes a plausible product, not its exclusive formation or kinetic predominance.

<details>
<summary>Starting pool, declared endpoint and event ledger</summary>

### Starting pool

Submitted SMILES · `*C/C(C)=C\C*.O=C(c1ccccc1)c1ccccc1.O=O`

Mapped structures in the initial material pool

`*[CH2:1]/[C:2]([CH3:3])=[CH:4]\[CH2:5]*`

`[O:6]=[C:7]([c:8]1[cH:9][cH:10][cH:11][cH:12][cH:13]1)[c:14]1[cH:15][cH:16][cH:17][cH:18][cH:19]1`

`[O:20]=[O:21]` · X3Sigma_g-

### Modelling assumptions

The irradiation overlaps benzophenone absorption.

Air supplies ground-state oxygen before sensitization.

### Declared endpoint

- chain · `C=C-C-[O;H0;+0]-[O;H1;+0]`

### Event ledger

1. **hν · Absorption · n→π*** · ground → S* · 6, 7
2. **Intersystem crossing · n→π*** · S* → T* · 6, 7
3. **Energy transfer (spin flip)** · Excitation from step 1 · O6–C7 1→2 · O6 unpaired e⁻ 1→0 · C7 unpaired e⁻ 1→0 · O20–O21 triplet→a1Delta_g
4. **6-centre cyclic concerted** · C1–C2 1→2 · C2–C4 2→1 · Form C4–O20 · O20–O21 2→1 · Form O21–H22 · C1 implicit H 2→1 · O20–O21 a1Delta_g→∅

</details>
