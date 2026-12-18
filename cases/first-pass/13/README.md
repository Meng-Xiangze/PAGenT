# Case 13

[All questions](../README.md) · [Operation record](record.json)

**reported** · declared target matched · 6 requests

## Original question

Consider poly(vinyl acetate) (PVAc) heated in the dark without oxygen or added reagents. Propose a plausible elementary pathway that releases a free, closed-shell acetic acid molecule and leaves an unsaturation on the polymer backbone.

## Starting pool

Submitted SMILES · `[*:1]CC(OC(C)=O)[*:2]`

Mapped structures in the initial material pool

`*[CH2:1][CH:2](*)[O:3][C:4]([CH3:5])=[O:6]`

### Modelling assumptions

The PVAc is treated as a regular head-to-tail linear chain of –CH2–CH(OAc)– repeats.

The dark, oxygen-free, reagent-free conditions exclude oxidation and added acid/base agents.

The proposed release is a thermal beta-H transfer/ester pyrolysis concerted through a six-membered transition state.

## Retained pathway

![Retained steps](path.svg)

Each row shows the participating species. The engine checked these edits against the material pool. It did not establish kinetics, chemical preference or agreement with the original question.

1. **6-centre cyclic concerted** · C1–C2 1→2 · Break C2–O3 · O3–C4 1→2 · C4–O6 2→1 · Form O6–H7 · C1 implicit H 2→1

### Declared endpoint

- cleaved · `[CH:1]-[O:2][C](=O)[CH3]`
- chain · `[CH]=[CH]`
- free · `CC(=O)O`

## Computation

no new calculation

## First answer

## Result

The declared endpoint was confirmed (`path_id: c53197011ad3`, confirmed, 1 accepted step, no expansions, no supplies, no withdrawals, no rejected checks).

**Species after the step**
- Polymer fragment `mol_2`: C1(H)=C2(H), both atoms carrying the chain continuation ports s1/s2 → the backbone unsaturation `[CH]=[CH]`.
- Free molecule `mol_3`: CH₃–C(=O3)–O6–H, i.e. acetic acid `CC(=O)O` (net new, 0 → 1).

## The elementary step (thermal ester pyrolysis, β-H transfer)

One concerted six-centre cyclic step (`primitive.cyclic_6center`), ring order C1–C2–O3–C4–O6–H7:

| Change | Before → after |
|---|---|
| C1–C2 | 1 → 2 (backbone C=C forms) |
| C1–H7 | 1 → 0 (β-H leaves the chain CH₂, now CH) |
| C2–O3 | 1 → 0 (the α-C–ester-O bond breaks; acetic acid detaches) |
| O3–C4 | 1 → 2 (the ester alkoxy O becomes the C=O of the acid) |
| C4–O6 | 2 → 1 (the original carbonyl O becomes O–H) |
| O6–H7 | 0 → 1 (H delivered to the carbonyl oxygen) |

No charges and no unpaired electrons appear at any point (0 → 0, |charge| 0 → 0), four atoms C, six H, two O are conserved, and one molecule becomes two — so both products are closed-shell.

## Why this is reasonable under the stated conditions

- **Dark, no O₂, no reagents.** Nothing in this step requires a photon, a radical initiator, or an external acid/base; it is an intramolecular, unimolecular (roughly) bond reorganisation of the ester group with a neighbouring β-C–H. Dark conditions are consistent: no absorbed photons were recorded (max_photons 0), and no step uses light.
- **Six-membered TS, not a tight four-centre one.** The hydrogen reaches the acyl oxygen through the ring C1–C2–O3–C4–O6, so the proton is delivered "in flight" and the two oxygens of the ester exchange roles (alkoxy O → C=O, carbonyl O → O–H). This is the standard topology for ester pyrolysis giving alkene + carboxylic acid, and it avoids a bare ion pair or free H⁺. By analogy only: card H1/H2 and the general six-centre relay pattern show that a relayed proton transfer avoids the tight direct transfer, and the engine's geometry check reports no hypercoordination in this ring.
- **Spin.** Everything stays a closed-shell singlet dia/paramagnetic-free path — the engine confirms unpaired electrons 0 → 0. Radical-pair routes (O–O homolysis of a peroxide, R1; radical H-abstraction, A1/A2/A5) are **not** needed here and were not tested; they are simply different hypotheses for a different starting material.
- **Chain retention.** Only the pendant ester leaves; the C1–C2 backbone bond is retained and simply raised to bond order 2. Both chain continuation ports are untouched.

## What the engine did and did not check

Checked: atom roles and connectivity of the six-centre ring, bond-order bookkeeping, no charges/radicals, atom balance, dark/zero-photon condition, the cleavage of C2–O3, the `[CH]=[CH]` backbone motif, and net formation of one acetic acid.

Not checked, and not to be assumed: an activation barrier or its height (no calculation was run; the engine verifies topology and electron bookkeeping only), whether a competing radical or ion-pair pathway might be lower in energy, and how a real PVAc melt's neighbouring units, chain conformation, or residual monomer/acid traces would affect the rate. Analogy cards (A-series, H1/H2, R1) are qualitative context only — no numbers were transferred, and no barrier may be inferred from them.
