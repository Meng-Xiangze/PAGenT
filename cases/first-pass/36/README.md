# Case 36

[All questions](../README.md) · [Operation record](record.json)

**reported** · declared target matched · 7 requests

## Original question

A cellulose acetate film is stored in moist air. Acetic acid has already formed. Propose a plausible elementary pathway by which that acetic acid leads to cleavage of another acetate side group, releasing a free acetic acid molecule and leaving a hydroxyl group on the chain.

## Starting pool

Submitted SMILES · `[*:1][C@@H]1O[C@H](COC(C)=O)[C@@H](O[*:2])[C@H](O)[C@@H]1O.O.CC(=O)O.O=O`

Mapped structures in the initial material pool

`*[C@@H:1]1[O:2][C@H:3]([CH2:4][O:5][C:6]([CH3:7])=[O:8])[C@@H:9]([O:10]*)[C@H:11]([O:12][H:22])[C@@H:13]1[O:14][H:23]`

`[O:15]([H:24])[H:25]`

`[CH3:16][C:17](=[O:18])[O:19][H:26]`

`[O:20]=[O:21]` · X3Sigma_g-

### Modelling assumptions

The unspecified cellulose acetate substitution is represented by one regular beta-1,4 anhydroglucose period carrying a C6 acetate and C2/C3 hydroxyls; the periodic representation is only a representative local acetate-containing chain environment.

Moist air supplies water and oxygen; oxygen is not required in the proposed acid-catalyzed hydrolysis pathway.

The preformed acetic acid acts as a proton-transfer catalyst and is regenerated after acyl-oxygen cleavage.

Open ports denote continuation of the real beta-1,4 cellulose backbone and are not additional atoms.

## Retained pathway

![Retained steps](path.svg)

Each row shows the participating species. The engine checked these edits against the material pool. It did not establish kinetics, chemical preference or agreement with the original question.

1. **6-centre cyclic concerted** · C6–O8 2→1 · Form C6–O15 · Form O8–H26 · Break O15–H24 · Form O19–H24 · Break O19–H26

2. **4-centre cyclic concerted** · Break O5–C6 · Form O5–H26 · C6–O8 1→2 · Break O8–H26

### Declared endpoint

- cleaved · `[CH3:1][C:2](=O)[O:3][CH2:4]`
- chain · `[C&H2:1]-[O&H1:2]`
- free · `CC(=O)O`
- present · `CC(=O)O`

## Computation

no new calculation

## First answer

## Verified pathway: acetic-acid-catalyzed acyl–oxygen cleavage of a cellulose acetate side group

The engine confirmed the path (`9e84ada7c586`, 2 committed elementary steps, both product steps linked, cleavage linked to the released acid). All atom numbers below are from the established pool.

**Starting pool (relevant atoms):** chain C4–**O5**–**C6**(=O8)–C7(CH₃) acetate; water **O15**–H24/H25; preformed acetic acid C16–C17(=O18)–**O19**–H26.

### Step 1 — Concerted six-centre relay (neutral, no free ion pair)
`v1=O8, v2=H26, v3=O19, v4=H24, v5=O15, v6=C6`

- The preformed acetic acid transfers H26 to the ester carbonyl oxygen **O8** (O19–H26 breaks, O8–H26 forms).
- Water **O15** attacks the acetyl carbon **C6** (O15–C6 forms); the C6=O8 π bond drops to single.
- One water proton **H24** is taken by the acetate oxygen **O19** (O15–H24 breaks, O19–H24 forms), regenerating acetic acid immediately.

Net: ester + water + CH₃COOH → neutral tetrahedral intermediate at C6 (bearing O5, O8–H26, O15–H25) + regenerated CH₃COOH (mol_6). Charge and radical bookkeeping stayed at zero throughout. Because the medium is gas, this coordinated relay was chosen over a stepwise route to a bare acetate/protonated-carbonyl ion pair, which would be unstabilized there.

### Step 2 — Four-centre elimination from the tetrahedral intermediate
`v1=O5, v2=H26, v3=8, v4=6`

- C6–O8 reforms the C=O (order 1→2).
- H26 transfers from O8 to the leaving ester oxygen **O5** (O8–H26 breaks, O5–H26 forms).
- The acyl–oxygen bond **C6–O5 breaks**.

### Final state (as returned)
- **Chain hydroxyl:** C4–O5–H26, i.e. `[C&H2]-[O&H1]` (matched at atoms C4/O5).
- **New free acetic acid:** mol_8 = C7–C6(=O8)–O15–H25, `CC(=O)O` (matched in steps 1–2; count 1 → 2).
- **Regenerated catalyst acid:** mol_6 = the original acetic acid, now carrying H24 on O19.
- Net stoichiometry: one ester + one H₂O → chain–OH + one CH₃COOH, with the preformed acid acting catalytically. O₂ (mol_4) was not used.

## What was checked vs. what remains unchecked
- **Checked by the engine:** bond orders, electron/unpaired count, formal-charge sum, element balance, the cleavage of the C6–O5 bond, the retained chain OH, and the increase in free acetic acid.
- **Not established by the engine:** actual barriers. Both TSS are strained concerted rings — the 4-centre [H26–O5–C6–O8] elimination is a tight four-centre transfer. In water (H1/H2-type precedents) a water-relay or stepwise ionic route would likely be competitive, so the gas-phase preference for this concerted path is an assumption, not a computed result. If a calculation were to be run, the decisive comparison would be this 4-centre elimination against a water-assisted relay in the stated medium; local DFT on the six- and four-centre TSS would test it. No such job was run here.
