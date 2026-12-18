# Case 61

[All questions](../README.md) · [Operation record](record.json)

**reported** · declared target matched · 5 requests

## Original question

An aliphatic polydisulfide with the backbone repeat –CH2CH2–S–S– is irradiated with UV light under nitrogen, with no O2. Propose a plausible elementary pathway in which a backbone S–S bond is cleaved and forms sulfur-centered radical chain ends.

## Starting pool

Submitted SMILES · `[*:1]CCSS[*:2]`

Mapped structures in the initial material pool

`*[CH2:1][CH2:2][S:3][S:4]*`

### Modelling assumptions

The polysulfide is a regular linear chain with the stated repeat, represented by one periodic repeat unit and open continuation sites.

No oxygen, peroxides, or other reactive additives participate; nitrogen is an inert atmosphere.

UV irradiation induces homolytic backbone S–S scission and the resulting sulfur radicals remain as polymer chain ends.

## Retained pathway

![Retained steps](path.svg)

Each row shows the participating species. The engine checked these edits against the material pool. It did not establish kinetics, chemical preference or agreement with the original question.

1. **Homolysis ↔ recombination** · Break S3–S4 · S3 unpaired e⁻ 0→1 · S4 unpaired e⁻ 0→1

### Declared endpoint

- cleaved · `[S:1]-[S:2]`
- chain · `[C;H2]-[S;D1;H0;+0;R0;v1]`

## Computation

no new calculation

## First answer

## What the engine verified

**One accepted elementary step (n=2; 1 step, 0 expansions, 0 supplies, 0 withdrawals, 0 rejected checks).**

**Step 1 — homolytic S–S scission under UV light** (`primitive.homolysis_recombination`, roles a = S3, b = S4, 1 photon recorded as a hypothesis)

- Bond change recorded in the path: **S3–S4, order 1 → 0** (one σ bond broken; no π bonds touched).
- Electron bookkeeping: total unpaired electrons **0 → 2**, with **S3 0→1 and S4 0→1**, formal charges unchanged (sum |charge| 0 → 0), element counts unchanged (C₂H₄S₂ before and after). Coordination at both sulfurs drops 2 → 1, i.e. no hypercoordinate or 3-centre sulfur species — just an open-chain 2-centre σ-homolysis.
- Fragmentation: the periodic repeat splits into **mol_2 (C1–C2–S3•, chain continuation at C1)** and **mol_3 (S4•, continuation at S4)** — one molecule → two. Each sulfur now carries one unpaired electron and one remaining bond (to C2 for S3; to the next unit's neighbor beyond the cut for S4 in the real chain), which is the "sulfur-centered radical chain end."
- No `electron_rearrangement` was needed: the rule itself delivers the diradical state (spin coupling on 3,4 left unassigned by the engine), and I did not invent a π bond or a charge pair.

**Endpoint confirmation** (`confirm_path`, path_id faa19f29dc2d, confirmed)

- `cleaved` matched: broken bond **[3, 4]**, the backbone S–S pair.
- `chain` matched: atoms **[2, 3]** = a CH₂–S unit with S bearing one bond, no H, no charge, one unpaired electron (v1) — the radical chain end at a chain terminus.

## Chemical reading

This is the standard photoinitiation of a polydisulfide: the weak, UV-active S–S chromophore absorbs and the σ bond homolyses into two macroradicals, R–S• + •S–R′. The engine's ΔC→TS→S is a simple σ-cleavage profile; whether the two radicals stay in the solvent cage and recombine or escape is a diffusion/cage question not represented here.

## Points that were *not* checked

- **Spin/electronic evolution and light absorption were not verified.** The receipt explicitly records `absorption_verified: false`, `electronic_evolution_verified: false`, and the light cap is null (illumination stated, no finite dose). The 1 photon I entered is a bookkeeping hypothesis, not a validated excitation; radical-pair spin state and singlet/triplet accessibility remain unverified.
- **Barriers were not computed.** No `evidence` calculation was run, so I make no claim about ΔG‡ for S–S scission, and I did not exclude any alternative (e.g. C–S scission or a sensitised pathway) — those were simply never tested.
- **Recombination and downstream transfer chemistry are outside this pathway.** The pool returned contains the two radicals only; radical recombination is the reverse of the same reversible rule and is chemically accessible but was not executed, and no O₂-derived chemistry (peroxyl, sulfinyl) applies since the system is oxygen-free under N₂.
