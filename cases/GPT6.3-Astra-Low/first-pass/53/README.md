# 53 · Thermal oxidation of a cellulose ring carbon

[All cases](../README.md)  ·  [Operation record](record.json)  ·  [← 52](../52/README.md)  ·  [54 →](../54/README.md)

**Answered** · declared target matched · 10 requests

## Original question

A cellulose chain composed of β-1,4-linked glucopyranosyl units, each bearing hydroxyl groups at C2, C3 and C6, undergoes thermo-oxidative aging in air in the dark, with no irradiation. Propose a plausible elementary pathway that forms a hydroperoxide group (C–OOH) on a ring carbon of the sugar unit. The hydroperoxide must still be on the cellulose chain at the end.

## Retained pathway

![Retained events in sequence](path.svg)

Brackets with ‡ show proposed bond changes. Electronic labels describe the proposed states.

## First answer

A plausible pathway is **thermal radical autoxidation of cellulose**, involving hydrogen abstraction from a ring carbon, molecular oxygen addition, and subsequent hydrogen-atom transfer.

Here, **C5 of the glucopyranosyl unit** is selected as the oxidation site. Its C–H bond is adjacent to the ring oxygen, which can stabilize the resulting carbon-centered radical.

Let $`\mathrm{Cell{-}C_5H}`$ represent the local reactive site within the intact cellulose chain.

### Step 1 — Thermal initiation: hydrogen abstraction

Ground-state molecular oxygen abstracts a hydrogen atom from C5, generating a carbon-centered cellulose radical and a hydroperoxyl radical.

$$
\mathrm{Cell{-}C_5H + {}^3O_2
\xrightarrow{\Delta}
Cell{-}C_5^{\bullet} + HOO^{\bullet}}
$$

- The C5–H bond breaks homolytically during hydrogen transfer.
- A carbon-centered radical forms at C5.
- No irradiation is involved.

Direct hydrogen abstraction by molecular oxygen is energetically demanding, so this is a possible rare initiation event at sufficiently elevated temperatures rather than necessarily the dominant initiation route during mild aging.

### Step 2 — Oxygen addition: peroxyl radical formation

The cellulose carbon-centered radical reacts with another molecule of oxygen from air.

$$
\mathrm{Cell{-}C_5^{\bullet}+{}^3O_2
\longrightarrow Cell{-}C_5{-}OO^{\bullet}}
$$

A new C5–O bond forms, producing a **cellulose-bound peroxyl radical**. The glucopyranose ring remains intact.

### Step 3 — Hydrogen-atom transfer: hydroperoxide formation

The cellulose-bound peroxyl radical accepts a hydrogen atom from the hydroperoxyl radical generated in Step 1.

$$
\mathrm{Cell{-}C_5{-}OO^{\bullet}+HOO^{\bullet}
\longrightarrow
Cell{-}C_5{-}OOH+O_2}
$$

This radical termination reaction produces a closed-shell hydroperoxide attached directly to the cellulose ring carbon.

### Overall reaction

After cancellation of the radical intermediates and regenerated oxygen:

$$
\boxed{\mathrm{Cell{-}C_5H+O_2
\xrightarrow{\Delta}
Cell{-}C_5{-}OOH}}
$$

### Final product verification

| Structural requirement | Result |
|---|---|
| Hydroperoxide group (–OOH) formed | ✓ |
| Hydroperoxide directly bonded to a sugar ring carbon | ✓ C5 |
| Glucopyranose ring retained | ✓ |
| β-1,4-glycosidic connectivity retained | ✓ |
| Hydroxyl groups at C2, C3 and C6 retained | ✓ |
| Hydroperoxide remains on the cellulose chain | ✓ |
| No irradiation or photochemical excitation | ✓ |
| Atom and charge balance | ✓ |

The three elementary steps have been structurally verified. The final hydroperoxide connectivity is **C5–O–O–H** (mapped atoms 3–18–19–17).

**Mechanistic qualification:** The pathway establishes a chemically consistent route to the requested product, not its kinetic dominance. The thermal initiation barrier, radical-pair spin evolution, and electronic state of the regenerated oxygen remain unresolved. The pathway stops at hydroperoxide formation, before any subsequent O–O cleavage or cellulose chain degradation.

<details>
<summary>Starting pool, declared endpoint and event ledger</summary>

### Starting pool

Submitted SMILES · `OC[C@H]1O[C@@H](O*)[C@H](O)[C@@H](O)[C@@H]1*.O=O`

Mapped structures in the initial material pool

`*[O:6][C@@H:5]1[O:4][C@H:3]([CH2:2][O:1][H:14])[C@@H:11](*)[C@H:9]([O:10][H:16])[C@H:7]1[O:8][H:15]`

`[O:12]=[O:13]` · X3Sigma_g-

### Modelling assumptions

Use an internal β-D-glucopyranosyl residue and represent air by molecular oxygen.

### Declared endpoint

- chain · `[C;R]-[O;H0;+0]-[O;H1;+0]`

### Event ledger

1. **Radical 3-centre relay** · O12–O13 2→1 · Form O12–H17 · C3 implicit H 1→0 · C3 unpaired e⁻ 0→1 · O13 unpaired e⁻ 0→1 · O12–O13 triplet→∅
2. **Homolysis ↔ recombination** · Form C3–O18 · O18–O19 2→1 · C3 unpaired e⁻ 1→0 · O19 unpaired e⁻ 0→1 · O18–O19 triplet→∅
3. **Radical 3-centre relay** · O12–O13 1→2 · Break O12–H17 · Form H17–O19 · O13 unpaired e⁻ 1→0 · O19 unpaired e⁻ 1→0 · O12–O13 ∅→unknown

</details>
