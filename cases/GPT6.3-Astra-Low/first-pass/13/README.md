# 13 · Acetic acid elimination from PVAc

[All cases](../README.md)  ·  [Operation record](record.json)  ·  [← 12](../12/README.md)  ·  [14 →](../14/README.md)

**Answered** · declared target matched · 5 requests

## Original question

Consider poly(vinyl acetate) (PVAc) heated in the dark without oxygen or added reagents. Propose a plausible elementary pathway that releases a free, closed-shell acetic acid molecule and leaves an unsaturation on the polymer backbone.

## Retained pathway

![Retained events in sequence](path.svg)

Brackets with ‡ show proposed bond changes. Electronic labels describe the proposed states.

## First answer

A plausible pathway is **concerted thermal deacetylation via a six-membered cyclic transition state**, also known as an intramolecular ester pyrolysis ($`E_i`$ elimination).

### 1. Overall reaction

$$
\boxed{
\mathrm{
{-}CH_2{-}CH(OCOCH_3){-}
\xrightarrow{\Delta}
{-}CH{=}CH{-}
+
CH_3COOH
}
}
$$

The polymer backbone remains intact, while a pendant acetate group is eliminated as neutral acetic acid.

### 2. Elementary mechanism

The acetate group adopts a conformation that allows its carbonyl oxygen to approach a β-hydrogen on the adjacent backbone methylene carbon.

The six-membered transition-state arrangement is:

```text
          H ····· O
         /        ║
   — CH₂ — CH     C—CH₃
            \    /
              O
```

Three electron-pair movements occur **simultaneously**:

1. **Hydrogen transfer:** The ester carbonyl π electrons form an O–H bond with the adjacent backbone β-hydrogen.
2. **Alkene formation:** The breaking C–H bond supplies the electrons that form the backbone C=C π bond.
3. **Acetate elimination:** The backbone C–O bond breaks, and its electron pair forms the new carbonyl π bond of acetic acid.

These changes constitute a single concerted elementary step, rather than three successive intermediates.

### 3. Verified bond changes

Using the numbered PVAc segment:

$$
\mathrm{
{-}C_1H_2{-}C_2H
(O_3{-}C_4(=O_5){-}C_6H_3){-}
}
$$

| Bond | Initial order | Final order |
|---|---:|---:|
| C₁–H₇ | 1 | 0 |
| C₁–C₂ | 1 | 2 |
| C₂–O₃ | 1 | 0 |
| O₃–C₄ | 1 | 2 |
| C₄–O₅ | 2 | 1 |
| O₅–H₇ | 0 | 1 |

The original ester carbonyl oxygen becomes the hydroxyl oxygen of acetic acid, while the original ester linkage oxygen becomes its carbonyl oxygen.

### 4. Why this pathway is plausible

- It is a thermally accessible type of intramolecular ester elimination.
- It requires no molecular oxygen, irradiation, catalyst, or external hydrogen donor.
- It avoids the formation of isolated ions or radical intermediates.
- Repeated elimination at neighboring repeat units can generate conjugated polyene sequences, characteristic of PVAc thermal degradation.

### 5. Structural verification

The mechanism was successfully verified in **one elementary step**.

| Requirement | Result |
|---|---|
| Free acetic acid molecule | Verified |
| Backbone C=C unsaturation | Verified |
| Closed-shell products | Verified |
| Atom and charge conservation | Verified |
| Polymer backbone continuity | Preserved |
| Additional reagents or photons | None |

The structural verification establishes the correct products and electron bookkeeping, although it does not establish the activation barrier or prove kinetic dominance over competing thermal pathways.

**Conclusion:** A concerted six-centre syn elimination is a chemically plausible elementary mechanism for oxygen-free thermal deacetylation of PVAc.

<details>
<summary>Starting pool, declared endpoint and event ledger</summary>

### Starting pool

Submitted SMILES · `*CC(OC(=O)C)*`

Mapped structures in the initial material pool

`*[CH2:1][CH:2](*)[O:3][C:4](=[O:5])[CH3:6]`

### Modelling assumptions

The PVAc is head-to-tail with unspecified tacticity.

### Declared endpoint

- free · `CC(=O)O`
- chain · `[CH]=[CH]`

### Event ledger

1. **6-centre cyclic concerted** · C1–C2 1→2 · Break C2–O3 · O3–C4 1→2 · C4–O5 2→1 · Form O5–H7 · C1 implicit H 2→1

</details>
