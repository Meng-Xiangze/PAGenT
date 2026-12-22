# 44 · PE thermal oxidation to a hydroperoxide

[All cases](../README.md)  ·  [Operation record](record.json)  ·  [← 43](../43/README.md)  ·  [45 →](../45/README.md)

**Answered** · declared target matched · 11 requests

## Original question

Consider polyethylene (PE) heated in air without irradiation. Propose a plausible sequence of elementary reactions that forms a hydroperoxide group (–OOH) on the polymer.

## Retained pathway

![Retained events in sequence](path.svg)

Brackets with ‡ show proposed bond changes. Electronic labels describe the proposed states.

## First answer

Polyethylene (PE) heated in air can undergo **thermal autoxidation**, a free-radical chain reaction that produces polymer-bound hydroperoxide groups (–OOH) without requiring irradiation.

Let $` \mathrm{P-H} `$ represent a C–H bond in polyethylene and $` \mathrm{P^\bullet} `$ a carbon-centered polymer radical.

### Step 1. Initiation — formation of a polymer radical

At sufficiently high temperatures, molecular oxygen can abstract a hydrogen atom from the PE backbone:

$$
\mathrm{P-H + O_2 \xrightarrow{\Delta} P^\bullet + HOO^\bullet}
$$

This produces a carbon-centered macroradical and a hydroperoxyl radical.

Direct hydrogen abstraction by oxygen is energetically demanding. In practical PE samples, pre-existing defects, impurities, or residual hydroperoxides often facilitate initiation.

### Step 2. Propagation — oxygen addition

The polymer radical rapidly reacts with atmospheric oxygen to form a polymer peroxyl radical:

$$
\mathrm{P^\bullet + O_2 \longrightarrow P-OO^\bullet}
$$

Structurally:

$$
\mathrm{-CH_2-\dot{C}H-CH_2- + O_2}
$$

$$
\mathrm{\longrightarrow -CH_2-CH(OO^\bullet)-CH_2-}
$$

### Step 3. Propagation — hydroperoxide formation

The peroxyl radical abstracts a hydrogen atom from another C–H site on the same or a neighboring polymer chain:

$$
\mathrm{P-OO^\bullet + P-H
\longrightarrow P-OOH + P^\bullet}
$$

For an intramolecular hydrogen abstraction, the transformation is:

$$
\mathrm{-CH_2-CH(OO^\bullet)-CH_2-CH_2-}
$$

$$
\mathrm{\longrightarrow -CH_2-CH(OOH)-CH_2-\dot{C}H-}
$$

The newly generated carbon-centered radical can react with another oxygen molecule, continuing the oxidation cycle.

### Overall propagation reaction

$$
\boxed{\mathrm{P-H + O_2 \longrightarrow P-OOH}}
$$

The resulting hydroperoxide-bearing PE structure is:

```text
          O–O–H
          |
–CH₂–CH–CH₂–
```

The three-step pathway was structurally verified with atom and electron bookkeeping, confirming the formation of the polymer-bound **–OOH** group without irradiation. The verification establishes structural consistency, not kinetic feasibility or the dominant initiation mechanism at a particular temperature.

<details>
<summary>Starting pool, declared endpoint and event ledger</summary>

### Starting pool

Submitted SMILES · `*CC*.O=O`

Mapped structures in the initial material pool

`*[CH2:1][CH2:2]*`

`[O:3]=[O:4]` · X3Sigma_g-

### Modelling assumptions

Use an unbranched PE segment with access to atmospheric oxygen.

### Declared endpoint

- chain · `[CH](-C)(-C)-[OH0+0]-[OH1+0]`

### Event ledger

1. **Radical 3-centre relay** · O3–O4 2→1 · Form O3–H7 · C2 implicit H 2→1 · C2 unpaired e⁻ 0→1 · O4 unpaired e⁻ 0→1 · O3–O4 triplet→∅
2. **Homolysis ↔ recombination** · Form C2–O8 · O8–O9 2→1 · C2 unpaired e⁻ 1→0 · O9 unpaired e⁻ 0→1 · O8–O9 triplet→∅
3. **Radical 3-centre relay** · Form O9–H10 · C6 implicit H 2→1 · C6 unpaired e⁻ 0→1 · O9 unpaired e⁻ 1→0

</details>
