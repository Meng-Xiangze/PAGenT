# 29 · Terephthalate release from PET in base

[All cases](../README.md)  ·  [Operation record](record.json)  ·  [← 28](../28/README.md)  ·  [30 →](../30/README.md)

**Answered** · declared target matched · 12 requests

## Original question

Consider poly(ethylene terephthalate) (PET) undergoing hydrolysis in alkaline aqueous solution. Propose a plausible sequence of elementary reactions that releases free terephthalate.

## Retained pathway

![Retained events in sequence](path.svg)

Brackets with ‡ show proposed bond changes. Electronic labels describe the proposed states.

## First answer

PET undergoes alkaline hydrolysis through **base-promoted nucleophilic acyl substitution (saponification)**. To release one free terephthalate ion, both ester bonds connecting the same terephthaloyl unit to the polymer backbone must be cleaved.

A plausible mechanism consists of four elementary reactions involving two hydroxide ions and water-assisted proton transfer.

## 1. Starting structure

Consider a segment of the PET backbone:

$$
\mathrm{R{-}O{-}C(=O){-}C_6H_4{-}C(=O){-}O{-}R'}
$$

where $`R`$ and $`R'`$ represent the remaining polymer chains, and the two carbonyl substituents are in the para position.

## 2. Elementary reaction sequence

### Step 1 — Nucleophilic attack by hydroxide

A hydroxide ion attacks the electrophilic carbonyl carbon of the first ester. The carbonyl π electrons move onto the carbonyl oxygen, forming a negatively charged tetrahedral intermediate.

$$
\begin{aligned}
&\mathrm{R{-}O{-}C(=O){-}C_6H_4{-}COOR' + OH^-}\\
&\quad\longrightarrow\\
&\mathrm{R{-}O{-}C(OH)(O^-){-}C_6H_4{-}COOR'}
\end{aligned}
$$

**Bond changes:**
- Formation of a C–O bond with hydroxide.
- Conversion of the carbonyl C=O bond into a C–O⁻ bond.

### Step 2 — Collapse of the tetrahedral intermediate

The tetrahedral intermediate collapses, cleaving the first ester acyl–oxygen bond. A water molecule mediates proton transfer from the newly introduced hydroxyl group to the departing polymer oxygen.

$$
\begin{aligned}
&\mathrm{R{-}O{-}C(OH)(O^-){-}C_6H_4{-}COOR'}\\
&\quad\xrightarrow{\mathrm{H_2O}}\\
&\mathrm{R{-}OH + {}^-OOC{-}C_6H_4{-}COOR'}
\end{aligned}
$$

This produces:
- A hydroxyl-terminated polymer fragment.
- A monoester of terephthalate containing one carboxylate group.

The water molecule acts as a proton shuttle and is regenerated.

### Step 3 — Hydroxide attack on the second ester

A second hydroxide ion attacks the remaining ester carbonyl, producing another tetrahedral intermediate.

$$
\begin{aligned}
&\mathrm{{}^-OOC{-}C_6H_4{-}C(=O){-}OR' + OH^-}\\
&\quad\longrightarrow\\
&\mathrm{{}^-OOC{-}C_6H_4{-}C(OH)(O^-){-}OR'}
\end{aligned}
$$

The intermediate now carries an overall charge of $`-2`$.

### Step 4 — Second ester cleavage and terephthalate release

The second tetrahedral intermediate collapses through an analogous water-assisted proton-transfer mechanism.

$$
\begin{aligned}
&\mathrm{{}^-OOC{-}C_6H_4{-}C(OH)(O^-){-}OR'}\\
&\quad\xrightarrow{\mathrm{H_2O}}\\
&\mathrm{{}^-OOC{-}C_6H_4{-}COO^- + R'{-}OH}
\end{aligned}
$$

The terephthalate dianion is now completely detached from the polymer backbone.

## 3. Overall reaction

$$
\boxed{
\begin{aligned}
&\mathrm{R{-}OOC{-}C_6H_4{-}COO{-}R' + 2OH^-}\\
&\quad\longrightarrow\\
&\mathrm{R{-}OH + {}^-OOC{-}C_6H_4{-}COO^- + R'{-}OH}
\end{aligned}
}
$$

The released product is **free terephthalate**, $`\mathrm{C_8H_4O_4^{2-}}`$.

For complete alkaline depolymerization of PET, neglecting end-group corrections, the overall reaction is:

$$
\mathrm{
(C_{10}H_8O_4)_n + 2n\,OH^-
\longrightarrow
n\,C_8H_4O_4^{2-}
+ n\,HOCH_2CH_2OH
}
$$

The final products are terephthalate and ethylene glycol.

## 4. Mechanistic verification

The four-step pathway was structurally verified using two adjacent PET repeat units.

| Step | Elementary reaction | Verified bond changes |
|---|---|---|
| 1 | First hydroxide addition | C5–O15 forms; C5=O6 becomes single |
| 2 | First ester cleavage | C5–O4 breaks; C5=O15 forms; O4 is protonated |
| 3 | Second hydroxide addition | C11–O16 forms; C11=O12 becomes single |
| 4 | Second ester cleavage | C11–O27 breaks; C11=O16 forms; O27 is protonated |

The pathway conserves atoms and formal charge and produces exactly one independent terephthalate dianion and two hydroxyl-terminated polymer fragments.

The water-assisted collapse is a plausible elementary mechanism in aqueous solution because it allows proton transfer through a six-centre arrangement rather than a strained direct proton transfer. However, the structural verification does not establish activation barriers or prove that this pathway is kinetically dominant.

**The key driving force** is the formation of resonance-stabilized carboxylate groups under alkaline conditions, which makes ester hydrolysis effectively irreversible under these conditions.

<details>
<summary>Starting pool, declared endpoint and event ledger</summary>

### Starting pool

Submitted SMILES · `*OCCOC(=O)c1ccc(C(=O)*)cc1.[OH-].[OH-].O`

Mapped structures in the initial material pool

`*[O:1][CH2:2][CH2:3][O:4][C:5](=[O:6])[c:7]1[cH:8][cH:9][c:10]([C:11](*)=[O:12])[cH:13][cH:14]1`

`[O-:15][H:18]`

`[O-:16][H:19]`

`[O:17]([H:20])[H:21]`

### Modelling assumptions

Free terephthalate is the dianion under alkaline conditions.

Two hydroxide equivalents are available, with spectator counterions omitted.

### Declared endpoint

- free · `O=C([O-])c1ccc(C(=O)[O-])cc1`

### Event ledger

1. **Closed-shell 3-centre relay** · C5–O6 2→1 · Form C5–O15 · O6 charge 0→-1 · O15 charge -1→0
2. **6-centre cyclic concerted** · Break O4–C5 · Form O4–H20 · C5–O15 1→2 · Break O15–H18 · Form O17–H18 · Break O17–H20
3. **Closed-shell 3-centre relay** · C11–O12 2→1 · Form C11–O16 · O12 charge 0→-1 · O16 charge -1→0
4. **6-centre cyclic concerted** · C11–O16 1→2 · Break C11–O27 · Break O16–H19 · Form O17–H19 · Break O17–H21 · Form H21–O27

</details>
