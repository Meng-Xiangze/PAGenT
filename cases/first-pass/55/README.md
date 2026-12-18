# Case 55

[All questions](../README.md) · [Operation record](record.json)

**reported** · declared target matched · 16 requests

## Original question

Consider a polyethylene chain carrying one secondary hydroperoxide group, –CH2–CH(OOH)–CH2–, heated in humid air in the dark. Propose a plausible elementary pathway that forms a carboxylic acid group on the chain.

## Starting pool

Submitted SMILES · `[*:1]CC(OO)C[*:2].O=O.O`

Mapped structures in the initial material pool

`*[CH2:1][CH:2]([O:3][O:4][H:9])[CH2:5]*`

`[O:6]=[O:7]` · X3Sigma_g-

`[O:8]([H:10])[H:11]`

### Modelling assumptions

The polymer is a linear polyethylene chain whose two continuations are represented by * and whose regular parent repeat is –CH2CH2–.

The stated –CH2–CH(OOH)–CH2– segment is the only hydroperoxide shown and its hydroperoxide is the secondary hydroperoxide named by the request.

Humid air is represented by ground-state O2 and H2O; the polymer is treated in a gas atmosphere, with no bulk aqueous medium specified.

The unspecified elevated temperature is not fixed numerically; the dark condition is taken literally.

## Retained pathway

![Retained steps](path.svg)

Each row shows the participating species. The engine checked these edits against the material pool. It did not establish kinetics, chemical preference or agreement with the original question.

1. **Homolysis ↔ recombination** · Break O3–O4 · O3 unpaired e⁻ 0→1 · O4 unpaired e⁻ 0→1

2. **Radical 3-centre relay** · Break C1–C2 · C2–O3 1→2 · C1 unpaired e⁻ 0→1 · O3 unpaired e⁻ 1→0

3. **Radical 3-centre relay** · O6–O7 2→1 · Form O6–H16 · C2 implicit H 1→0 · C2 unpaired e⁻ 0→1 · O7 unpaired e⁻ 0→1 · O6–O7 triplet→∅

4. **Homolysis ↔ recombination** · Form C2–O7 · C2 unpaired e⁻ 1→0 · O7 unpaired e⁻ 1→0

5. **6-centre cyclic concerted** · Break C2–O7 · Form C2–O8 · Form O7–H18 · Break O8–H10 · Form H10–O17 · Break O17–H18

### Declared endpoint

- chain · `[CX4][CX3](=[OX1])[OX2H]`

## Computation

no new calculation

## First answer

## Pathway — verified in the pool (5 accepted steps, endpoint confirmed)

**Starting pool (n = 1).** One PE segment `[*:1]CH2–CH(OOH)–CH2[*:2]` (C1–C2(H)(O3–O4–H9)–C5), triplet O₂ (O6–O7), one H₂O (O8H10H11); the chain was extended at both ports (steps: 2 expansions) so C1 and C5 sit inside a real chain, and one further H₂O (O17H18H19) was added as an allowed humid‑air supply.

| step | rule | atom changes actually recorded |
|---|---|---|
| 1 | homolysis ↔ recombination | O3–O4 1→0; O3 and O4 each gain one unpaired electron → chain alkoxy radical R–CH(O•)– + HO• (**dark, thermal**; precedent R1: secondary ROOH thermally homolyses O–O) |
| 2 | radical 3‑centre relay | C1–C2 1→0, C2–O3 1→2, unpaired e⁻ O3→C1: β‑scission giving the **chain aldehyde** O3=C2(H)–C5 and a chain‑end radical •C1H2– (this is the C–C scission that a chain carboxylic acid requires) |
| 3 | radical 3‑centre relay | C2–H → O6–H, O6=O7 2→1, unpaired e⁻ O6→C2: ³O₂ abstracts the aldehydic H → **acyl radical** R–C•(=O3) + **HO₂•** (H16–O6–O7•) |
| 4 | homolysis ↔ recombination (reverse) | C2–O7 0→1, both radicals pair: R–C(=O3)–O7–O6–H16, the **chain peroxy acid** |
| 5 | cyclic 6‑centre concerted | C2–O8 formed, C2–O7 broken, O8–H10 broken, H10–O17 formed, O17–H18 broken, O7–H18 formed: neutral, closed‑shell two‑water relay hydrolysis → **R–C(=O3)–O8H11 (carboxylic acid)** + H–O7–O6–H (H₂O₂) + regenerated H₂O |

**Endpoint confirm_path:** `status: confirmed`, `endpoint_verified: true`. The chain check `[CX4][CX3](=[OX1])[OX2H]` matched exactly once, atoms **[5, 2, 3, 8]** — i.e. C5 (CH₂, still bonded to C14) – C2(=O3) – O8H11 on the surviving chain fragment mol_12. Counts: 5 steps, 2 expansions, 1 supply, 0 withdrawals, 0 rejected step checks; every committed step was accepted with `none_needed` (no extra π‑bond/charge rearrangement was required — the rules themselves produced valid Lewis structures).

## What the final pool contains
- **mol_12**: chain = HOOC(C2)–C5H2–C14H2–C15H2–[*:s1], i.e. the carboxylic acid group at the new chain end (C1–C2 cleavage is the unavoidable consequence of converting the in‑chain –CH(OH)– carbon into –COOH).
- **mol_13**: HO–O7–O6–H (H₂O₂ byproduct); **mol_14**: water restored.
- **Unchanged persistent radicals**: HO• (mol_5, O4–H9) and the other half of the scission, •C1H2–C12H2–C13H2–[*], which the constrained endpoint did not require to react.

## What was and was not established
- The engine checked only bonds, atom/charge balance, radical bookkeeping and the declared target. No barrier, rate or spin‑surface crossing was computed: the thermal O–O homolysis step (R1 precedent) and the triplet‑O₂ hydrogen abstraction (step 3, a known but slow initiation) are plausible at the stated "heated, dark" conditions but unquantified here; the temperature is not specified.
- Step 5 was deliberately written as a concerted 6‑centre relay through a second water so that no separated ion pair or tight 4‑centre proton transfer is needed — this is the same qualitative preference as the aqueous methyl‑acetate comparison (H1); note that the medium here is a gas atmosphere, so the analogy concerns the relay topology, not a solvation barrier. The step is the microscopic reverse of peracid perhydrolysis (acid + H₂O₂ ⇌ peracid + H₂O), driven here by dilution of H₂O₂ in humid air.
- Competing channels that I did not test — e.g. Russell‑type self‑reaction of peroxyls, alkoxy + O₂ → ketone + HO₂•, or direct peracid/aldehyde Baeyer–Villiger — are outside this verified record; the engine did not exclude them. No claim is made that this is the only or the lowest‑barrier route.
- Transient radical states (steps 1–4) have unassigned spin coupling; cage recombination, spin conservation of the ³O₂ abstraction, and excited‑state chemistry were not evaluated and are not needed for this dark pathway.
