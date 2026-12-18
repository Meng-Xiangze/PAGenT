# Case 36

[All questions](../README.md) · [Operation record](record.json)

**reported** · declared target matched · 11 requests

## Original question

A cellulose acetate film is stored in moist air. Acetic acid has already formed. Propose a plausible elementary pathway by which that acetic acid leads to cleavage of another acetate side group, releasing a free acetic acid molecule and leaving a hydroxyl group on the chain.

## Starting pool

Submitted SMILES · `*C1OC(COC(C)=O)C(O*)C(OC(C)=O)C(OC(C)=O)1.CC(=O)O.O`

Mapped structures in the initial material pool

`*[CH:1]1[O:2][CH:3]([CH2:4][O:5][C:6]([CH3:7])=[O:8])[CH:9]([O:10]*)[CH:11]([O:12][C:13]([CH3:14])=[O:15])[CH:16]1[O:17][C:18]([CH3:19])=[O:20]`

`[CH3:21][C:22](=[O:23])[O:24][H:26]`

`[O:25]([H:27])[H:28]`

### Modelling assumptions

A representative cellulose triacetate anhydroglucose repeat is used; any partially substituted cellulose acetate ester behaves analogously at an acetate side group.

Moisture is represented by one explicit water molecule; air oxygen is not included because it is not required for acid-catalyzed ester hydrolysis.

The pre-existing acetic acid is treated as the acid catalyst, with no other catalyst assumed.

No temperature, illumination, or bulk aqueous medium was specified.

## Retained pathway

![Retained steps](path.svg)

Each row shows the participating species. The engine checked these edits against the material pool. It did not establish kinetics, chemical preference or agreement with the original question.

1. **Closed-shell 3-centre relay** · Form O15–H26 · Break O24–H26 · O15 charge 0→1 · O24 charge 0→-1

2. **Closed-shell 3-centre relay** · C13–O15 2→1 · Form C13–O25 · O15 charge 1→0 · O25 charge 0→1

3. **Closed-shell 3-centre relay** · Form O24–H27 · Break O25–H27 · O24 charge -1→0 · O25 charge 1→0

4. **6-centre cyclic concerted** · Break O12–C13 · Form O12–H27 · C13–O15 1→2 · Break O15–H26 · Form O24–H26 · Break O24–H27

### Declared endpoint

- cleaved · `[CH3][C:1](=[O])[O:2][#6]`
- chain · `[CX4]([#6])([#6])[OH]`
- free · `CC(=O)O`

## Computation

no new calculation

## First answer

The proposed pathway was accepted and the declared endpoint confirmed.

**Verified pathway (4 elementary steps, 0 expansions, 0 supplies, 0 withdrawals, 0 rejected step checks):**

1. **Acid protonation of the ester carbonyl.**\
   Pre-existing acetic acid transfers its hydroxyl proton (H26) to the carbonyl oxygen O15 of an acetate side group on the cellulose chain.\
   Changes: O15–H26 formed; O24–H26 broken. Products: protonated ester (O15–H⁺) + acetate (O24⁻).

2. **Water attack on the protonated carbonyl.**\
   Water oxygen O25 attacks C13.\
   Changes: C13–O25 formed; C13=O15 order 2→1. Products: tetrahedral oxonium intermediate (O25⁺) and acetate.

3. **Deprotonation of the oxonium oxygen.**\
   Acetate O24 removes H27 from O25.\
   Changes: O24–H27 formed; O25–H27 broken. Products: neutral tetrahedral intermediate + regenerated neutral acetic acid.

4. **Six-centre proton-relay elimination.**\
   The regenerated acetic acid acts as a proton-shuttle across a six-centre TS [O12–H27–O24–H26–O15–C13].\
   Changes: C13–O12 broken; O12–H27 formed; C13–O15 1→2; O15–H26 broken; O24–H26 formed; O24–H27 broken.\
   Products: chain hydroxyl at C11 via O12–H27; a new free acetic acid molecule (C13(=O15)–O25–H28–C14); and regenerated acetic acid carrier.

**Checks matched by the engine:**
- **Cleaved bond:** [12,13] (ester C13–O12 bond absent in the final pool).
- **Chain hydroxyl:** atoms [9, 11, 12, 16] match `[CX4]([#6])([#6])[OH]` at C11–O12H.
- **Free acetic acid:** `CC(=O)O` count increased from 1 to 2, i.e. one net new acetic acid molecule released.
- **Chain retention:** the polymer repeat remains intact apart from the hydrolysed side group.

**Scope and unresolved items:**\
The engine verified connectivity, bond-order changes, charge balance and the above endpoints. It did not calculate barriers or prove that this six-centre relay is kinetically preferred over an untested four-centre or alternative proton-transfer route. No photons, radical pairs or excited states were involved. The medium was not specified as bulk water; the pool used a representative triacetate repeat and one explicit water molecule.
