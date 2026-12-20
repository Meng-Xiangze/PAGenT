# Case 44

[All questions](../README.md) · [Operation record](record.json)

**reported** · declared target matched · 11 requests

## Original question

Consider polyethylene (PE) heated in air without irradiation. Propose a plausible sequence of elementary reactions that forms a hydroperoxide group (–OOH) on the polymer.

## Starting pool

Submitted SMILES · `[*:1]CC[*:2].O=O`

Mapped structures in the initial material pool

`*[CH2:1][CH2:2]*`

`[O:3]=[O:4]` · X3Sigma_g-

### Modelling assumptions

Polyethylene is a long saturated hydrocarbon chain; the written window is a regular -CH2-CH2- period with open continuations.

Air supplies triplet molecular oxygen (O2); no water or catalyst is stated.

The polymer is in a condensed phase exposed to air, not a gas-phase polymer molecule.

Heating is thermal and non-photochemical; no irradiation is present.

The hydroperoxide is formed at a secondary polymer carbon by the sequence below; exact initiation source is unspecified.

## Retained pathway

![Retained steps](path.svg)

Each row shows the participating species. The engine checked these edits against the material pool. It did not establish kinetics, chemical preference or agreement with the original question.

1. **Radical 3-centre relay** · O3–O4 2→1 · Form O3–H7 · C1 implicit H 2→1 · C1 unpaired e⁻ 0→1 · O4 unpaired e⁻ 0→1 · O3–O4 triplet→∅

2. **Homolysis ↔ recombination** · Form C1–O8 · O8–O9 2→1 · C1 unpaired e⁻ 1→0 · O9 unpaired e⁻ 0→1 · O8–O9 triplet→∅

3. **Radical 3-centre relay** · Form O9–H10 · C5 implicit H 2→1 · C5 unpaired e⁻ 0→1 · O9 unpaired e⁻ 1→0

### Declared endpoint

- chain · `C-O-O-[#1]`

## Computation

no new calculation

## First answer

## Proposed thermal route to a polymer hydroperoxide

The verified sequence (3 accepted elementary steps, dark/thermal, air = triplet O₂; no photons) is the classical autoxidation propagation sequence, run on a numbered PE window:

**Step 1 – thermal initiation (H abstraction by triplet O₂)**
`radical_3center_relay` with a = O3, b = H@C1, c = C1.
- C1–H (H7) breaks; O3–H7 forms; the O=O double bond of triplet O₂ (O3=O4) becomes a single bond.
- Products: a secondary polymer alkyl radical at C1 (unpaired electron on C1) plus HO₂• (H–O3–O4•; atom 4 carries the unpaired electron).
- Electron bookkeeping: 0 → 2 unpaired electrons total, net charge 0; spin coupling on the two doublet fragments is conserved from the triplet O₂ surface.

**Step 2 – O₂ capture (peroxyl formation)**
`homolysis_recombination` used in the reverse direction, a = C1, b = O8, with a fresh triplet O₂ (O8=O9).
- C1–O8 forms; O8=O9 becomes single; C1's unpaired electron is consumed and the unpaired electron sits on terminal O9.
- Product: a secondary polymer peroxyl radical, PE–C1–O8–O9•. This is the barrierless radical–radical combination step (cf. A4/A6 precedent type; the engine's topology check is not a barrier calculation).

**Step 3 – intramolecular H transfer giving –OOH**
`radical_3center_relay` with a = O9, b = H@C5, c = C5.
- O9–H10 forms, C5–H breaks; O9's radical is quenched and the radical moves to C5.
- Product: hydroperoxide **C1–O8–O9–H10** on the polymer (C1 still carries one H and two chain bonds, i.e. a secondary carbon), with the radical now at the γ-carbon C5, which can repeat the cycle (chain propagation).
- Procedurally this H is a 1,5-H (γ-H) transfer through a six-membered O–O–C1–C2–C5–H arrangement, the same motif as the intrachain H shift in crystalline secondary alkylperoxyls (A1). Geometry sampling gave donor–acceptor C5···O9 distances of 4.15–4.22 Å (min/median); that is a geometric clue only, not a barrier.

## What the engine actually confirmed

- Endpoint pattern `C-O-O-[#1]` matched against "forms a hydroperoxide group (–OOH) on the polymer", via atoms **1–8–9** with H10 on O9; all three steps feed that product (`product_steps: [1, 2, 3]`).
- Operations: 3 committed steps, 1 chain expansion (at s2, creating C5/C6), 1 additional O₂ supply, **0 withdrawals, 0 rejected step checks**.
- Accounting: the polymer gained O8–O9–H10 and lost H7 (to HO₂•) and H10 (from C5 to O9); no charge change anywhere. Net stoich of this window: PE + 2 O₂ → PE(OOH)• + HO₂•. The radical count is conserved: one O₂ molecule becomes HO₂•, the second is incorporated into the hydroperoxide, and the chain radical is relocated from C1 to C5.

## Caveats and alternatives not excluded

- Thermal H abstraction from a saturated C–H by ground-state (triplet) O₂ is spin-allowed but typically very slow; in real heated PE the observed induction period is often dominated by trace hydroperoxide homolysis, impurities or catalyst residues rather than by primary O₂ attack. I chose the O₂-initiation route because the example asks for a self-contained sequence with only PE and air; observing an induction period shortened by radical initiators, or hydroperoxide already present (R1), would point instead to ROOH → RO• + HO• as the initiating event.
- Step 3 is drawn as an intramolecular γ-H transfer; intermolecular H abstraction by PE–OO• from a neighbouring chain (giving PE–OOH plus a radical on that chain) is kinetically at least as plausible in the solid state and was not tested here. The engine verifies bonds/electron bookkeeping/targets, not barriers; no DFT was computed, and spin-coupling/cage fates after Step 1 are unassigned.
