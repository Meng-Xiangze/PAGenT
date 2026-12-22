# 04 · PVC diene extension to a triene

[All cases](../README.md)  ·  [Operation record](record.json)  ·  [← 03](../03/README.md)  ·  [05 →](../05/README.md)

**Answered** · declared target matched · 7 requests

## Original question

Consider a PVC chain whose backbone contains the segment –CH=CH–CH=CH–CHCl–CH2–CHCl–, with hydrogen chloride present, kept in the dark without oxygen. Propose a plausible elementary pathway by which that hydrogen chloride leads to the release of another hydrogen chloride molecule and extends the diene to a triene.

## Retained pathway

![Retained events in sequence](path.svg)

Brackets with ‡ show proposed bond changes. Electronic labels describe the proposed states.

## First answer

A plausible pathway is **HCl-assisted autocatalytic dehydrochlorination through a six-centred cyclic transition state**. It is a concerted, non-radical mechanism that requires neither oxygen nor light.

### 1. Overall reaction

$$
\begin{aligned}
&\mathrm{-CH{=}CH-CH{=}CH-CHCl-CH_2-CHCl-}\\
&\qquad +\mathrm{HCl}\\
&\longrightarrow\\
&\mathrm{-CH{=}CH-CH{=}CH-CH{=}CH-CHCl-}\\
&\qquad +\mathrm{2HCl}
\end{aligned}
$$

The conjugated diene becomes a conjugated triene, with a net release of one additional HCl molecule.

### 2. Elementary mechanism

The existing HCl molecule interacts with the allylic chlorine and the hydrogen on the adjacent methylene group, forming a six-centred cyclic transition state.

```text
          Cl ····· H
          |        |
  — CH ═ CH — CH   Cl
               \   ⋮
                CH₂
```

More precisely, the six-membered transition-state perimeter is:

$$
\mathrm{
C_\alpha-Cl_p\cdots H_a-Cl_a\cdots H_\beta-C_\beta-C_\alpha
}
$$

Here, $`Cl_p`$ is the polymer-bound chlorine, while $`H_a-Cl_a`$ is the initially present HCl.

The following bond rearrangements occur **simultaneously in one elementary step**:

- The allylic $`C_\alpha-Cl_p`$ bond breaks.
- The departing chlorine accepts the hydrogen $`H_a`$ from the existing HCl.
- The chlorine $`Cl_a`$ of the existing HCl abstracts the adjacent $`H_\beta`$.
- The original $`H_a-Cl_a`$ bond breaks.
- The electrons from the $`C_\beta-H_\beta`$ bond form the new $`C_\alpha=C_\beta`$ double bond.

The two resulting HCl molecules are therefore:

$$
\boxed{\mathrm{Cl_p-H_a \quad+\quad Cl_a-H_\beta}}
$$

### 3. Why this pathway is plausible

- **Allylic activation:** The chlorine immediately adjacent to the conjugated diene occupies an allylic position, facilitating its departure.
- **Conjugation:** Formation of the additional double bond extends the conjugated system, providing electronic stabilization.
- **Cyclic proton relay:** HCl assists elimination without requiring the formation of separated ions or free radicals.
- **Autocatalysis:** One HCl molecule participates and two emerge, allowing the released HCl to promote further dehydrochlorination along the PVC chain.

### 4. Mechanism verification

The proposed pathway was structurally verified in one elementary step:

| Property | Result |
|---|---|
| Conjugated diene → triene | Confirmed |
| Free HCl molecules | 1 → 2 |
| Net HCl production | +1 |
| Polymer backbone cleavage | None |
| Radical intermediates | None |
| Oxygen or photon consumption | None |
| Atom and charge conservation | Confirmed |

This provides a chemically plausible explanation for **autocatalytic PVC dehydrochlorination in the dark under oxygen-free conditions**. The structural and electron bookkeeping are verified, although the activation barrier and kinetic accessibility of the proposed transition state remain unestablished.

<details>
<summary>Starting pool, declared endpoint and event ledger</summary>

### Starting pool

Submitted SMILES · `*CC(Cl)CC=CC=CC(Cl)CC(Cl)*.Cl`

Mapped structures in the initial material pool

`*[CH2:1][CH:2]([Cl:3])[CH2:4][CH:5]=[CH:6][CH:7]=[CH:8][CH:9]([Cl:10])[CH2:11][CH:12](*)[Cl:13]`

`[Cl:14][H:15]`

### Modelling assumptions

Regular PVC flanks the diene with CH2 immediately preceding it.

### Declared endpoint

- free · `Cl`
- chain · `[CH]=[CH]-[CH]=[CH]-[CH]=[CH]`

### Event ledger

1. **6-centre cyclic concerted** · Break C9–Cl10 · C9–C11 1→2 · Form Cl10–H15 · Break Cl14–H15 · Form Cl14–H16 · C11 implicit H 2→1

</details>
