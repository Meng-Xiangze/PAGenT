# Case 37

[All questions](../README.md) · [Operation record](record.json)

**reported** · declared target matched · 15 requests

## Original question

A PET chain that already has a carboxylic-acid end is kept in moist air. Propose a plausible elementary pathway in which that acid end leads to cleavage of a backbone ester.

## Starting pool

Submitted SMILES · `[*]OCCOC(=O)c1ccc(C(=O)O)cc1.O.O=O`

Mapped structures in the initial material pool

`*[O:1][CH2:2][CH2:3][O:4][C:5](=[O:6])[c:7]1[cH:8][cH:9][c:10]([C:11](=[O:12])[O:13][H:19])[cH:14][cH:15]1`

`[O:16]([H:20])[H:21]`

`[O:17]=[O:18]` · X3Sigma_g-

### Modelling assumptions

The drawn polymer is a minimal terminal window of PET retaining the real backbone and one open continuation.

Moist air is represented by one water molecule and one triplet O2 molecule; no light or bulk aqueous medium is assumed.

The carboxylic-acid end is the terminal aryl-C(=O)OH group.

## Retained pathway

![Retained steps](path.svg)

Each row shows the participating species. The engine checked these edits against the material pool. It did not establish kinetics, chemical preference or agreement with the original question.

1. **Closed-shell 3-centre relay** · Break O13–H19 · Form O16–H19 · O13 charge 0→-1 · O16 charge 0→1

2. **Closed-shell 3-centre relay** · Form O6–H19 · Break O16–H19 · O6 charge 0→1 · O16 charge 1→0

3. **Closed-shell 3-centre relay** · C5–O6 2→1 · Form C5–O16 · O6 charge 1→0 · O16 charge 0→1

4. **Closed-shell 3-centre relay** · Form O4–H20 · Break O16–H20 · O4 charge 0→1 · O16 charge 1→0

5. **Closed-shell 3-centre relay** · Break O4–C5 · C5–O6 1→2 · O4 charge 1→0 · O6 charge 0→1

### Declared endpoint

- cleaved · `[CH2][O:1][C:2](=O)c`

## Computation

no new calculation

## First answer

**Confirmed cleavage pathway.**\
The engine confirmed the path (`dde805e40a38`) and the requested backbone-ester cleavage:

\[
[\mathrm{CH_2}]\!-\![\mathrm O{:}1]\!-\![\mathrm C{:}2](=\mathrm O)\!-\!\mathrm{aryl}
\]

The verified bond broken is **O4–C5**.

### Atom-resolved mechanism

Starting fragment: `[*]O1–C2H2–C3H2–O4–C5(=O6)–aryl–C11(=O12)–O13–H19`, with water O16–H20/H21. O2 (triplet) remained unchanged.

1. **Carboxylic-acid proton donation.**\
   O13–H19 breaks and O16–H19 forms.\
   Products: terminal carboxylate O13⁻ and hydronium O16⁺.

2. **Carbonyl activation.**\
   O16–H19 breaks and O6–H19 forms.\
   The water O16 is regenerated; the backbone ester carbonyl oxygen O6 becomes protonated.

3. **Water addition to the ester carbonyl.**\
   O16 attacks C5, forming C5–O16, while C5=O6 drops to a single bond.\
   This gives the tetrahedral intermediate, with O16⁺ and terminal O13⁻ as the charge pair.

4. **Proton transfer to the leaving oxygen.**\
   O16–H20 breaks and O4–H20 forms, making O4 the protonated leaving group.\
   The sampled tetrahedral geometry placed O16 and O4 at about 2.2 Å, so this direct relay is geometrically reasonable; this is only geometric evidence, not a calculated barrier.

5. **Elimination and ester cleavage.**\
   C5–O4 breaks and C5–O6 reforms as a double bond.\
   O4 becomes neutral alcohol O4–H20; O6 becomes protonated, C5(=O6H)⁺, while terminal O13 remains ⁻.

Thus water is formally consumed: O16 becomes the hydroxyl oxygen of the new C5 carboxyl group, H20 becomes the alcohol proton on the released glycol end, and H19 remains on O6. The chain fragment carrying open site `s1` retains atoms 1–4 and the hydroxyl at O4; the terephthalate fragment contains atoms 5–16, 19 and 21.

### What was and was not established

- **Operations:** 5 committed elementary steps, 0 expansions, 0 supplemental additions, 0 withdrawals.
- One `check_steps` call was rejected only because the direction was ambiguous; resubmitting with `direction: "forward"` succeeded. That was a bookkeeping rejection, not chemical evidence against the step.
- The path used the single supplied water; triplet O2 was an unchanged spectator. No light, radical, electron-transfer or energy-transfer step was used.
- The recorded immediate product is a charge-balanced **zwitterionic ion pair**: O6⁺/O13⁻. Neutralization and restoration of a terminal COOH by additional proton relays through atmospheric moisture were **not executed**. Under the stated gas representation, stabilization of the separated formal charges is unresolved and could materially affect feasibility.
- No barrier or local DFT was computed. The result establishes structural and electron bookkeeping consistency, not kinetics. A direct six-centre relay involving the terminal acid was not pursued because the sampled acid oxygen–ester distances were about 7 Å (O13–O4) and 6.5 Å (O13–C5); that is a geometric clue, not proof that every alternative is impossible.
