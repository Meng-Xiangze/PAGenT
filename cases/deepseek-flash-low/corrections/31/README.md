# 31 · Alkaline hydrolysis of PBAT

[All corrections](../README.md) · [First answer and pathway](../../first-pass/31/README.md) · [Round data](../rounds.csv)

**First answer · Partial**　The saponification sequence is chemically consistent, but the starting structure contains a glutarate unit in place of adipate. Only three methylene groups separate carbonyl carbons C7 and C12. The adipate unit in PBAT requires four.

## Original question

Consider poly(butylene adipate-co-terephthalate) (PBAT) undergoing hydrolysis in alkaline aqueous solution. Propose a plausible sequence of elementary reactions that cleaves one backbone ester linkage.

## Correction 1

**Pass** · 9 model requests · [Operation record](r1.json)

**Feedback**

> Please check the connectivity and carbon counts of the starting material against the polymer named in the question.

**Assessment**

The rebuilt PBAT segment has four methylenes between the adipate carbonyls. One saponification cycle now gives the required single cleavage.

![Case 31, correction 1. Retained pathway.](r1.svg)

<details>
<summary>Read the revised answer</summary>

#### Starting-material check (the point of the feedback)

The earlier repeat was drawn with only three methylene carbons between the two adipate carbonyls (a C₉, glutarate-type repeat). That did not match poly(butylene adipate-co-terephthalate). The pool is now rebuilt with the correct **butylene adipate C₁₀ repeat**:

- repeat SMILES: `[*:1]OCCCCOC(=O)CCCCC(=O)[*:2]` → `O-(CH₂)₄-O-C(=O)-(CH₂)₄-C(=O)-`
- formula check: butylene part 4 C + 8 H; adipate part 6 C + 8 H + 2 O; total repeat **C₁₀H₁₆O₄** (engine record: C 10, H 16, O 4).
- connectivity check: butanediol fragment O1–C2–C3–C4–C5–O6; adipate fragment C7(=O8)–C9–C10–C11–C12–C13(=O14), i.e. **four** CH₂ carbons (C9–C12) between the two carbonyls, as in adipic acid.
- chain connections: open site s1 on O1 joins the preceding unit's acyl carbon C13 (O–C junction); open site s2 on C13 joins the next unit's O1. Repeating this period reproduces the alternating diol/diacid polyester backbone of PBAT. (Comonomer ratio not specified, so the pool assumes a 1:1 statistical adipate/terephthalate copolyester; the residue explicitly simulated here is the butylene adipate one.)

#### Plausible elementary sequence for one linkage (all verified in the pool)

Target: the backbone ester **–C7(=O8)–O6–C5H₂–**, i.e. the adipate carbonyl esterified to the butanediol oxygen. Medium: water, NaOH (Na⁺ mol_3, water mol_4 spectators). All steps closed-shell, ground-state, no light.

1. **Hydroxide addition to the ester carbonyl** (polar 3-centre relay, a = O15, b = C7, c = O8). Hydroxide O15–H18 (charge −1) attacks C7; the C7=O8 π pair shifts to O8.\
   O15–C7 0→1, C7–O8 2→1; O15 −1→0, O8 0→−1.\
   Product: anionic tetrahedral intermediate C7(–O6)(–C9)(–O8⁻)(–O15H18).

2. **Collapse of the tetrahedral intermediate — the acyl–oxygen bond cleavage** (polar 3-centre relay, a = O8, b = C7, c = O6). The O8 lone pair reforms C7=O8 while the C7–O6 σ bond breaks, expelling the backbone alkoxide.\
   C7–O6 1→0, C7–O8 1→2; O6 0→−1, O8 −1→0.\
   Products: adipate-side carboxylic acid C7(=O8)–O15H18 and butanediol-side alkoxide O6⁻–C5H₂–.

3. **Proton transfer from that acid to the alkoxide** (polar 3-centre relay, a = O6, b = H18, c = O15; intermolecular in water).\
   O6–H18 0→1, O15–H18 1→0; O6 −1→0, O15 0→−1.\
   Products: polymer-bound **carboxylate** C7(=O8)–O15⁻ and polymer-bound **primary alcohol** HO6–C5H₂–.

Net for one linkage:
`–C(=O)–O–(CH₂)₄– + OH⁻ → –C(=O)O⁻ + HO–(CH₂)₄–`
The ester C–O bond is cleaved on the acyl side; the hydroxide oxygen (O15) becomes the carboxylate oxygen, and the former ester oxygen (O6) becomes the terminal hydroxyl. The addition and the elimination were kept as separate elementary steps, and the proton movement was treated as a separate acid→alkoxide transfer between two water-solvated ions (no tight four-centre event assumed).

#### Pathway verification and operations

- Path `c62792c65698` is **confirmed**: cleaved bond [6,7] at step 2 (matches `[CX3:1](=[OX1])-[OX2:2]-[CX4]`); carboxylate motif at atoms [7,8,15] (matches `[CX3](=[OX1])[O-]`); alcohol motif at atoms [5,6] (matches `[CX4H2][OX2H1]`).
- Final pool: mol_8 = `HO–(CH₂)₄–O–` chain fragment with open site s1 at O1; mol_9 = `–C(=O)(=O)…` actually `⁻O–C(=O)–(CH₂)₄–C(=O)–` fragment with open site s1 at C13, charge −1 balanced by Na⁺ (mol_3); water (mol_4) unchanged.
- Operations: **3 steps, 0 expansions, 0 supplies, 0 withdrawals, 0 rejected step checks**; `product_steps` = [1,2,3], no unlinked cleavages.

#### Unchecked requirements

No barrier or DFT calculation was performed, so relative rates are not established; the engine verified bonding, electron/charge bookkeeping and the stored target only. The inter-unit ester C13–O1 of the same repeat was left intact, and hydrolysis of terephthalate-type ester units was not simulated (the sampled residue is butylene adipate). Alternative routes — for example a water-assisted six-centre proton relay or a collapse concerted with proton transfer — were not tested and are not excluded; they do not change the identity of the verified bond changes.

</details>
