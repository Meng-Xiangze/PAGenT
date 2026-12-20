# Case 81

[All questions](../README.md) · [Operation record](record.json)

**reported** · declared target matched · 15 requests

## Original question

Poly(ethylene terephthalate) (PET), repeating unit –O–CH2CH2–O–C(=O)–C6H4–C(=O)–, is exposed to hydroxyl radicals (HO•) in air. The hydroxyl radicals are in unlimited supply. Propose a plausible elementary pathway, initiated by HO•, that leads to oxidative chain scission and forms a carboxylic acid chain end on the PET fragments.

## Starting pool

Submitted SMILES · `[*:1]OCCOC(=O)c1ccc(cc1)C(=O)[*:2].O=O.[OH]`

Mapped structures in the initial material pool

`*[O:1][CH2:2][CH2:3][O:4][C:5](=[O:6])[c:7]1[cH:8][cH:9][c:10]([C:13](*)=[O:14])[cH:11][cH:12]1`

`[O:15]=[O:16]` · X3Sigma_g-

`[O:17][H:18]`

### Modelling assumptions

The written material is one PET repeat period with both chain continuations left open; air supplies triplet O2 and HO• is supplied in excess.

The proposed scission is the ester O-CH2 bond on the terephthalate side of the ethylene glycol unit, chosen to expose a carboxylic acid chain end while retaining the polymer continuation.

## Retained pathway

![Retained steps](path.svg)

Each row shows the participating species. The engine checked these edits against the material pool. It did not establish kinetics, chemical preference or agreement with the original question.

1. **Radical 3-centre relay** · Form O17–H19 · C3 implicit H 2→1 · C3 unpaired e⁻ 0→1 · O17 unpaired e⁻ 1→0

2. **Homolysis ↔ recombination** · Form C3–O15 · O15–O16 2→1 · C3 unpaired e⁻ 1→0 · O16 unpaired e⁻ 0→1 · O15–O16 triplet→∅

3. **Radical 3-centre relay** · Form O16–H20 · C2 implicit H 2→1 · C2 unpaired e⁻ 0→1 · O16 unpaired e⁻ 1→0

4. **Radical 3-centre relay** · C2–C3 1→2 · Break C3–O4 · C2 unpaired e⁻ 1→0 · O4 unpaired e⁻ 0→1

5. **Radical 3-centre relay** · Form O4–H20 · Break O16–H20 · O4 unpaired e⁻ 1→0 · O16 unpaired e⁻ 0→1

### Declared endpoint

- cleaved · `[CH2:1][O:2][C](=[O])[c]`
- chain · `[c:1]-[C:2](=[O:3])-[O&H1:4]`

## Computation

no new calculation

## First answer

A plausible HO•-initiated oxidative chain-scission pathway was built and verified in the atom-numbered PET pool. It uses five accepted elementary steps and gives a terephthalate carboxylic-acid chain end. The engine’s endpoint check matched the required C3–O4 cleavage and the carboxylic acid fragment atoms O4–C5(=O6)–C7.

### Elementary pathway

Numbering follows the established pool: C2–C3 are the ethylene glycol methylenes, O4 is the ester oxygen attached to carbonyl C5 and aromatic C7; O17 is the attacking HO• oxygen, and O15–O16 is O₂.

1. **Initiation by H abstraction**\
   HO• O17 abstracts a methylene H from C3, giving water O17–H18/H19 and a carbon-centred PET radical at C3.\
   Verified change: O17–H formed; C3–H broken; radical moves to C3.

2. **O₂ addition**\
   Triplet O₂ adds at the C3 radical through O15. The O15–O16 bond becomes single and the radical localizes on the distal oxygen O16.\
   Verified change: C3–O15 formed; O15–O16 2→1; radical O16.

3. **Intramolecular H transfer to the peroxyl radical**\
   O16• abstracts an adjacent H from C2, forming a C3–OOH hydroperoxide and placing the radical at C2.\
   Verified change: O16–H formed; C2–H broken; radical C2.

4. **β-Scission — the chain-breaking step**\
   The C2 radical is β to the C3–O4 ester bond. C2–C3 becomes a double bond, C3–O4 breaks, and the radical is transferred to O4.\
   Verified change: C2–C3 1→2; C3–O4 1→0; radical O4. This is the verified cleavage of bond [3,4].

5. **Carboxylic acid formation**\
   The acyloxy radical O4• abstracts the hydroperoxide H from O16, forming O4–H and leaving a peroxyl radical on the other fragment.\
   Verified change: O4–H formed; O16–H broken; O4 radical quenched. The product contains O4–C5(=O6)–C7, i.e. the required –C(=O)OH end.

The final separated fragments are a carboxylic-acid-terminated terephthalate fragment and a vinyl ether/peroxyl radical fragment. The pathway therefore achieves both endpoint requirements: **oxidative C–O chain scission** and **formation of a –C(=O)OH chain end**.

### Verification summary

- `confirm_path` status: **confirmed**
- Accepted elementary steps: **5**
- Cleavage match: **bond [3,4] broken at step 4**
- Carboxylic-acid motif match: **atoms [4,5,6,7]**
- Expansions: **0**
- Added supplies: **0**
- Withdrawals: **0**
- Rejected step checks: **0**
- Unlinked cleavages: **0**
- No endpoint refinement was needed.

The engine verified connectivity, atom balance, formal charge, radical bookkeeping, and the declared endpoint. It did not verify activation barriers, transition-state geometries, solvent stabilization, or reaction rates. In particular, the intramolecular H transfer from C2 to O16 and the final H transfer from the hydroperoxide to O4 are chemically plausible radical steps but were not shown here to be kinetically preferred over alternative radical fates. No electronic-state crossing is required by the recorded steps, but excited-state or surface-crossing accessibility was not tested.
