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

The vinyl chloride repeat is taken as the regular head-to-tail regioisomer with unspecified stereochemistry.

Hydroxide and water are supplied in unlimited amount by the stated moist, alkaline aqueous medium.

No molecular oxygen is included because the question specifies moist alkaline water without added oxidants.

The C=C is taken to be an ordinary backbone alkene formed by dehydrochlorination, with one hydrogen remaining on each alkene carbon.

## Retained pathway

![Retained steps](path.svg)

Each row shows the participating species. The engine checked these edits against the material pool. It did not establish kinetics, chemical preference or agreement with the original question.

1. **Open-chain 4-bond concerted** · C1–C2 1→2 · Break C2–Cl3 · Form O5–H9 · C1 implicit H 2→1 · Cl3 charge 0→-1 · O5 charge -1→0

### Declared endpoint

- cleaved · `[CH1:1]-[Cl:2]`
- chain · `[CH1]=[CH1]`

## Computation

no new calculation

## First answer

A plausible one-step pathway is **base-promoted β-elimination (an E2-like dehydrochlorination)** at one PVC repeat unit.

### Verified elementary step

Using the established PVC fragment `[*:1]CC(Cl)[*:2]` and hydroxide, the accepted step changes atoms as follows:

- **O5** of hydroxide attacks the β-hydrogen on **C1** (`H@1`, atom 9), forming **O5–H9**.
- The **C1–H9** bond breaks as its electron pair supplies the new π bond.
- **C1–C2** changes from a single bond to a double bond: **1 → 2**.
- The **C2–Cl3** bond breaks, releasing **Cl3 as Cl⁻**.
- C1 and C2 each retain one hydrogen, giving the backbone alkene unit `–CH=CH–`.

Overall, in the simplified repeat-unit environment:

\[
\ce{–CH2–CH(Cl)– + OH^- -> –CH=CH– + Cl^- + H2O}
\]

The hydroxide oxygen becomes neutral water, while chloride is released as the only new anion. Thus net charge and electron count are conserved, and no radicals or excited states are introduced.

### Conditions and bookkeeping

- Medium: water; photon budget: dark (0 photons).
- Accepted steps: **1**.
- Expansions: **0**; additional supplies: **0**.
- Withdrawals: **0**; rejected step checks: **0**.
- The endpoint check confirmed both required features: loss of the **C–Cl** bond and formation of **`[CH1]=[CH1]`** on the backbone. No inter-unit bond expansion was required because the elimination occurs between atoms already present in the written repeat unit.

The engine verifies connectivity, atom/electron bookkeeping and the declared endpoint; it does **not** establish the activation barrier or prove that this concerted route dominates over possible stepwise alternatives under a particular alkaline treatment.
