# Case 20

[All questions](../README.md) · [Operation record](record.json)

**reported** · declared target matched · 31 requests

## Original question

Consider poly(lactic acid) (PLA) undergoing hydrolysis in acidic aqueous solution. Propose a plausible sequence of elementary reactions that releases free lactic acid.

## Starting pool

Submitted SMILES · `[*]OC(C)C(=O)[*].O.[OH3+]`

Mapped structures in the initial material pool

`*[O:1][CH:2]([CH3:3])[C:4](*)=[O:5]`

`[O:6]([H:8])[H:9]`

`[O+:7]([H:10])([H:11])[H:12]`

### Modelling assumptions

PLA is represented as the regular aliphatic polyester repeat [-O-CH(CH3)-C(=O)-] of unspecified degree of polymerization.

Hydronium ion is used as the generic Brønsted acid catalyst; the spectator anion is omitted.

Complete hydrolysis to monomeric lactic acid is inferred from the request to release free lactic acid.

Water is both bulk solvent and the stoichiometric hydrolytic reactant.

## Retained pathway

![Retained steps](path.svg)

Each row shows the participating species. The engine checked these edits against the material pool. It did not establish kinetics, chemical preference or agreement with the original question.

1. **Closed-shell 3-centre relay** · Form O5–H10 · Break O7–H10 · O5 charge 0→1 · O7 charge 1→0

2. **Closed-shell 3-centre relay** · C4–O5 2→1 · Form C4–O6 · O5 charge 1→0 · O6 charge 0→1

3. **Closed-shell 3-centre relay** · Break O6–H8 · Form O7–H8 · O6 charge 1→0 · O7 charge 0→1

4. **Closed-shell 3-centre relay** · Break O7–H8 · Form H8–O15 · O7 charge 1→0 · O15 charge 0→1

5. **Heterolysis ↔ coordination** · C4–O5 1→2 · Break C4–O15 · O5 charge 0→1 · O15 charge 1→0

6. **Closed-shell 3-centre relay** · Break O5–H10 · Form O7–H10 · O5 charge 1→0 · O7 charge 0→1

7. **Closed-shell 3-centre relay** · Break O7–H10 · Form H10–O22 · O7 charge 1→0 · O22 charge 0→1

8. **Closed-shell 3-centre relay** · C21–O22 2→1 · Form C21–O23 · O22 charge 1→0 · O23 charge 0→1

9. **Closed-shell 3-centre relay** · Form O7–H24 · Break O23–H24 · O7 charge 0→1 · O23 charge 1→0

10. **Closed-shell 3-centre relay** · Form O1–H11 · Break O7–H11 · O1 charge 0→1 · O7 charge 1→0

11. **Heterolysis ↔ coordination** · Break O1–C21 · C21–O22 1→2 · O1 charge 1→0 · O22 charge 0→1

12. **Closed-shell 3-centre relay** · Form O7–H10 · Break H10–O22 · O7 charge 0→1 · O22 charge 1→0

### Declared endpoint

- cleaved · `[#6:1](=[#8])-[#8:2]-[#6]`
- cleaved · `[#6:1](=[#8])-[#8:2]-[#6]`
- free · `CC(O)C(=O)O`
- present · `O`
- present · `[OH3+]`

## Computation

no new calculation

## First answer

The verified path is a stepwise acid-catalyzed ester hydrolysis of the PLA repeat unit, confirmed by `confirm_path` (`endpoint_verified: true`). The engine recorded 12 elementary steps, 2 chain expansions, 2 water additions, 0 withdrawals and 0 rejected step checks.

## Mechanism

The starting window contained a central lactate residue flanked by two ester bonds. Both ester linkages were hydrolyzed by the same acid-catalyzed cycle: protonate the carbonyl, add water, transfer protons, protonate the alkoxy leaving group, cleave the C–O bond, then regenerate the acid catalyst.

### Cleavage of the first ester: C4–O15

1. **Carbonyl protonation** — hydronium O7 transfers H10 to carbonyl O5; O5 becomes protonated and O7 becomes water.
2. **Water attack** — water O6 adds to C4; the C4=O5 π bond becomes a C4–O5 single bond, giving the tetrahedral intermediate with O6 protonated.
3. **Deprotonation of O6** — water O7 removes a proton from O6+, giving neutral O6–H and regenerating hydronium.
4. **Protonation of the alkoxy oxygen** — hydronium protonates O15, the ester oxygen.
5. **C4–O15 cleavage** — the C4–O15 bond breaks; O5 lone-pair donation forms C4=O5, giving a protonated carboxylic acid at C4 and neutral alcohol O15.
6. **Catalyst regeneration** — water removes the proton from O5+, giving the neutral carboxyl group and regenerating hydronium.

### Cleavage of the second ester: C21–O1

7. Hydronium protonates carbonyl O22.
8. Water O23 adds to C21, forming the second tetrahedral intermediate.
9. Water O7 removes a proton from O23+, regenerating hydronium.
10. Hydronium protonates O1, the ester oxygen attached to the central lactate unit.
11. The C21–O1 bond cleaves while O22 forms C21=O22; this releases the central fragment bearing O1–H.
12. Water removes the proton from O22+, regenerating hydronium and giving the neutral carboxyl terminus on the remaining chain fragment.

## Verified outcome

- Free lactic acid, `CC(O)C(=O)O`, was formed: the central residue now has O1–H, C2(H)(CH3), and C4(=O5)–O6H.
- The confirmed `free` check matched `CC(O)C(=O)O` (before 0, after 1).
- The `cleaved` checks matched the broken ester bond C4–O15; the accepted path also independently cleaved the second ester bond C21–O1 at step 11.
- Water and hydronium were present in the final pool; hydronium is regenerated overall, consistent with acid catalysis.
- No withdrawals or rejected step checks occurred.

## Unchecked or unresolved points

The engine verified connectivity, bond changes, electron and charge bookkeeping, and the declared endpoint. It did **not** establish activation barriers, the rate-determining step, pH dependence, polymer molecular-weight distribution, stereochemistry, or whether an alternative hydrolysis sequence is lower in energy. Those remain chemical/kinetic questions rather than engine-verified claims.
