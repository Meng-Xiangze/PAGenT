# Case 68

[All questions](../README.md) · [Operation record](record.json)

**reported** · declared target matched · 12 requests

## Original question

A cellulose chain composed of β-1,4-linked glucopyranosyl units, each bearing hydroxyl groups at C2, C3 and C6, undergoes photo-oxidation under UV light in air. A discrete amount of tert-butyl hydroperoxide is already present as a peroxide photoinitiator and is not replenished. Propose a plausible elementary pathway that forms a hydroperoxide group (C–OOH) on a ring carbon of the sugar unit. The hydroperoxide must still be on the cellulose chain at the end.

## Starting pool

Submitted SMILES · `[*:1]O[C@H]1O[C@H](CO)[C@H]([*:2])[C@@H](O)[C@@H]1O.CC(C)(C)OO.O=O`

Mapped structures in the initial material pool

`*[O:1][C@H:2]1[O:3][C@H:4]([CH2:5][O:6][H:20])[C@H:7](*)[C@@H:8]([O:9][H:21])[C@@H:10]1[O:11][H:22]`

`[CH3:12][C:13]([CH3:14])([CH3:15])[O:16][O:17][H:23]`

`[O:18]=[O:19]` · X3Sigma_g-

### Modelling assumptions

The cellulose is represented by one beta-1,4-linked D-glucopyranosyl repeat period, with glycosidic oxygen in the repeat and the C4-O junction to the next unit.

One molecule of tert-butyl hydroperoxide is initially available as the stated discrete, non-replenished peroxide photoinitiator.

Air is represented by triplet molecular oxygen; water is not assumed to be present.

The UV exposure is illumination without a stated finite photon dose.

## Retained pathway

![Retained steps](path.svg)

Each row shows the participating species. The engine checked these edits against the material pool. It did not establish kinetics, chemical preference or agreement with the original question.

1. **Homolysis ↔ recombination** · Break O16–O17 · O16 unpaired e⁻ 0→1 · O17 unpaired e⁻ 0→1

2. **Radical 3-centre relay** · Form O16–H24 · C8 implicit H 1→0 · C8 unpaired e⁻ 0→1 · O16 unpaired e⁻ 1→0

3. **Homolysis ↔ recombination** · Form C8–O18 · O18–O19 2→1 · C8 unpaired e⁻ 1→0 · O19 unpaired e⁻ 0→1 · O18–O19 triplet→∅

4. **Radical 3-centre relay** · Break O16–H24 · Form O19–H24 · O16 unpaired e⁻ 0→1 · O19 unpaired e⁻ 1→0

### Declared endpoint

- chain · `[C&R]-[O&H0]-[O&H1]`

## Computation

no new calculation

## First answer

## Proposed pathway

Using the numbered atoms in the pool, the confirmed route is:

1. **Photoinitiation by O–O homolysis**\
   UV irradiation of the discrete tert-butyl hydroperoxide cleaves the O16–O17 bond:
   \[
   \mathrm{tBuOOH \rightarrow tBuO^\bullet + HO^\bullet}
   \]
   Verified change: O16–O17 bond order \(1\to0\), with one unpaired electron on O16 and one on O17.

2. **Hydrogen abstraction from the cellulose ring**\
   The tert-butoxyl radical O16\(^\bullet\) abstracts a ring C8–H hydrogen:
   \[
   \mathrm{Cell{-}C8{-}H + tBuO^\bullet \rightarrow Cell{-}C8^\bullet + tBuOH}
   \]
   Verified change: C8–H24 breaks, O16–H24 forms, and the unpaired electron moves to ring carbon C8. C8 is one of the glucopyranosyl ring CHOH carbons, still bearing O9–H.

3. **O₂ capture at the ring carbon radical**\
   The cellulose C8 radical traps triplet O₂ from air:
   \[
   \mathrm{Cell{-}C8^\bullet + {}^{3}O_2 \rightarrow Cell{-}C8{-}O18{-}O19^\bullet}
   \]
   Verified change: C8–O18 forms, O18–O19 becomes a single bond, and the unpaired electron resides on terminal O19. This is a chain-bound alkylperoxyl radical.

4. **Hydrogen transfer to give the hydroperoxide**\
   O19\(^\bullet\) abstracts the O16–H24 hydrogen from the tert-butanol formed in step 2:
   \[
   \mathrm{Cell{-}C8{-}OO^\bullet + tBuOH \rightarrow Cell{-}C8{-}OOH + tBuO^\bullet}
   \]
   Verified change: O16–H24 breaks, O19–H24 forms, and the tert-butoxyl radical is regenerated.

Thus the final hydroperoxide is **C8–O18–O19–H24**, with C8 still a ring carbon of the cellulose chain. The hydrogen in the hydroperoxide is the hydrogen originally abstracted from C8, relayed through tert-butanol.

## Verification

- `confirm_path` succeeded for path `0c62699c24d7`.
- Matched endpoint motif `[C&R]-[O&H0]-[O&H1]` on atoms **[8, 18, 19]**.
- Operation counts: **4 committed steps, 0 expansions, 0 added supplies, 0 withdrawals, 0 rejected step checks**.
- The cellulose open sites **s1** and **s2** remain, so the chain structure is retained.

## Qualifications

- The engine verified connectivity, atom balance, and electron bookkeeping; it did not calculate barriers or prove kinetic feasibility.
- Photochemical absorption and electronic evolution were not verified, and no finite photon count was recorded. The UV-driven O–O homolysis is the stated plausible initiation premise.
- Spin coupling and any triplet-to-doublet evolution during O₂ capture were not verified by the engine.
- Other ring C–H sites, •OH as an alternative abstractor, and other possible H donors such as cellulose hydroxyls were not tested; their exclusion is not claimed.
- The final pool also retains •OH and regenerated tBuO•; later radical termination or secondary oxidation was not modeled.
