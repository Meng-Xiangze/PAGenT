# 11 · PET scission to vinyl ester and acid ends

[All cases](../README.md)  ·  [Operation record](record.json)  ·  [← 10](../10/README.md)  ·  [12 →](../12/README.md)

**Answered** · declared target matched · 6 requests

## Original question

Poly(ethylene terephthalate) is heated in the dark without oxygen. Propose a plausible elementary pathway by which a backbone ester linkage is cleaved, giving a vinyl ester chain end and a carboxylic acid chain end.

## Retained pathway

![Retained events in sequence](path.svg)

Brackets with ‡ show proposed bond changes. Electronic labels describe the proposed states.

## First answer

A plausible pathway is **thermal β-hydrogen elimination through a six-membered cyclic transition state** (an $`E_i`$ elimination). This is a non-radical mechanism for the thermal degradation of PET.

### 1. Overall reaction

Consider the following segment of the PET backbone, where $`P`$ and $`P'`$ represent the remaining polymer chains:

$$
\begin{aligned}
&\mathrm{P{-}C(=O){-}O{-}CH_2{-}CH_2{-}O{-}C(=O){-}P'}\\
&\qquad\xrightarrow{\Delta}\\
&\underbrace{\mathrm{P{-}C(=O){-}OH}}_{\text{Carboxylic acid chain end}}
+
\underbrace{\mathrm{CH_2{=}CH{-}O{-}C(=O){-}P'}}_{\text{Vinyl ester chain end}}
\end{aligned}
$$

### 2. Elementary mechanism

The polymer segment adopts a conformation that permits a six-membered cyclic transition state:

```text
              O ····· H
              ║       |
         P — C        CH—O—C(=O)—P′
              \       |
               O ——— CH₂
```

Three electron-pair movements occur **simultaneously**:

1. The ester carbonyl π electrons form an O–H bond with the β-hydrogen.
2. The β-C–H bond electrons form a C=C double bond between the two ethylene carbons.
3. The ester O–CH₂ bond breaks, and its electrons form the new carbonyl π bond.

This concerted rearrangement cleaves the polymer backbone in a single elementary step.

### 3. Mechanistic characteristics

| Property | Description |
|---|---|
| Reaction type | Intramolecular thermal β-elimination |
| Transition state | Six-membered cyclic |
| Elementary steps | 1 |
| Radical intermediates | None required |
| Ionic intermediates | None required |
| Oxygen or light | Not required |
| Products | One vinyl ester and one carboxylic acid chain end |

### 4. Structural verification

The atom-mapped pathway was successfully verified:

- **Chain scission:** O10–C11 bond broken.
- **Hydrogen transfer:** H29 transferred from C12 to O9.
- **Alkene formation:** C11–C12 converted to C11=C12.
- **Carbonyl rearrangement:** C8=O9 converted to C8–O9H, while C8–O10 becomes C8=O10.
- **Mass and charge:** Conserved.

Both requested chain-end structures were confirmed on separate polymer fragments.

**Conclusion:** Concerted six-centre β-hydrogen elimination provides a chemically plausible explanation for PET chain scission under anaerobic thermal conditions, without involving photochemistry, oxidation or hydrolysis. The structural verification establishes the consistency of the pathway, although its activation barrier and kinetic dominance have not been determined.

<details>
<summary>Starting pool, declared endpoint and event ledger</summary>

### Starting pool

Submitted SMILES · `*OC(=O)c1ccc(C(=O)OCC*)cc1`

Mapped structures in the initial material pool

`*[O:1][C:2](=[O:3])[c:4]1[cH:5][cH:6][c:7]([C:8](=[O:9])[O:10][CH2:11][CH2:12]*)[cH:13][cH:14]1`

### Modelling assumptions

Model an internal linkage in linear PET with no added reagents.

### Declared endpoint

- cleaved · `[C:1](=O)[O:2][CH2:3]`
- chain · `cC(=O)O[CH]=[CH2]`
- chain · `cC(=O)[OH]`

### Event ledger

1. **6-centre cyclic concerted** · C8–O9 2→1 · C8–O10 1→2 · Form O9–H29 · Break O10–C11 · C11–C12 1→2 · C12 implicit H 2→1

</details>
