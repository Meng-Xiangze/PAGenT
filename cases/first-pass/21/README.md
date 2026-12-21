# Case 21

[All questions](../README.md) · [Operation record](record.json)

**reported** · declared target matched · 15 requests

## Original question

Consider nylon 6 (PA6) undergoing hydrolysis in acidic aqueous solution. Propose a plausible sequence of elementary reactions that cleaves a backbone amide bond.

## Starting pool

Submitted SMILES · `[*:1][NH]CCCCCC(=O)[*:2].O.[OH3+]`

Mapped structures in the initial material pool

`*[N:1]([CH2:2][CH2:3][CH2:4][CH2:5][CH2:6][C:7](*)=[O:8])[H:11]`

`[O:9]([H:12])[H:13]`

`[O+:10]([H:14])([H:15])[H:16]`

### Modelling assumptions

Nylon 6 is treated as a linear repeating amide chain, with one representative repeat shown and continuations at both ends.

Acidic aqueous solution is modeled explicitly as bulk water plus hydronium ion.

The proposed sequence is illustrative and need not identify a single isolated product.

## Retained pathway

![Retained steps](path.svg)

Each row shows the participating species. The engine checked these edits against the material pool. It did not establish kinetics, chemical preference or agreement with the original question.

1. **Closed-shell 3-centre relay** · Form O8–H14 · Break O10–H14 · O8 charge 0→1 · O10 charge 1→0

2. **Closed-shell 3-centre relay** · C7–O8 2→1 · Form C7–O9 · O8 charge 1→0 · O9 charge 0→1

3. **Closed-shell 3-centre relay** · Break O9–H12 · Form H12–N24 · O9 charge 1→0 · N24 charge 0→1

4. **Closed-shell 3-centre relay** · C7–O8 1→2 · Break C7–N24 · O8 charge 0→1 · N24 charge 1→0

5. **Closed-shell 3-centre relay** · Break O8–H14 · Form H14–N24 · O8 charge 1→0 · N24 charge 0→1

### Declared endpoint

- cleaved · `[C:1](=[O])[N:2]`

## Computation

no new calculation

## First answer

A plausible acid-catalyzed PA6 amide-hydrolysis sequence is:

1. **Carbonyl protonation.** Hydronium transfers H14 to the backbone amide carbonyl oxygen O8: O10–H14 breaks and O8–H14 forms. O8 becomes positively charged and the carbonyl is activated.
2. **Water attack.** A water oxygen, O9, attacks the carbonyl carbon C7. The C7=O8 double bond becomes single, C7–O9 forms, and O9 becomes the positively charged oxygen of a tetrahedral oxonium intermediate; O8 is neutralized.
3. **Nitrogen protonation.** The tetrahedral oxonium transfers H12 to the amide nitrogen N24: O9–H12 breaks and N24–H12 forms. N24 becomes positively charged, while O9 becomes neutral.
4. **Tetrahedral collapse and C–N cleavage.** The O8 lone pair reforms C7=O8 while the C7–N24 bond breaks. N24 departs as the neutral amine fragment and O8 becomes the protonated carbonyl oxygen. This is the verified backbone cleavage: the engine confirmed loss of bond **[7, 24]**.
5. **Proton transfer to the amine.** The protonated acid transfers H14 to the liberated amine N24: O8–H14 breaks and N24–H14 forms. This gives a neutral terminal carboxylic acid fragment and a protonated ammonium-terminated fragment.

The resulting two chain fragments are consistent with acid hydrolysis: one exposes a terminal –C(=O)OH at C7 using O8 and O9, and the other begins at N24 as –NH₃⁺ attached to C23. The final proton is on the nitrogen rather than returned directly to bulk water; in real acidic solution that speciation is pH-dependent and can exchange with solvent.

The verified path used **5 accepted steps, 1 chain expansion, 0 added supplies, 0 withdrawals, and 0 rejected step checks**. The engine verified connectivity, formal-charge and electron bookkeeping, and the requested amide-bond cleavage; it did not establish a barrier or exclude alternative proton relays or direct-water-attack pathways. No DFT calculation was performed here, so this is a mechanistically plausible sequence rather than a kinetically established one.
