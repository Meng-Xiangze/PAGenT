# 03 · PVC dehydrochlorination

[All cases](../README.md)  ·  [Operation record](record.json)  ·  [← 02](../02/README.md)  ·  [04 →](../04/README.md)

**Answered** · declared target matched · 5 requests

## Original question

Consider poly(vinyl chloride) (PVC) heated in the dark without oxygen. Propose a plausible elementary pathway that releases hydrogen chloride (HCl) and leaves a C=C bond on the polymer backbone.

## Retained pathway

![Retained events in sequence](path.svg)

Brackets with ‡ show proposed bond changes. Electronic labels describe the proposed states.

## First answer

A plausible pathway is **thermal dehydrochlorination of PVC through a concerted four-center elimination (Eᵢ mechanism)**.

### Overall reaction

$$
\boxed{
\mathrm{-CH_2-CH(Cl)-}
\xrightarrow{\Delta}
\mathrm{-CH=CH-}+\mathrm{HCl}\uparrow
}
$$

### Elementary mechanism

Upon heating, a hydrogen atom on the adjacent methylene group and the chlorine atom adopt a suitable syn-coplanar arrangement, allowing a four-center cyclic transition state.

```text
       H ····· Cl
       ⋮        ⋮
   — CH ────── CH —
        ↓  Δ
   — CH ══════ CH —  +  HCl
```

The following bond changes occur simultaneously in a single elementary step:

- **C–H bond cleavage:** A β-hydrogen is removed from the neighboring carbon.
- **C–Cl bond cleavage:** Chlorine detaches from the polymer backbone.
- **H–Cl bond formation:** Molecular hydrogen chloride is released.
- **C=C bond formation:** The carbon–carbon single bond becomes a double bond.

### Why this pathway is plausible

- It requires thermal activation but no light or oxygen.
- It does not require an external base, free radicals, or separated ionic intermediates.
- It preserves the polymer backbone while introducing unsaturation.

Repeated dehydrochlorination at neighboring sites can subsequently produce conjugated polyene sequences, which contribute to the characteristic discoloration of thermally degraded PVC.

**Verification:** The single elementary step was structurally confirmed to produce one HCl molecule and one backbone C=C bond, conserving atoms and charge. The activation barrier and kinetic dominance of this four-center pathway remain unverified.

<details>
<summary>Starting pool, declared endpoint and event ledger</summary>

### Starting pool

Submitted SMILES · `*CC(Cl)*`

Mapped structures in the initial material pool

`*[CH2:1][CH:2](*)[Cl:3]`

### Modelling assumptions

Use a regular head-to-tail segment with unspecified tacticity.

### Declared endpoint

- free · `Cl`
- chain · `C=C`

### Event ledger

1. **4-centre cyclic concerted** · C1–C2 1→2 · Break C2–Cl3 · Form Cl3–H4 · C1 implicit H 2→1

</details>
