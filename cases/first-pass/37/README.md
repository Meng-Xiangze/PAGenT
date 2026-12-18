# Case 37

[All questions](../README.md) · [Operation record](record.json)

**reported** · declared target matched · 17 requests

## Original question

A PET chain that already has a carboxylic-acid end is kept in moist air. Propose a plausible elementary pathway in which that acid end leads to cleavage of a backbone ester.

## Starting pool

Submitted SMILES · `[H:20][O:1][C:2](=[O:3])[c:4]1[cH:5][cH:6][c:7]([C:8](=[O:9])[O:10][CH2:11][CH2:12][*])[cH:13][cH:14]1.[H:15][O:16][H:17].[O:18]=[O:19]`

Mapped structures in the initial material pool

`*[CH2:12][CH2:11][O:10][C:8]([c:7]1[cH:6][cH:5][c:4]([C:2]([O:1][H:20])=[O:3])[cH:14][cH:13]1)=[O:9]`

`[H:15][O:16][H:17]`

`[O:18]=[O:19]` · X3Sigma_g-

### Modelling assumptions

The drawn chain is a representative acid-terminated PET window containing one backbone terephthalate ester; * marks continuation into the rest of the PET chain.

Moist air is represented by H2O and triplet O2; no illumination, temperature or pressure beyond ambient exposure is specified.

O2 is included as an air component but is treated as spectator in the proposed acid-catalyzed hydrolytic pathway.

## Retained pathway

![Retained steps](path.svg)

Each row shows the participating species. The engine checked these edits against the material pool. It did not establish kinetics, chemical preference or agreement with the original question.

1. **Closed-shell 3-centre relay** · Break O1–H20 · Form O16–H20 · O1 charge 0→-1 · O16 charge 0→1

2. **Closed-shell 3-centre relay** · Form O9–H20 · Break O16–H20 · O9 charge 0→1 · O16 charge 1→0

3. **Closed-shell 3-centre relay** · C8–O9 2→1 · Form C8–O16 · O9 charge 1→0 · O16 charge 0→1

4. **Closed-shell 3-centre relay** · Form O10–H17 · Break O16–H17 · O10 charge 0→1 · O16 charge 1→0

5. **Closed-shell 3-centre relay** · C8–O9 1→2 · Break C8–O10 · O9 charge 0→1 · O10 charge 1→0

6. **Closed-shell 3-centre relay** · Form O1–H20 · Break O9–H20 · O1 charge -1→0 · O9 charge 1→0

### Declared endpoint

- cleaved · `[C:8](=[O:9])[O:10]`

## Computation

no new calculation

## First answer

**Outcome.** The declared endpoint was confirmed on path 7e5c4bf0ee50: the backbone ester bond C8–O10 is gone, verified as broken bond [8, 10]. Operations: 6 accepted elementary steps, 0 expansions, 0 supplement_pool additions, 0 withdrawals, 0 rejected step checks. Nothing was withdrawn, so the whole chain of six committed steps is the pathway.

**The proposed pathway (acid-catalysed, AAC2-type, water as proton shuttle).** The acid end is the para-carboxyl on the same terephthalate ring as the ester that gets cut, so its proton can reach the ester through the one water molecule of moist air (O16, H15, H17):

1. O1–H20 → O16 (relay): the acid end becomes a carboxylate (O1 −1) and water becomes an oxonium (O16 +1). Formal charges ±1, all electrons paired.
2. O16–H20 → O9 (relay): the carbonyl oxygen of the backbone ester is protonated (O9 +1) and water is regenerated. This is the activation step — the acid end's proton is now on the ester being cleaved.
3. O16 of water attacks C8 (relay, a = O16, b = C8, c = O9): C8–O9 2→1 and a new C8–O16 bond forms; O16 is +1 in the oxonium tetrahedral intermediate. Only the π bond was consumed; C8–O10 was untouched.
4. O16–H17 → O10 (relay): the departing ester alkoxy oxygen is protonated, so the group that will leave is a neutral alcohol rather than an alkoxide (O10 transiently +1, O16 back to neutral C8–OH).
5. Collapse (relay, a = O9 lone pair, b = C8, c = O10): C8–O9 1→2 and **C8–O10 1→0** — the bond-cleaving step. This yields the two fragments: mol_12 (ring-carboxyl at C8 with O16–H15, plus the regenerated COOH at C2) and mol_11 (HO10–H17–CH2–CH2–*, the chain end).
6. O9–H20 → O1 (relay): the proton on the protonated acyl oxygen is returned to the carboxylate, restoring the neutral carboxylic-acid end.

Net atom bookkeeping over the six steps: the only bonds made/broken are O–H transfers, formation of C8–O16 and C8–O10 cleavage; H15 stays on O16 (now the new COOH on the ring), H17 ends on O10 (alcohol end), H20 returns to O1. So the reaction is simply ester + H₂O → carboxylic acid (at C8) + HO–CH₂–CH₂– chain end, with the acid end acting as a regenerated proton donor/shuttle — the acid end is not consumed.

**What this does and does not establish.**
- The engine verified bonds, electron bookkeeping, charge balance (net 0 throughout; the ±1 ion pairs are intramolecular in the single merged molecule after step 3), and the declared cleaved-bond target. It did not compute any barrier.
- Chemically, the rate-limiting geometry is the water-mediated proton relay onto the ester carbonyl and the subsequent collapse; a direct 4-centre acid-to-carbonyl proton transfer, or attack of water on the unprotonated ester (neutral AAC2), are untested alternatives here — this pathway does not exclude them. The medium was not specified (no bulk solvent set; water is one explicit molecule), so whether a discrete ion pair or a fully concerted relay dominates is a hypothesis, not a verified result.
- O₂ (triplet, mol_3) was a spectator throughout; no oxidation, radical-pair chemistry or spin-state change was explored, and nothing here bears on photochemical routes (no light was specified).
- The drawn chain is a window; the asterisk continuation was never expanded, and no cross-unit reaction was tested.
