# 36 · Acetic acid–promoted deacetylation of cellulose acetate

[All corrections](../README.md) · [First answer and pathway](../../first-pass/36/README.md) · [Round data](../rounds.csv)

**First answer · Partial**　The route accounts for ester activation, water addition and release of acetic acid. In step 5, the neutral tetrahedral intermediate collapses through a strained four-membered arrangement that couples direct O6-to-O4 proton transfer to C5–O4 cleavage. The acetic acid regenerated in step 4 could mediate both proton transfers through a six-membered arrangement.

## Original question

A cellulose acetate film is stored in moist air. Acetic acid has already formed. Propose a plausible elementary pathway by which that acetic acid leads to cleavage of another acetate side group, releasing a free acetic acid molecule and leaving a hydroxyl group on the chain.

## Correction 1

**Pass** · 5 model requests · [Operation record](r1.json)

**Feedback**

> Please reconsider the geometry of the proton transfer during the final cleavage in step 5 in the stated environment.

**Assessment**

The acetic acid regenerated in step 4 shuttles two protons during collapse in step 5. This restores the polymer hydroxyl and releases a net molecule of acetic acid.

![Case 36, correction 1. Retained pathway.](r1.svg)

<details>
<summary>Read the revised answer</summary>

#### Revised answer

I revisited the final proton transfer and replaced the earlier tight four-centre collapse in step 5 with a **six-centre relay mediated by the regenerated acetic acid molecule**. The earlier step 5 was withdrawn, not rejected; it is no longer part of the pathway. Steps 1–4 are unchanged.

Using the pool numbering: the scissile acetate ester is\
$$
\mathrm{C3{-}O4{-}C5(=O6){-}C7}
$$
and the preformed acetic acid is C17–C18(=O19)–O20–H26.

#### Elementary steps

1. **Proton transfer from acetic acid to water.**\
   Acetic acid O20–H26 protonates water O21, giving acetate O20⁻ and hydronium O21–H26⁺.\
   *Verified:* O20–H26 breaks; O21–H26 forms; O20 becomes −1 and O21 becomes +1.

2. **Carbonyl activation.**\
   Hydronium transfers H26 to the ester carbonyl oxygen O6, regenerating water O21 and giving a protonated carbonyl at O6.\
   *Verified:* O21–H26 breaks; O6–H26 forms; O6 becomes +1.

3. **Water attack on the activated carbonyl.**\
   Water O21 attacks acyl carbon C5. The C5=O6 π bond becomes a C5–O6 single bond, and C5–O21 forms, producing the tetrahedral oxonium intermediate.\
   *Verified:* C5–O6 2→1; C5–O21 0→1; O21 becomes +1 and O6 becomes neutral.

4. **Deprotonation to the neutral tetrahedral intermediate.**\
   Acetate O20⁻ removes H27 from O21, regenerating acetic acid and giving the neutral tetrahedral intermediate.\
   *Verified:* O21–H27 breaks; O20–H27 forms; both O20 and O21 return to neutral.

5. **Six-centre relay collapse and leaving-group protonation.**\
   Instead of transferring H26 directly from O6 to O4 through a tight four-centre cycle, a second acetic acid molecule acts as a proton carrier. The verified cyclic six-centre arrangement is\
   $$
   \mathrm{O20{-}H26{-}O6{-}C5{-}O4{-}H27}
   $$
   with the roles:
   - O6–H26 donates H26 to the acetic-acid oxygen O20;
   - O20–H27 donates H27 to the leaving ester oxygen O4;
   - C5–O4 breaks;
   - C5=O6 reforms.

   *Verified bond changes:*\
   O20–H27 1→0; O20–H26 0→1; O6–H26 1→0; O4–H27 0→1; C5–O4 1→0; C5–O6 1→2.

This gives **O4–H27 on the polymer** and releases a free acetic acid molecule, C5(=O6)–O21H28–C7. The relay acetic acid remains an acetic acid molecule, now carrying H26 on O20. The step is charge-neutral and closed-shell, and the engine reports a monocyclic six-centre TS with no hypercoordination.

#### Verified endpoint

`confirm_path` succeeded for path `f0f0dbdecee7`:

- **Cleavage:** `[CH3:7][C:5](=[O:6])[O:4]` matched; O4–C5 is broken in step 5.
- **Chain hydroxyl:** `[O&H1]-C` matched at O4–C3.
- **Free acetic acid:** `CC(=O)O` matched, increasing from one to two acetic acid molecules. The product acid contains atoms C5, O6, C7, O21.

Operation record for the revised path: **5 accepted steps, 0 expansions, 0 supplements, 1 withdrawal, 0 rejected step checks**.

#### Caveats

The six-centre relay avoids the strained direct four-centre proton transfer and uses an acetic acid molecule already available in the film. However, the engine verified connectivity, valence, electron bookkeeping, and endpoint matching only; it did **not** compute a barrier or optimize a saddle point. The relative barrier for this relay versus a water-assisted pathway, and the role of the surrounding moist film, remain unquantified. Triplet O₂ remains an unchanged spectator. The engine does not prove kinetic feasibility or exclude untested alternatives.

</details>
