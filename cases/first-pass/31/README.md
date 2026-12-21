# Case 31

[All questions](../README.md) · [Operation record](record.json)

**reported** · declared target matched · 9 requests

## Original question

Consider poly(butylene adipate-co-terephthalate) (PBAT) undergoing hydrolysis in alkaline aqueous solution. Propose a plausible sequence of elementary reactions that cleaves one backbone ester linkage.

## Starting pool

Submitted SMILES · `[*:1]OCCCCOC(=O)CCCCC(=O)[*:2].[OH-]`

Mapped structures in the initial material pool

`*[O:1][CH2:2][CH2:3][CH2:4][CH2:5][O:6][C:7](=[O:8])[CH2:9][CH2:10][CH2:11][CH2:12][C:13](*)=[O:14]`

`[O-:15][H:16]`

### Modelling assumptions

The request does not name products, so I treat one representative adipate–butanediol backbone ester in PBAT as the target.

Alkaline aqueous solution is modeled by explicit hydroxide and bulk water; sodium counterion is a spectator and omitted.

The PBAT chain is represented by one regular repeat period with open continuation sites, and no light or oxygen is specified.

## Retained pathway

![Retained steps](path.svg)

Each row shows the participating species. The engine checked these edits against the material pool. It did not establish kinetics, chemical preference or agreement with the original question.

1. **Closed-shell 3-centre relay** · C7–O8 2→1 · Form C7–O15 · O8 charge 0→-1 · O15 charge -1→0

2. **Closed-shell 3-centre relay** · Break O6–C7 · C7–O8 1→2 · O6 charge 0→-1 · O8 charge -1→0

3. **Closed-shell 3-centre relay** · Form O6–H16 · Break O15–H16 · O6 charge -1→0 · O15 charge 0→-1

### Declared endpoint

- cleaved · `[C:1](=[O:2])[O:3]`

## Computation

no new calculation

## First answer

**Confirmed pathway (3 elementary steps, n = 4)**

The recorded target — breaking the backbone ester C7(=O8)–O6 of the adipate–butanediol repeat — is confirmed by the engine (`confirm_path`: cleared bonded pair [6,7] between atoms 6 and 7). All three steps are `primitive.polar_3center_relay`; net result is the classical base-promoted (saponification) cleavage: ester + OH⁻ → carboxylate + alcohol.

**Step 1 — Hydroxide attack on the adipate carbonyl (atoms O15, C7, O8)**
- Formed O15–C7 (0→1); C7–O8 fell from double to single (2→1).
- O15: charge −1 → 0; O8: charge 0 → −1.
- No hypercoordination (O15 1/2/2, C7 3/4/4); unpaired electrons 0 throughout; total charge kept at −1. The hydroxide oxygen keeps its hydrogen (atom 16), giving the monoanionic tetrahedral intermediate C7(OH)(O15H16)(O6)(C9) with O8⁻.

**Step 2 — Collapse of the tetrahedral intermediate, C–O cleavage (atoms O8, C7, O6)**
- Reform C7=O8 pi bond (1→2); break C7–O6 (1→0).
- O8: −1 → 0; O6: 0 → −1.
- This is the actual bond-breaking event: the window splits into a butanediol-side fragment (atoms 1–6) bearing alkoxide O6⁻, and an adipate-side fragment (atoms 7–15,16) bearing the neutral carboxylic acid C7(=O8)–O15H16.

**Step 3 — Proton transfer from the carboxylic acid to the alkoxide (atoms O6, H16, O15)**
- Form O6–H16 (0→1); break O15–H16 (1→0).
- O6: −1 → 0; O15: 0 → −1.
- Acceptor O6⁻ and donor O15–H16 are the actual pool species generated in step 2. The transfer is strongly downhill (carboxylic acid pKa ≈ 4–5 vs alcohol ≈ 16–18), so the final pool is the neutral alcohol-terminated fragment (O6–H16) plus the carboxylate-terminated fragment C7(=O8)–O15⁻, with all atom, hydrogen and charge balances preserved (C10H17O5 before and after each step).

**Net change and bookkeeping**
- Net: chain–C(=O)–O–chain + OH⁻ → chain–C(=O)O⁻ + HO–chain. The hydroxide oxygen (15) becomes the carboxylate oxygen; its hydrogen (16) ends up on the former ester oxygen (6). The carboxylate motif matches the endpoint `[C:1](=[O:2])[O:3]`, and marked pair (1,3) = C7–O6 has no bond at all.
- Operations: 3 accepted steps, 0 expansions, 0 supplements, 0 withdrawals, 0 rejected checks.

**What the engine did not test (uncertain principles)**
- No barrier was computed; the engine verified connectivity, electron bookkeeping, charge and endpoint only. I did not run local DFT, so relative rates of the direct 3‑centre proton transfer versus an explicit water-relay transfer (the kind of comparison in cue H1 for alkaline methyl acetate) remain untested here. In bulk water both ends are solvated and the ions are stabilized, so the direct transfer used is a defensible elementary step; a water bridge would have introduced an H₃O⁺-type intermediate that is thermodynamically uphill in alkaline solution.
- The pool contains only one representative repeat window; PBAT's terephthalate ester and the junctions beyond the open sites s1/s2 were not sampled, and no regioselectivity among backbone esters is claimed — any backbone ester should follow the same three-step motif.
