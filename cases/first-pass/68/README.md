# Case 68

[All questions](../README.md) · [Operation record](record.json)

**reported** · declared target matched · 13 requests

## Original question

A cellulose chain composed of β-1,4-linked glucopyranosyl units, each bearing hydroxyl groups at C2, C3 and C6, undergoes photo-oxidation under UV light in air. A discrete amount of tert-butyl hydroperoxide is already present as a peroxide photoinitiator and is not replenished. Propose a plausible elementary pathway that forms a hydroperoxide group (C–OOH) on a ring carbon of the sugar unit. The hydroperoxide must still be on the cellulose chain at the end.

## Starting pool

Submitted SMILES · `OC[C@H]1O[C@@H]([*:1])[C@H](O)[C@@H](O)[C@@H]1O[*:2].CC(C)(C)OO.O=O`

Mapped structures in the initial material pool

`*[C@@H:5]1[O:4][C@H:3]([CH2:2][O:1][H:20])[C@@H:10]([O:11]*)[C@H:8]([O:9][H:22])[C@H:6]1[O:7][H:21]`

`[CH3:12][C:13]([CH3:14])([CH3:15])[O:16][O:17][H:23]`

`[O:18]=[O:19]` · X3Sigma_g-

### Modelling assumptions

The cellulose is represented as one shortest β-1,4-linked D-glucopyranosyl repeat with continuation ports at C1 and O4; hydrogen counts and β stereochemistry are retained.

Air supplies O2, modeled as triplet O=O; no water or bulk solvent was stated.

tert-Butyl hydroperoxide is a finite, non-replenished photoinitiator and need not remain intact at the endpoint.

UV illumination is recorded without a stated finite photon dose.

## Retained pathway

![Retained steps](path.svg)

Each row shows the participating species. The engine checked these edits against the material pool. It did not establish kinetics, chemical preference or agreement with the original question.

1. **Homolysis ↔ recombination** · Break O16–O17 · O16 unpaired e⁻ 0→1 · O17 unpaired e⁻ 0→1

2. **Radical 3-centre relay** · Form O17–H24 · C8 implicit H 1→0 · C8 unpaired e⁻ 0→1 · O17 unpaired e⁻ 1→0

3. **Homolysis ↔ recombination** · Form C8–O18 · O18–O19 2→1 · C8 unpaired e⁻ 1→0 · O19 unpaired e⁻ 0→1 · O18–O19 triplet→∅

4. **Radical 3-centre relay** · Form O19–H25 · C2 implicit H 2→1 · C2 unpaired e⁻ 0→1 · O19 unpaired e⁻ 1→0

5. **Homolysis ↔ recombination** · Form C2–O16 · C2 unpaired e⁻ 1→0 · O16 unpaired e⁻ 1→0

### Declared endpoint

- chain · `[C;R;H0]-[O;X2]-[O;X2;H1]`

## Computation

no new calculation

## First answer

The path is confirmed: five accepted elementary steps, no withdrawals, no rejected checks, and the declared endpoint matched on atoms 8–18–19.

## What the verified mechanism does

Cellulose repeat = one β‑1,4 glucopyranosyl unit (ring C1 = 5, C2 = 6, C3 = 8, C4 = 10, C5 = 3; O2 = 7, O3 = 9, O6 = 1, with continuation ports s1 at C1 and s2 at O4). The initiator is the single tBuOOH (O16–O17) and air supplies triplet O₂ (O18–O19).

1. **Initiator photolysis** — O16–O17 homolysis (recorded with 1 absorbed photon) gives tBuO• at O16 and HO• at O17. The engine flagged no charge change and +2 unpaired electrons; that radical pair is the intended state, so no rearrangement was written.
2. **H abstraction at the ring** — HO• (O17) takes the C3 hydrogen (now H24) from ring carbon C8: O17–H24 formed, C8–H24 broken. Product: water (O17 with H23, H24) plus a C3 carbon radical. Unpaired electron moved from O17 to C8.
3. **O₂ capture** — the C3 radical recombines with one oxygen of triplet O₂: C8–O18 formed and O18–O19 reduced from a double to a single bond, leaving the unpaired electron on O19. This is a chain-bound C3‑peroxyl radical (O2 was consumed as its triplet diradical; the engine does not check spin surfaces).
4. **Chain transfer (the OOH hydrogen)** — because the hydroperoxide initiator is finite and was already spent in step 1, the O–H hydrogen cannot come from another tBuOOH. The peroxyl O19 abstracts a C6 hydrogen (H25, on C2): O19–H25 formed, C2–H25 broken, radical left at C2. Result: **C8–O18–O19–H25, a hydroperoxide on ring carbon C3**, with both ports s1/s2 and the pyranose ring intact.
5. **Termination** — the C6 radical (C2) and the leftover tBuO• (O16) recombine to C2–O16, a C6 tert-butoxy ether; unpaired electrons 2 → 0.

## Endpoint check

`confirm_path` matched the chain requirement on atoms [8, 18, 19]: ring carbon C8 (now H₀) – O18 – O19(H). So the C–OOH sits on a ring carbon and is still part of the cellulose chain. Operations: 5 steps, 0 expansions, 0 supplies, 0 withdrawals, 0 rejected step checks. Both open sites (s1, s2) and the six-membered ring were retained throughout.

## What remains unchecked

- **Light**: one photon was recorded for the O–O homolysis as a hypothesis; the engine reports absorption and electronic evolution as unverified, and no finite dose was stated. Step 1 is justified only because the O–O bond is a UV chromophore; steps 2–5 are thermal radical chemistry.
- **Site selectivity**: C3 vs C1/C6/C2–H abstraction, and HO• versus tBuO• as the abstracting radical, are my chemical choices; the engine checks only bonds and electron bookkeeping. Peroxyl self-termination (Russell-type, giving ketone/alcohol/O₂) or disproportionation were not tested and are not excluded.
- **Energetics**: no barriers were computed. Analogy cards are qualitative only — A4 supports barrierless O₂ capture by a carbon radical, R1 concerns RO–OH homolysis in a different (isolated peroxide) system, and A1 is an intrachain H shift in a crystalline peroxyl, a different medium and radical.
- **Step 5 is a bookkeeping-closing option**: it is a plausible cross-termination, but nothing in the question requires the tert-butoxy ether; the required product is already present after step 4.
