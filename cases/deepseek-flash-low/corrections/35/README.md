# 35 · Dehydrochlorination of PVC in aqueous base

[All corrections](../README.md) · [First answer and pathway](../../first-pass/35/README.md) · [Round data](../rounds.csv)

**First answer · Partial**　The proposed elimination gives the requested backbone alkene. Step 1 assigns a discrete carbanion at C1 after hydroxide removes a proton from the saturated backbone, with no explanation of how that anion would be stabilized in water. Concerted elimination would avoid this intermediate.

## Original question

Consider poly(vinyl chloride) (PVC) in contact with moist, alkaline water in the dark, without added oxidants or light. Water and hydroxide are in unlimited supply. Propose a plausible elementary pathway that leaves a C=C bond on the polymer backbone.

## Correction 1

**Pass** · 5 model requests · [Operation record](r1.json)

**Feedback**

> Is the intermediate you propose at the end of step 1 a credible discrete species in this medium?

**Assessment**

Concerted E2 elimination forms the backbone alkene, water and chloride without requiring a discrete alkyl carbanion in water.

![Case 35, correction 1. Retained pathway.](r1.svg)

<details>
<summary>Read the revised answer</summary>

You were right to press on that point. A discrete secondary backbone carbanion (`–CH₂–C⁻H–` on PVC) is **not** a credible long-lived intermediate in moist, strongly alkaline water: it would be far more basic than water and would be protonated essentially on contact, so an E1cb route with a discrete carbanion intermediate is a poor description of this medium. I have therefore withdrawn the two-step proposal and replaced it with a single concerted elementary step.

**Revised pathway (path `421ab66d9b02`, confirmed; endpoint_verified = true)**

Conditions unchanged: aqueous, alkaline, dark, no added oxidant, water/OH⁻ unlimited.

- **Elementary step 1 — concerted E2 elimination (open_4bond_concerted, single step).** Hydroxide O4 (atom 4, charge −1) abstracts a β-hydrogen from backbone carbon C1 (the hydrogen is tracked as atom 9 derived from C1), while in the same step:
  - C1–H(9) 1→0 (proton transfer to hydroxide),
  - O4–H(9) 0→1 (water formed),
  - C1–C2 1→2 (backbone π bond formed),
  - C2–Cl3 1→0 (chloride expelled, Cl3 0→−1; O4 −1→0).

  The engine reports an open-chain 5-centre TS (C1, C2, Cl3, O4, H9) with no hypercoordination and exact electron/charge balance. No carbanion, radical, O₂ or photon is involved.

**How the requested outcome is met**

- Chain check (C1=C2, one H on each carbon): matched at atoms [1, 2] in step 1.
- Cleaved check (loss of C2–Cl3): matched at bond [2, 3] in step 1.
- Both requirements feed from the same single product step, so they are linked. No unlinked cleavages, no photon steps, no cycles.

**Operation counts (final accepted state)**

- Accepted steps: 1. Expansions: 0. Supplementations: 0.
- Withdrawals: 2 (the earlier stepwise E1cb route was withdrawn back to the original pool before the revised step was committed; one earlier draft that would have transferred hydroxide's own H onto C1 was also discarded before commit).
- Rejected checks: 1 (direction-ambiguous repeat of the elimination). Rejection and withdrawal are tool events, not chemical steps; none of the withdrawn material is part of the pathway.

**What remains unverified**

- No barrier or rate was computed; the engine checks bonds, electron/charge bookkeeping and declared targets only.
- The stereochemical requirement (anti-periplanar β-H and C–Cl along the chain) and the relative weight of E2 versus any surface/interface-mediated process under real PVC/alkaline-water conditions are not tested by this graph check.
- I did not claim any untested alternative was excluded; the revision states only which pathway is more credible in this medium.

</details>
