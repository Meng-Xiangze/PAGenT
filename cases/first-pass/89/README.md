# Case 89

[All questions](../README.md) · [Operation record](record.json)

**reported** · path only · 7 requests

## Original question

Polyethylene is present with 2-hydroxybenzophenone in unlimited supply, under UV light, under nitrogen, without oxygen. Propose a plausible elementary pathway in which 2-hydroxybenzophenone absorbs one photon and returns to the ground state, with no chemical change to the molecule itself and no chemical change to the polyethylene chain.

## Starting pool

Submitted SMILES · `[*:1]CC[*:2].Oc1ccccc1C(=O)c1ccccc1.N#N`

Mapped structures in the initial material pool

`*[CH2:1][CH2:2]*`

`[O:3]([c:4]1[cH:5][cH:6][cH:7][cH:8][c:9]1[C:10](=[O:11])[c:12]1[cH:13][cH:14][cH:15][cH:16][cH:17]1)[H:20]`

`[N:18]#[N:19]`

### Modelling assumptions

Polyethylene is treated as a regular linear saturated chain, represented by its C2H4 repeat with open continuations.

Nitrogen is modeled as one N2 molecule in the local environment.

No oxygen is included because the stated atmosphere is nitrogen and oxygen is explicitly excluded.

The photon is treated as absorbed by 2-hydroxybenzophenone; no solvent or medium is specified.

## Retained pathway

![Retained steps](path.svg)

Each row shows the participating species. The engine checked these edits against the material pool. It did not establish kinetics, chemical preference or agreement with the original question.

1. **Closed-shell 3-centre relay** · O3–C4 1→2 · Break O3–H20 · C4–C5 2→1 · C5–C6 1→2 · C6–C7 2→1 · C7–C8 1→2 · C8–C9 2→1 · C9–C10 1→2 · C10–O11 2→1 · Form O11–H20

2. **Closed-shell 3-centre relay** · O3–C4 2→1 · Form O3–H20 · C4–C5 1→2 · C5–C6 2→1 · C6–C7 1→2 · C7–C8 2→1 · C8–C9 1→2 · C9–C10 2→1 · C10–O11 1→2 · Break O11–H20

## Computation

no new calculation

## First answer

A plausible photostabilization pathway is **reversible excited-state intramolecular proton transfer (ESIPT) followed by thermal return**, which converts the absorbed UV photon into heat without net change to either 2-hydroxybenzophenone or polyethylene.

### Structural pathway verified in the pool

2-Hydroxybenzophenone has the phenolic O3–H20 hydrogen-bonded toward the carbonyl oxygen O11 (O3···O11 ≈ 2.6 Å in the sampled geometry).

1. **Photon absorption and ESIPT** — one photon is counted at 2-hydroxybenzophenone.\
   H20 transfers from phenolic O3 to carbonyl O11, coupled with π-bond reorganization:
   - O11–H20 forms; O3–H20 breaks.
   - O3–C4 becomes double; the ring and C9–C10/C10–O11 bond orders shift accordingly.
   - This gives a transient neutral keto tautomer: O3=C4, C9=C10, and C10–O11 single, with no radicals or formal charges.

2. **Thermal back-proton transfer** — the reverse elementary step occurs:
   - H20 returns from O11 to O3.
   - The original aromatic/carbonyl π pattern is restored: O3–C4 single, C10=O11 double, and the ring double bonds restored.
   - The final 2-hydroxybenzophenone has the same connectivity, bond orders, hydrogen count and charge as initially.

Polyethylene atoms 1–2 and N₂ atoms 18–19 were never edited. The final pool again contains unchanged linear polyethylene, unchanged N₂, and restored 2-hydroxybenzophenone, with no O₂ or radicals.

### What the engine recorded

- Accepted elementary steps: **2**
- Photon cap/recorded: **1/1**
- Expansions: 0; supplies added: 0; withdrawals: 0; rejected step checks: 0
- The path was confirmed on a **path-only** basis; no separate endpoint target was recorded.
- Both accepted steps were closed-shell, neutral overall, with zero net change in unpaired electrons or formal charge.

### Qualifications

The engine checked the atom and bond bookkeeping and that the starting structure is regenerated. It did **not** verify the excited-state electronic evolution, the absorption cross-section, the ESIPT barrier, the rate of internal conversion, or whether a competing fluorescence/intersystem-crossing route dominates. `absorption_verified` and `electronic_evolution_verified` were both false. Thus this is a structurally consistent ESIPT/photostability pathway, not a calculated kinetic proof. A pure internal-conversion route without a transient tautomer would involve no bond edits and is not distinguishable by this structural path engine.
