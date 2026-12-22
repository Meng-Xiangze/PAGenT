# 31 · Alkaline hydrolysis of PBAT

[All cases](../README.md)  ·  [Operation record](record.json)  ·  [← 30](../30/README.md)  ·  [32 →](../32/README.md)

**Answered** · declared target matched · 8 requests

## Original question

Consider poly(butylene adipate-co-terephthalate) (PBAT) undergoing hydrolysis in alkaline aqueous solution. Propose a plausible sequence of elementary reactions that cleaves one backbone ester linkage.

## Retained pathway

![Retained events in sequence](path.svg)

Brackets with ‡ show proposed bond changes. Electronic labels describe the proposed states.

## First answer

PBAT undergoes alkaline hydrolysis through **nucleophilic acyl substitution (saponification)** of its backbone ester linkages. A plausible mechanism involves hydroxide attack, formation of a tetrahedral intermediate, and subsequent ester bond cleavage assisted by water.

## 1. Select a backbone ester linkage

Consider a representative PBAT chain segment containing adipate and terephthalate units:

$$
\mathrm{
\cdots-O-C(=O)-(CH_2)_4-
\underbrace{C(=O)-O}_{\text{ester linkage}}
-(CH_2)_4-O-C(=O)-C_6H_4-C(=O)-O-\cdots
}
$$

For simplicity, represent the selected ester linkage as:

$$
\mathrm{P_1-C(=O)-O-P_2}
$$

where $`P_1`$ and $`P_2`$ represent the remaining portions of the polymer chain.

## 2. Elementary reaction sequence

### Step 1 — Nucleophilic attack by hydroxide

The hydroxide ion attacks the electrophilic carbonyl carbon of the ester. Simultaneously, the carbonyl π electrons move onto the carbonyl oxygen, forming a negatively charged tetrahedral intermediate.

$$
\mathrm{
P_1-C(=O)-O-P_2 + OH^-
\longrightarrow
P_1-C(O^-)(OH)-O-P_2
}
$$

**Bond changes:**
- Formation of a C–O bond between hydroxide and the carbonyl carbon.
- Conversion of the C=O double bond into a C–O⁻ single bond.

### Step 2 — Water-assisted collapse and ester cleavage

The tetrahedral intermediate collapses through a water-assisted proton relay. A neighboring water molecule donates a proton to the departing ester oxygen while accepting a proton from the newly introduced hydroxyl group.

Simultaneously, a carbonyl double bond forms and the ester acyl–oxygen bond breaks.

$$
\begin{aligned}
&\mathrm{P_1-C(O^-)(OH)-O-P_2 + H_2O}\\
&\qquad\longrightarrow
\mathrm{P_1-COO^- + HO-P_2 + H_2O}
\end{aligned}
$$

This concerted, six-centre proton-transfer pathway avoids the need to release a free alkoxide intermediate.

**Bond changes:**
- Cleavage of the backbone ester C–O bond.
- Reformation of a carbonyl double bond.
- Proton transfer through the assisting water molecule.
- Formation of a hydroxyl-terminated polymer fragment.

## 3. Overall reaction

$$
\boxed{
\mathrm{
P_1-C(=O)-O-P_2 + OH^-
\longrightarrow
P_1-COO^- + HO-P_2
}
}
$$

For the selected PBAT segment, the resulting fragments are:

**Fragment 1 — Carboxylate-terminated chain**

$$
\mathrm{\cdots-O-C(=O)-(CH_2)_4-COO^-}
$$

**Fragment 2 — Hydroxyl-terminated chain**

$$
\mathrm{HO-(CH_2)_4-O-C(=O)-C_6H_4-C(=O)-O-\cdots}
$$

## 4. Mechanistic consequences

| Property | Result |
|---|---|
| Reaction type | Alkaline ester hydrolysis (saponification) |
| Nucleophile | $`\mathrm{OH^-}`$ |
| Intermediate | Tetrahedral oxyanion |
| Bond cleaved | Ester acyl–oxygen bond |
| New chain ends | Carboxylate and hydroxyl |
| Hydroxide consumption | One equivalent per ester cleavage |
| Effect on polymer | Backbone chain scission and reduced molecular weight |

**Mechanism verification:** Both elementary steps were structurally verified, including cleavage of the selected backbone bond (C8–O10), conservation of atoms and charge, and formation of two separate polymer fragments. The water-assisted pathway is chemically plausible, although its activation barrier and kinetic preference over alternative proton-transfer pathways have not been established specifically for PBAT.

<details>
<summary>Starting pool, declared endpoint and event ledger</summary>

### Starting pool

Submitted SMILES · `*OC(=O)CCCCC(=O)OCCCCOC(=O)c1ccc(C(=O)O*)cc1.O.[OH-]`

Mapped structures in the initial material pool

`*[O:1][C:2](=[O:3])[CH2:4][CH2:5][CH2:6][CH2:7][C:8](=[O:9])[O:10][CH2:11][CH2:12][CH2:13][CH2:14][O:15][C:16](=[O:17])[c:18]1[cH:19][cH:20][c:21]([C:22](=[O:23])[O:24]*)[cH:25][cH:26]1`

`[O:27]([H:29])[H:30]`

`[O-:28][H:31]`

### Modelling assumptions

Choose an accessible adipate–butylene ester in a local adipate–butylene–terephthalate sequence without assuming periodicity.

Omit spectator counterions.

### Declared endpoint

- cleaved · `[C:1](=O)-[O:2]-C`

### Event ledger

1. **Closed-shell 3-centre relay** · C8–O9 2→1 · Form C8–O28 · O9 charge 0→-1 · O28 charge -1→0
2. **6-centre cyclic concerted** · Break C8–O10 · C8–O28 1→2 · Form O10–H29 · Break O27–H29 · Form O27–H31 · Break O28–H31

</details>
