# Case 35

[All questions](../README.md) · [Operation record](record.json)

**reported** · declared target matched · 5 requests

## Original question

Consider poly(vinyl chloride) (PVC) in contact with moist, alkaline water in the dark, without added oxidants or light. Water and hydroxide are in unlimited supply. Propose a plausible elementary pathway that leaves a C=C bond on the polymer backbone.

## Starting pool

Submitted SMILES · `[*:1]CC(Cl)[*:2].O.[OH-]`

Mapped structures in the initial material pool

`*[CH2:1][CH:2](*)[Cl:3]`

`[O:4]([H:6])[H:7]`

`[O-:5][H:8]`

### Modelling assumptions

The polymer is regular head-to-tail PVC, represented by one -CH2-CHCl- repeat with open ports at both chain continuations.

Water and hydroxide are available in unlimited amount as stated; no molecular oxygen, added oxidant, or photoexcitation is supplied.

The aqueous alkaline conditions are represented by bulk water with free hydroxide ion.

## Retained pathway

![Retained steps](path.svg)

Each row shows the participating species. The engine checked these edits against the material pool. It did not establish kinetics, chemical preference or agreement with the original question.

1. **Open-chain 4-bond concerted** · C1–C2 1→2 · Break C2–Cl3 · Form O5–H9 · C1 implicit H 2→1 · Cl3 charge 0→-1 · O5 charge -1→0

### Declared endpoint

- chain · `[C&H1]=[C&H1]`

## Computation

no new calculation

## First answer

A plausible route is a single concerted **E2 dehydrochlorination** within one vinyl chloride repeat unit.

### Verified elementary step
Hydroxide removes the β-hydrogen on C1 while the C2–Cl bond breaks and the C1–C2 bond becomes a double bond:

- C1–C2: bond order **1 → 2**
- C1–H: **broken**
- C2–Cl: **broken**
- O5–H: **formed** (hydroxide O5 gains the β-H, becoming water)
- O5 charge: **−1 → 0**
- Cl3 charge: **0 → −1**

Thus the polymer backbone segment becomes `[C&H1]=[C&H1]`, with net formation of water and chloride. The reaction is charge- and atom-balanced, and requires no photon or oxidant.

### Engine record
There was **1 accepted step**, **0 chain expansions**, **0 supplemental supply additions**, and **0 withdrawals**. The endpoint check matched the required C=C backbone motif, and the path was confirmed.

### Scope and caveats
The engine verified connectivity, electron bookkeeping, charge balance, and the declared unsaturated endpoint. It does not establish an activation barrier or stereoelectronic feasibility in the actual solid polymer. In practice, E2 elimination requires a suitably aligned C–H and C–Cl arrangement and enough chain mobility or swelling; these kinetic and conformational requirements remain unchecked here. No alternative mechanism has been excluded.
