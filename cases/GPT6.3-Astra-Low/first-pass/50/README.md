# 50 · Thermal oxidation of PVC

[All cases](../README.md)  ·  [Operation record](record.json)  ·  [← 49](../49/README.md)  ·  [51 →](../51/README.md)

**Answered** · declared target matched · 10 requests

## Original question

Poly(vinyl chloride), repeating unit –CH2–CHCl–, undergoes thermo-oxidative aging in air in the dark, with no irradiation. Propose a plausible elementary pathway that forms a hydroperoxide group (C–OOH) on the PVC backbone. The hydroperoxide must still be on the polymer chain at the end.

## Retained pathway

![Retained events in sequence](path.svg)

Brackets with ‡ show proposed bond changes. Electronic labels describe the proposed states.

## First answer

A plausible pathway is **thermally initiated radical autoxidation of PVC**, involving formation of a carbon-centred macroradical, molecular oxygen addition, and hydrogen abstraction to produce a polymer-bound hydroperoxide.

The following three elementary steps require no irradiation.

### Step 1. Thermal initiation — C–Cl homolysis

At sufficiently elevated temperature, homolytic cleavage of a C–Cl bond can generate a carbon-centred macroradical and a chlorine radical.

$$
\begin{aligned}
&\mathrm{-CH_2-CHCl-CH_2-CHCl-}\\
&\xrightarrow{\Delta}\\
&\mathrm{-CH_2-CH^{\bullet}-CH_2-CHCl-}
+\mathrm{Cl^{\bullet}}
\end{aligned}
$$

- **Bond broken:** C–Cl.
- **Radicals generated:** a PVC macroradical and Cl•.
- **Energy source:** thermal energy, not photons.

### Step 2. Oxygen addition — formation of a peroxyl radical

The carbon-centred macroradical captures ground-state triplet molecular oxygen from air.

$$
\begin{aligned}
&\mathrm{-CH_2-CH^{\bullet}-CH_2-CHCl-}
+\mathrm{{}^{3}O_2}\\
&\longrightarrow\\
&\mathrm{-CH_2-CH(OO^{\bullet})-CH_2-CHCl-}
\end{aligned}
$$

A C–O bond forms, producing a polymer-bound peroxyl radical (–OO•). This is a characteristic propagation reaction in polymer autoxidation.

### Step 3. Hydrogen abstraction — hydroperoxide formation

The terminal oxygen radical abstracts a hydrogen atom from the –CHCl– site of a neighboring repeat unit on the same chain.

$$
\begin{aligned}
&\mathrm{-CH_2-CH(OO^{\bullet})-CH_2-CHCl-}\\
&\longrightarrow\\
&\mathrm{-CH_2-CH(OOH)-CH_2-C^{\bullet}(Cl)-}
\end{aligned}
$$

This intramolecular hydrogen-atom transfer can proceed through a six-membered transition-state arrangement.

- **Bond broken:** neighboring C–H.
- **Bond formed:** terminal O–H.
- **Bond retained:** C–O–O connectivity.
- **New radical:** a carbon-centred radical capable of further oxidative propagation.

### Final product

$$
\boxed{\mathrm{-CH_2-CH(OOH)-CH_2-C^{\bullet}(Cl)-}}
$$

The hydroperoxide group is covalently attached to the PVC backbone.

```text
           O–O–H
           |
  –CH₂–CH–CH₂–C•–
                |
                Cl
```

### Mechanism verification

| Requirement | Result |
|---|---|
| PVC starting structure | ✓ |
| Molecular oxygen from air | ✓ |
| Thermal conditions without irradiation | ✓ |
| Elementary reaction steps | 3 |
| Atom and charge conservation | ✓ |
| Backbone C–C connectivity retained | ✓ |
| Polymer-bound C–OOH at endpoint | ✓ |
| Photons consumed | 0 |

**Mechanistic qualification:** Direct thermal C–Cl homolysis is energetically demanding and is not necessarily the dominant initiation mechanism during ordinary PVC aging. Dehydrochlorination, structural defects, and pre-existing oxidative impurities can influence initiation in real PVC. The proposed pathway is structurally and electronically verified, but its kinetic dominance and activation barriers have not been established.

The mechanism deliberately stops at hydroperoxide formation, before any subsequent thermal O–O decomposition, so the requested **polymer-bound hydroperoxide remains intact**.

<details>
<summary>Starting pool, declared endpoint and event ledger</summary>

### Starting pool

Submitted SMILES · `*CC(Cl)*.O=O`

Mapped structures in the initial material pool

`*[CH2:1][CH:2](*)[Cl:3]`

`[O:4]=[O:5]` · X3Sigma_g-

### Modelling assumptions

No stereoregularity is specified.

### Declared endpoint

- chain · `C-C(-[O;H0;+0]-[OH;+0])-C`

### Event ledger

1. **Homolysis ↔ recombination** · Break C2–Cl3 · C2 unpaired e⁻ 0→1 · Cl3 unpaired e⁻ 0→1
2. **Homolysis ↔ recombination** · Form C2–O4 · O4–O5 2→1 · C2 unpaired e⁻ 1→0 · O5 unpaired e⁻ 0→1 · O4–O5 triplet→∅
3. **Radical 3-centre relay** · Form O5–H9 · O5 unpaired e⁻ 1→0 · C7 implicit H 1→0 · C7 unpaired e⁻ 0→1

</details>
