# Case 43

[All questions](../README.md) · [Operation record](record.json)

**reported** · declared target matched · 17 requests

## Original question

1,4-Polybutadiene, repeating unit –CH2–CH=CH–CH2–, is in contact with a trace of acetic acid, in the dark, under anaerobic conditions. Propose a plausible elementary pathway in which acetic acid catalyzes chain scission of the polybutadiene backbone.

## Starting pool

Submitted SMILES · `[*:1]CC=CC[*:2].CC(=O)O`

Mapped structures in the initial material pool

`*[CH2:1][CH:2]=[CH:3][CH2:4]*`

`[CH3:5][C:6](=[O:7])[O:8][H:9]`

### Modelling assumptions

The drawn one-repeat window is representative of the regular linear 1,4-polybutadiene chain; its double-bond geometry is left unspecified.

Trace acetic acid is treated as a regenerated catalyst rather than a stoichiometric reagent.

Anaerobic and dark conditions mean no O2 and zero photons are supplied; no bulk solvent is specified.

## Retained pathway

![Retained steps](path.svg)

Each row shows the participating species. The engine checked these edits against the material pool. It did not establish kinetics, chemical preference or agreement with the original question.

1. **Closed-shell 3-centre relay** · C2–C3 2→1 · Form C2–H9 · Break O8–H9 · C3 charge 0→1 · O8 charge 0→-1

2. **Heterolysis ↔ coordination** · Break C1–C2 · C2–C3 1→2 · C1 charge 0→1 · C3 charge 1→0

3. **Closed-shell 3-centre relay** · C1–C13 1→2 · Form O8–H18 · C1 charge 1→0 · O8 charge -1→0 · C13 implicit H 2→1

### Declared endpoint

- cleaved · `[C&H2:1]-[C&H1:2]=[C&H1:3]-[C&H2:4]`
- present · `CC(=O)O`

## Computation

no new calculation

## First answer

The numbered-pool pathway was structurally confirmed, but it is a **formal acid-catalysed carbocation route**, not a kinetically validated one.

### Confirmed pathway
Using the expanded 1,4-polybutadiene window, the feasible three-step sequence is:

1. **Proton transfer and carbocation formation**
   - Acetic acid transfers H9 from O8 to alkene C2.
   - The C2=C3 π bond becomes a C2–C3 single bond.
   - O8 becomes acetate and the positive charge is placed on C3.
   - Net change: `C2–C3 2→1; C2–H9 formed; O8–H9 broken; C3 +1; O8 −1`.

2. **Backbone β-scission**
   - The original repeat bond **C1–C2** is broken.
   - The C2–C3 double bond is restored, neutralising C2 and C3.
   - C1 is left as a primary carbocation.
   - This is the verified chain-scission event: `C1–C2 1→0; C2–C3 1→2; C1 +1; C3 0`.
   - The endpoint checker confirmed cleavage of the marked repeat motif at bond **1–2**.

3. **Deprotonation and catalyst regeneration**
   - Acetate abstracts an allylic hydrogen from C13.
   - The resulting electron pair forms **C1=C13**, neutralising C1.
   - Acetic acid is regenerated with the transferred hydrogen on O8.
   - Net change: `C1–C13 1→2; O8–H18 formed; C13 loses H; C1 0; O8 0`.

The net result is scission of a repeat-unit backbone bond into two shorter fragments: one retains the C2=C3 alkene, and the other has a newly formed conjugated alkene terminus involving C1=C13 and C10=C11. Acetic acid is present again after the cycle.

### Verification and operation record
- `confirm_path` succeeded for `path_id 4a1338ef0f71`.
- Confirmed: **cleaved repeat motif at C1–C2** and **acetic acid present**.
- Operations: **3 accepted steps, 2 chain expansions, 1 withdrawal, 0 supply additions, 0 failed step checks**.
- I first explored scission at the inter-repeat C4–C17 bond. The endpoint check rejected that path because it did not cleave the declared repeat motif; I then voluntarily withdrew those two steps and rebuilt the route. The earlier rejection was an endpoint mismatch, not evidence that acid-promoted scission is impossible.

### Important limitations
The engine verified atom connectivity, electron bookkeeping and the declared target only. It did **not** establish a barrier or prove kinetic competence. The main chemical weakness is that acetic acid is a weak acid and protonating a neutral alkene in a low-polarity polymer to give a separated carbocation/acetate pair is strongly uphill; the scission also passes through a primary-carbocation description. Ion pairing or a more polar local environment could change that picture, but no medium or barrier calculation was supplied. Dark, anaerobic conditions exclude O2/radical-chain and photochemical routes in this construction, but do not themselves make this carbocation route fast. No DFT or experimental barrier evidence was obtained.
