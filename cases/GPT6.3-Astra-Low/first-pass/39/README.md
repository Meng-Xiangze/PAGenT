# 39 · Autocatalytic acetic acid elimination from PVAc

[All cases](../README.md)  ·  [Operation record](record.json)  ·  [← 38](../38/README.md)  ·  [40 →](../40/README.md)

**Answered** · declared target matched · 5 requests

## Original question

Poly(vinyl acetate) (PVAc), repeating unit –CH2–CH(OCOCH3)–, is heated under nitrogen, with no O2, in the presence of a trace of acetic acid already formed. Propose a plausible elementary pathway that forms a C=C bond on the polymer backbone and releases a free acetic acid molecule, so that acetic acid is still present at the end.

## Retained pathway

![Retained events in sequence](path.svg)

Brackets with ‡ show proposed bond changes. Electronic labels describe the proposed states.

## First answer

A plausible pathway is **acetic-acid-assisted thermal deacetylation through a concerted six-membered cyclic transition state**. The pre-existing acetic acid acts as a proton shuttle and is regenerated during the elimination.

### 1. Overall reaction

$$
\underbrace{\mathrm{-CH_2-CH(OCOCH_3)-}}_{\text{PVAc}}
+\underbrace{\mathrm{CH_3COOH}}_{\text{catalyst}}
\xrightarrow[\mathrm{N_2}]{\Delta}
\underbrace{\mathrm{-CH=CH-}}_{\text{unsaturated backbone}}
+2\,\mathrm{CH_3COOH}
$$

The net reaction is therefore:

$$
\boxed{\mathrm{-CH_2-CH(OCOCH_3)-
\xrightarrow[\mathrm{CH_3COOH}]{\Delta}
-CH=CH-+CH_3COOH}}
$$

### 2. Elementary mechanism

The existing acetic acid approaches the pendant acetate group and a hydrogen on the adjacent backbone carbon, forming a six-centre transition-state arrangement.

```text
        Hβ ··· O—C(=O)CH₃
        |       |
  ——— CH — CH · H
            |   ⋮
            O···
            |
          C(=O)CH₃
```

The six-centre reaction perimeter is:

$$
\mathrm{C_\beta-C_\alpha-O_{ester}-H_{acid}
-O_{acid}-H_\beta}
$$

The following changes occur **simultaneously in one elementary step**:

- The hydroxyl oxygen of the pre-existing acetic acid accepts the β-hydrogen from the backbone.
- The electrons of the breaking C–H bond form the backbone C=C π bond.
- The backbone C–O bond breaks, releasing the pendant acetate group.
- The original acidic proton transfers to the departing ester oxygen, producing a new molecule of acetic acid.

### 3. Verified bond changes

| Bond | Change |
|---|---|
| C1–C2 | Single → double |
| C1–H12 | Broken |
| C2–O3 | Broken |
| O10–H11 | Broken |
| O3–H11 | Formed |
| O10–H12 | Formed |

The original acetic acid is regenerated with the hydrogen taken from the polymer, while the eliminated acetate becomes a second acetic acid molecule.

### 4. Mechanistic significance

This pathway is consistent with **autocatalytic deacetylation of PVAc** because the reaction produces additional acetic acid that could assist subsequent elimination events.

- **Backbone C=C formation:** verified.
- **Net release of one free acetic acid molecule:** verified.
- **Regeneration of the acid catalyst:** verified.
- **Polymer backbone continuity:** preserved.
- **Oxygen or radical intermediates:** not required.
- **Atom and charge balance:** verified.

The proposed pathway satisfies all requested structural outcomes in one elementary step. Its concerted nature avoids discrete charge-separated intermediates in the polymer environment. However, the activation barrier and transition-state geometry have not been computationally established, so this is a plausible mechanistic proposal rather than proof of the kinetically dominant pathway.

<details>
<summary>Starting pool, declared endpoint and event ledger</summary>

### Starting pool

Submitted SMILES · `*CC(OC(=O)C)*.CC(=O)O`

Mapped structures in the initial material pool

`*[CH2:1][CH:2](*)[O:3][C:4](=[O:5])[CH3:6]`

`[CH3:7][C:8](=[O:9])[O:10][H:11]`

### Modelling assumptions

Nitrogen is an inert atmosphere.

One acetic acid molecule represents the trace supply.

### Declared endpoint

- chain · `[CH]=[CH]`
- free · `CC(=O)O`
- present · `CC(=O)O`

### Event ledger

1. **6-centre cyclic concerted** · C1–C2 1→2 · Break C2–O3 · Form O3–H11 · Break O10–H11 · Form O10–H12 · C1 implicit H 2→1

</details>
