# Case 21

[All questions](../README.md) · [Operation record](record.json)

**reported** · declared target matched · 15 requests

## Original question

Consider nylon 6 (PA6) undergoing hydrolysis in acidic aqueous solution. Propose a plausible sequence of elementary reactions that cleaves a backbone amide bond.

## Starting pool

Submitted SMILES · `[*:1]NC(=O)CCCCC[*:2].[OH3+].O`

Mapped structures in the initial material pool

`*[N:1]([C:2](=[O:3])[CH2:4][CH2:5][CH2:6][CH2:7][CH2:8]*)[H:11]`

`[O+:9]([H:12])([H:13])[H:14]`

`[O:10]([H:15])[H:16]`

### Modelling assumptions

PA6 is represented by one complete regular repeat period with open continuations at both ends; the actual polymer chain is long enough for one backbone amide bond to be cleaved.

Acidic aqueous solution is modeled by explicit hydronium plus one explicit water molecule, with bulk solvent water.

Chain end groups and molecular weight are not specified and are not required for the local hydrolysis event.

## Retained pathway

![Retained steps](path.svg)

Each row shows the participating species. The engine checked these edits against the material pool. It did not establish kinetics, chemical preference or agreement with the original question.

1. **Closed-shell 3-centre relay** · Form O3–H12 · Break O9–H12 · O3 charge 0→1 · O9 charge 1→0

2. **Closed-shell 3-centre relay** · C2–O3 2→1 · Form C2–O10 · O3 charge 1→0 · O10 charge 0→1

3. **Closed-shell 3-centre relay** · Form O9–H16 · Break O10–H16 · O9 charge 0→1 · O10 charge 1→0

4. **Closed-shell 3-centre relay** · Form N1–H16 · Break O9–H16 · N1 charge 0→1 · O9 charge 1→0

5. **Closed-shell 3-centre relay** · Break N1–C2 · C2–O10 1→2 · N1 charge 1→0 · O10 charge 0→1

6. **Closed-shell 3-centre relay** · Form O9–H15 · Break O10–H15 · O9 charge 0→1 · O10 charge 1→0

### Declared endpoint

- cleaved · `[CX3:1](=O)[NX3:2]`

## Computation

no new calculation

## First answer

A plausible acidic-hydrolysis sequence was built and verified for one PA6 repeat unit. The confirmed path (six accepted elementary steps, no withdrawals or rejected checks) cleaves the backbone amide bond N1–C2.

## Verified sequence

1. **Carbonyl protonation.** A proton (H12) transfers from hydronium O9 to the amide carbonyl oxygen O3. O3 becomes positively charged and O9 becomes neutral water.

2. **Water attack on the protonated amide.** A water molecule O10 adds to C2. The new C2–O10 bond forms while the C2=O3 bond falls from double to single. This gives the tetrahedral intermediate with positive charge on O10.

3. **Deprotonation of the attacking water.** A proton (H16) transfers from O10 to solvent water O9. The neutral tetrahedral intermediate is obtained and hydronium is regenerated.

4. **Protonation of the amide nitrogen.** A proton (H16) transfers from hydronium O9 to N1. N1 becomes a positively charged ammonium leaving group.

5. **Collapse and C–N cleavage.** The C2–N1 bond breaks, and the C2–O10 bond rises from single to double. N1 becomes a neutral amine, while O10 becomes a protonated carbonyl oxygen. This is the verified backbone amide cleavage.

6. **Deprotonation of the acid oxygen.** A proton (H15) transfers from O10 to water O9, giving the neutral carboxylic acid product and regenerating hydronium.

## Net result

- The PA6 amide bond **N1–C2 is broken**, matching the declared cleavage target `[CX3:1](=O)[NX3:2]`.
- One water molecule is incorporated: its oxygen O10 becomes the carbonyl oxygen of the new carboxylic acid, and the new amine nitrogen retains the proton delivered in step 4.
- The acid is regenerated overall, consistent with acid-catalyzed hydrolysis in aqueous solution.
- The process is closed-shell throughout; no radicals are formed.

## Limits of the verification

The engine checked bond connectivity, charge and electron bookkeeping, and the declared structural endpoint. It did **not** calculate barriers or establish kinetics. The reverse or stepwise alternatives, explicit bulk solvation, chain-end effects, and polymer conformational constraints remain unchecked.
