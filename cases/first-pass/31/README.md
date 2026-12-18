# Case 31

[All questions](../README.md) · [Operation record](record.json)

**reported** · declared target matched · 9 requests

## Original question

Consider poly(butylene adipate-co-terephthalate) (PBAT) undergoing hydrolysis in alkaline aqueous solution. Propose a plausible sequence of elementary reactions that cleaves one backbone ester linkage.

## Starting pool

Submitted SMILES · `*OCCCCOC(=O)CCCC(=O)OCCCCOC(=O)c1ccc(cc1)C(=O)OCCCC*.[OH-].O`

Mapped structures in the initial material pool

`*[O:1][CH2:2][CH2:3][CH2:4][CH2:5][O:6][C:7](=[O:8])[CH2:9][CH2:10][CH2:11][C:12](=[O:13])[O:14][CH2:15][CH2:16][CH2:17][CH2:18][O:19][C:20](=[O:21])[c:22]1[cH:23][cH:24][c:25]([C:28](=[O:29])[O:30][CH2:31][CH2:32][CH2:33][CH2:34]*)[cH:26][cH:27]1`

`[O-:35][H:37]`

`[O:36]([H:38])[H:39]`

### Modelling assumptions

PBAT is a random copolymer; the drawn segment is a representative local window with open continuations rather than a regular repeat sequence.

Alkaline aqueous solution is represented explicitly by hydroxide plus one water molecule, with bulk water as the medium.

No specific PBAT sequence, end group, or degree of polymerization is assumed.

## Retained pathway

![Retained steps](path.svg)

Each row shows the participating species. The engine checked these edits against the material pool. It did not establish kinetics, chemical preference or agreement with the original question.

1. **Closed-shell 3-centre relay** · C7–O8 2→1 · Form C7–O35 · O8 charge 0→-1 · O35 charge -1→0

2. **Closed-shell 3-centre relay** · Break O6–C7 · C7–O8 1→2 · O6 charge 0→-1 · O8 charge -1→0

3. **Closed-shell 3-centre relay** · Form O6–H37 · Break O35–H37 · O6 charge -1→0 · O35 charge 0→-1

### Declared endpoint

- cleaved · `[C:1](=[O:2])([#6])[O:4]`

## Computation

no new calculation

## First answer

## Verified mechanism: alkaline hydrolysis of one PBAT backbone ester

**Starting pool.** A representative PBAT window (adipate–butanediol–terephthalate–butanediol segment with open continuations at O1 and C34), plus explicit hydroxide O35–H37 and one water O36(H38,H39), medium water. Three elementary steps were executed and the endpoint was confirmed (`path_id 8ba9759c5e0e`, broken bond **[6,7]**).

### Step 1 — Hydroxide addition to the ester carbonyl (nucleophilic addition)
- Pool atoms: hydroxide O35 attacks adipate carbonyl C7.
- Bond changes: **O35–C7 0→1**, **C7=O8 2→1** (π bond opened).
- Charges: O35 −1→0, O8 0→−1. Tetrahedral alkoxide intermediate: C7 now bonded to O35(H), O6, O8⁻ and C9.
- Rule: `polar_3center_relay` (open-chain 3-centre TS O35···C7···O8), closed-shell 2e; no rearrangement needed.

### Step 2 — Collapse of the tetrahedral intermediate (C–O cleavage)
- O8 lone pair re-forms the carbonyl and the C7–O6 σ bond breaks.
- Bond changes: **C7–O6 1→0** (the backbone ester bond broken), **C7–O8 1→2**.
- Charges: O8 −1→0, O6 0→−1.
- Products: neutral carboxylic acid C7(=O8)–O35H on one fragment and an alkoxide O6⁻ on the other fragment. This event is the verified cleavage ([6,7]).
- Rule: `polar_3center_relay` (TS O6···C7···O8), no rearrangement needed.

### Step 3 — Proton transfer to the alkoxide
- Intermolecular transfer of H37 from the carboxylic acid O35–H to the alkoxide O6.
- Bond changes: **O6–H37 0→1**, **O35–H37 1→0**.
- Charges: O6 −1→0, O35 0→−1.
- Products: a neutral alcohol-terminated fragment (O6–H37) and a **carboxylate-terminated fragment** (C7(=O8)–O35⁻), i.e. the two expected alkaline-hydrolysis products.
- Rule: `polar_3center_relay` (TS O35···H37···O6), no rearrangement needed.

### Outcome and checks
- Endpoint pattern `[C:1](=[O:2])([#6])[O:4]` under the quote “cleaves one backbone ester linkage”: **matched**, broken bond [6,7].
- Operation counts: 3 accepted steps, 0 expansions, 0 supplements, 0 withdrawals, 0 rejected check_steps. The final pool contains the water, the alcohol fragment (mol_7) and the carboxylate fragment (mol_8).
- The engine verified only connectivity, atom/charge balance, bond orders and the declared endpoint. It did **not** compute barriers or establish which ester (adipate vs terephthalate) reacts fastest, nor desolvation/accessibility in a real PBAT film.
- By analogy card H1, a water-assisted proton relay during tetrahedral collapse can have a lower computed barrier than a direct transfer; such a relay was not tested here, so the separate-step version above is a plausible, electron-balanced sequence rather than a proven lowest-energy path. The separated carboxylate/alkoxide fragments in water are justified by solvation and ion pairing, not by any calculation in this run.
