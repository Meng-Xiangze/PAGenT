# Case 53

[All questions](../README.md) · [Operation record](record.json)

**reported** · declared target matched · 10 requests

## Original question

A cellulose chain composed of β-1,4-linked glucopyranosyl units, each bearing hydroxyl groups at C2, C3 and C6, undergoes thermo-oxidative aging in air in the dark, with no irradiation. Propose a plausible elementary pathway that forms a hydroperoxide group (C–OOH) on a ring carbon of the sugar unit. The hydroperoxide must still be on the cellulose chain at the end.

## Starting pool

Submitted SMILES · `[*:1][C@@H]1O[C@H](CO)[C@@H](O[C@@H]2O[C@H](CO)[C@@H](O[*:2])[C@H](O)[C@H]2O)[C@H](O)[C@H]1O.O=O`

Mapped structures in the initial material pool

`*[C@@H:1]1[O:2][C@H:3]([CH2:4][O:5][H:25])[C@@H:6]([O:7][C@@H:8]2[O:9][C@H:10]([CH2:11][O:12][H:26])[C@@H:13]([O:14]*)[C@H:15]([O:16][H:27])[C@H:17]2[O:18][H:28])[C@H:19]([O:20][H:29])[C@H:21]1[O:22][H:30]`

`[O:23]=[O:24]` · X3Sigma_g-

### Modelling assumptions

The drawn two-residue window is one cellobiose period of beta-1,4-linked cellulose, with open continuation sites at C1 and O4.

Air is represented by ground-state molecular oxygen O=O; no water, catalyst, radical initiator, or added reagent is assumed beyond the stated thermo-oxidative aging.

The hydroperoxide may form at any ring carbon of a glucopyranosyl unit; the pathway below chooses a representative secondary ring C-H site.

## Retained pathway

![Retained steps](path.svg)

Each row shows the participating species. The engine checked these edits against the material pool. It did not establish kinetics, chemical preference or agreement with the original question.

1. **Radical 3-centre relay** · O23–O24 2→1 · Form O23–H31 · C8 implicit H 1→0 · C8 unpaired e⁻ 0→1 · O24 unpaired e⁻ 0→1 · O23–O24 triplet→∅

2. **Homolysis ↔ recombination** · Form C8–O32 · O32–O33 2→1 · C8 unpaired e⁻ 1→0 · O33 unpaired e⁻ 0→1 · O32–O33 triplet→∅

3. **Radical 3-centre relay** · Form O33–H34 · C10 implicit H 1→0 · C10 unpaired e⁻ 0→1 · O33 unpaired e⁻ 1→0

### Declared endpoint

- chain · `[C&R]-[O&X2&H0]-[O&X2&H1]`

## Computation

no new calculation

## First answer

## Proposed pathway — verified by the engine

**Materials pool:** one cellobiose window of β‑1,4‑cellulose (two glucopyranosyl units, open sites s1 at C1 and s2 at O4; 12 C, 20 H, 10 O, encoded with 20 written carbons including ring O's as numbered), plus triplet O₂ supplied from air; conditions dark (max 0 photons), gas. One further O₂ molecule was added to the pool from the same air supply during the sequence.

### Elementary steps actually recorded (3 steps, all accepted)

**Step 1 — initiation, radical 3‑centre relay (forward), a = O23, b = H@C8, c = C8**
- O23–O24 2 → 1; O23–H31 formed; the C8–H bond broken.
- O24 gains one unpaired electron → HOO• (mol_4, atoms 23, 24, 31) is released.
- C8 (anomeric ring carbon, flanked by O7 and O9) gains one unpaired electron → ring carbon radical on the chain.
- Net: atoms conserved, 0 charge, unpaired 0 → 2; intermolecular, 2 molecules → 2 molecules.

**Step 2 — O₂ trapping, homolysis/recombination in reverse, a = C8, b = O32 (of new triplet O₂, atoms 32–33)**
- C8–O32 formed (order 1); O32–O33 2 → 1; C8 radical quenched to 0; O33 becomes the peroxyl radical.
- Product: chain‑bound C8–O32–O33• (a secondary alkylperoxyl on a ring carbon, analogous to A4/A6 association).
- Net: unpaired 1 → 1, charge 0, molecules 2 → 1. Spin coupling left unassigned by the engine.

**Step 3 — propagation, radical 3‑centre relay (forward), a = O33, b = H@C10, c = C10**
- O33–H34 formed by abstracting the α‑oxy ring C10–H of the neighbouring unit; C10 becomes the new radical (chain‑carrying).
- Product: C8–O32–O33–H, i.e. a hydroperoxide on ring carbon C8, still bonded to O7 (glycosidic link to the first unit) and O9 (ring oxygen) — the chain and its open site s2 are retained.

### Endpoint match and trace
- `confirm_path` on path 5313f9e5a35f returned **confirmed**, `endpoint_verified: true`.
- The required chain motif `[C&R]-[O&X2&H0]-[O&X2&H1]` matched atoms **[8, 32, 33]**: C8 is a ring atom, O32 carries 0 H, O33 carries H34.
- `product_steps: [1, 2, 3]`, `unlinked_cleavages: []` — all three steps are linked through the shared edited atoms C8/O23/O24 then C8/O32/O33 then O33/H34/C10.
- Operation counts: steps 3, supplies 1 (one extra triplet O₂ added; an earlier simultaneous supply attempt was refused only because step 1 was pending — a tool-order refusal, not a chemical rejection), expansions 0, withdrawals 0, rejected step checks 0. No step was withdrawn or discarded.

### What to keep in mind (not verified by the engine)
- No barriers were computed. Step 1 (direct H abstraction by ground‑state triplet O₂) is the conventional initiation of dark thermo‑oxidative autoxidation but is normally slow; a real cellulose sample may initiate instead at pre‑existing defects/hydroperoxides (R1) — that alternative was not tested here.
- The gas medium is a simplification of solid cellulose in air; neighbouring‑group participation and H‑bonding are not represented.
- Spin coupling after the radical–radical combination (C8 + ³O₂) is unassigned; a triplet‑to‑singlet crossing in the peroxyl radical pair is not examined by the engine.
- The remaining HOO• (mol_4) and the C10 radical are by‑products/chain carriers of this sequence; their onward reactions (further propagation, termination, β‑scission) were not explored. The hydroperoxide sits at the anomeric C1 position; other ring C–H sites are formally possible and were not compared.
