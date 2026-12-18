# Case 80

[All questions](../README.md) · [Operation record](record.json)

**reported** · declared target matched · 9 requests

## Original question

Polypropylene is in contact with water containing ample hydroxyl radicals, in the dark and without oxygen. The hydroxyl radicals are in unlimited supply. Propose a plausible elementary pathway in which the chain is cut and a C=C double bond is left at one new chain end. The chain end carrying the C=C double bond must be present at the end.

## Starting pool

Submitted SMILES · `[*:1]CC(C)[*:2].O.[OH]`

Mapped structures in the initial material pool

`*[CH2:1][CH:2](*)[CH3:3]`

`[O:4]([H:6])[H:7]`

`[O:5][H:8]`

### Modelling assumptions

The polymer is represented by its regular -CH2-CH(CH3)- repeat with open continuation sites because its molar mass and chain ends were not specified.

Stereochemistry and tacticity were not specified and are not imposed.

Water is treated as the bulk medium indicated by the question; no salts or pH additives were specified.

One hydroxyl radical is entered explicitly, with further equivalents supplied by the stated unlimited source.

## Retained pathway

![Retained steps](path.svg)

Each row shows the participating species. The engine checked these edits against the material pool. It did not establish kinetics, chemical preference or agreement with the original question.

1. **Radical 3-centre relay** · Form O5–H15 · C2 implicit H 1→0 · C2 unpaired e⁻ 0→1 · O5 unpaired e⁻ 1→0

2. **Radical 3-centre relay** · C1–C2 1→2 · Break C1–C10 · C2 unpaired e⁻ 1→0 · C10 unpaired e⁻ 0→1

### Declared endpoint

- cleaved · `[#6]-[CH1:1]([CH3])-[CH2:2]-[CH1]([CH3])-[#6]`
- chain · `[#6]-[C;H0]([CH3])=[CH2]`

## Computation

no new calculation

## First answer

## Pathway (verified in the pool, 2 accepted steps)

The pool started from one propylene repeat `[*:1]CH₂–CH(CH₃)–[*:2]`, water and one •OH (dark, water medium, no O₂). Because the endpoint motifs are five-carbon pentads, I expanded the chain once at each open site (2 non-chemical expansions, atoms 9–11 on the CH₂ side, 12–14 on the CH side) so the segment C11–C10(CH₃)–C1–C2(CH₃)–C14–C13(CH₃) existed. No supplies were added (0 supplements) and nothing was withdrawn or rejected (0 withdrawals, 0 rejected checks).

**Step 1 — hydrogen abstraction at the tertiary C–H (radical 3-centre relay).**
•OH (O5, one unpaired electron) takes the hydrogen on the tertiary carbon C2: C2–H15 goes 1→0, O5–H15 goes 0→1. The oxygen's unpaired electron pairs up (water, mol_5) and the unpaired electron appears on C2. The engine recorded a 3-centre open-chain TS (O5···H15···C2), net spin 1→1 and no charges. This is the standard initiation for polypropylene: the tertiary C–H is the weakest, and the radical sits on the backbone CH carrying the CH₃.

**Step 2 — β-scission of the tertiary macroradical (reverse radical 3-centre relay).**
With the radical on C2, the adjacent CH₂ (C1) is the β-carbon. The C1–C10 σ bond breaks (1→0) while C1–C2 rises 1→2; the unpaired electron moves from C2 to C10. The engine reports TS C1–C10–C2, one sigma broken, one pi formed, spin 1→1, net charge 0, one molecule → two.

**Verified products (confirmed by the engine):**
- mol_6: C1H₂=C2(CH₃)–C14H₂–C13H(CH₃)–…(open site) — a chain whose new end is `–C(CH₃)=CH₂`, the isopropenyl (vinylidene) terminus; this matched the required final motif `[#6]-[C;H0]([CH₃])=[CH₂]` (atoms 1, 2, 3, 14).
- mol_7: C11H₂–C10•(H)(CH₃) — the other fragment, a tertiary radical on a CH₂-ended chain piece.
- The cut is the bond C1–C10. `confirm_path` matched the declared `cleaved` pentad pattern and reported broken_bond [1, 10], endpoint_verified = true. Two steps, two expansions, no net charge (sum |q| stays 0), H count 19 → 19 conserved, one O–H bond gained by the hydroxyl radical giving water.

**So the elementary sequence is:** HO• abstracts the tertiary backbone H → tertiary macroradical; β-scission break of the C–C bond to the neighbouring CH₂ delivers a terminal C=C (isopropenyl end group) plus a carbon radical on the partner chain. Both steps are elementary, spin-conserving and charge-free, so they sit comfortably in the stated dark, O₂-free, water-contacting environment; light is not required.

**Requirements not checked by the engine / caveats:**
- Energetics: no barriers were computed. That β-scission of a tertiary alkyl radical is fast is a chemical expectation, not something the engine verified, and no alternative (e.g. H-abstraction by dissolved species, radical–radical termination) was tested or excluded.
- The remaining radical (C10) is left as drawn. In real water it would be trapped (another HO•, or H-atom/electron transfer), giving a hydroxyl or hydrogen end group; that termination is not part of this confirmed path and the endpoint does not demand it.
- Because there is no O₂, no peroxyl/alkoxyl route was included; that omission is a choice based on the stated conditions, not a proof that other pathways are impossible.
- Only two pentads were expanded; results for other tactic sequences or chain ends, and for the real semicrystalline medium, are not addressed.
