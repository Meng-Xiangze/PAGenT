# Case 11

[All questions](../README.md) · [Operation record](record.json)

**reported** · declared target matched · 5 requests

## Original question

Poly(ethylene terephthalate) is heated in the dark without oxygen. Propose a plausible elementary pathway by which a backbone ester linkage is cleaved, giving a vinyl ester chain end and a carboxylic acid chain end.

## Starting pool

Submitted SMILES · `[*:1]OCCOC(=O)c1ccc(cc1)C(=O)OCCOC(=O)c1ccc(cc1)C(=O)[*:2]`

Mapped structures in the initial material pool

`*[O:1][CH2:2][CH2:3][O:4][C:5](=[O:6])[c:7]1[cH:8][cH:9][c:10]([C:13](=[O:14])[O:15][CH2:16][CH2:17][O:18][C:19](=[O:20])[c:21]2[cH:22][cH:23][c:24]([C:27](*)=[O:28])[cH:25][cH:26]2)[cH:11][cH:12]1`

### Modelling assumptions

PET is treated as a regular linear chain with the written terephthalate–ethylene glycol repeat.

No catalyst, solvent, or oxygen is present; the temperature is unspecified.

The cleavage is considered at one internal terephthalate–ethylene glycol ester linkage within the displayed window.

The elementary step is proposed as a concerted six-membered β-H transfer characteristic of thermal ester pyrolysis.

## Retained pathway

![Retained steps](path.svg)

Each row shows the participating species. The engine checked these edits against the material pool. It did not establish kinetics, chemical preference or agreement with the original question.

1. **6-centre cyclic concerted** · C2–C3 1→2 · Break C3–O4 · O4–C5 1→2 · C5–O6 2→1 · Form O6–H29 · C2 implicit H 2→1

### Declared endpoint

- cleaved · `[C:1](=[O:2])[O:3][CH2:4]`
- chain · `[CH2:1]=[CH:2][O:3][C:4](=[O:5])[c:6]`
- chain · `[c:1][C:2](=[O:3])[OH:4]`

## Computation

no new calculation

## First answer

## Proposed elementary pathway

The pathway is the classical **concerted six-membered β-hydrogen transfer of thermal ester pyrolysis**, applied to one internal terephthalate–ethylene glycol ester linkage of PET.

**Starting segment (numbered in the pool):**

O1–C2H₂–C3H₂–O4–C5(=O6)–Ar

where C2 is the β-carbon relative to the ester oxygen O4, and C5=O6 is the terephthalate carbonyl. The starting pool was a neutral, closed-shell chain (20 C, 16 H, 8 O; O₂ absent, light dark, 0 photons recorded).

**The single verified step** was checked as `primitive.cyclic_6center` with ring order

H@C2 · O6 · C5 · O4 · C3 · C2

and then committed (`none_needed` for electron rearrangement, because the six deltas already give a closed-shell neutral Lewis structure). The engine's recorded atom changes are:

| Change | Verified event |
|---|---|
| C2–C3 | 1 → 2 (new C=C) |
| C2–H | 1 → 0 (β-H removed) |
| C3–O4 | 1 → 0 (backbone ester C–O broken) |
| O4–C5 | 1 → 2 (ester C–O becomes C=O) |
| C5–O6 | 2 → 1 (carbonyl O becomes OH oxygen) |
| O6–H | 0 → 1 (new O–H) |

In electron-flow terms: the β C–H bond pair forms the new C=C; the alkoxy C3–O4 σ bond pair is pushed into the ester C–O bond to make C=O; the original carbonyl π pair picks up the transferred hydrogen. The two oxygens effectively exchange roles, which is why the product acid is C5(=O4)–O6H and not the alternative tautomer.

**Products after step 1 (n = 2, one molecule → two molecules, all atoms and charges conserved, 0 unpaired electrons):**

- mol_2, atoms 1–3: O1–CH=CH₂ — the **vinyl ester chain end** (the O1 still carries the open site s1 to the preceding terephthalate unit, i.e. –C(=O)–O–CH=CH₂).
- mol_3, atoms 4–28 plus transferred H29: Ar–C5(=O4)–O6H — the **carboxylic acid chain end**, with O4 as the carbonyl and O6H as the hydroxyl.

**Endpoint check (`path_id 92a9a9f89013`, confirmed = true):**

- Cleaved bond [3, 4] matches the required ester cleavage pattern `[C:1](=[O:2])[O:3][CH2:4]` — the backbone linkage is genuinely severed (two fragments formed).
- `[CH2:1]=[CH:2][O:3][C:4](=[O:5])[c:6]` matched across the vinyl-ester chain end.
- `[c:1][C:2](=[O:3])[OH:4]` matched the carboxylic acid end.
- Operations: exactly **1 elementary step, 0 expansions, 0 supplies, 0 withdrawals, 0 rejected step checks**.

**What this does and does not establish**

- The step is bond/electron-bookkeeping verified and is the standard pericyclic route for ester → alkene + acid under hot, dark, oxygen-free conditions; no radical or ionic intermediates are needed, and O₂ is correctly excluded from this mechanism.
- The engine did **not** compute a barrier or rank this against alternative routes (e.g. homolysis of the O–C bond or a radical-chain process). The plausibility argument is mechanistic precedent, not a calculated energy. In a crystalline PET environment, chain packing and segment mobility could matter, and the actual pyrolysis temperature is unspecified.
- Spin/electronic-excited-state factors are not relevant here since the accepted path is a closed-shell singlet throughout; the record verifies connectivity, charge and radical bookkeeping only.
