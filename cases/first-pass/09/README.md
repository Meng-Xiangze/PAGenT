# Case 09

[All questions](../README.md) · [Operation record](record.json)

**reported** · declared target matched · 10 requests

## Original question

Consider poly(tetrafluoroethylene) (PTFE) heated in the dark without oxygen. Propose a plausible sequence of elementary reactions that releases a free tetrafluoroethylene (CF₂=CF₂) molecule.

## Starting pool

Submitted SMILES · `[*:1]C(F)(F)[*:2]`

Mapped structures in the initial material pool

`*[C:1](*)([F:2])[F:3]`

### Modelling assumptions

PTFE is modeled as an ideal regular linear chain with no specified end groups or additives.

Heating supplies thermal energy for homolytic backbone scission; the system is dark and oxygen-free.

The requested tetrafluoroethylene is a net released product; other fragments or byproducts are unspecified.

## Retained pathway

![Retained steps](path.svg)

Each row shows the participating species. The engine checked these edits against the material pool. It did not establish kinetics, chemical preference or agreement with the original question.

1. **Homolysis ↔ recombination** · Break C1–C8 · C1 unpaired e⁻ 0→1 · C8 unpaired e⁻ 0→1

2. **Radical 3-centre relay** · C1–C5 1→2 · Break C5–C11 · C1 unpaired e⁻ 1→0 · C11 unpaired e⁻ 0→1

### Declared endpoint

- free · `FC(F)=C(F)F`
- cleaved · `[C:1](F)(F)-[C:2](F)(F)`

## Computation

no new calculation

## First answer

**Confirmed pathway (2 steps, 3 chain expansions, 0 supplies, 0 withdrawals, 0 rejected steps)**

The engine modelled PTFE as an ideal linear chain `FC(F)([*:1])[*:2]` and expanded it to a four-carbon window (three C–C backbone bonds), then accepted:

1. **Step 1 — backbone homolysis (primitive.homolysis_recombination).** The C1–C8 backbone σ bond was broken: bond order 1 → 0, and one unpaired electron appeared on C1 and one on C8. No charge is created; the chain splits into a radical fragment bearing C8 (with its two F, atoms 7/8/9) and a larger radical fragment bearing C1.
2. **Step 2 — β-scission radical relay (primitive.radical_3center_relay, roles a = C1, b = C5, c = C11).** C1–C5 order 1 → 2, C5–C11 order 1 → 0, and the unpaired electron moved from C1 to C11. This detaches the closed-shell molecule C1(F)2=C5(F)2 — a free CF₂=CF₂ — and leaves a new chain-end radical at C11, so the radical centre propagates along the chain (the unzipping step).

Endpoint check: the cleaved-bond requirement `[C:1](F)(F)-[C:2](F)(F)` matched the broken C1–C8 bond, and the free-product requirement `FC(F)=C(F)F` matched one net molecule of tetrafluoroethylene (0 before → 1 after). No further rearrangement was needed at either step; both were committed as `none_needed`.

**What the verification covers and what it does not**
- Verified: bond/electron bookkeeping, element balance (C/F counts unchanged at each step), charge neutrality, radical count, and presence/absence of the required structures.
- Recorded conditions: dark, no photons, no oxygen. The chain scission is therefore presented as thermally driven; the engine does not check activation barriers, so I make no quantitative claim about the homolysis or β-scission barrier, and no calculation was run. The mechanistic analogy is radical depolymerisation of perfluorinated chains; that precedent alone does not establish a rate.
- The radical-pair spin coupling after the homolysis is explicitly left unassigned by the engine, and cage recombination versus escape is not tested — the accepted pathway is the escape-plus-β-scission branch.
- The model window is four CF₂ units with open continuation sites; real PTFE would require the chain to continue at the surviving open sites, shown as mol_3 and mol_5. Other routes (e.g. direct molecular elimination, or radical attack on a neighbouring chain) were not tested and are not excluded by the engine.
