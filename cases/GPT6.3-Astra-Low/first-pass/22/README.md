# 22 · Acid hydrolysis of MDI-based polyurethane

[All cases](../README.md)  ·  [Operation record](record.json)  ·  [← 21](../21/README.md)  ·  [23 →](../23/README.md)

**Answered** · declared target matched · 11 requests

## Original question

Consider a polyurethane made from 4,4′-methylene diphenyl diisocyanate (MDI) and 1,4-butanediol undergoing hydrolysis in acidic aqueous solution. Propose a plausible sequence of elementary reactions that cleaves a urethane linkage.

## Retained pathway

![Retained events in sequence](path.svg)

Brackets with ‡ show proposed bond changes. Electronic labels describe the proposed states.

## First answer

A plausible mechanism for the hydrolysis of an MDI–1,4-butanediol polyurethane in acidic aqueous solution is **acid-catalyzed nucleophilic acyl substitution**, proceeding through a tetrahedral intermediate followed by cleavage of the urethane acyl–oxygen bond.

## 1. Starting polymer structure

The idealized repeating unit is

$$
\left[
-\mathrm{O-(CH_2)_4-O-C(=O)-NH-C_6H_4-CH_2-C_6H_4-NH-C(=O)-}
\right]_n
$$

For simplicity, represent the urethane linkage undergoing hydrolysis as

$$
\mathrm{Ar-NH-C(=O)-O-R}
$$

where:

- $`\mathrm{Ar}`$ represents the MDI-derived aromatic polymer fragment.
- $`\mathrm{R}`$ represents the 1,4-butanediol-derived polymer fragment, $`\mathrm{(CH_2)_4-O-\cdots}`$.

## 2. Proposed elementary reaction mechanism

### Step 1 — Protonation of the carbonyl oxygen

Hydronium transfers a proton to the urethane carbonyl oxygen.

$$
\mathrm{Ar-NH-C(=O)-O-R + H_3O^+}
\rightleftharpoons
\mathrm{Ar-NH-C(=OH^+)-O-R + H_2O}
$$

Protonation increases the electrophilicity of the carbonyl carbon, facilitating nucleophilic attack by water.

### Step 2 — Nucleophilic attack by water

A water molecule attacks the activated carbonyl carbon. The carbonyl $`\pi`$ electrons move onto oxygen, while another water molecule accepts a proton from the attacking water.

$$
\begin{aligned}
&\mathrm{Ar-NH-C(=OH^+)-O-R + 2H_2O}\\
&\quad\rightleftharpoons
\mathrm{Ar-NH-C(OH)_2-O-R + H_3O^+}
\end{aligned}
$$

This produces a **tetrahedral intermediate**:

```text
          OH
          |
Ar–NH — C — O–R
          |
          OH
```

### Step 3 — Protonation of the leaving group

Hydronium protonates the alkoxy oxygen associated with the butanediol segment.

$$
\begin{aligned}
&\mathrm{Ar-NH-C(OH)_2-O-R + H_3O^+}\\
&\quad\rightleftharpoons
\mathrm{Ar-NH-C(OH)_2-O^{+}(H)-R + H_2O}
\end{aligned}
$$

The protonated alkoxy group can now leave as a neutral alcohol rather than an unfavorable alkoxide ion.

### Step 4 — Collapse of the tetrahedral intermediate and chain scission

A hydroxyl oxygen reforms the carbonyl double bond while the acyl–oxygen bond breaks. A water molecule simultaneously accepts a proton, regenerating hydronium.

$$
\begin{aligned}
&\mathrm{Ar-NH-C(OH)_2-O^{+}(H)-R + H_2O}\\
&\quad\longrightarrow
\mathrm{Ar-NH-C(=O)-OH + HO-R + H_3O^+}
\end{aligned}
$$

**This is the polymer chain-scission step.**

It generates two polymer fragments:

- An MDI-derived **carbamic acid chain end**, $`\mathrm{Ar-NH-COOH}`$.
- A butanediol-derived **hydroxyl chain end**, $`\mathrm{HO-(CH_2)_4-O-\cdots}`$.

## 3. Overall hydrolysis reaction

The net reaction for the four elementary steps is

$$
\boxed{
\mathrm{Ar-NH-COO-R + H_2O
\xrightarrow{H^+}
Ar-NH-COOH + HO-R}
}
$$

The carbamic acid is generally unstable and can subsequently undergo decarboxylation:

$$
\mathrm{Ar-NH-COOH \rightarrow Ar-NH_2 + CO_2}
$$

Thus, the expected overall degradation chemistry, including subsequent decarboxylation, is

$$
\boxed{
\mathrm{Ar-NH-COO-R + H_2O
\xrightarrow{H^+}
Ar-NH_2 + HO-R + CO_2}
}
$$

In sufficiently acidic solution, the resulting aromatic amine will predominantly exist in its protonated form, $`\mathrm{Ar-NH_3^+}`$.

## 4. Mechanism verification

The four-step hydrolysis pathway was structurally verified using the explicit MDI–1,4-butanediol polyurethane repeat unit.

| Step | Elementary event | Principal bond change |
|---|---|---|
| 1 | Carbonyl protonation | Formation of O15–H32 |
| 2 | Water addition and proton transfer | Formation of C14–O26 |
| 3 | Leaving-group protonation | Formation of O16–H30 |
| 4 | Tetrahedral intermediate collapse | **Cleavage of C14–O16** |

All four steps conserve atoms and charge, and the hydronium catalyst is regenerated. The requested urethane cleavage was confirmed. Subsequent decarboxylation is an expected downstream reaction, not part of the four verified steps.

This is a chemically plausible pathway rather than a demonstration that it is kinetically dominant. The activation barriers and competition with alternative pathways, including urethane C–N cleavage, have not been established.

<details>
<summary>Starting pool, declared endpoint and event ledger</summary>

### Starting pool

Submitted SMILES · `*C(=O)Nc1ccc(Cc2ccc(NC(=O)OCCCCO*)cc2)cc1.O.[OH3+]`

Mapped structures in the initial material pool

`*[C:1](=[O:2])[N:3]([c:4]1[cH:5][cH:6][c:7]([CH2:8][c:9]2[cH:10][cH:11][c:12]([N:13]([C:14](=[O:15])[O:16][CH2:17][CH2:18][CH2:19][CH2:20][O:21]*)[H:29])[cH:22][cH:23]2)[cH:24][cH:25]1)[H:28]`

`[O:26]([H:30])[H:31]`

`[O+:27]([H:32])([H:33])[H:34]`

### Modelling assumptions

Use an ideal linear alternating polyurethane.

Represent aqueous acid by hydronium with spectator counterion omitted.

Consider cleavage of the acyl–oxygen bond as one possible route.

### Declared endpoint

- cleaved · `N[C:1](=O)[O:2]C`

### Event ledger

1. **Closed-shell 3-centre relay** · Form O15–H32 · Break O27–H32 · O15 charge 0→1 · O27 charge 1→0
2. **Open-chain 4-bond concerted** · C14–O15 2→1 · Form C14–O26 · Break O26–H30 · Form O27–H30 · O15 charge 1→0 · O27 charge 0→1
3. **Closed-shell 3-centre relay** · Form O16–H30 · Break O27–H30 · O16 charge 0→1 · O27 charge 1→0
4. **Open-chain 4-bond concerted** · C14–O15 1→2 · Break C14–O16 · Break O15–H32 · Form O27–H32 · O16 charge 1→0 · O27 charge 0→1

</details>
