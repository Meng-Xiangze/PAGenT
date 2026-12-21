# Case 87

[All questions](../README.md) · [Operation record](record.json)

**reported** · declared target matched · 8 requests

## Original question

A polyethylene chain bears a secondary hydroperoxide group, –CH2–CH(OOH)–CH2–, and triphenyl phosphite is present in unlimited supply, in the dark, without oxygen. Propose a plausible elementary pathway by which the chain hydroperoxide is converted to an alcohol group, –CH2–CH(OH)–CH2–, and triphenyl phosphite is converted to triphenyl phosphate.

## Starting pool

Submitted SMILES · `[*:1][CH2:1][CH:2]([O:4][OH:5])[CH2:3][*:2].c1ccccc1OP(Oc1ccccc1)Oc1ccccc1`

Mapped structures in the initial material pool

`*[CH2:1][CH:2]([O:3][O:4][H:28])[CH2:5]*`

`[cH:6]1[cH:7][cH:8][cH:9][cH:10][c:11]1[O:12][P:13]([O:14][c:15]1[cH:16][cH:17][cH:18][cH:19][cH:20]1)[O:21][c:22]1[cH:23][cH:24][cH:25][cH:26][cH:27]1`

### Modelling assumptions

The written three-carbon segment is the smallest local window around the modified site of the polyethylene chain; its two * marks preserve the unspecified continuations.

One triphenyl phosphite molecule is included in the pool to represent the stated unlimited supply.

No water or oxygen-containing cosolvent is included beyond the stated hydroperoxide and phosphite; the dark condition means zero photons.

## Retained pathway

![Retained steps](path.svg)

Each row shows the participating species. The engine checked these edits against the material pool. It did not establish kinetics, chemical preference or agreement with the original question.

1. **Closed-shell 3-centre relay** · Break O3–O4 · Form O4–P13 · O3 charge 0→-1 · P13 charge 0→1

2. **Closed-shell 3-centre relay** · Form O3–H28 · O4–P13 1→2 · Break O4–H28 · O3 charge -1→0 · P13 charge 1→0

### Declared endpoint

- cleaved · `C-[O:1]-[O&H1:2]`
- chain · `[C&H2]-[C&H1](-[C&H2])-[O&H1]`
- free · `O=P(Oc1ccccc1)(Oc2ccccc2)Oc3ccccc3`

## Computation

no new calculation

## First answer

## Proposed pathway

The verified route uses one triphenyl phosphite molecule and the chain hydroperoxide in two elementary steps; no photon or O₂ is involved.

1. **Nucleophilic attack at the terminal peroxide oxygen and O–O cleavage.**\
   The phosphorus lone pair of triphenyl phosphite, P13, attacks the terminal hydroperoxide oxygen O4 while the peroxide bond O3–O4 breaks. This converts the hydroperoxide into a polymer alkoxide at O3 and a protonated phosphite oxygen at O4, represented as the ion pair\
   \[
   \ce{polymer-CH2-CH(O^-)-CH2- + Ph3P^+-OH}
   \]
   The engine records one broken σ bond, O3–O4, and one formed σ bond, P13–O4.

2. **Proton transfer to the alkoxide with P=O formation.**\
   The alkoxide O3 takes the proton H28 from O4. This gives the secondary alcohol\
   \[
   \ce{-CH2-CH(OH)-CH2-}
   \]
   and leaves \(\ce{Ph3P^+-O^-}\), whose Lewis structure is neutralized by raising P13–O4 from single to double bond order. That gives neutral triphenyl phosphate, \(\ce{O=P(OPh)3}\). The engine recorded formation of O3–H28, cleavage of O4–H28, and P13–O4 order \(1\to2\).

## Checked outcome

The final path was confirmed:

- O3–O4 is absent, satisfying loss of the peroxide linkage.
- The polymer segment contains the required secondary alcohol motif.
- Free triphenyl phosphate is present.
- Two steps were accepted, with zero expansions, supplies, withdrawals, or rejected checks; the overall composition remains \(\ce{C21H21O5P}\).

## Limitations

The engine verifies atom and electron bookkeeping and the stated endpoint; it does **not** establish barrier heights. In particular, the first step gives a charge-separated ion pair, and under the recorded gas-phase condition such separation would be energetically costly without stabilization or ion pairing in a condensed polymer environment. A concerted proton-relay route was not tested, and the engine result does not exclude alternatives. No DFT calculation was run.
