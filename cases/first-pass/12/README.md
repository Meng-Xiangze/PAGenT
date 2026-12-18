# Case 12

[All questions](../README.md) · [Operation record](record.json)

**reported** · declared target matched · 5 requests

## Original question

A linear polyurethane made from hexamethylene diisocyanate and 1,4-butanediol is heated in the dark without oxygen. Propose a plausible elementary pathway by which a urethane linkage dissociates into an isocyanate chain end (–N=C=O) and a hydroxyl chain end.

## Starting pool

Submitted SMILES · `[*:1]OCCCCOC(=O)NCCCCCCNC(=O)[*:2]`

Mapped structures in the initial material pool

`*[O:1][CH2:2][CH2:3][CH2:4][CH2:5][O:6][C:7](=[O:8])[N:9]([CH2:10][CH2:11][CH2:12][CH2:13][CH2:14][CH2:15][N:16]([C:17](*)=[O:18])[H:20])[H:19]`

### Modelling assumptions

The linear high polymer is represented by one complete repeat unit of the HDI–1,4-butanediol polyurethane.

“Heated” is treated as thermal heating without a stated numerical temperature.

The polymer is dry and oxygen-free; no water, catalyst, or other reagent was specified.

Dissociation proceeds by the microscopic reverse of urethane formation, with proton transfer from NH to the departing alkoxide-like oxygen, giving an NCO chain end and an OH chain end.

## Retained pathway

![Retained steps](path.svg)

Each row shows the participating species. The engine checked these edits against the material pool. It did not establish kinetics, chemical preference or agreement with the original question.

1. **4-centre cyclic concerted** · Break O6–C7 · Form O6–H19 · C7–N9 1→2 · Break N9–H19

### Declared endpoint

- cleaved · `[OX2:1][CX3:2](=O)[NX3H1]`
- chain · `[CX4][NX2]=[CX2]=[OX1]`
- chain · `[CX4][OX2H1]`

## Computation

no new calculation

## First answer

## Proposed elementary pathway (verified)

The pathway is a single concerted **four-centre cyclic elimination** (microscopic reverse of urethane formation), running through the four-atom ring **H19–O6–C7–N9**, i.e. the urethane **O6–C7(=O8)–N9(H19)** linkage in the repeat unit.

Using the pool numbers:

- **C7–N9** order 1 → 2 (N becomes the isocyanate N, C7 the isocyanate carbon)
- **C7–O6** order 1 → 0 (urethane C–O bond broken)
- **N9–H19** order 1 → 0 and **O6–H19** order 0 → 1 (proton moves from N onto the departing oxygen)
- The carbonyl **C7=O8** is untouched, so the N side becomes **C10–N9=C7=O8**, an –N=C=O chain end, while the O6 side becomes **C5–O6–H19**, an –OH chain end.

Electron and charge bookkeeping was checked by the engine: 0 unpaired electrons before and after, all atoms neutral, element counts C12H22N2O4 unchanged, one molecule → two molecules (cleavage at the chosen urethane, both fragments retaining their open chain-continuation sites). The step was accepted with no extra electron rearrangement (the rule's own bond deltas already give the closed-shell N=C=O).

Endpoint confirmation (path **a3e1c1775efa**): cleaved bond **O6–C7**; chain motifs **[C5–O6]** (hydroxyl, with H19) and **[C7(=O8)–N9–C10]** (isocyanate) both matched. Operations: 1 step, 0 expansions, 0 supplies, 0 withdrawals, 0 rejected checks.

## Why this is plausible

- It is directly analogous to the listed precedent that **carbamic acid / urethane breakdown** proceeds as a four-centre elimination; no catalyst, water, acid or base was specified, and in a dry, nonpolar polymer melt a concerted intramolecular H transfer avoids a zwitterionic ion pair (O⁻/N⁺ and related resonance-separated forms) whose separation is poorly stabilized in that medium.
- The reaction is the microscopic reverse of urethane formation, so the N=C=O/OH connectivity is the natural pairing of the fragments.
- Dark and oxygen-free conditions rule out photolysis and radical/oxidative channels (e.g. peroxyl chemistry, sensitized O₂); none was invoked.

## What remains unchecked

- **No barrier or rate was computed.** The engine verifies connectivity, bond orders, electron bookkeeping and the declared endpoint only. This 4-centre route is thermally allowed in principle, but whether it is fast at the stated (unspecified) heating temperature is unverified; unassisted 4-centre eliminations are typically high-barrier, and the usual industrial reverse (urethane dissociation) requires high temperature.
- **Recombination was not tested**: in a real melt the free –NCO and –OH ends can re-close, and transurethanization/allophanate chemistry or attacked alternatives were not explored.
- **Analogy limits**: the listed precedents were gas-phase carbamic acids/computations; condensed-phase polymer effects (crystallinity, H bonding, neighboring urethanes, trace catalyst) differ and were not modelled.
- Only one interior urethane of the repeat unit was treated; the other end of the unit sits at an open site, so that urethane was not part of the tested step.
