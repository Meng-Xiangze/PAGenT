# Case 14

[All questions](../README.md) · [Operation record](record.json)

**reported** · declared target matched · 7 requests

## Original question

Poly(vinyl alcohol) is heated in the dark without oxygen. Propose a plausible elementary pathway that eliminates a water molecule from the backbone and leaves a carbon–carbon double bond in the main chain. Free water must be present at the end.

## Starting pool

Submitted SMILES · `[*:1]CC(O)[*:2]`

Mapped structures in the initial material pool

`*[CH2:1][CH:2](*)[O:3][H:4]`

### Modelling assumptions

The input is treated as a regular linear poly(vinyl alcohol) chain, with no specified stereochemistry, degree of polymerization, end groups, or tacticity.

The stated absence of oxygen excludes oxidative pathways, and the stated dark condition excludes photochemical activation.

Water is formed from the polymer hydroxyl group and a hydrogen from the adjacent backbone carbon; this atom origin is an assumption because the request does not specify it.

## Retained pathway

![Retained steps](path.svg)

Each row shows the participating species. The engine checked these edits against the material pool. It did not establish kinetics, chemical preference or agreement with the original question.

1. **6-centre cyclic concerted** · C1–C2 1→2 · Break C2–O3 · Form O3–H8 · Break O5–H8 · Form O5–H13 · C1 implicit H 2→1

### Declared endpoint

- cleaved · `[C:1][OH:2]`
- chain · `[CX3H1]=[CX3H1]`
- free · `O`

## Computation

no new calculation

## First answer

The path is confirmed. Here is what was built and what it does and does not show.

## The elementary step

**One concerted 6-centre cyclic elimination** (`primitive.cyclic_6center`), run at room temperature/thermal conditions with the recorded light setting dark (0 photons) and no O₂ in the pool.

Ring, in role order v1→v6: **C1 – C2 – O3 – H8 – O5 – H13(H@1)**

Bond changes actually verified:

| Change | Before → after |
|---|---|
| C1–C2 | 1 → 2 (backbone C=C forms) |
| C1–H13 (β‑H) | 1 → 0 |
| C2–O3 | 1 → 0 (hydroxyl leaves the backbone) |
| O3–H8 | 0 → 1 |
| O5–H8 | 1 → 0 |
| O5–H13 | 0 → 1 |

Net: the backbone loses –OH plus one β‑H as H₂O; the neighbouring repeat unit's hydroxyl O5 is **regenerated** (its H is swapped for the β‑H), so no co‑reagent is consumed and the chain stays intact. All atoms closed‑shell, neutral, no radical or charge ever appears, and the product counts (C₆H₁₂O₃) are unchanged: the pool ends with 2 molecules — the modified chain plus free water (O3 with H4 and H8).

## Why a relay and not a bare 4‑centre elimination

A direct four‑centre H–C–C–O loss is a tight, strained proton transfer with no acid/base help. The mechanistic cues for proton‑coupled bond change (A3, H1, H2 precedents: a water/OH relay is lower than direct transfer in ester/amide hydrolysis, and combined addition–cleavage raises barriers) favour drawing in an adjacent OH as a shuttle, which turns it into a six‑centre ring with two H atoms tracked simultaneously. That neighbour hydroxyl is present in the actual PVA chain (the pool supplied it at the expanded sites), so the relay is not a borrowed motif. Note the alternative — a direct four‑centre step — was simply not tested; nothing here excludes it.

## Checks, counts, and caveats

- Operations: **1 accepted step, 2 chain expansions, 0 supplies, 0 withdrawals, 0 rejected step checks.** No withdrawn or rejected steps exist in this record.
- Endpoint matches: C–OH bond `[C:1][OH:2]` broken (atoms 2–3); `[CX3H1]=[CX3H1]` chain motif matched at atoms 1–2; free water `O` count 0 → 1.
- The engine flagged the TS topology as a **bridged 6‑centre ring** (non‑adjacent ring atoms C1 and O5 are also joined by two bonds through C6, giving a small 4‑membered ring). That is a geometric warning about this conformer, not a rejection; whether the chain can reach a favourable conformer is not settled by the tool.
- Unverified: no barrier was computed. The 6‑centre route is justified by analogy and topology only; topology and analogy cannot establish a barrier, and the engine does not prove feasibility or exclude untried alternatives. Whether water elimination is competitive with other dark thermal processes in PVA remains an open, untested question.
- H‑atom bookkeeping (worth flagging): the water oxygen ends with its own original proton plus the neighbour hydroxyl's proton, while the β‑H migrates to the neighbour oxygen. In a real polymer this simply means the oxygen is scrambled between units; with isotope labelling you would see which proton ends up where.
