# 21 · Acid hydrolysis of nylon 6

[All cases](../README.md)  ·  [Operation record](record.json)  ·  [← 20](../20/README.md)  ·  [22 →](../22/README.md)

**Answered** · declared target matched · 12 requests

## Original question

Consider nylon 6 (PA6) undergoing hydrolysis in acidic aqueous solution. Propose a plausible sequence of elementary reactions that cleaves a backbone amide bond.

## Retained pathway

![Retained events in sequence](path.svg)

Brackets with ‡ show proposed bond changes. Electronic labels describe the proposed states.

## First answer

Nylon 6 (PA6) undergoes acid-catalyzed hydrolysis through a **nucleophilic addition–elimination mechanism**, involving a tetrahedral intermediate followed by cleavage of the backbone amide C–N bond.

The repeating unit of PA6 is:

$$
\left[-\mathrm{NH-(CH_2)_5-C(=O)-}\right]_n
$$

Let $`\mathrm{R}`$ and $`\mathrm{R'}`$ represent the remaining polymer chain segments on either side of the amide bond undergoing hydrolysis.

## 1. Proposed elementary reaction sequence

### Step 1 — Protonation of the carbonyl oxygen

The carbonyl oxygen accepts a proton from hydronium.

$$
\mathrm{
R-C(=O)-NH-R' + H_3O^+
\rightleftharpoons
R-C(=OH^+)-NH-R' + H_2O
}
$$

Protonation increases the electrophilicity of the carbonyl carbon, making it more susceptible to nucleophilic attack.

### Step 2 — Nucleophilic attack by water

A water molecule attacks the carbonyl carbon while transferring a proton to a neighboring solvent water molecule.

$$
\begin{aligned}
&\mathrm{R-C(=OH^+)-NH-R' + 2H_2O}\\
&\qquad\rightleftharpoons
\mathrm{R-C(OH)_2-NH-R' + H_3O^+}
\end{aligned}
$$

The carbonyl π bond is broken, and a new C–O bond is formed, producing a **tetrahedral intermediate**.

```text
        OH
        |
 R — C — NH — R'
        |
        OH
```

### Step 3 — Protonation of the amide nitrogen

Hydronium transfers a proton to the nitrogen of the tetrahedral intermediate.

$$
\begin{aligned}
&\mathrm{R-C(OH)_2-NH-R' + H_3O^+}\\
&\qquad\rightleftharpoons
\mathrm{R-C(OH)_2-NH_2^+-R' + H_2O}
\end{aligned}
$$

```text
        OH
        |
 R — C — NH₂⁺ — R'
        |
        OH
```

Nitrogen protonation converts the nitrogen-containing group into a better leaving group, allowing it to depart as a neutral amine rather than an unfavorable amide anion.

### Step 4 — Collapse of the tetrahedral intermediate and chain scission

A hydroxyl oxygen reforms the carbonyl double bond while the C–N bond undergoes heterolytic cleavage. A neighboring water molecule accepts the hydroxyl proton.

$$
\begin{aligned}
&\mathrm{R-C(OH)_2-NH_2^+-R' + H_2O}\\
&\qquad\longrightarrow
\mathrm{R-C(=O)-OH + H_2N-R' + H_3O^+}
\end{aligned}
$$

**This is the elementary step responsible for polymer backbone scission.**

It produces:

- A carboxylic acid chain end ($`\mathrm{-COOH}`$).
- An amino chain end ($`\mathrm{-NH_2}`$).
- Regenerated hydronium.

In acidic aqueous solution, the newly formed amino end will predominantly exist in its protonated ammonium form, $`\mathrm{-NH_3^+}`$.

## 2. Overall hydrolysis reaction

The net hydrolysis reaction, before accounting for final amine protonation, is:

$$
\boxed{
\mathrm{
R-C(=O)-NH-R' + H_2O
\xrightarrow{H^+}
R-COOH + H_2N-R'
}
}
$$

For PA6 specifically:

```text
…–NH–(CH₂)₅–C(=O)–NH–(CH₂)₅–C(=O)–…
                  ↑
           Bond cleaved

                H₂O, H⁺
                   ↓

…–NH–(CH₂)₅–COOH  +  H₂N–(CH₂)₅–C(=O)–…
```

## 3. Mechanism verification

The four proposed elementary steps were checked using an explicit PA6 backbone segment, water and hydronium.

| Step | Principal chemical change | Status |
|---|---|---|
| 1 | Carbonyl oxygen protonation | Verified |
| 2 | Water addition and tetrahedral intermediate formation | Verified |
| 3 | Nitrogen protonation | Verified |
| 4 | C–N cleavage and carbonyl reformation | Verified |

The pathway confirms cleavage of the designated backbone amide bond (C7–N24), with conservation of atoms and electric charge. This establishes structural and electronic bookkeeping consistency, not activation barriers or a unique kinetic mechanism.

## 4. Consequences for PA6 degradation

Each hydrolytic chain-scission event increases the number of polymer molecules by one and generates two new chain ends. Repeated hydrolysis consequently leads to:

- Decreasing number-average molecular weight.
- Increasing concentrations of carboxyl and amino end groups.
- Reduction in mechanical strength and melt viscosity.
- Eventual formation of 6-aminohexanoic acid (ε-aminocaproic acid), predominantly in its protonated amino form under acidic conditions, upon complete hydrolysis.

The central mechanistic feature is therefore **acid-assisted water addition followed by protonation of nitrogen and heterolytic C–N bond cleavage**, rather than direct homolytic or radical backbone scission.

<details>
<summary>Starting pool, declared endpoint and event ledger</summary>

### Starting pool

Submitted SMILES · `*NCCCCCC(=O)*.O.[OH3+]`

Mapped structures in the initial material pool

`*[N:1]([CH2:2][CH2:3][CH2:4][CH2:5][CH2:6][C:7](*)=[O:8])[H:11]`

`[O:9]([H:12])[H:13]`

`[O+:10]([H:14])([H:15])[H:16]`

### Modelling assumptions

Hydronium represents the acid; its spectator counterion is omitted.

### Declared endpoint

- cleaved · `[C:1](=O)-[NH:2]`

### Event ledger

1. **Closed-shell 3-centre relay** · Form O8–H14 · Break O10–H14 · O8 charge 0→1 · O10 charge 1→0
2. **Open-chain 4-bond concerted** · C7–O8 2→1 · Form C7–O9 · Break O9–H12 · Form O10–H12 · O8 charge 1→0 · O10 charge 0→1
3. **Closed-shell 3-centre relay** · Break O10–H12 · Form H12–N24 · O10 charge 1→0 · N24 charge 0→1
4. **Open-chain 4-bond concerted** · C7–O8 1→2 · Break C7–N24 · Break O8–H14 · Form O10–H14 · O10 charge 0→1 · N24 charge 1→0

</details>
