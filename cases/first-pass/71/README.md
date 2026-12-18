# Case 71

[All questions](../README.md) · [Operation record](record.json)

**reported** · declared target matched · 5 requests

## Original question

Consider a polybutadiene chain reacting with singlet molecular oxygen (¹O₂). Singlet oxygen is in unlimited supply. Propose a plausible elementary pathway that forms an allylic hydroperoxide on the chain.

## Starting pool

Submitted SMILES · `[*:1]CC=CC[*:2].O=O`

Mapped structures in the initial material pool

`*[CH2:1][CH:2]=[CH:3][CH2:4]*`

`[O:5]=[O:6]` · a1Delta_g

### Modelling assumptions

The polybutadiene is interpreted as a regular 1,4-linked polybutadiene chain; a 1,2-vinyl microstructure would give a different ene site.

The chain double-bond geometry is unspecified and is not required by the requested outcome.

The unlimited singlet-oxygen supply is represented as neutral molecular O2 in its a1Delta_g state.

## Retained pathway

![Retained steps](path.svg)

Each row shows the participating species. The engine checked these edits against the material pool. It did not establish kinetics, chemical preference or agreement with the original question.

1. **6-centre cyclic concerted** · C2–C3 2→1 · Form C2–O6 · C3–C4 1→2 · O5–O6 2→1 · Form O5–H7 · C4 implicit H 2→1 · O5–O6 a1Delta_g→∅

### Declared endpoint

- chain · `[#6;H1](-[#8;H0]-[#8;H1])-[#6;H1]=[#6;H1]`

## Computation

no new calculation

## First answer

## Pathway: a concerted 6‑centre ene reaction of ¹O₂ with the chain alkene

**Verified step (accepted step 1, `primitive.cyclic_6center`)**

The pool held one 1,4‑polybutadiene segment, `[*:1]CC=CC[*:2]` (atoms C1–C2=C3–C4, open at C1 and C4) plus one molecule of O=O recorded as **a1Delta_g** singlet oxygen (O5, O6). The single proof step took the six ring atoms in the order

**C4 (v1) – C2? no: v1 = O6, v2 = C2, v3 = C3, v4 = C4, v5 = H@4, v6 = O5**

and executed the alternating ±1 pattern of a cyclic 6‑centre concerted (ene) step:

- C2–O6: 0 → 1 (new C–O σ bond, the hydroperoxide O attaches to the alkene carbon)
- C2–C3: 2 → 1 (the original π bond is consumed)
- C3–C4: 1 → 2 (a new π bond forms between the two allylic carbons)
- C4–H7: 1 → 0 and O5–H7: 0 → 1 (the allylic hydrogen is transferred to the distal peroxide oxygen)
- O5–O6: 2 → 1 (the ¹O₂ doubly bonded unit becomes the single O–O bond of a hydroperoxide)

Bookkeeping returned by the engine: broken 1 σ + 2 π, formed 2 σ + 1 π; 0 → 0 unpaired electrons; |formal charge| sum 0 → 0; two molecules → one (O₂ is incorporated into the chain); element counts C4H6O2 preserved. The ¹O₂ a1Delta_g term is consumed in the step (the singlet is the dienophile/ene partner, and the product is a closed‑shell peroxide), so no separate energy‑transfer or radical step was needed. The engine reports no hypercoordination and a monocyclic 6‑centre TS.

**Resulting product (pool, mol_3)**

C1–C2(H)(O6–O5–H7)–C3(H)=C4(H), i.e. the double bond has shifted one position along the chain and the hydroperoxide sits on the allylic carbon C2: `[*:1]C(CC=C[*:2])OOH` written along the chain as –CH(OOH)–CH=CH–. The endpoint check confirmed the required motif `[#6;H1](-[#8;H0]-[#8;H1])-[#6;H1]=[#6;H1]` against atoms [2, 3, 4, 5, 6] — the CH bearing the O–O–H (terminal O with no H, distal O with one H) is attached to the CH=CH unit. No chain bonds were cut; both open sites s1 (C1) and s2 (C4) survive, so the polymer backbone stays intact and the modification is a pendant allylic hydroperoxide.

**Chemical comment and what was not checked**

- This is the textbook singlet‑oxygen *ene* reaction: ¹O₂ is the enophile (its LUMO is low‑lying), the alkene is the ene, and the allylic H is delivered intramolecularly inside one six‑membered, closed‑shell, charge‑free transition state — so no biradical, ion pair, solvent relay or added acid/base is required. That contrasts with ground‑state (triplet) ³O₂, which does not undergo a concerted ene reaction and instead needs radical initiation; here the singlet term (a1Delta_g) was the reacting species.
- Per the engine's own statement, the check verifies bonds, electron bookkeeping and the target motif only. It does **not** establish a barrier, a rate, or whether a stepwise biradical/perepoxide route might compete on the singlet surface (a perepoxide is a known alternative description of the same adduct); no energy calculation was run, so no comparison of routes is claimed.
- Unspecified and left open: chain double‑bond geometry (cis/trans), the 1,4 vs 1,2 microstructure (a 1,2‑vinyl branch would offer a different, more substituted ene site and a different allylic H), and whether the hydroperoxide is later reduced or decomposes. These were recorded as assumptions only.
- No steps were rejected or withdrawn; the single accepted step and the endpoint check both succeeded on the first attempt.
