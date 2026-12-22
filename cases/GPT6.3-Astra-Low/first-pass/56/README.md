# 56 · Oxidative release of CO₂ from PE

[All cases](../README.md)  ·  [Operation record](record.json)  ·  [← 55](../55/README.md)  ·  [57 →](../57/README.md)

**Answered** · declared target matched · 24 requests

## Original question

Consider polyethylene (PE) in air, without irradiation. Assume a carbon-centered radical is already present at an internal site on the PE backbone. Starting from that radical, propose a plausible reaction pathway that ultimately releases carbon dioxide (CO₂).

## Retained pathway

![Retained events in sequence](path.svg)

Brackets with ‡ show proposed bond changes. Electronic labels describe the proposed states.

## First answer

A plausible pathway is **radical autoxidation of polyethylene, followed by oxidative chain scission and decarboxylation of an acyloxy radical**. This mechanism does not require irradiation, provided that thermal decomposition of peroxide intermediates can occur.

Let $`R`$ and $`R'`$ represent the remaining polyethylene chain segments, and let $`\bullet`$ denote an unpaired electron.

## 1. Oxygen addition

The initial secondary carbon-centered radical reacts with atmospheric oxygen to form a peroxyl radical:

$$
\mathrm{R{-}CH^{\bullet}{-}R' + O_2
\longrightarrow R{-}CH(OO^{\bullet}){-}R'}
$$

This is a characteristic propagation reaction in PE autoxidation.

## 2. Hydroperoxide formation

The peroxyl radical abstracts a hydrogen atom from another methylene group of the PE backbone:

$$
\mathrm{R{-}CH(OO^{\bullet}){-}R' + P{-}H
\longrightarrow
R{-}CH(OOH){-}R' + P^{\bullet}}
$$

Here, $`P{-}H`$ represents a PE C–H site, which can be on the same chain. This generates a **hydroperoxide** and another carbon-centered radical.

## 3. Thermal decomposition of the hydroperoxide

The relatively weak peroxide O–O bond undergoes homolytic cleavage:

$$
\mathrm{R{-}CH(OOH){-}R'
\xrightarrow{\Delta}
R{-}CH(O^{\bullet}){-}R' + {}^{\bullet}OH}
$$

An alkoxy radical and a hydroxyl radical are produced.

## 4. β-Scission of the alkoxy radical

The alkoxy radical undergoes β-scission, breaking a backbone C–C bond and generating an aldehyde chain end:

$$
\mathrm{R{-}CH(O^{\bullet}){-}R'
\longrightarrow
R{-}CHO + {}^{\bullet}R'}
$$

This is an important **oxidative chain-scission step** in polyethylene degradation.

## 5. Formation of an acyl radical

The hydroxyl radical abstracts the aldehydic hydrogen:

$$
\mathrm{R{-}CHO + {}^{\bullet}OH
\longrightarrow
R{-}C(=O)^{\bullet} + H_2O}
$$

The resulting species is an acyl radical.

## 6. Further oxygen addition

The acyl radical reacts with another atmospheric oxygen molecule to produce an acylperoxyl radical:

$$
\mathrm{R{-}C(=O)^{\bullet} + O_2
\longrightarrow
R{-}C(=O){-}OO^{\bullet}}
$$

## 7. Perester formation

One possible branch is recombination of the acylperoxyl radical with the carbon-centered chain-end radical generated in step 4:

$$
\mathrm{R{-}C(=O){-}OO^{\bullet}
+ {}^{\bullet}R'
\longrightarrow
R{-}C(=O){-}OO{-}R'}
$$

This produces a peroxide ester (perester).

## 8. Formation of an acyloxy radical

Thermal homolysis of the perester O–O bond produces an acyloxy radical and an alkoxy radical:

$$
\mathrm{R{-}C(=O){-}OO{-}R'
\xrightarrow{\Delta}
R{-}C(=O){-}O^{\bullet}
+ {}^{\bullet}O{-}R'}
$$

## 9. Decarboxylation — CO₂ release

The acyloxy radical undergoes decarboxylation by cleaving the remaining bond between the carbonyl carbon and the polymer backbone:

$$
\boxed{
\mathrm{R{-}C(=O){-}O^{\bullet}
\longrightarrow
R^{\bullet}+CO_2\uparrow}
}
$$

This releases carbon dioxide and generates another polymer radical capable of continuing the oxidation process.

---

## Overall mechanistic sequence

$$
\begin{aligned}
&\text{PE carbon-centered radical}\\
&\quad\downarrow\ +O_2\\
&\text{Peroxyl radical}\\
&\quad\downarrow\ \text{H abstraction}\\
&\text{Hydroperoxide}\\
&\quad\downarrow\ \text{O–O homolysis}\\
&\text{Alkoxy radical}\\
&\quad\downarrow\ \beta\text{-scission}\\
&\text{Aldehyde chain end}\\
&\quad\downarrow\ \text{H abstraction}\\
&\text{Acyl radical}\\
&\quad\downarrow\ +O_2\\
&\text{Acylperoxyl radical}\\
&\quad\downarrow\ \text{Radical recombination}\\
&\text{Perester}\\
&\quad\downarrow\ \text{O–O homolysis}\\
&\text{Acyloxy radical}\\
&\quad\downarrow\ \text{Decarboxylation}\\
&\boxed{\mathrm{CO_2}+\text{polymer radical}}
\end{aligned}
$$

### Atom tracking and mechanistic verification

The nine elementary steps were checked for structural connectivity, atom conservation and electron bookkeeping. The resulting free CO₂ molecule was confirmed.

| Atom in released CO₂ | Origin |
|---|---|
| Carbon | Original radical-bearing PE backbone carbon (C2) |
| First oxygen | First atmospheric O₂ molecule (O3) |
| Second oxygen | Second atmospheric O₂ molecule (O11) |

**No photons are required in this proposed pathway.**

The pathway is chemically plausible as a thermo-oxidative degradation branch, although it is not necessarily the dominant pathway. In particular, perester formation competes with oxygen trapping of carbon-centered radicals, and thermal peroxide decomposition may be slow at ambient temperature. The structural verification does not establish activation barriers, radical-pair spin dynamics or reaction rates.

<details>
<summary>Starting pool, declared endpoint and event ledger</summary>

### Starting pool

Submitted SMILES · `*C[CH]*.O=O`

Mapped structures in the initial material pool

`*[CH2:1][CH:2]*`

`[O:3]=[O:4]` · X3Sigma_g-

### Modelling assumptions

Air can replenish oxygen.

Thermal peroxide decomposition is possible during aging.

### Declared endpoint

- free · `O=C=O`

### Event ledger

1. **Homolysis ↔ recombination** · Form C2–O3 · O3–O4 2→1 · C2 unpaired e⁻ 1→0 · O4 unpaired e⁻ 0→1 · O3–O4 triplet→∅
2. **Radical 3-centre relay** · Form O4–H9 · O4 unpaired e⁻ 1→0 · C7 implicit H 2→1 · C7 unpaired e⁻ 0→1
3. **Homolysis ↔ recombination** · Break O3–O4 · O3 unpaired e⁻ 0→1 · O4 unpaired e⁻ 0→1
4. **Radical 3-centre relay** · C2–O3 1→2 · Break C2–C5 · O3 unpaired e⁻ 1→0 · C5 unpaired e⁻ 0→1
5. **Radical 3-centre relay** · Form O4–H10 · C2 implicit H 1→0 · C2 unpaired e⁻ 0→1 · O4 unpaired e⁻ 1→0
6. **Homolysis ↔ recombination** · Form C2–O11 · O11–O12 2→1 · C2 unpaired e⁻ 1→0 · O12 unpaired e⁻ 0→1 · O11–O12 triplet→∅
7. **Homolysis ↔ recombination** · Form C5–O12 · C5 unpaired e⁻ 1→0 · O12 unpaired e⁻ 1→0
8. **Homolysis ↔ recombination** · Break O11–O12 · O11 unpaired e⁻ 0→1 · O12 unpaired e⁻ 0→1
9. **Radical 3-centre relay** · Break C1–C2 · C2–O11 1→2 · C1 unpaired e⁻ 0→1 · O11 unpaired e⁻ 1→0

</details>
