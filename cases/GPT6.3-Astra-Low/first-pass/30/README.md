# 30 · Phenoxide end formation in bisphenol A polycarbonate

[All cases](../README.md)  ·  [Operation record](record.json)  ·  [← 29](../29/README.md)  ·  [31 →](../31/README.md)

**Answered** · declared target matched · 8 requests

## Original question

Consider bisphenol-A polycarbonate undergoing hydrolysis in alkaline aqueous solution. Propose a plausible sequence of elementary reactions that cleaves a carbonate linkage and gives a polymer fragment bearing a phenoxide terminus.

## Retained pathway

![Retained events in sequence](path.svg)

Brackets with ‡ show proposed bond changes. Electronic labels describe the proposed states.

## First answer

Alkaline hydrolysis of bisphenol-A polycarbonate can proceed through a **nucleophilic acyl substitution mechanism (addition–elimination)** at the carbonate linkage, resulting in polymer chain scission.

Let $`P_L`$ and $`P_R`$ represent the remaining polymer chains, and $`\mathrm{Ar}`$ represent the aromatic rings of the bisphenol-A residues.

### Step 1: Nucleophilic attack by hydroxide

The hydroxide ion attacks the electrophilic carbonyl carbon of the carbonate linkage. Simultaneously, the carbonyl π electrons move onto the carbonyl oxygen, forming a negatively charged tetrahedral intermediate.

$$
\begin{aligned}
&\mathrm{P_L{-}Ar{-}O{-}C(=O){-}O{-}Ar{-}P_R}
+\mathrm{OH^-}\\
&\qquad\longrightarrow
\mathrm{P_L{-}Ar{-}O{-}C(O^-)(OH){-}O{-}Ar{-}P_R}
\end{aligned}
$$

**Electron movement:**
- A lone pair on hydroxide forms a bond with the carbonate carbon.
- The carbonyl π bond breaks, producing an oxyanion.

### Step 2: Collapse of the tetrahedral intermediate

The negatively charged oxygen reforms the carbonyl double bond. Simultaneously, one carbonate carbon–oxygen bond breaks heterolytically, releasing a polymer fragment with a phenoxide terminus.

$$
\begin{aligned}
&\mathrm{P_L{-}Ar{-}O{-}C(O^-)(OH){-}O{-}Ar{-}P_R}\\
&\qquad\longrightarrow
\mathrm{P_L{-}Ar{-}O{-}C(=O){-}OH}\\
&\qquad\quad+\mathrm{^{-}O{-}Ar{-}P_R}
\end{aligned}
$$

This elimination is plausible because the departing phenoxide ion is resonance-stabilized by its aromatic ring and solvated by the aqueous medium.

### Overall reaction

$$
\boxed{
\begin{aligned}
&\mathrm{P_L{-}Ar{-}O{-}C(=O){-}O{-}Ar{-}P_R}
+\mathrm{OH^-}\\
&\longrightarrow
\mathrm{P_L{-}Ar{-}O{-}C(=O){-}OH}
+\mathrm{^{-}O{-}Ar{-}P_R}
\end{aligned}
}
$$

The immediate products are:

- **A polymer fragment bearing a phenoxide terminus** ($`\mathrm{-Ar{-}O^-}`$).
- A polymer fragment bearing a carbonic acid monoester terminus ($`\mathrm{-Ar{-}O{-}C(=O){-}OH}`$), which can undergo further reactions under alkaline conditions.

### Mechanistic verification

Both elementary steps were structurally verified in the polymer model:

| Step | Bond changes | Result |
|---|---|---|
| 1 | C14–O20 formed; C14=O15 reduced to a single bond | Tetrahedral oxyanion |
| 2 | C14=O15 restored; C14–O41 cleaved | Chain scission and phenoxide formation |

The resulting oxygen O41 retains its bond to aromatic carbon C40 and carries a formal charge of −1, confirming the requested phenoxide terminus.

The two-step pathway conserves atoms and charge. Its structural verification establishes mechanistic consistency, rather than an experimentally determined activation barrier or rate. Subsequent proton-transfer equilibria will depend on the solution pH.

<details>
<summary>Starting pool, declared endpoint and event ledger</summary>

### Starting pool

Submitted SMILES · `*Oc1ccc(C(C)(C)c2ccc(OC(=O)*)cc2)cc1.[OH-].O`

Mapped structures in the initial material pool

`*[O:1][c:2]1[cH:3][cH:4][c:5]([C:6]([CH3:7])([CH3:8])[c:9]2[cH:10][cH:11][c:12]([O:13][C:14](*)=[O:15])[cH:16][cH:17]2)[cH:18][cH:19]1`

`[O-:20][H:22]`

`[O:21]([H:23])[H:24]`

### Modelling assumptions

Hydroxide represents the base; spectator counterions are omitted.

### Declared endpoint

- cleaved · `c[O:1][C:2](=O)[O:3]c`
- chain · `c-[O-;H0]`

### Event ledger

1. **Closed-shell 3-centre relay** · C14–O15 2→1 · Form C14–O20 · O15 charge 0→-1 · O20 charge -1→0
2. **Closed-shell 3-centre relay** · C14–O15 1→2 · Break C14–O41 · O15 charge -1→0 · O41 charge 0→-1

</details>
