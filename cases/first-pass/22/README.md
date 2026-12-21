# Case 22

[All questions](../README.md) · [Operation record](record.json)

**reported** · declared target matched · 13 requests

## Original question

Consider a polyurethane made from 4,4′-methylene diphenyl diisocyanate (MDI) and 1,4-butanediol undergoing hydrolysis in acidic aqueous solution. Propose a plausible sequence of elementary reactions that cleaves a urethane linkage.

## Starting pool

Submitted SMILES · `[*]CCOC(=O)Nc1ccc(Cc2ccc(NC(=O)OCC[*])cc2)cc1.O.[OH3+]`

Mapped structures in the initial material pool

`*[CH2:1][CH2:2][O:3][C:4](=[O:5])[N:6]([c:7]1[cH:8][cH:9][c:10]([CH2:11][c:12]2[cH:13][cH:14][c:15]([N:16]([C:17](=[O:18])[O:19][CH2:20][CH2:21]*)[H:29])[cH:22][cH:23]2)[cH:24][cH:25]1)[H:28]`

`[O:26]([H:30])[H:31]`

`[O+:27]([H:32])([H:33])[H:34]`

### Modelling assumptions

The polyurethane is modeled as a regular linear alternating copolymer of 4,4'-MDI and 1,4-butanediol; the repeat junction is the central C-C bond of the butanediol residue.

A 'urethane linkage' is the carbamate group Ar-NH-C(=O)-O-alkyl; its hydrolysis is taken to cleave the C(=O)-N bond.

The acidic aqueous medium is represented as bulk water plus one hydronium ion; no other acid, buffer or salt is specified.

No crosslinks, side reactions or additional cleavage events are assumed; only one urethane cleavage is requested.

## Retained pathway

![Retained steps](path.svg)

Each row shows the participating species. The engine checked these edits against the material pool. It did not establish kinetics, chemical preference or agreement with the original question.

1. **Closed-shell 3-centre relay** · Form O5–H32 · Break O27–H32 · O5 charge 0→1 · O27 charge 1→0

2. **4-centre cyclic concerted** · C4–O5 2→1 · Form C4–O26 · Form O5–H30 · Break O26–H30

3. **Closed-shell 3-centre relay** · Break O5–H30 · Form O27–H30 · O5 charge 1→0 · O27 charge 0→1

4. **4-centre cyclic concerted** · C4–O5 1→2 · Break C4–N6 · Break O5–H32 · Form N6–H32

5. **4-centre cyclic concerted** · Break O3–C4 · Form O3–H31 · C4–O26 1→2 · Break O26–H31

### Declared endpoint

- cleaved · `[#8:1][#6:2](=[#8])[#7:3]`

## Computation

no new calculation

## First answer

The pathway ran in the pool and `confirm_path` returned **confirmed** for the recorded endpoint ("cleaves a urethane linkage", target motif `[#8:1][#6:2](=[#8])[#7:3]`). Five elementary steps were checked and committed (5 accepted steps, 0 expansions, 0 supplements, 0 withdrawals, 0 rejected step checks), starting from the repeat unit `[*]CCOC(=O)Nc1ccc(Cc2ccc(NC(=O)OCC[*])cc2)cc1` plus one water and one hydronium in bulk water.

**The sequence actually executed (working on the left-hand urethane, carbonyl C4, carbonyl O5, carbamate N6, alkoxy O3; pendant carbamate on the right, N16–C17(=O18)–O19, untouched)**

1. **Protonation of the carbamate carbonyl (polar 3-centre relay).** Hydronium O27–H32 transfers H32 to O5: O27–H32 1→0, O5–H32 0→1; O5 0→+1, O27 +1→0. This gives the oxonium C4=O5H⁺ and one neutral water (O27H33H34).
2. **Water addition to the activated carbonyl (cyclic 4-centre).** Water O26 attacks C4 while its H30 goes to O5: C4–O5 2→1, C4–O26 formed, O5–H30 formed, O26–H30 broken. Now C4 is tetrahedral: bonded to O3 (chain alkoxy), O5(H32,H30)⁺, O26(H31), N6(H28).
3. **Deprotonation of the oxonium (polar 3-centre relay).** O5–H30 is transferred to water O27: O5 +1→0, O27 0→+1. This yields the neutral tetrahedral intermediate C4(OH)(OH)(O-alkyl)(NHAr) **and regenerates the hydronium**, i.e. the acid is a catalyst, not a reagent.
4. **C–N cleavage (cyclic 4-centre acyl cleavage).** O5–H32 is relayed to the nitrogen while the C4–N6 σ-bond breaks and the carbonyl re-forms: O5–H32 1→0, N6–H32 0→1, C4–O5 1→2, C4–N6 1→0 (2 σ broken, 1 σ + 1 π formed, all atoms neutral before and after). The chain splits into mol_10 (MDI-derived aryl amine, N6H2–C7…) and mol_9, the alkyl hydrogen carbonate end group …C2–O3–C4(=O5)–O26H31. This is the step that matches the H2 precedent (N-protonation accompanying C–N cleavage).
5. **Decarboxylation of the hydrogen carbonate end (cyclic 4-centre).** O26–H31 goes to O3 while O3–C4 breaks and C4–O26 becomes double: O3–C4 1→0, O26–C4 1→2, O3–H31 formed, O26–H31 broken, releasing CO₂ (mol_12: C4=O5, C4=O26) and restoring the butanediol-derived alcohol terminus (mol_11: C1–C2–O3–H31).

**Endpoint match.** The engine's verified target is the loss of the [O][C]\(=O)[N] connectivity. Concretely, C4–N6 was severed in step 4 and the residual C4–O3 bond in step 5, so the carbamate motif O3–C4(=O5)–N6 no longer exists anywhere; the path receipt reports the cleavage as matched (`broken_bond [3,4]`, `endpoint_verified: true`). Net stoichiometry: urethane + H₂O → ArNH₂ + HO–(CH₂)₄–… + CO₂, with H₃O⁺ unchanged at the end (O27 is again H₃O⁺, mol_8).

**What is established vs. not.** The engine verified bond bookkeeping, charge balance, valence/coordination and the declared target for each step; it did not compute barriers, and no DFT was run. So the stepwise vs. concerted character (each 4-centre step could in principle be a two-step sequence via ion pairs or an extra water relay, as in H1/H3 precedents), the ordering of protonation (carbonyl-O first here, whereas N-protonation first is the alternative favoured in H2 for amides and would change the identity of the proton delivered to N), and the relative stability of the tetrahedral intermediate and of the transient alkyl hydrogen carbonate are all unquantified. The competing alkyl–oxygen (C4–O3) cleavage of the urethane was not tested, so it is not excluded — the analogous decarboxylation of the alternative carbamic-acid product would also give amine + CO₂, and an ¹⁸O-labelling of the attacking water (which would appear in the released CO₂ here, from O26) is the observation that would discriminate the two routes. Radical, photochemical and surface channels are irrelevant here and were not examined.
