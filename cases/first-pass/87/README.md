# Case 87

[All questions](../README.md) · [Operation record](record.json)

**reported** · declared target matched · 7 requests

## Original question

A polyethylene chain bears a secondary hydroperoxide group, –CH2–CH(OOH)–CH2–, and triphenyl phosphite is present in unlimited supply, in the dark, without oxygen. Propose a plausible elementary pathway by which the chain hydroperoxide is converted to an alcohol group, –CH2–CH(OH)–CH2–, and triphenyl phosphite is converted to triphenyl phosphate.

## Starting pool

Submitted SMILES · `*CC(OO)C*.c1ccccc1OP(Oc2ccccc2)Oc3ccccc3`

Mapped structures in the initial material pool

`*[CH2:1][CH:2]([O:3][O:4][H:28])[CH2:5]*`

`[cH:6]1[cH:7][cH:8][cH:9][cH:10][c:11]1[O:12][P:13]([O:14][c:15]1[cH:16][cH:17][cH:18][cH:19][cH:20]1)[O:21][c:22]1[cH:23][cH:24][cH:25][cH:26][cH:27]1`

### Modelling assumptions

The polyethylene chain continues beyond the written * ports.

Triphenyl phosphite is present in unlimited supply, as stated.

No oxygen is present and the reaction is conducted in the dark.

The local polyethylene window *CC(OO)C* represents one secondary hydroperoxide site flanked by methylene units.

## Retained pathway

![Retained steps](path.svg)

Each row shows the participating species. The engine checked these edits against the material pool. It did not establish kinetics, chemical preference or agreement with the original question.

1. **Closed-shell 3-centre relay** · Break O3–O4 · Form O4–P13 · O3 charge 0→-1 · P13 charge 0→1

2. **Closed-shell 3-centre relay** · Form O3–H28 · O4–P13 1→2 · Break O4–H28 · O3 charge -1→0 · P13 charge 1→0

### Declared endpoint

- cleaved · `[OH1:1]-[O:2]`
- chain · `[C&H2]-[C&H1](-[C&H2])-[O&H1]`
- free · `O=P(Oc1ccccc1)(Oc2ccccc2)Oc3ccccc3`

## Computation

no new calculation

## First answer

A plausible dark, oxygen-free pathway is a polar, two-step oxygen transfer from the hydroperoxide to triphenyl phosphite. It was verified in the numbered pool.

1. **Nucleophilic attack by phosphorus and O–O cleavage.**\
   The phosphorus atom P13 of triphenyl phosphite attacks the terminal peroxide oxygen O4, while the O3–O4 bond breaks:
   \[
   \ce{>CH-O3-O4H + P(OPh)3 -> >CH-O3^- + ^+P(OPh)3-O4H}
   \]
   Atom changes: P13–O4 formed; O3–O4 broken; O3 becomes anionic and P13 becomes cationic. The two ions are treated as a contacting ion pair.

2. **Proton transfer and collapse to P=O.**\
   The chain alkoxide O3 abstracts H28 from O4. At the same time, the existing P13–O4 single bond becomes a P=O double bond, neutralizing both centers:
   \[
   \ce{>CH-O3^- + ^+P(OPh)3-O4H -> >CH-O3H + O=P(OPh)3}
   \]
   Atom changes: O3–H28 formed; O4–H28 broken; P13–O4 bond order raised from 1 to 2. This gives the secondary polyethylene alcohol, –CH2–CH(OH)–CH2–, and triphenyl phosphate.

The confirmed endpoint records 2 accepted elementary steps, 0 supply additions, 0 withdrawals and no rejected step checks. The engine verified the O–O cleavage, chain retention, alcohol motif and free triphenyl phosphate; the cleavage feeds the product through the edited oxygen atom. No photons or O2 are involved, consistent with the dark, oxygen-free conditions.

This is a connectivity and electron-bookkeeping pathway, not a kinetic proof. In particular, the stability of the contacting ion pair depends on the polymer/medium polarity, and the calculated barrier and whether any part of the second step is better represented as pre-associated proton transfer remain unchecked. The engine does not establish that alternative pathways are inaccessible.
