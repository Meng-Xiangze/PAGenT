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

PTFE is treated as a regular linear high-mass polymer composed of –(CF2–CF2)– repeat units.

Heating supplies thermal activation only; no oxygen, peroxide, catalyst or other reagent is added.

Radical intermediates are transient chain ends and are not counted as final products.

Depolymerization is represented as reactive chain-end unzipping after backbone homolysis.

## Retained pathway

![Retained steps](path.svg)

Each row shows the participating species. The engine checked these edits against the material pool. It did not establish kinetics, chemical preference or agreement with the original question.

1. **Homolysis ↔ recombination** · Break C1–C8 · C1 unpaired e⁻ 0→1 · C8 unpaired e⁻ 0→1

2. **Radical 3-centre relay** · C1–C4 1→2 · Break C4–C14 · C1 unpaired e⁻ 1→0 · C14 unpaired e⁻ 0→1

### Declared endpoint

- free · `FC(F)=C(F)F`
- cleaved · `[#6:1](-[#9])(-[#9])-[#6:2](-[#9])(-[#9])`

## Computation

no new calculation

## First answer

A plausible oxygen-free, dark thermal route is radical initiation followed by chain-end unzipping.

1. **Initiation by backbone homolysis.**\
   Thermal cleavage of a C–C bond in the PTFE backbone breaks the bond between atoms C1 and C8, producing two chain-end radicals:
   \[
   \ce{...-CF2(14)-CF2(4)-CF2(1)-CF2(8)-CF2(10)-... -> ...-CF2(14)-CF2(4)-CF2^\bullet(1) + ^\bullet CF2(8)-CF2(10)-...}
   \]
   Verified change: C1–C8 bond order 1 → 0; C1 and C8 each gain one unpaired electron.

2. **β-Scission/chain unzipping to release tetrafluoroethylene.**\
   On the radical-bearing fragment, the C1 radical combines with the adjacent C1–C4 bond to form a double bond, while the C4–C14 σ bond breaks:
   \[
   \ce{...-CF2(14)-CF2(4)-CF2^\bullet(1) -> ...-CF2^\bullet(14) + CF2(1)=CF2(4)}
   \]
   Verified changes: C1–C4 bond order 1 → 2; C4–C14 bond order 1 → 0; the unpaired electron moves from C1 to C14. The expelled molecule contains C1, C4, and fluorines 2, 3, 5, 6: a closed-shell, open-site-free \(\ce{FC(F)=C(F)F}\), tetrafluoroethylene.

The remaining C14 radical can undergo the same unzipping sequence, so this is a propagating chain-end depolymerization rather than a single special atom rearrangement.

**Verification and scope.** The recorded path confirms the required cleavage of the original C1–C8 C–C bond and the net appearance of one free \(\ce{CF2=CF2}\) molecule. It used 2 accepted elementary steps and 2 chain expansions, with 0 added supplies, 0 withdrawals, and 0 rejected step checks. No photons were used, consistent with dark conditions.

The engine verified connectivity, atom balance, electron bookkeeping, and the declared endpoint. It did not calculate a barrier, establish a temperature threshold, or test alternative initiation mechanisms. Radical-pair spin coupling after homolysis is unassigned, and gas-phase modeling leaves condensed-phase cage recombination and crystallinity effects unresolved; this is therefore a plausible bookkeeping-verified mechanism, not proof of kinetic dominance.
