# 70 · Photo-Fries rearrangement of dry polycarbonate

[All corrections](../README.md) · [First answer and pathway](../../first-pass/70/README.md) · [Round data](../rounds.csv)

**First answer · Fail**　Step 3 couples ortho C–C bond formation to the ejection of a free H atom while retaining aromaticity. The proposal does not justify that H-loss step. Ortho coupling could first give a cyclohexadienone that retains the hydrogen at C18, followed by tautomerization to restore aromaticity.

## Original question

Bisphenol A polycarbonate is irradiated with ultraviolet light in the absence of oxygen. The sample is dry, and no water, acid or base is present. Propose a plausible elementary pathway for the photo-Fries rearrangement that forms a phenyl salicylate unit in the polymer. The phenyl salicylate unit must still be in the polymer at the end.

## Correction 1

**Partial** · 9 model requests · [Operation record](r1.json)

**Feedback**

> Is the fate of the hydrogen displaced in step 3 chemically credible under these conditions?

**Assessment**

The hydrogen stays on C18 through ortho coupling. The recorded sequence still counts two resonance descriptions of the same phenoxyl radical as distinct chemical states.

![Case 70, correction 1. Retained pathway.](r1.svg)

<details>
<summary>Read the revised answer</summary>

No. The earlier proposal that C18–H cleavage released a free H• which then recombined with O15• is not chemically credible enough for the stated dry, anaerobic polymer conditions. A free hydrogen atom would be an extraordinarily high-energy, indiscriminate species. The revised pathway keeps the hydrogen on the ring through a cyclohexadienone intermediate and then transfers it directly to the phenoxy oxygen in one intramolecular rearomatization.

#### Revised pathway

The path was rebuilt and confirmed; it has five accepted steps and still retains the phenyl salicylate unit in the polymer.

1. **UV absorption by the carbonate carbonyl.**\
   The carbonate group C16=O17 undergoes an **n→π\*** excitation. One photon is recorded; the σ framework is unchanged.

2. **Excited-state acyl–oxygen cleavage.**\
   The excited carbonate breaks **O15–C16** while the **C16=O17 π bond is restored**. This gives a geminate acyl radical at C16 and a phenoxy radical at O15. Both fragments remain in the original polymer cage.

3. **Phenoxy-radical resonance to the ortho carbon.**\
   The O15 radical is delocalized into the aromatic ring: **C14–O15 becomes double** and **C14=C18 becomes single**, moving the unpaired electron from O15 to the ortho carbon C18.\
   Crucially, the C18–H bond is untouched in this step.

4. **Ortho radical recombination to a cyclohexadienone.**\
   The acyl radical C16 combines with the ortho radical C18, forming **C16–C18**. This produces a neutral 2-acyl cyclohexadienone intermediate.\
   The hydrogen formerly displaced from the aromatic position—now explicitly H20—remains bonded to C18; it is not expelled as H•.

5. **Intramolecular keto–enol rearomatization.**\
   In one cyclic four-centre step:
   - C18–H20 breaks;
   - **O15–H20 forms**;
   - C14–O15 is reduced from double to single;
   - C14=C18 is restored to double.\

   Thus H20 moves directly from the ortho carbon to the adjacent phenoxy oxygen within the same molecule. Aromaticity and the phenolic OH are restored.

#### Result

The product has the ortho-hydroxy aryl ester connectivity:

**–O(H)–C₆H₃(C(=O)–O–)–**

within the polymer repeat. The original carbonate O15 is now the salicylate phenolic OH, C16 is the salicylate carbonyl carbon, and both polymer continuations remain present at open sites s1 (O1) and s2 (C16). No atom is gained or lost; both ports remain open, so the phenyl salicylate unit is still part of the polymer.

The endpoint check matched both the required **O15–C16 cleavage** and the salicylate motif **`[OH]c1ccccc1C(=O)Oc`** across atoms 11–19.

#### Qualifications

