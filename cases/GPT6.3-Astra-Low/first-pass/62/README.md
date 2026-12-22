# 62 · UV-induced HCl elimination from PVC

[All cases](../README.md)  ·  [Operation record](record.json)  ·  [← 61](../61/README.md)  ·  [63 →](../63/README.md)

**Answered** · declared target matched · 9 requests

## Original question

Poly(vinyl chloride) (PVC), repeating unit –CH2–CHCl–, is irradiated with UV light under nitrogen, with no O2. Propose a plausible elementary pathway that releases hydrogen chloride (HCl) and leaves a C=C bond on the PVC backbone.

## Retained pathway

![Retained events in sequence](path.svg)

Brackets with ‡ show proposed bond changes. Electronic labels describe the proposed states.

## First answer

A plausible pathway is **UV-induced radical dehydrochlorination of PVC**, involving C–Cl bond homolysis followed by hydrogen abstraction and double-bond formation.

### Step 1. Photoexcitation

PVC absorbs a UV photon, promoting an electron from a chlorine lone pair into the C–Cl antibonding orbital ($`n\rightarrow\sigma^*`$).

$$
\mathrm{-CH_2-CHCl-}
\xrightarrow{h\nu}
\mathrm{[-CH_2-CHCl-]^*}
$$

This excitation weakens the C–Cl bond.

### Step 2. Homolytic C–Cl bond cleavage

The excited C–Cl bond undergoes homolysis, producing a carbon-centered macroradical and a chlorine radical.

$$
\mathrm{[-CH_2-CHCl-]^*}
\longrightarrow
\mathrm{-CH_2-\dot{C}H-}
+\mathrm{Cl^\bullet}
$$

### Step 3. Hydrogen abstraction and C=C formation

The chlorine radical abstracts a hydrogen atom from the adjacent methylene group. Concurrently, the remaining carbon-centered electrons pair to form a π bond.

$$
\mathrm{-CH_2-\dot{C}H-}
+\mathrm{Cl^\bullet}
\longrightarrow
\mathrm{-CH=CH-}
+\mathrm{HCl}
$$

This is a radical-pair disproportionation step that produces a closed-shell, unsaturated polymer segment.

### Overall reaction

$$
\boxed{
\mathrm{-CH_2-CHCl-}
\xrightarrow[\mathrm{N_2,\ no\ O_2}]{h\nu}
\mathrm{-CH=CH-}
+\mathrm{HCl}
}
$$

### Mechanistic verification

| Property | Result |
|---|---|
| Elementary events | 3 |
| Photons absorbed | 1 |
| HCl molecules released | 1 |
| Backbone C=C bonds formed | 1 |
| Backbone chain scission | None |
| Oxygen consumption | None |
| Atom and charge balance | Verified |

Nitrogen remains an inert spectator. Repeated dehydrochlorination at neighboring units can generate **conjugated polyene sequences**, contributing to the characteristic yellowing and eventual discoloration of degraded PVC.

**Qualification:** The pathway is structurally and electronically balanced. Direct C–Cl photoexcitation assumes sufficiently short-wavelength UV irradiation, and the final disproportionation requires compatible radical-pair spin and geometry. Its kinetic dominance over competing pathways has not been established.

<details>
<summary>Starting pool, declared endpoint and event ledger</summary>

### Starting pool

Submitted SMILES · `*CC(Cl)*.N#N`

Mapped structures in the initial material pool

`*[CH2:1][CH:2](*)[Cl:3]`

`[N:4]#[N:5]`

### Modelling assumptions

Nitrogen is an inert spectator; oxygen is absent.

### Declared endpoint

- free · `Cl`
- chain · `[CH]=[CH]`

### Event ledger

1. **hν · Absorption · n→σ*** · ground → S* · 3, 2
2. **Homolysis ↔ recombination** · Excitation from step 1 · Break C2–Cl3 · C2 unpaired e⁻ 0→1 · Cl3 unpaired e⁻ 0→1
3. **Radical 3-centre relay** · C1–C2 1→2 · Form Cl3–H6 · C1 implicit H 2→1 · C2 unpaired e⁻ 1→0 · Cl3 unpaired e⁻ 1→0

</details>
