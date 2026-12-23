# 92 · Photosensitized crosslinking of poly(vinyl cinnamate)

[All cases](../README.md)  ·  [Operation record](record.json)  ·  [← 91](../91/README.md)  ·  [93 →](../93/README.md)

**Answered** · declared target matched · 14 requests

## Original question

Consider poly(vinyl cinnamate) containing Michler’s ketone as a photosensitizer under irradiation at wavelengths selectively absorbed by the sensitizer. Propose a plausible reaction pathway leading to crosslinking between two cinnamate side groups on different polymer chains.

## Retained pathway

![Retained events in sequence](path.svg)

Brackets with ‡ show proposed bond changes. Electronic labels describe the proposed states.

## First answer

The most plausible pathway is a **triplet-sensitized photochemical [2+2] cycloaddition** between two cinnamate side groups, producing a cyclobutane ring that covalently crosslinks the polymer chains.

Let **MK** represent Michler’s ketone, and $`P_1`$ and $`P_2`$ represent two different poly(vinyl cinnamate) chains.

### 1. Photoexcitation of Michler’s ketone

Since the irradiation wavelength is selectively absorbed by the sensitizer, Michler’s ketone is excited to a singlet excited state:

$$
\mathrm{MK}\xrightarrow{h\nu}{}^{1}\mathrm{MK}^{*}
$$

### 2. Intersystem crossing (ISC)

The excited sensitizer undergoes intersystem crossing to its triplet excited state:

$$
{}^{1}\mathrm{MK}^{*}
\xrightarrow{\mathrm{ISC}}
{}^{3}\mathrm{MK}^{*}
$$

### 3. Triplet–triplet energy transfer

The triplet sensitizer transfers its excitation energy to a neighboring cinnamate side group, regenerating ground-state Michler’s ketone:

$$
{}^{3}\mathrm{MK}^{*}+\mathrm{Cin}_1
\longrightarrow
\mathrm{MK}+{}^{3}\mathrm{Cin}_1^{*}
$$

The excited cinnamate can be represented by a triplet diradical structure:

$$
\mathrm{P_1{-}O{-}C(=O){-}\dot{C}H{-}\dot{C}H{-}Ph}
$$

### 4. Interchain radical addition

The excited cinnamate reacts with a suitably oriented, ground-state cinnamate group on a second polymer chain. Formation of the first intermolecular C–C bond produces a **1,4-diradical intermediate**:

```text
P₁–O–C(=O)–CH–CH•–Ph
            |
P₂–O–C(=O)–CH–CH•–Ph
```

### 5. Cyclobutane formation and crosslinking

Following conversion to a singlet-coupled diradical, the two remaining radical centers recombine, forming a second C–C bond and closing a four-membered ring.

```text
P₁–O–C(=O)–CH──CH–Ph
            │   │
P₂–O–C(=O)–CH──CH–Ph
```

This is one possible regioisomer of the cinnamate photodimer.

### Overall reaction

$$
\boxed{
\mathrm{Cin}_1+\mathrm{Cin}_2
\xrightarrow[\text{Michler's ketone}]{h\nu}
\text{Cyclobutane interchain crosslink}
}
$$

The five-step pathway was structurally verified: both cinnamate double bonds become single bonds, two new interchain C–C bonds form, and Michler’s ketone is regenerated. The excited-state energetics and spin-crossing probabilities remain assumptions rather than verified calculations.

**Consequence:** Repeated photocycloaddition creates a three-dimensional covalent polymer network, reducing solubility in the irradiated regions. This is the basis of the negative-working photoresist behavior of poly(vinyl cinnamate).

<details>
<summary>Starting pool, declared endpoint and event ledger</summary>

### Starting pool

Submitted SMILES · `*CC(OC(=O)/C=C/c1ccccc1)*.CN(C)c1ccc(C(=O)c2ccc(N(C)C)cc2)cc1`

Mapped structures in the initial material pool

`*[CH2:1][CH:2](*)[O:3][C:4](=[O:5])/[CH:6]=[CH:7]/[c:8]1[cH:9][cH:10][cH:11][cH:12][cH:13]1`

`[CH3:14][N:15]([CH3:16])[c:17]1[cH:18][cH:19][c:20]([C:21](=[O:22])[c:23]2[cH:24][cH:25][c:26]([N:27]([CH3:28])[CH3:29])[cH:30][cH:31]2)[cH:32][cH:33]1`

### Modelling assumptions

Assume initially trans cinnamates and unspecified backbone tacticity.

Model the requested interchain link by a new bond between two cinnamate alkene sites on distinct chains; the second chain is another copy of the polymer.

### Declared endpoint

- chain · `C(=O)-[CH]-[CH](-c1ccccc1)-[CH](-c1ccccc1)-[CH]-C(=O)`

### Event ledger

1. **hν · Absorption · π→π*** · ground → S* · 21, 22
2. **Intersystem crossing · π→π*** · S* → T* · 21, 22
3. **Energy transfer (spin flip)** · Excitation from step 1 · C6–C7 2→1 · C21–O22 1→2 · C6 unpaired e⁻ 0→1 · C7 unpaired e⁻ 0→1 · C21 unpaired e⁻ 1→0 · O22 unpaired e⁻ 1→0
4. **Radical 3-centre relay** · Excitation from step 1 · Form C6–C39 · C39–C40 2→1 · C6 unpaired e⁻ 1→0 · C40 unpaired e⁻ 0→1
5. **Homolysis ↔ recombination** · Form C7–C40 · C7 unpaired e⁻ 1→0 · C40 unpaired e⁻ 1→0

</details>