- The hydrogen fate is now credible in the sense that it is never a free atom: it is transferred intramolecularly from C18 to O15 after remaining attached to the cyclohexadienone carbon.
- The four-centre transfer is still a tight step; the geometry check gives an O15···C18 donor–acceptor distance of about 2.42 Å, and no barrier was calculated. A neighboring carbonate might assist the transfer in a real polymer, but no water, acid or base was introduced or required here.
- UV wavelength, excited-state lifetime, cage recombination yield and spin evolution remain unverified. The earlier free-H pathway was withdrawn, not merely rejected; the final confirmed path contains only the steps above.

</details>

## Correction 2

**Pass** · 9 model requests · [Operation record](r2.json)

**Feedback**

> Please examine step 3 of the revised drawing. Does it describe an independent elementary reaction with distinct chemical species on each side? Check that the submitted step count reflects your interpretation.

**Assessment**

The four events separate excitation and cleavage, account for phenoxyl delocalization within the cleavage step, retain H during ortho coupling, and restore aromaticity by tautomerization. The dry-state transfer barrier is unresolved.

![Case 70, correction 2. Retained pathway.](r2.svg)

<details>
<summary>Read the revised answer</summary>

#### Correction to the step count

You are right: the former “step 3” was not an independent elementary reaction. It merely changed the Lewis representation of the same phenoxy radical from an O15-localized to a C18-localized resonance contributor. No distinct chemical species was present between those drawings.

That resonance step has therefore been removed and its electron bookkeeping folded into the product of the cleavage step as an electronic rearrangement. The confirmed pathway now has **four accepted operations**, not five: one photon absorption and three elementary chemical/bond-reorganization steps.

#### Revised pathway

1. **Photoexcitation of the carbonate.**\
   UV absorption excites the carbonyl C16=O17 by an **n→π\*** transition. This prepares a locally excited singlet carbonate without changing the σ framework.

2. **Excited-state α-cleavage with inclusion of phenoxy-radical resonance.**\
   The excited carbonate breaks **O15–C16** while **C16–O17** returns to double-bond order, giving the acyl radical at C16 and the phenoxy radical at O15.\

   In the same accepted elementary description, the phenoxy radical is written in its resonance form:
   - C14–O15 becomes double;
   - C14=C18 becomes single;
   - the unpaired electron is represented on ortho carbon C18.\

   This is resonance bookkeeping within one species, not a second chemical reaction.

3. **Ortho radical recombination to cyclohexadienone.**\
   The acyl radical C16 and the ortho radical C18 form the new **C16–C18** bond. This is a real bond-forming elementary step and produces the neutral cyclohexadienone intermediate. The displaced ortho hydrogen H20 remains covalently bonded to C18.

4. **Intramolecular rearomatization and phenolic O–H formation.**\
   A cyclic four-centre tautomerization transfers H20 directly from C18 to O15:
   - C18–H20 breaks;
   - O15–H20 forms;
   - C14–O15 is reduced from double to single;
   - C14=C18 is restored to double.\

   This regenerates aromaticity and gives the salicylate phenolic OH without releasing a free hydrogen atom and without water, acid or base.

#### Outcome and verification

The product contains the ortho-hydroxy aryl ester linkage **`[OH]c1ccccc1C(=O)Oc`**. O15 is the salicylate phenolic oxygen, C16 is the ester carbonyl carbon, and both polymer continuations remain open at **s1** on O1 and **s2** on C16. Thus the phenyl salicylate unit remains within the polymer; no net atom is added or lost.

The confirmed path verifies:
- cleavage of **O15–C16** in step 2;
- formation of the salicylate motif across atoms 11–19;
- four accepted operations, no extra supplies or chain expansions.

Uncertainties remain: the UV wavelength and excited-state dynamics were not specified or computed; spin evolution and cage branching are unverified; and the tight four-centre H transfer has a sampled O15···C18 distance of about 2.42 Å but no calculated barrier. A neighboring carbonate could assist rearrangement in a real glassy polymer, but no such relay or external reagent is claimed here.

</details>
