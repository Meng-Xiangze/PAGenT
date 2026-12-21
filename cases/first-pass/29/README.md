# Case 29

[All questions](../README.md) · [Operation record](record.json)

**reported** · declared target matched · 17 requests

## Original question

Consider poly(ethylene terephthalate) (PET) undergoing hydrolysis in alkaline aqueous solution. Propose a plausible sequence of elementary reactions that releases free terephthalate.

## Starting pool

Submitted SMILES · `[*:1]OCCOC(=O)c1ccc(cc1)C(=O)[*:2].[OH-].O`

Mapped structures in the initial material pool

`*[O:1][CH2:2][CH2:3][O:4][C:5](=[O:6])[c:7]1[cH:8][cH:9][c:10]([C:13](*)=[O:14])[cH:11][cH:12]1`

`[O-:15][H:17]`

`[O:16]([H:18])[H:19]`

### Modelling assumptions

Alkalinity is represented by explicit hydroxide ion; any metal counterion is a spectator and is omitted.

Water is explicit as the hydrolyzing medium and bulk aqueous solution is specified.

The PET repeat is the regular ethylene terephthalate unit C10H8O4; polymer chain ends and molecular-weight distribution are unspecified.

Free terephthalate in alkaline solution is taken to be the terephthalate dianion.

## Retained pathway

![Retained steps](path.svg)

Each row shows the participating species. The engine checked these edits against the material pool. It did not establish kinetics, chemical preference or agreement with the original question.

1. **Closed-shell 3-centre relay** · C5–O6 2→1 · Form C5–O15 · O6 charge 0→-1 · O15 charge -1→0

2. **Closed-shell 3-centre relay** · Break O4–C5 · C5–O6 1→2 · O4 charge 0→-1 · O6 charge -1→0

3. **Closed-shell 3-centre relay** · Form O4–H17 · Break O15–H17 · O4 charge -1→0 · O15 charge 0→-1

4. **Closed-shell 3-centre relay** · C13–O14 2→1 · Form C13–O34 · O14 charge 0→-1 · O34 charge -1→0

5. **Closed-shell 3-centre relay** · C13–O14 1→2 · Break C13–O25 · O14 charge -1→0 · O25 charge 0→-1

6. **Closed-shell 3-centre relay** · Form O25–H35 · Break O34–H35 · O25 charge -1→0 · O34 charge 0→-1

### Declared endpoint

- cleaved · `[CX3:1](=[OX1])[OX2:2]`
- free · `[O-]C(=O)c1ccc(cc1)C(=O)[O-]`

## Computation

no new calculation

## First answer

The mechanism was executed and confirmed in the alkaline aqueous pool (6 committed elementary steps; 1 chain expansion; 1 additional hydroxide supplied; 0 withdrawals; 0 rejected step checks). Path ID 76b919a124f2 is confirmed with endpoint_verified = true.

**Sequence of elementary steps for one terephthalate unit in PET**

PET repeat (C10H8O4, two ester linkages at C5–O4 and C13–O25) + 2 OH⁻ → terephthalate dianion + two alcohol-terminated chain fragments.

1. **Hydroxide attack on the first ester carbonyl** – The first OH⁻ (O15) adds to carbonyl C5; the C5=O6 π bond shifts to O6 (2→1). Product: tetrahedral alkoxide intermediate, charges O15 −1→0 and O6 0→−1.
2. **Collapse of the first tetrahedral intermediate** – The O6 lone pair reforms C5=O6 (1→2) and C5–O4 breaks (1→0). O4 leaves as alkoxide (−1) and O6 is neutralised. This is the actual ester C–O cleavage.
3. **Proton transfer to the alkoxide** – H17 transfers from the resulting carboxylic acid O15–H to the alkoxide O4. Product: carboxylate at C5 (O15, −1) and a neutral O4–H alcohol terminus on the departing chain.
4. **Hydroxide attack on the second ester carbonyl** – A second OH⁻ (O34) adds to C13; C13=O14 goes 2→1, giving the second tetrahedral intermediate (O14 −1, O34 neutral).
5. **Collapse of the second tetrahedral intermediate** – O14 reforms C13=O14 (1→2) and C13–O25 breaks (1→0). O25 leaves as alkoxide (−1).
6. **Second proton transfer** – H35 transfers from O34–H to the alkoxide O25, giving the second carboxylate (O34, −1) and a neutral O25–H alcohol chain end.

**Final verified pool**
- Free terephthalate dianion `[O-]C(=O)c1ccc(cc1)C(=O)[O-]` (mol_13, atoms 5–15 and 34; charges −1 at O15 and O34) — the required free product, matched in confirm_path.
- Neutral alcohol-terminated fragments mol_7 and mol_14 (retained chain fragments with open sites s1), plus unchanged water mol_3.
- The required ester cleavage pattern `[CX3:1](=[OX1])[OX2:2]` is matched by broken bond [4,5] at step 2; the second cleavage C13–O25 occurred at step 5. Both cleavages are linked to the terephthalate product through steps 1–6.

**What the engine checked and what remains outside it**
The checks cover connectivity, bond-order changes, formal charge and unpaired-electron bookkeeping, and the declared structural endpoint. Activating the ester toward hydroxide attack (the tetrahedral intermediate and its collapse) is a standard base-promoted hydrolysis sequence; the engine does not supply barriers, so the relative timing of addition vs. collapse is a mechanistic choice, and explicit water-assisted proton shuttling could replace the direct three-centre proton transfers (steps 3 and 6) without changing the products. The stoichiometric hydroxide consumption — two OH⁻ incorporated as the two terephthalate carboxylate oxygens — is consistent with the pool.
