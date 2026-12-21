# Case 01

[All questions](../README.md) · [Operation record](record.json)

**reported** · declared target matched · 11 requests

## Original question

Consider polyethylene (PE) undergoing thermal degradation in the dark without oxygen. Propose a plausible sequence of elementary reactions that forms a carbon–carbon double bond on the polymer backbone.

## Starting pool

Submitted SMILES · `[*:1][CH2:1][CH2:2][*:2]`

Mapped structures in the initial material pool

`*[CH2:1][CH2:2]*`

### Modelling assumptions

PE is represented as an ideal linear saturated chain of repeating -CH2-CH2- units with open continuation bonds.

The initial thermal degradation chemistry is initiated thermally without illumination or oxygen, but no catalyst, temperature, or chain length is specified.

A plausible radical pathway may also cause chain scission or other secondary events; only formation of a backbone C=C unit is locked as mandatory.

## Retained pathway

![Retained steps](path.svg)

Each row shows the participating species. The engine checked these edits against the material pool. It did not establish kinetics, chemical preference or agreement with the original question.

1. **Homolysis ↔ recombination** · Break C1–C3 · C1 unpaired e⁻ 0→1 · C3 unpaired e⁻ 0→1

2. **Radical 3-centre relay** · Form C1–H7 · C1 unpaired e⁻ 1→0 · C6 implicit H 2→1 · C6 unpaired e⁻ 0→1

3. **Radical 3-centre relay** · Form C3–H8 · C5–C6 1→2 · C3 unpaired e⁻ 1→0 · C5 implicit H 2→1 · C6 unpaired e⁻ 1→0

### Declared endpoint

- chain · `[CH1]=[CH1]`

## Computation

no new calculation

## First answer

The engine confirmed the pathway (`path_id` 09aabea8908b, `endpoint_verified: true`). It ran 3 accepted elementary steps, 2 chain expansions, 0 withdrawals and 0 rejected step checks; the locked target "[CH1]=[CH1]" matched on atoms 5–6.

## Proposed sequence (dark, no O₂, thermal)

**Step 1 — Initiation: backbone C–C homolysis.**\
A backbone bond (atom 1 – atom 3) breaks homolytically:
- C1–C3 order 1 → 0; C1 and C3 each gain one unpaired electron.

This is the thermal initiation step; it splits one chain into two carbon-centred macroradicals (mol_2 and mol_3). Spin coupling on the two radicals is recorded as unassigned — no excited state, surface crossing or light is invoked, and the engine does not check radical-pair spin.

**Step 2 — Intramolecular backbiting (1,4-H transfer).**\
Within the four-carbon macroradical, the primary radical at C1 abstracts a hydrogen from the backbone carbon C6:
- C1–H7 formed; C6–H (H7) broken; C1 unpaired e⁻ 1 → 0; C6 unpaired e⁻ 0 → 1.

The abstracted H (H7) is kept as an explicit atom bound to C1, quenching C1 to a CH₃ end and placing the radical at the internal, secondary carbon C6. The sampled geometry (C1···C6 ≈ 3.1 Å, 32/32 conformers) is consistent with a 5-membered transfer TS; no barrier was computed.

**Step 3 — Disproportionation / β-H transfer with C=C formation.**\
The secondary radical C6 (on mol_5) combines with the other macroradical C3 (on mol_6):
- C3–H8 formed (C3 radical 1 → 0); C5–H8 broken; and the electron rearrangement raises C5–C6 from 1 → 2 with both unpaired electrons quenched.

Net result: an internal vinylene unit forms on the backbone fragment — C5 and C6 are each CH (one H) joined by a double bond, i.e. **–CH=CH–** with the polymer continuation still attached at C6. Fragment mol_6 is left as a saturated C3–H8 / C4 end.

## What the engine verified vs. what it did not

Verified by the engine: atom connectivity, bond-order changes, charge balance, unpaired-electron bookkeeping, molecule counts and the declared endpoint motif. All three steps trace to the product through shared edited atoms (product_steps = [1, 2, 3]), and no required cleavage was left unlinked.

Not verified (my mechanistic judgement, open to challenge):
- **Barriers/kinetics.** No DFT or transition-state energies were computed here. The 1,4-H backbiting (5-membered TS) and the intermolecular disproportionation are proposed as plausible low-energy radical steps, but the engine neither proves feasibility nor excludes alternatives. A 6-membered (1,5) backbiting shift might compete in longer real chains, and a competing β-scission would instead give a terminal vinyl group (CH=CH₂), which the locked [CH1]=[CH1] target excludes.
- **Spin.** Triplet/singlet coupling of the radical pair and any cage effects are unassigned.
- **Conditions.** Temperature, chain length and radical concentration were not specified; the model is an ideal linear –CH₂–CH₂– chain, and I assumed no catalyst, no light and no oxygen (consistent with the recorded dark/0-photon conditions).
- **Net release.** Step 1 already produces chain scission, so the product is a shorter polymer bearing the internal C=C plus a saturated fragment; the question only locked formation of the backbone double bond, which is satisfied.
