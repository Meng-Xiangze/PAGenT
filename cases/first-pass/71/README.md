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

The unspecified polybutadiene is treated as a regular linear 1,4-polybutadiene chain with repeat -CH2-CH=CH-CH2-.

The quoted 1O2 supply is treated as unlimited, so another O=O molecule may be used in the elementary step.

No catalyst, solvent, or illumination condition was specified; the elementary pathway is proposed without adding such conditions.

## Retained pathway

![Retained steps](path.svg)

Each row shows the participating species. The engine checked these edits against the material pool. It did not establish kinetics, chemical preference or agreement with the original question.

1. **6-centre cyclic concerted** · C1–C2 1→2 · C2–C3 2→1 · Form C3–O5 · O5–O6 2→1 · Form O6–H7 · C1 implicit H 2→1 · O5–O6 a1Delta_g→∅

### Declared endpoint

- chain · `[C&H2]-[C&H1](-[C&H1]=[C&H1])-[O&H0]-[O&H1]`

## Computation

no new calculation

## First answer

## Proposed elementary pathway — concerted singlet-oxygen ene (Schenck) reaction

**One elementary step is enough.** The pathway was verified with a 6-center cyclic concerted ene TS, which is the standard profile for ¹O₂ (a¹Δ_g) acting as an eneophile on an alkene bearing an allylic C–H.

### Atom-level changes (numbered pool)

Starting 1,4-polybutadiene window: C1H₂–C2H=C3H–C4H₂, with O5=O6 as singlet oxygen (a¹Δ_g, closed shell). The reacting six-membered ring in the TS is:

**C1–C2–C3–O5–O6–H(hydrogen on C1)**

Within that single step:

- **C1–H breaks** (one allylic H, tracked as H@1, becomes O6–H).
- **C3–O5 forms** — the oxygen attacks the far end of the C2=C3 π bond.
- **O5=O6 (order 2) becomes O5–O6 (order 1)** — the ¹O₂ double bond is reduced to the peroxide O–O single bond.
- **C1–C2 becomes a double bond** (1→2) while **C2–C3 drops to single** (2→1): the allylic double bond has migrated.
- **O6–H forms**, giving the hydroperoxide O–O–H.

### Product (confirmed)

C1H=C2H–C3H(OOH)–C4H₂, i.e. an allylic hydroperoxide on the chain:

`C4H2–C3H(–C2H=C1H)–O5–O6H7`

This matches the requested endpoint motif `[C&H2]-[C&H1](-[C&H1]=[C&H1])-[O&H0]-[O&H1]` (matched atoms 1–6), confirmed at **step 1**, with the 6-center ene recognized as monocyclic and no rings formed or opened.

### Bookkeeping checked by the engine

- **Atoms:** C₄H₆O₂ before → C₄H₆O₂ after; all atoms conserved, 2 molecules → 1.
- **Electrons/charge:** 0 unpaired electrons → 0; sum |formal charge| 0 → 0; no radicals or ions generated.
- **Bonds:** broken 1σ + 2π; formed 2σ + 1π — exactly the ene pattern.
- **No hypercoordination** at any atom along the TS.

### Operations summary

- **Steps:** 1 accepted elementary step (no withdrawals, no rejected step checks).
- **Expansions/supplies:** 0 — the written repeat window already contained the allylic C–H and the C=C, and the unlimited ¹O₂ supply was used directly.
- **Path:** `b2fa0779258c`, `confirmed: true`, `endpoint_verified: true`.

### Qualifications

- The engine verifies bond changes, electron bookkeeping, and the declared structural target; it does **not** prove the barrier or rule out alternative routes. I did not run a local DFT calculation for this step.
- The singlet-oxygen electronic state (a¹Δ_g) was an explicit input condition; this pathway assumes the excited ¹O₂ is the species entering the reaction, not ground-state ³O₂ (which would be a radical chain instead).
- No catalyst, solvent, or illumination conditions were specified, and none were added.
- Polybutadiene microstructure is treated as the ideal regular 1,4-repeat; in a real polymer, 1,2-vinyl side groups would offer competing sites.
