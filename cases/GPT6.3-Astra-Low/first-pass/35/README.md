# 35 · PVC elimination in aqueous base

[All cases](../README.md)  ·  [Operation record](record.json)  ·  [← 34](../34/README.md)  ·  [36 →](../36/README.md)

**Answered** · declared target matched · 5 requests

## Original question

Consider poly(vinyl chloride) (PVC) in contact with moist, alkaline water in the dark, without added oxidants or light. Water and hydroxide are in unlimited supply. Propose a plausible elementary pathway that leaves a C=C bond on the polymer backbone.

## Retained pathway

![Retained events in sequence](path.svg)

Brackets with ‡ show proposed bond changes. Electronic labels describe the proposed states.

## First answer

A plausible pathway is **base-induced dehydrochlorination of PVC through a concerted E2 elimination mechanism**. This pathway does not require light, molecular oxygen, or radical initiation.

## 1. Overall reaction

$$
\boxed{
\mathrm{-CH_2-CH(Cl)- + OH^-
\longrightarrow
-CH=CH- + H_2O + Cl^-}
}
$$

The terminal dashes represent continuation of the PVC backbone.

## 2. Elementary mechanism

Hydroxide acts as a Brønsted base and abstracts a β-hydrogen from the carbon adjacent to the chlorine-bearing carbon.

```text
           H       Cl
           |       |
HO⁻  +  — CH ——— CH —
             ↓
        — CH ═ CH —  +  H₂O  +  Cl⁻
```

Three electron-pair movements occur **simultaneously in one elementary step**:

1. A lone pair on hydroxide oxygen attacks the β-hydrogen.
2. The electrons from the breaking C–H bond form a π bond between the two backbone carbons.
3. The C–Cl bond breaks heterolytically, releasing chloride.

An approximately anti-periplanar arrangement of the departing hydrogen and chlorine is preferred for this elimination.

## 3. Verified bond changes

| Bond | Initial state | Final state |
|---|---|---|
| C1–H9 | Single | Broken |
| C1–C2 | Single | Double |
| C2–Cl3 | Single | Broken |
| O5–H9 | Absent | Single |

The hydroxide ion becomes water, while chlorine leaves as chloride. No discrete carbocation, carbanion, or radical intermediate is required.

## 4. Mechanistic assessment

| Requirement | Result |
|---|---|
| Backbone C=C formation | ✓ |
| Polymer chain continuity retained | ✓ |
| Atom conservation | ✓ |
| Charge conservation | ✓ |
| No added oxidants | ✓ |
| No light required | ✓ |
| Number of elementary steps | 1 |

**The structural endpoint has been verified.**

However, kinetic feasibility remains uncertain. Hydroxide is strongly solvated in water, and PVC has limited accessibility to aqueous reagents. Consequently, dehydrochlorination may be very slow under mild ambient alkaline conditions. Elevated temperature, higher alkalinity, and accessible chain conformations could favor elimination.

Thus, **hydroxide-mediated E2 dehydrochlorination is a chemically plausible nonoxidative pathway to backbone unsaturation**, although its rate and dominance under the specified conditions are not established by structural verification alone.

<details>
<summary>Starting pool, declared endpoint and event ledger</summary>

### Starting pool

Submitted SMILES · `*CC(Cl)*.O.[OH-]`

Mapped structures in the initial material pool

`*[CH2:1][CH:2](*)[Cl:3]`

`[O:4]([H:6])[H:7]`

`[O-:5][H:8]`

### Modelling assumptions

Model a regular head-to-tail PVC segment with unspecified tacticity.

Water and hydroxide are replenishable; spectator counterions are omitted.

### Declared endpoint

- chain · `C=C`

### Event ledger

1. **Open-chain 4-bond concerted** · C1–C2 1→2 · Break C2–Cl3 · Form O5–H9 · C1 implicit H 2→1 · Cl3 charge 0→-1 · O5 charge -1→0

</details>
