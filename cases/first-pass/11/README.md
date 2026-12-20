# Case 11

[All questions](../README.md) · [Operation record](record.json)

**reported** · declared target matched · 6 requests

## Original question

Poly(ethylene terephthalate) is heated in the dark without oxygen. Propose a plausible elementary pathway by which a backbone ester linkage is cleaved, giving a vinyl ester chain end and a carboxylic acid chain end.

## Starting pool

Submitted SMILES · `[*]OCCOC(=O)c1ccc(cc1)C(=O)[*]`

Mapped structures in the initial material pool

`*[O:1][CH2:2][CH2:3][O:4][C:5](=[O:6])[c:7]1[cH:8][cH:9][c:10]([C:13](*)=[O:14])[cH:11][cH:12]1`

### Modelling assumptions

The sample is represented as an ideal regular linear PET chain; end groups and any copolymerized or branching defects are omitted.

Heating is purely thermal in the dark; no oxygen, water, catalyst, or other additive is introduced except the PET repeat itself.

The open sites are the regular ester junctions between successive PET periods.

## Retained pathway

![Retained steps](path.svg)

Each row shows the participating species. The engine checked these edits against the material pool. It did not establish kinetics, chemical preference or agreement with the original question.

1. **6-centre cyclic concerted** · C2–C3 1→2 · Break C3–O4 · O4–C5 1→2 · C5–O6 2→1 · Form O6–H15 · C2 implicit H 2→1

### Declared endpoint

- cleaved · `[CH2:1][O:2][CX3](=O)c`
- chain · `[C&H2]=[C&H1]-O-[C&X3](=O)-c`
- chain · `[O&H1]-[C&X3](=O)-c`

## Computation

no new calculation

## First answer

## Proposed elementary pathway — thermal syn-elimination (retro-ene) of a backbone ester

The engine verified one elementary step and confirmed the recorded endpoint (path confirmed, 1 step, 0 expansions, 0 supplies, 0 withdrawals, 0 rejected check attempts).

**The step (cyclic 6-centre, closed-shell, dark):**
- Breaking: the alkoxy C–O bond of the ester, C3–O4 (1→0), and a β-C–H bond on the ethylene carbon C2 (H15 transferred, 1→0).
- Forming: O6–H15 (0→1) and the vinyl double bond C2=C3 (1→2).
- Within the six-membered ring, the acyl unit's bond orders shift: C5–O4 goes 1→2 while C5–O6 goes 2→1. This is simply the delocalisation of the carboxylic acid: the hydrogen arrives at the *carbonyl* oxygen, and the C–O that was the ester single bond becomes the new C=O. Net result is the same acid after resonance.

Atoms in the TS ring, in order (H@C2 – O6 – C5 – O4 – C3 – C2):
v1 = H on C2, v2 = O6 (carbonyl O), v3 = C5 (carbonyl C), v4 = O4 (ester alkoxy O), v5 = C3 (α-CH₂), v6 = C2 (β-CH₂).

**Product identities (verified by atom trace, not just formula):**
- Vinyl ester end: O1–C2H=C3H₂, which is the original ester alkoxy O1 of the neighbouring terephthalate unit now attached to the enol carbon — i.e. Ar–C(=O)–O–CH=CH₂, still open at site s1 toward the rest of the chain.
- Carboxylic acid end: O4=C5(–O6H)–Ar, i.e. Ar–C(=O)–OH, carrying atom 15 (H) on the hydroxyl oxygen and still open at s1 on the other side.
- Bond broken: C3–O4 (the backbone C–O of the ester), confirmed by the cleavage check.
- Element and charge balance: C₁₀H₈O₄ before and after, no radicals (0 unpaired throughout), neutral, one molecule → two.

**Conditions consistency:** purely thermal, no photons used (dark, max_photons 0), no oxygen, no water or acid/base relay brought in — the six-centre geometry itself delivers the proton intramolecularly, so no external proton donor/acceptor is needed.

**What the engine did *not* establish:**
- No barrier was calculated. The geometric check only reported C2···O6 ≈ 3.1 Å (min 3.07, median 3.21 Å) from MMFF94s/ETKDG screening, which is consistent with a six-membered arrangement but is not an energy.
- The check of a concerted, closed-shell path does not exclude untested alternatives (e.g. homolytic O–O/O–C alternatives or ionic routes); the engine verifies bonds, electron bookkeeping and the declared arithmetic, not kinetics or surface crossings.
- Real PET pyrolysis in the dark is typically dominated by other pathways (random chain scission, formation of anhydride/ketene ends, acetaldehyde); this is a *plausible* elementary elimination that accounts for vinyl ester plus acid ends, offered as one candidate, not as the exclusive or dominant route.
