# Case 42

[All questions](../README.md) · [Operation record](record.json)

**reported** · declared target matched · 12 requests

## Original question

1,4-Polybutadiene, repeating unit –CH2–CH=CH–CH2–, is placed in an aqueous alkaline medium. Water and hydroxide are in unlimited supply. The sample is kept in the dark, without oxygen. Propose a plausible elementary pathway for alkaline hydrolytic backbone scission that forms an alcohol chain end on the polybutadiene fragments.

## Starting pool

Submitted SMILES · `[*:1]CC=CC[*:2].O.[OH-]`

Mapped structures in the initial material pool

`*[CH2:1][CH:2]=[CH:3][CH2:4]*`

`[O:5]([H:7])[H:8]`

`[O-:6][H:9]`

### Modelling assumptions

The 1,4-polybutadiene repeat is represented by one open repeat period with continuation sites s1 and s2.

Water and hydroxide are entered as one explicit molecule each although both are stated to be in unlimited supply.

The stated dark, oxygen-free condition is represented by photons = 0 and no O2 supply.

## Retained pathway

![Retained steps](path.svg)

Each row shows the participating species. The engine checked these edits against the material pool. It did not establish kinetics, chemical preference or agreement with the original question.

1. **Closed-shell 3-centre relay** · C2–C3 2→1 · Form C2–O6 · C3 charge 0→-1 · O6 charge -1→0

2. **Closed-shell 3-centre relay** · Form C3–H7 · Break O5–H7 · C3 charge -1→0 · O5 charge 0→-1

3. **Closed-shell 3-centre relay** · Break C1–C2 · Form C1–O5 · C2 charge 0→-1 · O5 charge -1→0

4. **Closed-shell 3-centre relay** · Form C2–H11 · Break O10–H11 · C2 charge -1→0 · O10 charge 0→-1

### Declared endpoint

- cleaved · `[C:1]~[C:2]`
- chain · `[CX4][OX2H1]`

## Computation

no new calculation

## First answer

A four-step polar pathway was executed and the declared endpoint confirmed.

**Numbered starting repeat:** C1H2–C2H=C3H–C4H2, with open sites at C1 and C4. The explicit aqueous reagents were water O5–H7/H8 and hydroxide O6–H9.

**Pathway**

1. **Hydroxide addition to the C=C bond.** O6 of HO⁻ adds to C2 while the C2=C3 π bond becomes a single bond:\
   C2–C3 2→1, C2–O6 0→1; O6 is neutralized and C3 becomes a carbanion.

2. **Protonation of C3 by water.** One water proton, H7, transfers to C3:\
   C3–H7 formed, O5–H7 broken; C3 becomes neutral and O5 becomes hydroxide.

3. **Nucleophilic C–C cleavage by that hydroxide.** O5 attacks the saturated C1 centre and expels C2 as a carbanion:\
   C1–C2 1→0, C1–O5 0→1. The backbone bond C1–C2 is broken; C1 now bears an alcohol oxygen, and C2 is a carbanion bearing its original O6–H group.

4. **Protonation of C2 by a second water molecule.** O10–H11 transfers its proton to C2:\
   C2–H11 formed, O10–H11 broken; C2 becomes a neutral CH2OH end and O10 remains as regenerated hydroxide.

**Net result**

The cut is between C1 and C2. The two cut ends are both primary alcohol termini: C1–O5(H) on one fragment and C2–O6(H) on the other. Overall, a repeat unit plus two water molecules is converted into two hydroxymethyl-terminated polybutadiene fragments, with hydroxide regenerated.

The endpoint check confirmed:

- cleavage: `[C:1]~[C:2]` matched the broken bond C1–C2;
- chain motif: `[CX4][OX2H1]` matched C1–O5;
- operations: 4 accepted steps, 0 chain expansions, 1 added water supply, 0 withdrawals, 0 rejected step checks.

**Caveats.** This is an engine-verified connectivity and electron-bookkeeping pathway, not evidence of a low barrier. Step 3 is the demanding formal step: an SN2-like hydroxide displacement at saturated carbon with a carbanion leaving group; the check receipt noted a five-neighbour C1 transition-state geometry. No barrier calculations were performed, so the kinetic feasibility of that step in dark aqueous alkali remains uncertain. No alternative mechanism is excluded.
