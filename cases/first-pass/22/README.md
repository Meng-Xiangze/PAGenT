# Case 22

[All questions](../README.md) · [Operation record](record.json)

**reported** · declared target matched · 15 requests

## Original question

Consider a polyurethane made from 4,4′-methylene diphenyl diisocyanate (MDI) and 1,4-butanediol undergoing hydrolysis in acidic aqueous solution. Propose a plausible sequence of elementary reactions that cleaves a urethane linkage.

## Starting pool

Submitted SMILES · `[*:1]OCCCCOC(=O)Nc1ccc(Cc2ccc(NC(=O)[*:2])cc2)cc1.O.[OH3+]`

Mapped structures in the initial material pool

`*[O:1][CH2:2][CH2:3][CH2:4][CH2:5][O:6][C:7](=[O:8])[N:9]([c:10]1[cH:11][cH:12][c:13]([CH2:14][c:15]2[cH:16][cH:17][c:18]([N:19]([C:20](*)=[O:21])[H:29])[cH:22][cH:23]2)[cH:24][cH:25]1)[H:28]`

`[O:26]([H:30])[H:31]`

`[O+:27]([H:32])([H:33])[H:34]`

### Modelling assumptions

The periodic polymer is represented by one MDI–1,4-butanediol repeat with open ports on a urethane O and a urethane carbonyl C.

Acidic aqueous solution is represented by explicit water and hydronium; no other acid species or concentration is assumed.

No stereochemistry is specified for the polymer repeat.

## Retained pathway

![Retained steps](path.svg)

Each row shows the participating species. The engine checked these edits against the material pool. It did not establish kinetics, chemical preference or agreement with the original question.

1. **Closed-shell 3-centre relay** · Form O8–H32 · Break O27–H32 · O8 charge 0→1 · O27 charge 1→0

2. **Closed-shell 3-centre relay** · C7–O8 2→1 · Form C7–O26 · O8 charge 1→0 · O26 charge 0→1

3. **Closed-shell 3-centre relay** · Break O26–H30 · Form O27–H30 · O26 charge 1→0 · O27 charge 0→1

4. **Closed-shell 3-centre relay** · Form N9–H30 · Break O27–H30 · N9 charge 0→1 · O27 charge 1→0

5. **Closed-shell 3-centre relay** · C7–O8 1→2 · Break C7–N9 · O8 charge 0→1 · N9 charge 1→0

6. **Closed-shell 3-centre relay** · Break O8–H32 · Form O27–H32 · O8 charge 1→0 · O27 charge 0→1

### Declared endpoint

- cleaved · `[N:2]-[C:1](=[O])-[O:3]`

## Computation

no new calculation

## First answer

## Plausible acid-catalysed hydrolysis sequence

The engine confirmed cleavage of the selected urethane motif: the **C7–N9 bond** (carbonyl carbon–nitrogen) was broken. The path contains **6 accepted elementary steps**, with **0 expansions, 0 added supplies, 0 withdrawals and 0 rejected checks**.

1. **Carbonyl protonation.** Hydronium O27–H32 transfers H32 to urethane carbonyl O8; O8 becomes protonated (+1) and O27 becomes water.
2. **Water attack.** Water O26 adds to carbonyl C7. The C7=O8 π bond falls to single, giving a tetrahedral oxonium intermediate with O26 protonated (+1).
3. **Deprotonation of the tetrahedral intermediate.** Water O27 accepts H30 from O26, giving the neutral tetrahedral intermediate and regenerating hydronium.
4. **Nitrogen protonation.** Hydronium O27–H30 transfers H30 to urethane nitrogen N9, making N9 cationic (+1) and a better leaving group.
5. **Collapse and C–N cleavage.** An O8 lone pair reforms C7=O8 while **C7–N9 breaks**. N9 becomes the neutral aryl amine, and O8 remains protonated on the carbonic acid monoester fragment.
6. **Final deprotonation.** Water O27 accepts H32 from O8, regenerating hydronium and leaving neutral O6–C7(=O8)–O26H carbonic acid monoester.

The endpoint check matched the required cleavage with broken atom pair **[7, 9]**. Charge and electron bookkeeping were conserved at every accepted step; no radicals were introduced.

## Limitations

- This is a structurally verified, plausible acid-hydrolysis route, not a barrier calculation. Relative rates versus C–O cleavage or a water-relay mechanism were not computed.
- The medium was represented by one explicit water molecule and hydronium; additional microsolvation could change the preferred proton-transfer relay, as noted in the related precedents.
- Further decarboxylation of the carbonic acid monoester to the alcohol plus CO₂ is chemically expected but was **not** included or verified because the question asked only for cleavage of a urethane linkage.
