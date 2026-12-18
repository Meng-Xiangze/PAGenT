# Case 51

[All questions](../README.md) · [Operation record](record.json)

**reported** · declared target matched · 11 requests

## Original question

Polyamide 6 (PA6, nylon 6), repeating unit –(CH2)5–C(=O)–NH–, undergoes thermo-oxidative aging in air in the dark, with no irradiation. Propose a plausible elementary pathway that forms an N-vicinal backbone hydroperoxide, that is a –CH(OOH)–NH–C(=O)– group on the polyamide chain. The hydroperoxide must still be on the PA6 chain at the end.

## Starting pool

Submitted SMILES · `[*:1]N([H])CCCCC(=O)[*:2].O=O`

Mapped structures in the initial material pool

`*[N:1]([H:2])[CH2:3][CH2:4][CH2:5][CH2:6][C:7](*)=[O:8]`

`[O:9]=[O:10]` · X3Sigma_g-

### Modelling assumptions

PA6 is treated as a regular linear N-H polyamide with its specified –(CH2)5–C(=O)–NH– repeat.

Air supplies molecular oxygen only; no water, catalyst, initiator, or irradiation is added.

A thermal H-abstraction initiation can generate the N-vicinal backbone carbon radical without committing to the detailed initiator identity.

The hydroperoxide end group is the polymer-bound –CH(OOH)–NH–C(=O)– motif, not free H2O2.

## Retained pathway

![Retained steps](path.svg)

Each row shows the participating species. The engine checked these edits against the material pool. It did not establish kinetics, chemical preference or agreement with the original question.

1. **Radical 3-centre relay** · O9–O10 2→1 · Form O9–H19 · C3 implicit H 2→1 · C3 unpaired e⁻ 0→1 · O10 unpaired e⁻ 0→1 · O9–O10 triplet→∅

2. **Homolysis ↔ recombination** · Form C3–O20 · O20–O21 2→1 · C3 unpaired e⁻ 1→0 · O21 unpaired e⁻ 0→1 · O20–O21 triplet→∅

3. **Radical 3-centre relay** · Form O21–H22 · C5 implicit H 2→1 · C5 unpaired e⁻ 0→1 · O21 unpaired e⁻ 1→0

### Declared endpoint

- chain · `[C;H1]([O;H0][O;H1])([#6])[N;H1][C;H0](=O)[#6]`

## Computation

no new calculation

## First answer

## Pathway (three verified elementary steps, dark, air, 3O₂)

**Pool:** one PA6 segment expanded at the N-side open site (so N1 is amide-bonded to carbonyl C12(=O11)–C13) and triplet O₂ (mol_2, O9–O10). Conditions recorded: dark, 0 photons; 1 expansion, 1 O₂ supplement, 3 accepted steps, 0 withdrawals, 0 rejected checks.

1. **Initiation – H abstraction by triplet O₂** (`radical_3center_relay`, a = O9, b = H@3, c = C3): O9–H19 formed, the C3–H bond (on the N-vicinal methylene) broken, the unpaired electron left on O10. Products: backbone radical –C3H•–NH–C(=O)– plus HOO• (mol_4).
2. **O₂ capture – radical recombination** (`homolysis_recombination` in the recombination direction, a = C3, b = O20 of a fresh triplet O₂ from the supplement): C3–O20 bond formed, O21 keeps one unpaired electron. Product: the backbone peroxyl –CH(OO•)–NH–C(=O)–.
3. **Hydroperoxide formation – intramolecular 1,5-H abstraction** (`radical_3center_relay`, a = O21, b = H@5, c = C5): O21–H22 formed, one C5–H broken; the unpaired electron moves to C5. Product: **–CH(OOH)–NH–C(=O)–** on the chain (C3 H₁, O20 H₀, O21 H₁, O–O single bond), plus a chain radical at C5.

**Endpoint check (`confirm_path`, path 232f0c7a9e9f): confirmed.** The matched atoms [1, 3, 4, 11, 12, 13, 20, 21] confirm the N-vicinal motif –CH(OOH)–NH–C12(=O11)–C13– with the polyamide repeat junction N1–C12 intact and both chain ports untouched. The hydroperoxide oxygens (O20, O21) derive from the second O₂; the first O₂ left as HOO• still in the pool, together with the C5 radical, as radicals that persist in this medium. No rearrangement step was needed at any of the three stages (all charge-neutral, no adjacent radical pair to pair into a π bond).

## What the engine did not verify

- **No energies or barriers.** The initiation step (3O₂ abstracting C–H directly) is bookkeeping-valid but is expected to be slow at ordinary temperatures; I did not calculate it, and a peroxide-homolysis initiation (ROOH → RO• + HO•, cf. R1) or an intermolecular H-abstraction from a neighbouring chain are untested alternatives. Analogy (A4, A7) with alkyl-radical O₂ capture does not establish these barriers.
- **Spin.** Radical-pair spin coupling and cage branching are unassigned/facility-level bookkeeping only; singlet O₂ was not invoked and no excited state or photon absorption is involved (photons 0).
- The six-membered geometry of the 1,5-H abstraction is only a topological/geometric argument; the engine's TS record is a three-centre relay and no cyclic barrier was computed.
- The subsequent fate of HOO• and the C5 radical (termination, further oxidation, crossover to other backbone sites) was not explored, since it lies outside the requested endpoint.
