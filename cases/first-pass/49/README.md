# 49 · Methine oxidation in PLA

[All cases](../README.md)  ·  [Operation record](record.json)  ·  [← 48](../48/README.md)  ·  [50 →](../50/README.md)

**Answered** · declared target matched · 11 requests

## Original question

Polylactic acid undergoes thermo-oxidative aging in air, in the dark. Propose a plausible elementary pathway that forms a hydroperoxide group (C–OOH) on a backbone methine carbon. The hydroperoxide must still be on the polymer chain at the end.

## Retained pathway

![Retained events in sequence](path.svg)

Brackets with ‡ show proposed bond changes. Electronic labels describe the proposed states.

## First answer

A three-step dark thermal autoxidation pathway was verified. All three accepted steps lie on the confirmed path (`079074dc7731`); the final hydroperoxide is attached to an intact PLA backbone methine carbon.

1. **Initiation — methine H abstraction by triplet O₂.**\
   Triplet O₂ (O6–O7) abstracts H8 from the backbone methine C2 of PLA. The engine records C2–H8 breaking and O6–H8 forming; C2 gains one unpaired electron and O7 remains a radical, giving chain-bound methine radical C2• and HOO•. No photon is used; the recorded photon limit is zero.

2. **O₂ addition — formation of the chain-bound peroxyl radical.**\
   The methine radical C2 combines with a second O₂ molecule (O9–O10): C2–O9 forms, C2’s unpaired electron is paired, and O10 remains a radical. This gives the chain-bound peroxyl radical C2–O9–O10•. The backbone remains connected through O1 and C4.

3. **Propagation — hydroperoxide installation.**\
   Peroxyl radical O10 abstracts H16 from the methine C12 of a neighboring PLA chain. O10–H16 forms and C12–H16 breaks; C12 becomes a radical. The first chain now contains C2–O9–O10–H16, i.e. a C–OOH group on the original backbone methine carbon, and the second chain carries the new radical.

The endpoint checker matched the required chain motif at atoms `[1,2,3,4,5,9,10]`. In the product, C2 is still bonded to the ester oxygen O1, methyl C3, carbonyl C4, and peroxide oxygen O9, and now has no hydrogen; O9–O10–H16 is the hydroperoxide. No backbone bond was cleaved, and both polymer continuation sites remain open.

**Recorded operations:** 3 accepted elementary steps, 2 supplies added (one O₂ and one donor PLA chain), 0 chain expansions, 0 withdrawals, and 0 rejected step checks. Thus nothing was withdrawn or rejected; the engine verified connectivity, electron bookkeeping, and the declared endpoint.

**Unverified limitations:** This establishes a structurally valid radical pathway, not a barrier or rate. Direct H abstraction from a PLA methine C–H by triplet O₂ is the likely slow initiation step and was not energy-calculated; in real dark aging, trace hydroperoxide decomposition or impurities may initiate more readily. Radical-pair spin coupling, cage escape, oxygen diffusion, and solid-state chain mobility were not checked. The final pool is radical-bearing—HOO• and the donor-chain methine radical remain—so the autoxidation chain would continue unless terminated.

<details>
<summary>Starting pool, declared endpoint and event ledger</summary>

### Starting pool

Submitted SMILES · `[*:1]O[CH](C)C(=O)[*:2].O=O`

Mapped structures in the initial material pool

`*[O:1][CH:2]([CH3:3])[C:4](*)=[O:5]`

`[O:6]=[O:7]` · X3Sigma_g-

### Modelling assumptions

PLA is represented as the regular linear repeat [-O-CH(CH3)-C(=O)-] with open continuation at both ends.

Air is modeled as O2 only; no water or other air components are included.

The stated dark condition excludes photochemical excitation; only thermal oxidation is considered.

The hydroperoxide is formed on an intact backbone methine carbon by replacement of its H, with the polymer backbone retained.

No named molecular product is supplied; inferred co-products and intermediate steps will be stated when the pathway is assembled.

### Declared endpoint

- chain · `[C&X4&H0](-[O&X2&H0]-[O&X2&H1])(-[O&X2&H0])(-[C&X3&H0]=[O&X1])-[C&H3]`

### Event ledger

1. **Radical 3-centre relay** · O6–O7 2→1 · Form O6–H8 · C2 implicit H 1→0 · C2 unpaired e⁻ 0→1 · O7 unpaired e⁻ 0→1 · O6–O7 triplet→∅
2. **Homolysis ↔ recombination** · Form C2–O9 · O9–O10 2→1 · C2 unpaired e⁻ 1→0 · O10 unpaired e⁻ 0→1 · O9–O10 triplet→∅
3. **Radical 3-centre relay** · Form O10–H16 · O10 unpaired e⁻ 1→0 · C12 implicit H 1→0 · C12 unpaired e⁻ 0→1

</details>
