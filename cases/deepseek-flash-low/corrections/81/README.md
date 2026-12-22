# 81 · Hydroxyl radical–initiated scission of PET in air

[All corrections](../README.md) · [First answer and pathway](../../first-pass/81/README.md) · [Round data](../rounds.csv)

**First answer · Partial**　The sequence accounts for chain scission and the origin of the carboxyl end group. Two H transfers lack support. In step 3, a peroxyl radical abstracts H from water to regenerate HO•. In step 7, a second peroxyl radical abstracts H from the very carbon to which its peroxide group is attached.

## Original question

Poly(ethylene terephthalate) (PET), repeating unit –O–CH2CH2–O–C(=O)–C6H4–C(=O)–, is exposed to hydroxyl radicals (HO•) in air. The hydroxyl radicals are in unlimited supply. Propose a plausible elementary pathway, initiated by HO•, that leads to oxidative chain scission and forms a carboxylic acid chain end on the PET fragments.

## Correction 1

**Pass** · 23 model requests · [Operation record](r1.json)

**Feedback**

> Please reassess the hydrogen donors and the feasibility of the transfers in steps 3 and 7.

**Assessment**

Two supplied HO• radicals form H₂O₂ in the pool. H₂O₂ and HO₂• replace the water and self-abstraction donors. The final acyloxy radical takes a formyl H from a separate fragment to form the acid end.

![Case 81, correction 1. Retained pathway.](r1.svg)

<details>
<summary>Read the revised answer</summary>

#### Revised answer after the hydrogen-donor reassessment

The questionable transfers have been replaced. The revised 11-step pathway (`path_id` `a0b46c4ae92c`) is confirmed by the engine to give both required results:

- cleavage of the PET ethylene `C2–C3` bond, recorded at step 6;
- a carboxylic acid end on the terephthalate fragment, `C7–C5(=O6)–O4H`, matched through atoms `[4,5,6,7]`.

#### What changed in the hydrogen transfers

- **Old step 3, peroxyl accepting H from water:** replaced. Water is a very poor H donor for a peroxyl radical because the O–H bond of water is much stronger than the O–H bond being formed in the hydroperoxide.
- **New step 3:** two additional HO• radicals, allowed because hydroxyl radicals are unlimited, recombine to H₂O₂.
- **New step 4:** the C2 peroxyl radical abstracts H from H₂O₂, giving the C2 hydroperoxide and HO₂•. This is a much more plausible peroxyl H-abstraction because H₂O₂ and the hydroperoxide have comparable O–H bond strengths.
- **Old step 7, C3 peroxyl abstracting a hydrogen from its own C3:** replaced. That would generate a C3 radical prematurely and was not a good elementary H-transfer model.
- **New step 8:** the C3 peroxyl radical reacts with the HO₂• produced in step 4, giving the C3 hydroperoxide and O₂. This is the standard radical-termination-type reaction `RO₂• + HO₂• → ROOH + O₂` and avoids the self-abstraction problem.

#### Revised elementary sequence

Using the numbered pool: `C2–C3` is the PET ethylene bond; `O4` is the ester oxygen that becomes the acid oxygen; `C5=O6` is the terephthalate carbonyl.

1. **Initiation.** HO• O15 abstracts H from C2, giving water and a C2 carbon radical.
2. **First O₂ trapping.** Triplet O₂ (O16–O17) adds at C2, giving `C2–O16–O17•`.
3. **H₂O₂ formation.** Two supplied HO• radicals (O22–H23 and O24–H25) recombine to H₂O₂, O22–O24 with hydrogens H23 and H25.
4. **Hydroperoxide formation.** O17• abstracts H23 from H₂O₂, giving `C2–O16–O17–H23` and HO₂• `O22–O24–H25`.
5. **O–O homolysis.** Break O16–O17 to give the C2 alkoxy radical `C2–O16•` plus `HO•`.
6. **Required C–C scission.** β-Scission breaks `C2–C3`, forms `C2=O16`, and leaves the C3 radical still attached to `O4–C5–aryl`. This is the accepted cleavage step; the engine records broken bond `[2,3]`.
7. **Second O₂ trapping.** The C3 radical adds triplet O₂ (O20–O21), giving `C3–O20–O21•`.
8. **HO₂• as hydrogen donor.** O21• abstracts H25 from HO₂•, forming the C3 hydroperoxide `C3–O20–O21–H25` and O₂ (O22=O24). This removes the old unfavorable C3 self-H abstraction.
9. **Second O–O homolysis.** Break O20–O21 to give the C3 alkoxy radical `C3–O20•` plus `HO•`.
10. **C3–O4 β-scission.** Breaking C3–O4 with formation of `C3=O20` releases the O4 radical on the terephthalate carbonyl C5.
11. **Protonation to acid.** O4• abstracts the formyl-type H from the C2 formate fragment, forming the required `C7–C5(=O6)–O4H` acid end and linking the acid oxygen back through the C3–O4 scission.

#### Engine verification and operation count

- **11 accepted elementary steps**
- **3 supply additions:** two additional HO• radicals and the second O₂ molecule
- **2 withdrawals:** the previous route was withdrawn to replace the poor H donors; withdrawal is not a chemical rejection
- **0 rejected step checks**
- `confirm_path` confirmed the endpoint with all 11 steps in `product_steps`, `unlinked_cleavages` empty, and both endpoint checks matched.

#### Remaining limitations

The revised steps 4 and 8 use more credible hydrogen donors, but this remains a gas-phase model with no DFT barrier calculations. The O–H relays remain 3- or 4-center processes; the O₂ produced in step 8 has an unassigned electronic term, and radical-pair spin coupling is not verified. Step 11 is still an intermolecular formyl-H transfer to an acyloxy-type O radical and would benefit from a better explicit donor or solvent; it is retained because it closes the verified acid end and links the acid oxygen to the scission sequence. The engine checks connectivity, electron bookkeeping and endpoints, not kinetics or uniqueness of the mechanism.

</details>
