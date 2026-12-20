# Case 35

[All questions](../README.md) · [Operation record](record.json)

**reported** · declared target matched · 5 requests

## Original question

Consider poly(vinyl chloride) (PVC) in contact with moist, alkaline water in the dark, without added oxidants or light. Water and hydroxide are in unlimited supply. Propose a plausible elementary pathway that leaves a C=C bond on the polymer backbone.

## Starting pool

Submitted SMILES · `[*:1]CC(Cl)[*:2].[OH-].O`

Mapped structures in the initial material pool

`*[CH2:1][CH:2](*)[Cl:3]`

`[O-:4][H:6]`

`[O:5]([H:7])[H:8]`

### Modelling assumptions

The polymer is represented by its regular linear constitutional repeat [-CH2-CHCl-]; unspecified tacticity does not block an anti-periplanar E2 pathway.

Hydroxide is the base and water is the proton donor/acceptor medium; both are present in excess.

No molecular oxygen, oxidant, or photon is present under the stated dark, oxidant-free conditions.

Ambient temperature and ordinary liquid water are assumed because no temperature or pressure was specified.

## Retained pathway

![Retained steps](path.svg)

Each row shows the participating species. The engine checked these edits against the material pool. It did not establish kinetics, chemical preference or agreement with the original question.

1. **Open-chain 4-bond concerted** · C1–C2 1→2 · Break C2–Cl3 · Form O4–H9 · C1 implicit H 2→1 · Cl3 charge 0→-1 · O4 charge -1→0

### Declared endpoint

- chain · `C=C`
- cleaved · `[CH:1][Cl:2]`

## Computation

no new calculation

## First answer

**Yes — a single concerted E2-type dehydrochlorination accounts for it.**

**What the engine verified (path 544944abdaa8, confirmed)**

Starting pool: one PVC repeat fragment `[*:1]CH2–CH(Cl)[*:2]` (C1, C2, Cl3), hydroxide `[OH-]` (O4–H6), and one water (O5H7H8). Medium water, dark, 0 photons, no oxidant.

One elementary step was proposed and accepted — `primitive.open_4bond_concerted`, an open-chain 5-centre TS with roles v1=O4, v2=H@1 (the β-hydrogen, later numbered H9), v3=C1, v4=C2, v5=Cl3:

- **C1–H9 breaks** (1→0) and **O4–H9 forms** (0→1): hydroxide (O4–H6) is protonated to H2O (O4–H6,H9).
- **C2–Cl3 breaks** (1→0): chloride leaves as Cl⁻ (charge 0 → −1).
- **C1–C2 rises 1→2**: a π bond, i.e. the backbone C=C.
- Charge before/after: O4 −1→0, Cl3 0→−1; net charge 0, sum |formal charge| 1 → 1; unpaired electrons 0 → 0; element counts unchanged (C2 Cl1 H4 O1).

Endpoint checks both matched: chain `C=C` on atoms 1–2, and cleaved pair `[CH:1][Cl:2]` (bond 2–3 now absent). The chain fragment keeps both open sites s1 (on C1) and s2 (on C2), so the vinyl unit stays in the backbone with intact chain continuation — no inter-unit bond was touched, hence no `expand_chain` was needed.

**Why this is plausible under the stated conditions**

- Redox-neutral: no O₂, no radical, no photon required, so darkness and absence of oxidants are respected.
- The base is regenerated in the medium: OH⁻ is consumed, H₂O and Cl⁻ are the net small-molecule products; aqueous solvation stabilizes the departing Cl⁻, so no additional water relay or proton-shuttle was necessary — the concerted TS avoids free carbanion/carbocation pairs entirely.
- The β-H and the Cl are on adjacent backbone carbons, consistent with the eliminations known for PVC in alkaline water.

**What remains unchecked**

- No barrier, rate or DFT calculation was run; the engine verifies bonds, electron and charge bookkeeping and the declared structural targets, not energetics.
- Anti-periplanar (syndio-rich) geometry is required for the concerted E2; the assumed atactic/linear representation is a simplification, and tacticity-dependent reactivity is not checked.
- A stepwise deprotonation-then-elimination (E1cb-like) alternative is not excluded by the engine; only the concerted route was tested and confirmed.
- Operation counts: 1 committed step, 0 expansions, 0 supplements, 0 withdrawals, 0 rejected step checks.
