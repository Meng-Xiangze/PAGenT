# Case 03

[All questions](../README.md) · [Operation record](record.json)

**reported** · declared target matched · 6 requests

## Original question

Consider poly(vinyl chloride) (PVC) heated in the dark without oxygen. Propose a plausible elementary pathway that releases hydrogen chloride (HCl) and leaves a C=C bond on the polymer backbone.

## Starting pool

Submitted SMILES · `[*:1][CH2:1][CH:2]([Cl:3])[CH2:4][CH:5]([Cl:6])[*:2]`

Mapped structures in the initial material pool

`*[CH2:1][CH:2]([Cl:3])[CH2:4][CH:5](*)[Cl:6]`

### Modelling assumptions

The PVC is treated as a regular head-to-tail linear chain with unspecified continuations at both written ends.

The sample is neat PVC (solid or melt); no solvent or reaction medium was specified.

Heating is purely thermal; no temperature, time, pressure or catalyst was specified.

The relevant elimination occurs between neighboring repeat units in the same chain.

## Retained pathway

![Retained steps](path.svg)

Each row shows the participating species. The engine checked these edits against the material pool. It did not establish kinetics, chemical preference or agreement with the original question.

1. **4-centre cyclic concerted** · Break C2–Cl3 · C2–C4 1→2 · Form Cl3–H7 · C4 implicit H 2→1

### Declared endpoint

- cleaved · `[C:1]-[Cl:2]`
- cleaved · `[CH2:1]-[H:2]`
- chain · `[C&H1]=[C&H1]`
- free · `[H]Cl`

## Computation

no new calculation

## First answer

A plausible elementary route is a **direct, neutral, four-center concertive HCl elimination** between two adjacent PVC repeat units. The engine verified it as a single accepted step and confirmed the path.

### Verified atom-level change
Using the numbered pool:

- **C2–Cl3** single bond breaks (order 1 → 0).
- One **C4–H** bond breaks; that hydrogen is atom **H7** (order 1 → 0).
- **C2–C4** single bond becomes a double bond (order 1 → 2).
- **Cl3–H7** forms, giving free **HCl** (order 0 → 1).

Thus the backbone segment becomes

\[
\mathrm{-CH_2-C(H)=C(H)-CH(Cl)-}
\]

with Cl3 and H7 released as HCl. The polymer backbone remains intact; no chain scission or cross-linking is introduced. The step is closed-shell and neutral throughout, conserving all atoms and electrons.

### Why this is plausible under the stated conditions
In neat PVC in the dark, there is no solvent or added acid/base relay to stabilize separated ions. A concerted four-center elimination avoids discrete carbocation/chloride or carbanion/proton intermediates: the C–H hydrogen is transferred directly to the departing chloride while the adjacent C–C bond is promoted to a double bond. The engine’s check showed a monocyclic four-center TS with no hypercoordination.

This is best regarded as an **idealized backbone elementary step**, not proof that it dominates real PVC degradation. The engine did not calculate its barrier; initiation at structural defects, local packing, temperature, and possible multi-site or defect-assisted zipping routes remain unresolved. It also does not rule out alternative mechanisms.

### Verification summary
- Confirmed path: `fcc5788eb4bd`
- Accepted steps: **1**
- Expansions: **0**
- Supplies added: **0**
- Withdrawals: **0**
- Rejected step checks: **0**
- Endpoint checks matched: both required cleavages, the backbone C=C motif, and free HCl.
- Light condition remained dark; no photons were used.
