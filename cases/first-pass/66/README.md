# Case 66

[All questions](../README.md) · [Operation record](record.json)

**reported** · declared target matched · 11 requests

## Original question

Polyisoprene, repeating unit –CH2–C(CH3)=CH–CH2–, undergoes photo-oxidation under UV light in air. A hydroperoxide group is already present on the chain as the starting point for the photochemistry. Propose a plausible elementary pathway that forms an allylic hydroperoxide group (C–OOH) on the polyisoprene chain. The hydroperoxide must still be on the chain at the end.

## Starting pool

Submitted SMILES · `[*:1][CH:1]([O:11][OH:12])[C:2]([CH3:3])=[CH:4][CH2:5][CH2:6][C:7]([CH3:8])=[CH:9][CH2:10][*:2].[O:13]=[O:14]`

Mapped structures in the initial material pool

`*[CH:1]([C:2]([CH3:3])=[CH:4][CH2:5][CH2:6][C:7]([CH3:8])=[CH:9][CH2:10]*)[O:11][O:12][H:15]`

`[O:13]=[O:14]` · X3Sigma_g-

### Modelling assumptions

The polyisoprene is modeled as a short 1,4-polyisoprene window with both chain continuations retained as open ports.

The pre-existing hydroperoxide is placed on an allylic CH2 of the first written repeat; its photolysis is treated as the radical initiation step.

Air is represented by triplet O2, O=O, as a supply; no finite photon dose is specified, so UV illumination is left without a photon cap.

The final chain-bound hydroperoxide may be at a different allylic site after transfer of the hydroperoxide function, while the original photolyzed hydroperoxide is not required to survive.

## Retained pathway

![Retained steps](path.svg)

Each row shows the participating species. The engine checked these edits against the material pool. It did not establish kinetics, chemical preference or agreement with the original question.

1. **Homolysis ↔ recombination** · Break O11–O12 · O11 unpaired e⁻ 0→1 · O12 unpaired e⁻ 0→1

2. **Radical 3-centre relay** · Form O12–H16 · C5 implicit H 2→1 · C5 unpaired e⁻ 0→1 · O12 unpaired e⁻ 1→0

3. **Homolysis ↔ recombination** · Form C5–O13 · O13–O14 2→1 · C5 unpaired e⁻ 1→0 · O14 unpaired e⁻ 0→1 · O13–O14 triplet→∅

4. **Radical 3-centre relay** · Form O14–H17 · C10 implicit H 2→1 · C10 unpaired e⁻ 0→1 · O14 unpaired e⁻ 1→0

### Declared endpoint

- chain · `C=C-[C&H1]-O-[O&H1]`

## Computation

no new calculation

## First answer

A four-step chain-bound allylic hydroperoxide pathway was checked and confirmed (`path_id f092bde500a5`, `endpoint_verified: true`). The newly formed hydroperoxide remains attached to the polyisoprene chain.

### Elementary steps

1. **Photolytic O–O homolysis**\
   One photon is recorded for breaking `O11–O12` of the starting chain hydroperoxide. This gives the chain alkoxy radical `C1–O11•` and hydroxyl radical `•O12–H15`.

2. **Allylic H abstraction by •OH**\
   `•O12H` abstracts an allylic hydrogen from `C5` (`H16`). This forms water (`O12–H15,H16`) and an allylic carbon radical at `C5`. The verified change is `O12–H16` formed and `C5–H16` broken, with the radical transferred from `O12` to `C5`.

3. **O₂ capture at the allylic radical**\
   Triplet O₂ (`O13–O14`) adds to `C5`: the `C5–O13` bond forms and `O13–O14` changes from double to single. The unpaired electron moves to terminal `O14`, producing the allylic peroxyl radical `chain–C5(H)–O13–O14•`.

4. **Hydroperoxide formation by H transfer**\
   `O14•` abstracts an allylic hydrogen from `C10` (`H17`). This forms `O14–H17`, completing the chain-bound hydroperoxide `chain–C5(H)–O13–O14–H17`, and transfers the radical to `C10`.

The final chain motif matched by the engine is `C=C-[C&H1]-O-[O&H1]`, using atoms `[2, 4, 5, 13, 14]`. Thus `C2=C4–C5(H)–O13–O14(H)` is the new allylic hydroperoxide, with the hydroperoxide still bonded to the polymer chain. Both chain open sites (`s1` and `s2`) remain, so the chain is retained.

### Bookkeeping, limits, and unresolved points

- Confirmed operations: **4 accepted steps, 0 expansions, 0 additions, 0 withdrawals, 0 rejected step checks**; no unlinked cleavages or unlinked photon steps were reported.
- The engine verified the bond edits, electron bookkeeping, retained chain connectivity, and the declared hydroperoxide motif. It does not establish kinetic feasibility or exclude alternative pathways.
- One photon absorption was recorded, with no finite photon cap. However, `absorption_verified` and `electronic_evolution_verified` are both false; excited-state accessibility and possible surface crossings were not tested.
- Radical-pair spin coupling was left unassigned, and no barrier or local DFT calculation was run, so this is a mechanistically reasonable radical-chain proposal rather than a computed energetics result.
- The final pool still contains `O11•` on `C1` and the propagated allylic radical at `C10`. Their subsequent termination or further oxidation is left unresolved and is not needed for the confirmed structural endpoint.
