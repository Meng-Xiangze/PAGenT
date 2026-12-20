# Case 31

[All questions](../README.md) · [Operation record](record.json)

**reported** · declared target matched · 9 requests

## Original question

Consider poly(butylene adipate-co-terephthalate) (PBAT) undergoing hydrolysis in alkaline aqueous solution. Propose a plausible sequence of elementary reactions that cleaves one backbone ester linkage.

## Starting pool

Submitted SMILES · `[*:1]OCCCCOC(=O)CCCCC(=O)OCCCCOC(=O)c1ccc(cc1)C(=O)[*:2].[OH-]`

Mapped structures in the initial material pool

`*[O:1][CH2:2][CH2:3][CH2:4][CH2:5][O:6][C:7](=[O:8])[CH2:9][CH2:10][CH2:11][CH2:12][C:13](=[O:14])[O:15][CH2:16][CH2:17][CH2:18][CH2:19][O:20][C:21](=[O:22])[c:23]1[cH:24][cH:25][c:26]([C:29](*)=[O:30])[cH:27][cH:28]1`

`[O-:31][H:32]`

### Modelling assumptions

PBAT is a random copolymer of butanediol adipate and butanediol terephthalate; the drawn window shows one adipate and one terephthalate unit joined by butane-1,4-diol, with both chain continuations kept as open sites.

The alkaline aqueous medium is represented by hydroxide ion in bulk water; no temperature, concentration or catalyst beyond OH- was stated.

Only the ester C(=O)-O backbone bond is the target; any backbone ester linkage is acceptable, so the drawn one (adipate carbonyl to butanediol O) stands for it.

Water is treated as solvent and the ultimate proton donor, not as a separate drawn reactant.

## Retained pathway

![Retained steps](path.svg)

Each row shows the participating species. The engine checked these edits against the material pool. It did not establish kinetics, chemical preference or agreement with the original question.

1. **Closed-shell 3-centre relay** · C7–O8 2→1 · Form C7–O31 · O8 charge 0→-1 · O31 charge -1→0

2. **Closed-shell 3-centre relay** · Break O6–C7 · C7–O8 1→2 · O6 charge 0→-1 · O8 charge -1→0

3. **Closed-shell 3-centre relay** · Form O6–H32 · Break O31–H32 · O6 charge -1→0 · O31 charge 0→-1

### Declared endpoint

- cleaved · `[CX3:1](=[OX1])([#6])[OX2:2][#6]`

## Computation

no new calculation

## First answer

## Answer

The exploration is complete and confirmed (`path_id 8d4a01873290`, status confirmed, `endpoint_verified: true`). The engine accepted 3 elementary steps and verified the required loss of connectivity: the ester bond between atoms **O6 and C7** (broken_bond [6, 7]) is gone in the final pool, matching the endpoint pattern `[CX3:1](=[OX1])([#6])[OX2:2][#6]` ("cleaves one backbone ester linkage").

### Proposed sequence (alkaline hydrolysis of one PBAT adipate–butanediol ester)

Pool: PBAT window `[*:1]OCCCCOC(=O)CCC...C(=O)[*:2]` + OH⁻ (O31–H32, charge −1); medium water; no light, all closed-shell singlets.

**Step 1 — Hydroxide addition to the backbone ester carbonyl (tetrahedral alkoxide).**
`polar_3center_relay`, a=O31, b=C7, c=O8. O31 donates a lone pair to C7 (O31–C7 0→1), and the C7=O8 π bond drops 2→1. Charge moves O31 −1→0, O8 0→−1. Product: a tetrahedral carbon bearing O31H, O8⁻, O6, and C9. This is the classic anionic tetrahedral intermediate; nucleophilic attack of OH⁻ on an ester carbonyl has no large intrinsic barrier. Committed as accepted step 1.

**Step 2 — Collapse with C(acyl)–O cleavage.**
`polar_3center_relay`, a=O8, b=C7, c=O6. The O8 lone pair re-forms C7=O8 (1→2) while the C7–O6 σ bond breaks (1→0). Charge O8 −1→0, O6 0→−1. The chain splits into two molecules: the diol-terminated fragment O1–C2–C3–C4–C5–O6⁻ (mol_4) and the carboxylate-precursor fragment C7(=O8)(O31H)–C9… (mol_5). This step is the actual bond cleavage; keeping addition and collapse as separate steps follows the A3/H1 comparison, where combining them raised the calculated barrier.

**Step 3 — Proton transfer to give the true alkaline-medium products.**
`polar_3center_relay`, a=O6, b=H32 (H@31), c=O31. O6 accepts the carboxylic acid proton: O6–H32 forms, O31–H32 breaks; charge O6 −1→0, O31 0→−1. Final pool: neutral HO–C5H8–O–… chain end (mol_6) and a genuine carboxylate –C(=O)O⁻ (mol_7, O31⁻), with the terephthalate unit untouched.

### Checks on the outcome
- **Atoms traced through every step:** O31, C7, O8, O6, H32 each appear in actual bond/charge edits; the cleavage is a real graph change (molecule count 1 → 2), not just a shared fragment.
- **Bookkeeping:** C₂₂H₂₉O₉ and total charge −1 unchanged across all three steps; no radicals formed anywhere.
- **Net reaction:** one ester + OH⁻ → one carboxylate-terminated chain + one alcohol-terminated chain. The hydroxide oxygen ends up in the carboxylate; the original ester O6 ends up as the alcohol oxygen. This is stoichiometric saponification of one linkage, exactly as expected in aqueous base.
- **Operations:** 3 steps, 0 expansions, 0 supplies, 0 withdrawals, 0 rejected checks; `confirm_path` returned matched for the single "cleaved" requirement.

### Unresolved / not verified
- The engine verified connectivity, electron and charge bookkeeping, and the declared target; it did not compute barriers. The steps are chemically standard and consistent with the quoted precedents, but I did not run local DFT here and make no quantitative barrier claim.
- Water as an explicit proton shuttle (a water-relayed transfer, cf. H1) was not modeled; a direct acid→alkoxide transfer is downhill and adequate, but in real solution solvent mediation is likely.
- Competing pathways (e.g. attack at the terephthalate carbonyl C13 or at the other adipate carbonyl C21, base-induced elimination, or chain-end effects) were not explored; the readme-quoted rule allows any backbone ester, and C7 was chosen as the representative one. Nothing in this exploration excludes those alternatives.
- Alkaline conditions may also hydrolyze the same chain further (successive cleavages) or deprotonate the new alcohol only negligibly (pKa ~16); only the single stated cleavage was traced.
