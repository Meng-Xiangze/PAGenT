# Case 53

[All questions](../README.md) · [Operation record](record.json)

**reported** · declared target matched · 10 requests

## Original question

A cellulose chain composed of β-1,4-linked glucopyranosyl units, each bearing hydroxyl groups at C2, C3 and C6, undergoes thermo-oxidative aging in air in the dark, with no irradiation. Propose a plausible elementary pathway that forms a hydroperoxide group (C–OOH) on a ring carbon of the sugar unit. The hydroperoxide must still be on the cellulose chain at the end.

## Starting pool

Submitted SMILES · `[*:1][C@H]1O[C@H](CO)[C@H](O[*:2])[C@@H](O)[C@@H]1O.O=O`

Mapped structures in the initial material pool

`*[C@H:1]1[O:2][C@H:3]([CH2:4][O:5][H:14])[C@H:6]([O:7]*)[C@@H:8]([O:9][H:15])[C@@H:10]1[O:11][H:16]`

`[O:12]=[O:13]` · X3Sigma_g-

### Modelling assumptions

Air is modeled as a molecular oxygen supply, written O=O; no water or added initiator is supplied unless stated.

The cellulose chain is represented by one β-D-anhydroglucose period with glycosidic continuation ports; molecular weight and chain-end identities are unspecified.

Thermo-oxidative aging in the dark is treated as thermal radical autoxidation with photons = 0.

The required hydroperoxide may occur on any ring carbon of a glucopyranosyl unit because the user did not specify C1, C2, C3, C4 or C5.

A plausible radical-chain mechanism is intended; no catalyst or radical initiator was specified.

## Retained pathway

![Retained steps](path.svg)

Each row shows the participating species. The engine checked these edits against the material pool. It did not establish kinetics, chemical preference or agreement with the original question.

1. **Radical 3-centre relay** · O12–O13 2→1 · Form O12–H19 · C10 implicit H 1→0 · C10 unpaired e⁻ 0→1 · O13 unpaired e⁻ 0→1 · O12–O13 triplet→∅

2. **Homolysis ↔ recombination** · Form C10–O17 · O17–O18 2→1 · C10 unpaired e⁻ 1→0 · O18 unpaired e⁻ 0→1 · O17–O18 triplet→∅

3. **Radical 3-centre relay** · Form O18–H20 · C8 implicit H 1→0 · C8 unpaired e⁻ 0→1 · O18 unpaired e⁻ 1→0

### Declared endpoint

- chain · `[C&R]-O-[O&H1]`

## Computation

no new calculation

## First answer

A verified three-step dark thermal radical pathway is available. The engine confirmed the endpoint chain match `"[C&R]-O-[O&H1]"` at atoms **10–17–18**, with the hydroperoxide still attached to the cellulose chain.

### Elementary steps

1. **Initiation by H-atom transfer to triplet O₂**
   - C10–H19 is broken and O12–H19 is formed.
   - This produces a cellulose C10-centered radical and an HOO• species containing O12–O13; the unpaired electron remains on O13.
   - No photon is used.

2. **O₂ capture by the ring-carbon radical**
   - The C10 radical combines with a second O₂ molecule.
   - C10–O17 is formed, and the O17–O18 bond is reduced in bond order, leaving the terminal peroxyl radical on O18.
   - The intermediate is a chain-bound C10–O17–O18• peroxyl radical.

3. **Hydrogen-atom transfer to the peroxyl radical**
   - The adjacent ring C8–H is transferred to terminal O18.
   - O18–H20 is formed and C8–H is broken.
   - The product contains the hydroperoxide **C10–O17–O18–H20** on the glucopyranosyl ring carbon C10, while a new radical remains on ring carbon C8.

### Verification and limitations

- Confirmed operations: **3 accepted steps, 0 expansions, 1 oxygen-supply addition, 0 withdrawals, 0 rejected checks**.
- The chain’s two continuation ports remain at atoms 1 and 7, so the hydroperoxide remains on the cellulose chain.
- An HOO• molecule remains as a separate byproduct; a new C8-centered cellulose radical also remains.
- The engine verifies connectivity, atom balance, charge, and recorded dark conditions. It does **not** establish the activation barriers, the geometry of the intramolecular C8–H transfer, or whether other initiation routes compete. No DFT calculation was performed.
- In particular, direct H abstraction from cellulose by triplet O₂ can be slow; the proposed sequence is a structurally valid radical-autoxidation route for aging, not a claim that it is the fastest or unique pathway.
