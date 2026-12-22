# 63 · Photochemical release of terephthalic acid from PET

[All cases](../README.md)  ·  [Operation record](record.json)  ·  [← 62](../62/README.md)  ·  [64 →](../64/README.md)

**Answered** · declared target matched · 16 requests

## Original question

Consider poly(ethylene terephthalate) (PET) exposed to light in air. Propose a plausible reaction pathway that releases terephthalic acid.

## Retained pathway

![Retained events in sequence](path.svg)

Brackets with ‡ show proposed bond changes. Electronic labels describe the proposed states.

## First answer

A plausible pathway for the release of **terephthalic acid (TPA) from PET exposed to light in air** is successive **Norrish type II photochemical chain scission** at the two ester groups surrounding a terephthalate unit.

## 1. Starting structure

Consider a segment of the PET backbone:

$$
\mathrm{
R{-}O{-}CH_2{-}CH_2{-}O{-}C(=O){-}
C_6H_4{-}C(=O){-}O{-}CH_2{-}CH_2{-}O{-}R'
}
$$

where $`R`$ and $`R'`$ represent the remaining polymer chains, and the aromatic ring is para-substituted.

## 2. Proposed reaction mechanism

### Step 1 — Photoexcitation

An ester carbonyl absorbs UV light, producing an electronically excited state through an assumed $`n\rightarrow\pi^*`$ transition.

$$
\mathrm{{-}C(=O){-}O{-}}
\xrightarrow{h\nu}
\mathrm{{-}C(=O)^*{-}O{-}}
$$

The excited carbonyl oxygen can exhibit radical-like reactivity.

### Step 2 — Intramolecular hydrogen abstraction

The excited carbonyl oxygen abstracts a γ-hydrogen from the neighboring ethylene glycol segment through a six-membered arrangement, producing a 1,4-biradical.

$$
\begin{aligned}
&\mathrm{Ar{-}C(=O)^*{-}O{-}CH_2{-}CH_2{-}O{-}R}\\
&\quad\longrightarrow
\mathrm{Ar{-}\dot{C}(OH){-}O{-}CH_2{-}\dot{C}H{-}O{-}R}
\end{aligned}
$$

Here, $`\mathrm{Ar}`$ represents the substituted aromatic portion of PET.

### Step 3 — β-Scission

The biradical undergoes fragmentation, breaking the alkyl–oxygen bond of the ester and forming a carboxylic acid end group and a vinyl ester chain end.

$$
\begin{aligned}
&\mathrm{Ar{-}\dot{C}(OH){-}O{-}CH_2{-}\dot{C}H{-}O{-}R}\\
&\quad\longrightarrow
\mathrm{Ar{-}COOH}
+
\mathrm{CH_2{=}CH{-}O{-}R}
\end{aligned}
$$

The first chain scission produces a terephthalate-containing fragment with one free carboxylic acid group.

### Step 4 — Second photochemical chain scission

Continued irradiation induces the same sequence at the remaining ester group of the same terephthalate unit:

$$
\begin{aligned}
&\mathrm{HOOC{-}C_6H_4{-}COO{-}CH_2{-}CH_2{-}O{-}R'}\\
&\xrightarrow{h\nu}
\mathrm{HOOC{-}C_6H_4{-}COOH}\\
&\qquad+\mathrm{CH_2{=}CH{-}O{-}R'}
\end{aligned}
$$

This releases free terephthalic acid.

## 3. Overall reaction

$$
\begin{aligned}
&\mathrm{R{-}O{-}CH_2CH_2{-}OOC{-}C_6H_4{-}COO{-}CH_2CH_2{-}O{-}R'}\\
&\xrightarrow{\text{UV light, air}}\\
&\boxed{\mathrm{HOOC{-}C_6H_4{-}COOH}}\\
&\quad+\mathrm{R{-}O{-}CH{=}CH_2}\\
&\quad+\mathrm{CH_2{=}CH{-}O{-}R'}
\end{aligned}
$$

## 4. Role of atmospheric oxygen

Although this particular pathway does not consume molecular oxygen, atmospheric oxygen can participate in competing photooxidative degradation reactions, including:

- Trapping carbon-centered radicals to form peroxyl radicals.
- Formation and subsequent decomposition of hydroperoxides.
- Additional oxidative chain scission.
- Further oxidation of unsaturated chain ends.

These reactions can contribute to PET degradation under prolonged environmental exposure.

## 5. Mechanism verification

The proposed pathway was structurally verified through six elementary events:

| Event | Number |
|---|---:|
| Photon absorption | 2 |
| Intramolecular hydrogen abstraction | 2 |
| Chain fragmentation | 2 |
| Free terephthalic acid molecules generated | 1 |

The resulting product is confirmed as **terephthalic acid ($`\mathrm{C_8H_6O_4}`$)**, completely detached from the polymer backbone.

The verification establishes atom conservation, electronic bookkeeping and product connectivity, but not reaction rates, excited-state accessibility, spin evolution or experimental yield.

**In conclusion**, two successive Norrish type II photochemical scissions on either side of a terephthalate unit provide a chemically plausible, atom-balanced pathway for releasing terephthalic acid from PET without requiring hydrolysis.

<details>
<summary>Starting pool, declared endpoint and event ledger</summary>

### Starting pool

Submitted SMILES · `*OCCOC(=O)c1ccc(C(=O)*)cc1.O=O`

Mapped structures in the initial material pool

`*[O:1][CH2:2][CH2:3][O:4][C:5](=[O:6])[c:7]1[cH:8][cH:9][c:10]([C:11](*)=[O:12])[cH:13][cH:14]1`

`[O:15]=[O:16]` · X3Sigma_g-

### Modelling assumptions

The light includes UV absorbed by PET.

No water is assumed.

### Declared endpoint

- free · `O=C(O)c1ccc(C(=O)O)cc1`

### Event ledger

1. **hν · Absorption · n→π*** · ground → S* · 6, 5
2. **Radical 3-centre relay** · Excitation from step 1 · Form O6–H17 · C2 implicit H 2→1 · C2 unpaired e⁻ 0→1 · O6 unpaired e⁻ 1→0
3. **Radical 3-centre relay** · C2–C3 1→2 · Break C3–O4 · O4–C5 1→2 · C2 unpaired e⁻ 1→0 · C5 unpaired e⁻ 1→0
4. **hν · Absorption · n→π*** · ground → S* · 12, 11
5. **Radical 3-centre relay** · Excitation from step 4 · Form O12–H32 · O12 unpaired e⁻ 1→0 · C21 implicit H 2→1 · C21 unpaired e⁻ 0→1
6. **Radical 3-centre relay** · C11–O23 1→2 · C21–C22 1→2 · Break C22–O23 · C11 unpaired e⁻ 1→0 · C21 unpaired e⁻ 1→0

</details>
