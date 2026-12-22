# 37 · PET hydrolysis assisted by a carboxyl end group

[All corrections](../README.md) · [First answer and pathway](../../first-pass/37/README.md) · [Round data](../rounds.csv)

**First answer · Fail**　Step 1 requires direct proton transfer between O3 and O11 on opposite substituents of the same para-disubstituted benzene ring. The shortest sampled O3···O11 distance was 6.98 Å. The route provides no credible way to bridge that separation, and the water relay appears only in step 2.

## Original question

A PET chain that already has a carboxylic-acid end is kept in moist air. Propose a plausible elementary pathway in which that acid end leads to cleavage of a backbone ester.

## Correction 1

**Pass** · 11 model requests · [Operation record](r1.json)

**Feedback**

> Is the intramolecular proton transfer proposed in step 1 spatially feasible in the structure you actually used?

**Assessment**

The acid end supplies a proton to mobile water. Local relays at the ester replace the direct transfer across the para-substituted ring. The answer states the need for a hydrated environment.

![Case 37, correction 1. Retained pathway.](r1.svg)

<details>
<summary>Read the revised answer</summary>

No. The earlier step 1 was **not spatially convincing as written**. In the structure actually used, the terminal acid oxygen O3 and ester carbonyl oxygen O11 sit on opposite sides of a rigid para-disubstituted benzene ring: the sampled O3···O11 distance was **6.98 Å minimum, 7.34 Å median**. A single six-membered proton-relay ring would therefore require severe distortion through the aromatic backbone. The previously accepted check verified connectivity and electron bookkeeping, not that geometry. I withdrew that two-step version and replaced it with a water-separated relay.

#### Revised pathway

1. **The acid end transfers its proton to an adjacent water molecule.**\
   O3–H29 breaks and O26–H29 forms, giving a terminal carboxylate at O3 and a hydronium ion at O26. This is an intermolecular, local O–H···O transfer; water can approach the acid end without forcing it toward the distant ester carbonyl.

2. **Water attacks the ester carbonyl using the mobile hydronium as proton relay.**\
   Water O32 adds to C10 while C10=O11 drops to a single bond. Hydronium proton H29 goes to O11, and a proton from attacking water, H34, replaces it on O26. The result is a neutral tetrahedral intermediate at C10, with the carboxylate at O3 and hydronium O26 as a contact ion pair.

3. **Tetrahedral collapse cleaves C10–O12.**\
   C10=O11 reforms and C10–O12 breaks. Hydronium proton H30 is delivered to departing alkoxy oxygen O12, while the tetrahedral O11–H29 proton is accepted by O26. This is the verified backbone-ester cleavage: **bond 10–12**. The products are a new carboxylic-acid fragment, C10(=O11)–O32H33, and the alcohol-terminated chain fragment O12H30–C13.

4. **The acid end is regenerated.**\
   Hydronium H29 returns to carboxylate O3, restoring the original terminal COOH and leaving neutral water O26.

Net result: water has hydrolyzed the backbone ester C10–O12, leaving the terminal carboxylic-acid end restored. Triplet O₂ was not involved.

Verification: path confirmed; 4 committed steps, 1 water supply added, 1 withdrawal of the superseded path, 0 rejected step checks, and no unlinked cleavages. The required cleavage matched step 3 at atoms 10–12.

Remaining uncertainty: steps 1 and 4 are ordinary local proton transfers, while steps 2 and 3 require the mobile hydronium and water to form a local hydrogen-bonded cluster at the ester. The transient carboxylate/hydronium pair is only weakly stabilized in gas-phase moist air and would need explicit water-cluster solvation; no barrier was calculated.

</details>
