# Case 46

[All questions](../README.md) · [Operation record](record.json)

**reported** · declared target matched · 11 requests

## Original question

Isotactic polypropylene undergoes thermo-oxidative aging in air, in the dark. Propose a plausible elementary pathway that forms a tertiary hydroperoxide group (C–OOH) on a backbone carbon that bears a methyl group. The hydroperoxide must still be on the polypropylene chain at the end.

## Starting pool

Submitted SMILES · `[*:1][C@@H](C)[CH2][*:2].O=O`

Mapped structures in the initial material pool

`*[C@@H:1]([CH3:2])[CH2:3]*`

`[O:4]=[O:5]` · X3Sigma_g-

### Modelling assumptions

The periodic stereocentres all have the same relative configuration, so one stereochemically specified repeat represents isotactic polypropylene.

Air supplies triplet O2 (written O=O); no water or nitrogen is treated as a reactant.

The polymer is treated as the condensed-phase substrate exposed to air, so no bulk medium is declared.

The initiation site and detailed radical intermediates are left open because only the final tertiary hydroperoxide on the polymer is requested.

## Retained pathway

![Retained steps](path.svg)

Each row shows the participating species. The engine checked these edits against the material pool. It did not establish kinetics, chemical preference or agreement with the original question.

1. **Radical 3-centre relay** · O4–O5 2→1 · Form O4–H9 · C1 implicit H 1→0 · C1 unpaired e⁻ 0→1 · O5 unpaired e⁻ 0→1 · O4–O5 triplet→∅

2. **Homolysis ↔ recombination** · Form C1–O10 · O10–O11 2→1 · C1 unpaired e⁻ 1→0 · O11 unpaired e⁻ 0→1 · O10–O11 triplet→∅

3. **Radical 3-centre relay** · Form O11–H12 · C7 implicit H 1→0 · C7 unpaired e⁻ 0→1 · O11 unpaired e⁻ 1→0

### Declared endpoint

- chain · `[C&H0](-[C&H3])(-C)(-C)-[O&H0]-[O&H1]`

## Computation

no new calculation

## First answer

A plausible dark, thermal autoxidation route to a chain-bound tertiary hydroperoxide has been verified from the isotactic polypropylene repeat and ground-state triplet O₂. The route uses three elementary steps, no photons, and no chain scission.

### Verified elementary sequence

1. **Initiation by H abstraction at the tertiary backbone C–H**\
   Triplet O₂ (O4–O5) abstracts H9 from the methyl-bearing backbone carbon C1.\
   - O4–H9 forms; C1–H9 breaks.\
   - C1 becomes the tertiary backbone radical; the remaining O₂ fragment becomes HOO• (O5 radical).\
   This is a slow expected thermal initiation in the dark; no initiator was supplied.

2. **O₂ addition to the tertiary chain radical**\
   A second O₂ molecule (O10–O11) adds at C1.\
   - C1–O10 forms, with the terminal O11 retaining the radical.\
   - This gives the chain-bound tertiary peroxyl radical C1–O10–O11•.

3. **Hydrogen transfer to the peroxyl radical**\
   Terminal O11 abstracts H12 from the tertiary C–H of the adjacent propylene repeat at C7.\
   - O11–H12 and C7–H12 cleavage occur without chain cleavage.\
   - The product contains C1–O10–O11–H12, i.e. a C–OOH group on the original methyl-bearing backbone carbon C1.\
   - C7 becomes a new chain radical, so autoxidation can continue by further O₂ addition and H abstraction.

### Structural result

The confirmed motif is centred on atom 1:\
C1 bears a methyl group (C2), two backbone carbons (C3 and C8), and the hydroperoxide O10–O11–H12. Thus the tertiary C–OOH remains covalently attached to the polypropylene chain.

### Scope and uncertainty

- Path confirmation matched the requested motif through atoms C1, C2, C3, C8, O10 and O11.\
- Operations: 3 accepted steps, 1 chain expansion, 1 additional O₂ supply, 0 withdrawals and 0 rejected checks.\
- The engine verified connectivity, element/charge balance and electron bookkeeping; it did not calculate barriers. A direct O₂ abstraction from a tertiary C–H is expected to be slow, so this pathway is plausible for long-term dark thermo-oxidative aging rather than a fast room-temperature reaction.\
- Spin coupling of the radical products and possible triplet/singlet interconversion were not verified. No alternative initiation mechanisms, such as trace-radical or hydroperoxide decomposition, were available in the specified pool or excluded by this run.
