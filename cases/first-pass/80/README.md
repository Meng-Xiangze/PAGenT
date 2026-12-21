# Case 80

[All questions](../README.md) · [Operation record](record.json)

**reported** · declared target matched · 8 requests

## Original question

Polypropylene is in contact with water containing ample hydroxyl radicals, in the dark and without oxygen. The hydroxyl radicals are in unlimited supply. Propose a plausible elementary pathway in which the chain is cut and a C=C double bond is left at one new chain end. The chain end carrying the C=C double bond must be present at the end.

## Starting pool

Submitted SMILES · `[*:1]CC(C)[*:2].[OH].O`

Mapped structures in the initial material pool

`*[CH2:1][CH:2](*)[CH3:3]`

`[O:4][H:6]`

`[O:5]([H:7])[H:8]`

### Modelling assumptions

The polymer is a regular linear polypropylene chain with repeat -CH2-CH(CH3)- and open continuations at both ends.

Hydroxyl radicals are present in unlimited supply as stated, and water is the bulk medium.

No O2 is present and the conditions are dark, so no oxygen-dependent or photochemical step is included.

## Retained pathway

![Retained steps](path.svg)

Each row shows the participating species. The engine checked these edits against the material pool. It did not establish kinetics, chemical preference or agreement with the original question.

1. **Radical 3-centre relay** · Form O4–H12 · C2 implicit H 1→0 · C2 unpaired e⁻ 0→1 · O4 unpaired e⁻ 1→0

2. **Radical 3-centre relay** · C1–C2 1→2 · Break C1–C10 · C2 unpaired e⁻ 1→0 · C10 unpaired e⁻ 0→1

### Declared endpoint

- cleaved · `[CH2:1]-[CH:2]`
- chain · `[C&H2]=[C&H0]`

## Computation

no new calculation

## First answer

A verified two-step, dark, oxygen-free pathway is:

1. **Hydrogen abstraction by •OH**\
   Hydroxyl radical O4 abstracts H12 from the tertiary backbone carbon C2 of polypropylene:
   \[
   \ce{-CH2-C(H)(CH3)- + ^•OH -> -CH2-C^•(CH3)- + H2O}
   \]
   In the numbered pool, C2–H12 is broken, O4–H12 is formed, O4 loses its unpaired electron, and C2 gains one. The water molecules originally present remain unchanged.

2. **β-Scission of the carbon radical**\
   The radical at C2 forms the C1=C2 π bond while the C1–C10 σ bond breaks:
   \[
   \ce{-C10H(CH3)-C1H2-C2^•(CH3)- -> ^•C10H(CH3)- + CH2=C(CH3)-}
   \]
   This cuts the chain and places the radical on C10 of the other fragment. Bond changes are C1–C2 \(1\to2\), C1–C10 \(1\to0\), and the unpaired electron moves from C2 to C10.

The final confirmed endpoint contains the terminal alkene carbon pair **[CH2]=[C&H0]** at one new chain end and verifies that the original C1–C10 connection is absent. Thus the chain-end fragment is a terminal methylene alkene, \(\ce{CH2=C(CH3)-}\), with the remainder of the chain attached at the substituted alkene carbon.

The engine confirmed both structural requirements:
- **cleaved:** bond C1–C10 broken in step 2;
- **chain:** C1=C2 terminal \(\ce{CH2=C}\) motif present.

Operation counts were: **2 elementary steps, 1 chain expansion, 0 supplements, 0 withdrawals, 0 rejected step checks**. No photons or oxygen were introduced. One hydroxyl radical is consumed to water in step 1; the stated unlimited hydroxyl-radical supply makes replenishment unnecessary.

The engine checked connectivity, atom/charge balance, and electron bookkeeping. It did **not** calculate a barrier or establish kinetics, radical-cage fate, or whether competing reactions occur; those remain unverified. Other mechanisms are not excluded by this result.
