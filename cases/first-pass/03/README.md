# Case 03

[All questions](../README.md) · [Operation record](record.json)

**reported** · declared target matched · 5 requests

## Original question

Consider poly(vinyl chloride) (PVC) heated in the dark without oxygen. Propose a plausible elementary pathway that releases hydrogen chloride (HCl) and leaves a C=C bond on the polymer backbone.

## Starting pool

Submitted SMILES · `*[CH2:1][CH:2]([Cl:3])*`

Mapped structures in the initial material pool

`*[CH2:1][CH:2](*)[Cl:3]`

### Modelling assumptions

The polymer is a regular linear high-molar-mass PVC chain with the repeating unit -CH2-CHCl- and unspecified chain ends.

No water, solvent, initiator, additive, or catalyst is present beyond the stated dark, oxygen-free heating.

The elimination is local within the chain and no tacticity or exact degree of polymerization is specified.

## Retained pathway

![Retained steps](path.svg)

Each row shows the participating species. The engine checked these edits against the material pool. It did not establish kinetics, chemical preference or agreement with the original question.

1. **4-centre cyclic concerted** · C1–C2 1→2 · Break C2–Cl3 · Form Cl3–H4 · C1 implicit H 2→1

### Declared endpoint

- cleaved · `[C:1][Cl:2]`
- cleaved · `[C:1][H:2]`
- chain · `[C&H1]=[C&H1]`
- free · `[H]Cl`

## Computation

no new calculation

## First answer

**Proposed elementary pathway (verified, step 1 of 1)**

One elementary step: a concerted four‑centre (*cyclic*) elimination inside a single repeat unit of the PVC chain.

| Change | Atom numbers |
|---|---|
| C1–C2 single → double bond | 1–2: order 1 → 2 |
| C2–Cl bond broken | 2–3: order 1 → 0 |
| C1–H bond broken | 1–H4: order 1 → 0 |
| Cl3–H4 bond formed | 3–4: order 0 → 1 |

- The abstracted hydrogen is the *one* hydrogen on the CH₂ carbon C1 (implicit H count 2 → 1); C2 keeps its own hydrogen (1 → 1). The product repeat unit is –CH=CH– (mol_2, C1=C2, one H on each carbon), and the released HCl is molecule mol_3 (Cl3–H4).
- The TS is a monocyclic 4‑centre ring [C1–H···Cl–C2]; two σ bonds break (C–H, C–Cl), one σ (H–Cl) and one π (C=C) form. Lewis bookkeeping is clean: 0 unpaired electrons before and after, all formal charges 0, elements conserved (C₂H₃Cl in → C₂H₂ on the chain + HCl, the H being the removed one).
- Geometry check: in the reactant the transferring H on C1 and Cl on C2 approach to ≈2.7 Å (heavy‑atom C1···Cl3 distance), i.e. the elimination is geometrically feasible at the repeat‑unit level; no ring is opened or closed.

**Endpoint check** (confirm_path, path_id 19a795c8ef13, confirmed): both required cleavages matched (C2–Cl3 and C1–H4), the backbone C=C motif [C&H1]=[C&H1] on atoms 1–2 matched, and HCl appears as a free product. One step, one accepted check, no rejections, no withdrawals.

**Chemical context and caveats**
- This is the classic molecular (four‑centre) dehydrochlorination of PVC: a neutral, unimolecular elimination of HCl with no radicals or ions, so it is consistent with dark, oxygen‑free thermal conditions; only heat is required and no initiator is needed.
- Scope of what was verified: the engine checks connectivity, bond/electron bookkeeping, element balance and the stated endpoint only. It does not calculate the barrier. A concerted 4‑centre TS is orbital‑symmetry‑disfavoured in a strict sense; in real PVC the process is generally understood to initiate at defect sites (allylic Cl, branch points) and then propagate as a "zipper" conjugation, so I regard this single 4‑centre step as the representative local elementary event of that zipper rather than a claim about the actual initiation site or its activation energy. In the solid polymer, neighbouring chain segments and—if any—HCl catalysis can further lower the effective barrier; those were not modelled here.
- No water, base or oxygen was introduced, so no ionic (E1/E2-type with external base) or radical-chain alternative was explored; this does not mean those were shown to be impossible.
