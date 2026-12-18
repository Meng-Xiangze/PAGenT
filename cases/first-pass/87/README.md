# Case 87

[All questions](../README.md) · [Operation record](record.json)

**reported** · declared target matched · 7 requests

## Original question

A polyethylene chain bears a secondary hydroperoxide group, –CH2–CH(OOH)–CH2–, and triphenyl phosphite is present in unlimited supply, in the dark, without oxygen. Propose a plausible elementary pathway by which the chain hydroperoxide is converted to an alcohol group, –CH2–CH(OH)–CH2–, and triphenyl phosphite is converted to triphenyl phosphate.

## Starting pool

Submitted SMILES · `[*:1]CC(OO)C[*:2].c1ccccc1OP(Oc1ccccc1)Oc1ccccc1`

Mapped structures in the initial material pool

`*[CH2:1][CH:2]([O:3][O:4][H:28])[CH2:5]*`

`[cH:6]1[cH:7][cH:8][cH:9][cH:10][c:11]1[O:12][P:13]([O:14][c:15]1[cH:16][cH:17][cH:18][cH:19][cH:20]1)[O:21][c:22]1[cH:23][cH:24][cH:25][cH:26][cH:27]1`

### Modelling assumptions

The polyethylene chain is represented by the local three-carbon window –CH2–CH(OOH)–CH2– with open continuations, rather than by a finite alkane.

Only the stated hydroperoxide, triphenyl phosphite, dark conditions, and absence of oxygen are assumed; no water, radical initiator, or other reagent is supplied.

The open ends are continuations of the polyethylene backbone and are not treated as atoms or end groups.

## Retained pathway

![Retained steps](path.svg)

Each row shows the participating species. The engine checked these edits against the material pool. It did not establish kinetics, chemical preference or agreement with the original question.

1. **Closed-shell 3-centre relay** · Form O3–H28 · Break O4–H28 · O3 charge 0→1 · O4 charge 0→-1

2. **Closed-shell 3-centre relay** · Break O3–O4 · Form O4–P13 ×2 · O3 charge 1→0 · O4 charge -1→0

### Declared endpoint

- cleaved · `[O;H0;X2:1]-[O;H1;X2:2]`
- chain · `[#6;H2]-[#6;H1](-[O;H1])-[#6;H2]`
- free · `O=P(Oc1ccccc1)(Oc1ccccc1)Oc1ccccc1`

## Computation

no new calculation

## First answer

## Mechanism (verified in the pool, path `78bf684196b8`)

**Step 1 — proton relay from the hydroperoxide onto the chain‑bound oxygen (closed‑shell 3‑centre relay).**
The peroxide proton H28 moves from the terminal oxygen O4 to the adjacent, chain‑bound oxygen O3 (atoms O3, H28, O4 in one open‑chain 3‑centre TS): **O3–H28 forms, O4–H28 breaks**.
Product of this step: the local window becomes –CH₂–CH(O3H⁺)–O4⁻ with O3 (+1) and O4 (−1) — a zwitterionic contact pair, no radicals, no external acid/base needed.

**Step 2 — nucleophilic attack of P(III) on O4 with O–O cleavage, plus the P=O bond forming in the same committed step.**
The lone pair of phosphorus P13 of triphenyl phosphite attacks O4; the **O3–O4 bond breaks** heterolytically (pair stays on O3, which therefore returns to neutral and is now the alcohol O–H), and **P13–O4 forms**. In the same step the electron rearrangement raises **P13–O4 from single to double** (P(+1)/O4(−1) → neutral P=O).
Result: triphenyl phosphate O=P(OPh)₃ (mol_5, P13=O4) and the chain secondary alcohol –CH₂–CH(OH)–CH₂– (mol_4, O3–H28).

What the engine actually checked: the exact atom changes above (bonds, charges, unpaired electrons all 0 → 0), the broken O3–O4 bond, the retained/formed –CH₂–CH(OH)–CH₂– motif (atoms 1, 2, 3, 5), and the net appearance of triphenyl phosphate (0 → 1). Run record: 2 accepted steps, 0 expansions, 0 supplemental molecules, 0 withdrawals, 0 rejected step checks; endpoint confirmed.

## What remains chemical judgement rather than verification

- The proton transfer was written as an **intramolecular** 3‑centre relay because the medium contains no water, carboxylic acid or other regenerable donor/acceptor (dark, oxygen‑free, polyethylene + phosphite only). The charge‑separated intermediate is drawn as a contact pair; whether the real condensed phase stabilises it better, or whether a relay via a second hydroperoxide/phosphite molecule or the opposite step order (P attack before H transfer) is lower in energy, was **not tested** here and the engine cannot exclude it. No barriers were computed.
- This is a closed‑shell, two‑electron P(III)→P(V) redox oxygen transfer; no O₂ or radical step is invoked, consistent with the stated dark/anoxic conditions — homolysis of the hydroperoxide (a competing radical channel) was not explored and cannot be ruled out by this endpoint alone.
