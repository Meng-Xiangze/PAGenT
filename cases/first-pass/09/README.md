# Case 09

[All questions](../README.md) · [Operation record](record.json)

**reported** · declared target matched · 9 requests

## Original question

Consider poly(tetrafluoroethylene) (PTFE) heated in the dark without oxygen. Propose a plausible sequence of elementary reactions that releases a free tetrafluoroethylene (CF₂=CF₂) molecule.

## Starting pool

Submitted SMILES · `[*:1]C(F)(F)C(F)(F)[*:2]`

Mapped structures in the initial material pool

`*[C:1]([F:2])([F:3])[C:4](*)([F:5])[F:6]`

### Modelling assumptions

The PTFE chain is represented by one regular –CF2–CF2– repeat with open continuation sites.

The requested product is a free CF2=CF2 molecule detached from the chain; other thermal products are unrestricted.

The dark, oxygen-free condition means thermal energy only, with no photons and no O2 supply.

The detailed end groups and subsequent radical fates are not specified by the request.

## Retained pathway

![Retained steps](path.svg)

Each row shows the participating species. The engine checked these edits against the material pool. It did not establish kinetics, chemical preference or agreement with the original question.

1. **Homolysis ↔ recombination** · Break C1–C8 · C1 unpaired e⁻ 0→1 · C8 unpaired e⁻ 0→1

2. **Homolysis ↔ recombination** · C1–C4 1→2 · Break C4–C14 · C1 unpaired e⁻ 1→0 · C14 unpaired e⁻ 0→1

### Declared endpoint

- cleaved · `[C:1](F)(F)-[C:2](F)(F)`
- cleaved · `[C:1](F)(F)-[C:2](F)(F)`
- free · `FC(F)=C(F)F`

## Computation

no new calculation

## First answer

A plausible local sequence for oxygen-free, dark thermal heating of PTFE is:

1. **Backbone homolysis.** Break one –CF₂–CF₂– backbone bond, C1–C8, homolytically. This gives one unpaired electron on C1 and one on C8.
2. **Second backbone homolysis coupled to C=C formation.** Break the other adjacent backbone bond, C4–C14, and pair the two radicals on C1 and C4 to increase C1–C4 from a single to a double bond. This detaches atoms C1/C4 with their four fluorines as free CF₂=CF₂ and leaves a radical at C14 on the remaining chain.

Overall, two polymer C–C σ bonds are broken and one C=C π bond is formed; the released molecule is closed-shell CF₂=CF₂. The residual chain fragments retain carbon radicals, whose subsequent termination or further fragmentation is outside the requested target.

The path was verified structurally: two cleavages matched the two –CF₂–CF₂– backbone connections, and the free product matched FC(F)=C(F)F. Operation counts were 2 accepted steps, 2 chain expansions, 0 added supplies, 0 withdrawals, and 0 rejected step checks.

This is a structural and electron-bookkeeping proposal, not a claim about the exact barrier, radical-pair spin history, or whether the second step is concerted or occurs through a short-lived intermediate; those kinetic and spin questions remain unchecked.
