# Case 80

[All questions](../README.md) · [Operation record](record.json)

**reported** · declared target matched · 9 requests

## Original question

Polypropylene is in contact with water containing ample hydroxyl radicals, in the dark and without oxygen. The hydroxyl radicals are in unlimited supply. Propose a plausible elementary pathway in which the chain is cut and a C=C double bond is left at one new chain end. The chain end carrying the C=C double bond must be present at the end.

## Starting pool

Submitted SMILES · `[*]CC(C)[*].O.[OH]`

Mapped structures in the initial material pool

`*[CH2:1][CH:2](*)[CH3:3]`

`[O:4]([H:6])[H:7]`

`[O:5][H:8]`

### Modelling assumptions

Polypropylene is represented as a regular head-to-tail linear chain; no tacticity is specified.

A single explicit hydroxyl radical represents the user's stated unlimited hydroxyl-radical supply; additional OH radicals may be supplied as needed.

Water is the bulk medium, and no molecular oxygen is present because the user specified oxygen-free conditions.

The required C=C chain end is represented as the terminal methylene alkene ...-CH2-C(CH3)=CH2 expected from beta-scission of a polypropylene backbone radical; other alkene isomers are not required by the question.

The radical produced on the other fragment may be quenched by hydrogen-atom transfer from water, but the question only requires that the C=C-containing chain end be present at the end.

## Retained pathway

![Retained steps](path.svg)

Each row shows the participating species. The engine checked these edits against the material pool. It did not establish kinetics, chemical preference or agreement with the original question.

1. **Radical 3-centre relay** · Form O5–H15 · C2 implicit H 1→0 · C2 unpaired e⁻ 0→1 · O5 unpaired e⁻ 1→0

2. **Radical 3-centre relay** · C1–C2 1→2 · Break C1–C10 · C2 unpaired e⁻ 1→0 · C10 unpaired e⁻ 0→1

### Declared endpoint

- cleaved · `[CH2:1]-[CH:2]`
- chain · `[C&H2]=C(-[C&H3])-[C&H2]`

## Computation

no new calculation

## First answer

A plausible two-step elementary pathway was built and confirmed for the dark, oxygen-free aqueous system.

### Elementary steps

1. **Hydrogen abstraction by •OH at the polypropylene backbone**
   - A hydroxyl radical (O5•) abstracts the tertiary backbone hydrogen H15 from the substituted backbone carbon C2.
   - Verified bond changes: O5–H15 forms; C2–H15 breaks.
   - Electron bookkeeping: O5 loses its unpaired electron and C2 gains one.
   - Products: water (mol_5) and a mid-chain polypropylene radical at C2 (mol_4).
   - No photons or O₂ are involved.

2. **β-Scission of the backbone radical**
   - Using the radical at C2, the adjacent backbone bond C1–C10 breaks while C1–C2 increases from single to double bond.
   - The unpaired electron moves from C2 to C10, which becomes the radical on the other fragment.
   - Products:
     - mol_6: a chain fragment ending in **CH₂=C(CH₃)–CH₂–**, with the terminal double bond between C1 and C2.
     - mol_7: the complementary chain fragment carrying the radical at C10.

### Confirmed endpoint

The path check matched both requirements:

- **Chain cleavage:** the C1–C10 backbone bond is absent, matching the requested break between the CH₂ and CH backbone positions.
- **C=C chain end present:** the required motif appears as atoms C1=C2(–C3)–C14, i.e. a terminal methylene double bond with the methyl branch retained on the saturated carbon next to it.

### Operations and limitations

- Confirmed path operations: **2 chemical steps, 2 chain expansions, 0 added supplies, 0 withdrawals, 0 rejected step checks.**
- The two expansions only revealed neighboring repeat units; they were not chemical steps. No withdrawal occurred.
- One hydroxyl radical is sufficient for the displayed cleavage; the stated unlimited supply does not require consuming more in this minimal path.
- The complementary fragment in this verified path remains a carbon radical. Quenching it, for example by hydrogen transfer from water, is not required by the question and was not included or verified.
- The engine confirmed connectivity, electron bookkeeping, cleavage, and the product motif. It did not establish barriers, kinetics, or the relative contribution of this route compared with other possible radical pathways.
