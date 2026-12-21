# Case 20

[All questions](../README.md) · [Operation record](record.json)

**reported** · declared target matched · 26 requests

## Original question

Consider poly(lactic acid) (PLA) undergoing hydrolysis in acidic aqueous solution. Propose a plausible sequence of elementary reactions that releases free lactic acid.

## Starting pool

Submitted SMILES · `O.[OH3+].[*:1][O:3][CH:4]([CH3:7])[C:5](=[O:6])[*:2]`

Mapped structures in the initial material pool

`[O:1]([H:8])[H:9]`

`[O+:2]([H:10])([H:11])[H:12]`

`*[O:3][CH:4]([CH3:5])[C:6](*)=[O:7]`

### Modelling assumptions

PLA stereochemistry is unspecified, so the repeat is written without stereochemical labels.

The acidic medium is represented by a generic hydronium/acid catalyst that is regenerated and treated as a spectator overall.

Bulk aqueous solution supplies water, and one explicit water molecule is included as the hydrolyzing reagent.

Acid-catalyzed ester hydrolysis is assumed to proceed with acyl-oxygen cleavage via a tetrahedral intermediate, the usual pathway for ester hydrolysis under acidic conditions.

## Retained pathway

![Retained steps](path.svg)

Each row shows the participating species. The engine checked these edits against the material pool. It did not establish kinetics, chemical preference or agreement with the original question.

1. **Closed-shell 3-centre relay** · Break O2–H10 · Form H10–O17 · O2 charge 1→0 · O17 charge 0→1

2. **Closed-shell 3-centre relay** · Form O1–C16 · C16–O17 2→1 · O1 charge 0→1 · O17 charge 1→0

3. **Closed-shell 3-centre relay** · Break O1–H8 · Form O3–H8 · O1 charge 1→0 · O3 charge 0→1

4. **Closed-shell 3-centre relay** · Break O3–C16 · C16–O17 1→2 · O3 charge 1→0 · O17 charge 0→1

5. **Closed-shell 3-centre relay** · Form O2–H10 · Break H10–O17 · O2 charge 0→1 · O17 charge 1→0

6. **Closed-shell 3-centre relay** · Break O2–H10 · Form O7–H10 · O2 charge 1→0 · O7 charge 0→1

7. **Closed-shell 3-centre relay** · C6–O7 2→1 · Form C6–O23 · O7 charge 1→0 · O23 charge 0→1

8. **Closed-shell 3-centre relay** · Form O20–H24 · Break O23–H24 · O20 charge 0→1 · O23 charge 1→0

9. **Closed-shell 3-centre relay** · C6–O7 1→2 · Break C6–O20 · O7 charge 0→1 · O20 charge 1→0

10. **Closed-shell 3-centre relay** · Form O2–H10 · Break O7–H10 · O2 charge 0→1 · O7 charge 1→0

### Declared endpoint

- cleaved · `[C:1](=[O])[O:2]`
- free · `CC(O)C(=O)O`

## Computation

no new calculation

## First answer

A plausible acid-catalyzed hydrolysis sequence is the standard **acyl–oxygen cleavage via a tetrahedral intermediate**. Because the PLA repeat chosen as the target unit is connected to its neighbours at both ends, both ester linkages must be hydrolyzed to release one free lactic-acid molecule.

### Elementary sequence

For each ester linkage, the cycle is:

1. **Carbonyl protonation**\
   Hydronium transfers H⁺ to the carbonyl oxygen, activating the carbonyl.

2. **Water addition**\
   A water molecule attacks the carbonyl carbon, converting C=O to C–O and forming a tetrahedral oxonium intermediate.

3. **Proton relay to the alkoxy oxygen**\
   A proton is transferred from the attacking-water oxygen to the ester alkoxy oxygen, turning the latter into a protonated alcohol leaving group.

4. **Tetrahedral-intermediate collapse**\
   The C(acyl)–O(alkoxy) bond breaks while C=O reforms. This is the acyl–oxygen cleavage and gives a protonated carboxylic acid plus a neutral alcohol.

5. **Catalyst regeneration**\
   Water removes the proton from the protonated carboxylic acid, restoring hydronium and giving the neutral carboxylic acid.

This cycle was applied first to the left ester bond, C16–O3, and then to the right ester bond, C6–O20. After both cleavages, the central repeat unit is disconnected at both ends and becomes:

\[
\mathrm{HO{-}CH(CH_3){-}C(=O)OH}
\]

i.e. neutral lactic acid.

### What the verified path shows

- The required ester cleavage motif was matched by the actual break of **C16–O3** at step 4; a second acyl–oxygen cleavage, **C6–O20**, at step 9 freed the monomer.
- Free lactic acid was matched as `CC(O)C(=O)O` using atoms **3, 4, 5, 6, 7, 23**.
- All 10 accepted steps lie on the confirming path; there were **2 chain expansions**, **1 additional explicit water**, **0 withdrawals**, and **0 rejected step checks**.
- The hydronium catalyst was regenerated after each hydrolysis; the medium was aqueous.

### Scope and uncertainty

This verifies connectivity, proton movement, charge balance, and the declared products. It does **not** establish activation barriers, transition-state stabilities, or the exact solvent participation in the proton relays. In real water, the proton transfer in step 3 could be mediated by explicit solvent molecules rather than occurring as a direct three-centre event; the engine accepted a closed-shell three-centre relay and only sampled geometry. PLA stereochemistry was unspecified, so the configuration of the released lactic acid is not fixed.
