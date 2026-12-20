# Case 29

[All questions](../README.md) · [Operation record](record.json)

**reported** · declared target matched · 13 requests

## Original question

Consider poly(ethylene terephthalate) (PET) undergoing hydrolysis in alkaline aqueous solution. Propose a plausible sequence of elementary reactions that releases free terephthalate.

## Starting pool

Submitted SMILES · `[*:1]OCCOC(=O)c1ccc(cc1)C(=O)[*:2].[OH-]`

Mapped structures in the initial material pool

`*[O:1][CH2:2][CH2:3][O:4][C:5](=[O:6])[c:7]1[cH:8][cH:9][c:10]([C:13](*)=[O:14])[cH:11][cH:12]1`

`[O-:15][H:16]`

### Modelling assumptions

The one-period window represents the regular PET chain; the * sites mark its continuation and are not atoms.

Alkaline aqueous solution is modeled with water as the medium and hydroxide as the reacting base; spectator counterions are omitted.

The dianion [O-]C(=O)c1ccc(cc1)C(=O)[O-] is what is meant by free terephthalate.

Excess hydroxide is assumed available in the alkaline solution as needed for multiple ester cleavages.

## Retained pathway

![Retained steps](path.svg)

Each row shows the participating species. The engine checked these edits against the material pool. It did not establish kinetics, chemical preference or agreement with the original question.

1. **Closed-shell 3-centre relay** · C5–O6 2→1 · Form C5–O15 · O6 charge 0→-1 · O15 charge -1→0

2. **6-centre cyclic concerted** · Break O4–C5 · Form O4–H32 · C5–O15 1→2 · Break O15–H16 · Form H16–O31 · Break O31–H32

3. **Closed-shell 3-centre relay** · C13–O14 2→1 · Form C13–O34 · O14 charge 0→-1 · O34 charge -1→0

4. **6-centre cyclic concerted** · Break C13–O22 · C13–O34 1→2 · Form O22–H33 · Break O31–H33 · Form O31–H35 · Break O34–H35

### Declared endpoint

- free · `[O-]C(=O)c1ccc(cc1)C(=O)[O-]`
- cleaved · `[C:1](=[O])-[O:2]`

## Computation

no new calculation

## First answer

## What ran

Starting window: `[*:1]O(1)–CH2(2)–CH2(3)–O(4)–C(5)(=O6)–C6H4–C(13)(=O14)–[*:2]`, plus [OH⁻] (O15–H16), in water as medium.

| # | Step | Atoms changed |
|---|------|---------------|
| 1 | OH⁻ addition at ester C5 (closed-shell 3-centre relay) | O15–C5 0→1, C5–O6 2→1; charge −1 → O6 |
| 2 | Tetrahedral-intermediate collapse, 6-centre water relay | O15–C5 1→2, **C5–O4 broken**, O4–H32 formed, O31–H32 broken, O31–H16 formed, O15–H16 broken |
| 3 | Second OH⁻ (O34–H35) addition at ester C13 | O34–C13 0→1, C13–O14 2→1; charge −1 → O14 |
| 4 | Collapse, 6-centre water relay | O34–C13 1→2, **C13–O22 broken**, O22–H33 formed, O31–H33 broken, O31–H35 formed, O34–H35 broken |

One expansion (s2 → next repeat unit, giving O22), two supply additions (relay water O31; second OH⁻ O34–H35), 4 committed steps, 0 withdrawals, 0 rejected checks.

## Mechanism in words

Base-catalysed acyl substitution, twice over, at the two ester bonds that tie the terephthalate unit into the chain.

1. **Addition.** Hydroxide O15 attacks carbonyl C5; the π bond opens onto O6, giving the tetrahedral alkoxide. This is the only barrier-crossing step whose character is fixed by the rule used (open 3-centre TS, no ring).
2. **Elimination with relayed proton transfer.** Rather than expelling an unsupported alkoxide and then transferring a proton four-centre, a water (O31) shuttles: it hands H32 to leaving O4 while taking H16 from O15 as O15 re-forms the C=O. Net: carboxylate formed, glycol arm released as an alcohol, relay water regenerated. This is the analogue of the water-relay breakdown in H1; the engine verifies the six-membered perimeter [O15–H16–O31–H32–O4–C5] and all six bond changes.
3. **Second addition** of a fresh hydroxide at C13 (the ester to the neighbouring repeat unit).
4. **Second relayed collapse**, breaking C13–O22 and giving the second carboxylate.

Bookkeeping consequence worth noting: in each cycle the *incoming* hydroxide oxygen becomes the C=O oxygen (O15 at C5, O34 at C13) and the *original* carbonyl oxygen becomes the carboxylate O⁻ (O6, O14) — chemically just oxygen exchange, isotopically invisible in normal work.

## Endpoint check (`confirm_path`, confirmed)

- `free` matched: `O=C([O-])c1ccc(C(=O)[O-])cc1`, count 0 → 1, built from atoms 5,6,7–12,13,14,15,34 — i.e. the central terephthalate of the window is now a separate molecule (mol_10). Net release ✓.
- `cleaved` matched: bond 4–5 gone at step 2 and feeding that product (C5 is a product atom); the second cleavage 13–22 at step 4 is not even required by the quote but runs through the same product atoms.
- Chain retention: the glycol arm 1–2–3–4(H32) survives as a hydroxyethyl ester end on the upstream chain (mol_6), and the downstream unit survives as HO–CH2CH2–O–C(=O)–C6H4–C(=O)– (mol_12, open site at C27); relay water regenerated (mol_11). No radicals, no net charge change in either 6-centre step.

## What is not established

- No DFT was run, so no barrier is claimed for either 6-centre step or for the two additions; the choice of relay over a direct four-centre proton transfer during collapse rests on the H1 analogy, not on a number computed here.
- The stoichiometry shown consumes one OH⁻ per ester (ester + OH⁻ → carboxylate + alcohol); the leaving alkoxide was protonated by the relay water using the attacking hydroxide's own proton, so no hydroxide is regenerated in these edits. With real excess base the alkoxide could equally be protonated by solvent water to return OH⁻.
- The window is one repeat unit plus one expanded neighbour; further chain-wise statistics, cross-chain contact, and ion-pairing with Na⁺/K⁺ are outside what the engine verified.
