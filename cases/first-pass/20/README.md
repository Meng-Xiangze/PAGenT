# Case 20

[All questions](../README.md) · [Operation record](record.json)

**reported** · declared target matched · 30 requests

## Original question

Consider poly(lactic acid) (PLA) undergoing hydrolysis in acidic aqueous solution. Propose a plausible sequence of elementary reactions that releases free lactic acid.

## Starting pool

Submitted SMILES · `[*:1][O:1][CH:2]([CH3:3])[C:4](=[O:5])[*:2].[OH2:6].[OH3+:7]`

Mapped structures in the initial material pool

`*[O:1][CH:2]([CH3:3])[C:4](*)=[O:5]`

`[O:6]([H:8])[H:9]`

`[O+:7]([H:10])([H:11])[H:12]`

### Modelling assumptions

The PLA stereochemistry was not specified, so it is left unspecified.

The acidic aqueous medium is represented by water and hydronium ion.

PLA is represented as a regular open-ended repeat unit.

## Retained pathway

![Retained steps](path.svg)

Each row shows the participating species. The engine checked these edits against the material pool. It did not establish kinetics, chemical preference or agreement with the original question.

1. **Closed-shell 3-centre relay** · Form O5–H10 · Break O7–H10 · O5 charge 0→1 · O7 charge 1→0

2. **Closed-shell 3-centre relay** · C4–O5 2→1 · Form C4–O6 · O5 charge 1→0 · O6 charge 0→1

3. **Closed-shell 3-centre relay** · Break O6–H8 · Form O7–H8 · O6 charge 1→0 · O7 charge 0→1

4. **Closed-shell 3-centre relay** · Break O7–H8 · Form H8–O15 · O7 charge 1→0 · O15 charge 0→1

5. **Closed-shell 3-centre relay** · C4–O5 1→2 · Break C4–O15 · O5 charge 0→1 · O15 charge 1→0

6. **Closed-shell 3-centre relay** · Break O5–H10 · Form O7–H10 · O5 charge 1→0 · O7 charge 0→1

7. **Closed-shell 3-centre relay** · Break O7–H10 · Form H10–O22 · O7 charge 1→0 · O22 charge 0→1

8. **Closed-shell 3-centre relay** · C21–O22 2→1 · Form C21–O23 · O22 charge 1→0 · O23 charge 0→1

9. **Closed-shell 3-centre relay** · Form O7–H24 · Break O23–H24 · O7 charge 0→1 · O23 charge 1→0

10. **Closed-shell 3-centre relay** · Form O1–H24 · Break O7–H24 · O1 charge 0→1 · O7 charge 1→0

11. **Closed-shell 3-centre relay** · Break O1–C21 · C21–O22 1→2 · O1 charge 1→0 · O22 charge 0→1

12. **Closed-shell 3-centre relay** · Form O7–H10 · Break H10–O22 · O7 charge 0→1 · O22 charge 1→0

### Declared endpoint

- cleaved · `[C:1](=[O])-[O:2]`
- free · `CC(O)C(=O)O`

## Computation

no new calculation

## First answer

## Outcome

The elementary-step sequence ran to completion in the pool and the endpoint was confirmed: one ester C(acyl)–O bond is recorded as severed (C21–O1, step 11) and free lactic acid `CC(O)C(=O)O` (mol_23, atoms 1,2,3,4,5,6) has gone from 0 to 1 molecule. Operations: 12 committed steps, 2 chain expansions, 1 supplementary water, 0 withdrawals, 0 rejected checks. Path id `dcb071208576`.

## Starting pool

PLA was entered as the regular repeat unit `CC(O[*:1])C(=O)[*:2]`, junction O–C, expanded one unit on each side so that a real `…C(=O)–O–CH(CH3)–C(=O)–O–…` ester junction existed at both ends of the target unit (atoms 4–15 and 21–1). Water molecules (O6H2, later O23H2) and one hydronium (O7H3⁺) represent the acidic aqueous medium. Medium was set to water; stereochemistry left unspecified as not given.

## Mechanism actually executed (acid-catalysed A_AC2, stepwise)

Each of the two flanking ester bonds was hydrolysed by the same six-step cycle; the hydronium is a true catalyst and comes back unchanged.

**First ester (C4–O15), steps 1–6**
1. Hydronium H10⁺ transfers a proton to the carbonyl oxygen O5 (O5 → +1 oxonium, O7 → neutral water). This is the electrophilic activation.
2. Water O6 adds to the activated carbon C4: C4=O5 (order 2) becomes C4–O5 (order 1) and C4–O6 forms; the +1 charge moves to the attacking oxygen O6. Tetrahedral intermediate.
3. O6–H8 is transferred to solvent water O7, giving neutral tetrahedral intermediate and regenerating hydronium.
4. Hydronium protonates the bridging ester oxygen O15 (O15 → +1, O7 → neutral), converting it into the leaving group.
5. Collapse: O5 lone pair reforms C4=O5 while **C4–O15 breaks** (O15 leaves as neutral R–OH, O5 becomes +1). This is the actual C(acyl)–O cleavage of this bond, and the part of the chain carrying O15 (mol_13, next unit, O15–H8, new alcohol terminus) is set free.
6. O5–H10 is removed by water O7 → neutral carboxylic acid at C4 (C4(=O5)–O6H9) and regenerated hydronium.

**Second ester (C21–O1), steps 7–12** — same sequence at the other junction:
7. protonation of O22 → O22H⁺; 8. water O23 adds to C21 (C21=O22 → C21–O22), tetrahedral intermediate; 9. O23–H24 to solvent O7; 10. protonation of the bridging oxygen O1 (→ O1H⁺, the oxygen that belongs to the central repeat unit); 11. collapse with **C21–O1 broken** and C21=O22 reformed; 12. deprotonation of O22H⁺ by water O7 to the neutral acid terminus C21(=O22)–O23H25, hydronium restored.

Net atom bookkeeping for the released monomer: O1 (with H24) and O6 (with H9) are the two new hydroxyl oxygens derived from the two consumed water molecules (one oxygen into the acid, one into the α-OH), while O15 and O23 become the alcohol/acid termini of the neighbouring fragments. O1 stayed bonded to C2 throughout; C4–O15 and C21–O1 are the two formed/severed bonds; the carbonyl oxygens O5 and O22 are the original ones re-formed.

## Trace and scope

- Cleavage requirement matched on C21–O1 (step 11); the free-lactic-acid match (atoms 1,2,3,4,5,6) traces back through steps 1–11, i.e. the atom set of the released monomer is the atom set of the central repeat unit O1–C2–C3–C4–O5 plus water-derived O6.
- Product steps list 1–11; no unlinked cleavage and no photons involved (0 photon caps set, dark/thermal assumed).

## Unresolved / not tested

- No barrier was computed for any step; I did not run local DFT here, so relative ease of these proton transfers versus a concerted six-centre water relay, or of collapse through an alternative zwitterionic (protonated acid + alkoxide) ion pair, is untested. The engine verified connectivity, charge and electron bookkeeping only.
- The model is a three-unit chain window; real PLA has further repeat units beyond the two open sites (s1 at O20 and s1 at C16). Free lactic acid from an interior unit requires two successive chain scissions as done here; in a real chain the same chemistry operating repeatedly on chain ends gives the same monomer.
- Stepwise (ion-pair) proton transfers were chosen rather than a coupled relay; medium stabilization of the short-lived oxonium/hydronium pairs is assumed from bulk water, not calculated.
- Stereochemistry (L/D) is unspecified, and no side reactions (e.g. acid-catalysed transesterification, alcoholysis, decarboxylation) were explored.
