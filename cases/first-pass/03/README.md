# Case 03

[All questions](../README.md) · [Operation record](record.json)

**reported** · declared target matched · 5 requests

## Original question

Consider poly(vinyl chloride) (PVC) heated in the dark without oxygen. Propose a plausible elementary pathway that releases hydrogen chloride (HCl) and leaves a C=C bond on the polymer backbone.

## Starting pool

Submitted SMILES · `[*:1]CC(Cl)[*:2]`

Mapped structures in the initial material pool

`*[CH2:1][CH:2](*)[Cl:3]`

### Modelling assumptions

The PVC is a regular linear chain of -CH2-CHCl- repeat units; no tactic stereochemistry was specified.

The stated heating is thermal, in the dark (photons = 0), with no oxygen or other reagent supplied.

A plausible elementary dehydrochlorination step is considered without requiring a specific named product or catalyst.

## Retained pathway

![Retained steps](path.svg)

Each row shows the participating species. The engine checked these edits against the material pool. It did not establish kinetics, chemical preference or agreement with the original question.

1. **4-centre cyclic concerted** · C1–C2 1→2 · Break C2–Cl3 · Form Cl3–H4 · C1 implicit H 2→1

### Declared endpoint

- cleaved · `[C:1]([Cl:2])`
- chain · `[CH]([#6])=[CH]([#6])`
- free · `[H]Cl`

## Computation

no new calculation

## First answer

## Pathway confirmed (1 elementary step)

**Starting model.** The pool held one PVC repeat unit, `[*:1]CC(Cl)[*:2]` — C1 = CH₂ (bonded to site s1), C2 = CH–Cl (bonded to s2), Cl3 on C2, and H4 being one of the two hydrogens on C1.

**Step 1 — concerted four-centre HCl elimination (`primitive.cyclic_4center`).**
The reaction centre is the four-atom ring H4–Cl3–C2–C1:

- Cl3–H4 forms (order 0 → 1),
- C2–Cl3 breaks (order 1 → 0),
- C1=C2 rises (order 1 → 2),
- C1–H4 breaks (order 1 → 0).

The C–H σ pair of the CH₂ group and the C–Cl σ pair are pushed around the four-membered ring in one cyclic transition state, so the β-hydrogen ends up on the departing chlorine: one σ bond and one π bond are made, two σ bonds broken, net charge 0, all electrons paired, no radicals, no ions. That is the classical 1,2-dehydrochlorination of a head-to-tail vinyl chloride unit.

**Verified outcome (pool after the step).**
- `mol_2`: C1=C2 with one H on each carbon, still carrying both chain continuation sites s1 and s2 — i.e. the polymer backbone now contains a –CH=CH– unit.
- `mol_3`: Cl3–H4, a neutral closed-shell HCl molecule released from the chain.
- No rearrangement was needed: the rule's product was already a valid closed-shell Lewis structure (alkene + HCl), so `decide_rearrangement` was `none_needed`.

**Endpoint check.** `confirm_path` matched all three declared requirements against this single step: the C–Cl bond is completely absent in the final pool (`cleaved`), the pattern `[CH]([#6])=[CH]([#6])` is on the polymer chain (`chain`, matched across the chain continuation), and HCl exists as a free molecule (`free`). Operations: 1 accepted step, 0 expansions, 0 supplements, 0 withdrawals, 0 rejected checks.

**Mechanism narrative.** Heating supplies the activation energy; no photon is involved (conditions recorded as dark, 0 photons), and the reaction is a unimolecular thermal elimination on the chain. Each such step converts a –CH₂–CHCl– unit into –CH=CH– and liberates one HCl. Because the new double bond is allylic to the next C–Cl, further eliminations along the same chain are expected to propagate a conjugated polyene sequence, and the HCl released can assist later eliminations (the library also lists a six-centre HCl-bridged relay for this).

**What the engine did and did not establish.**
- Established: atom mapping, connectivity, bond-order and electron bookkeeping, net-neutral closed-shell state, and agreement with the requested endpoint.
- Not established: any barrier or rate. No calculation was requested or run, so this step is a chemically plausible elementary proposal, not a verified energetic preference. Per-step activation energies for dehydrochlorination, the competition with the six-centre HCl-mediated relay (analogous to H1's lower water-relay barrier), radical/chain routes, and whether a given PVC sample instead eliminates mainly at defect sites were not tested here. Details of stereochemistry (the model chain was written without tacticity) and neighbouring-unit effects were also not resolved. No alternative was excluded — only this one was checked and committed.
