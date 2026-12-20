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

The polymer is a regular alternating linear polyurethane, so one repeat is one 1,4-butanediol residue plus one hexamethylene diisocyanate residue.

The heating temperature is unspecified; the pathway is a thermal, dark, oxygen-free retro-urethane step.

The working repeat is written with open ports at the urethane C-O junction; no oxygen or water is supplied.

## Retained pathway

![Retained steps](path.svg)

Each row shows the participating species. The engine checked these edits against the material pool. It did not establish kinetics, chemical preference or agreement with the original question.

1. **4-centre cyclic concerted** · Break O6–C7 · Form O6–H19 · C7–N9 1→2 · Break N9–H19

### Declared endpoint

- cleaved · `[NH:1][C:2](=[O:3])[O:4]`
- chain · `[N&H0]=C=O`
- chain · `[O&H1]`

## Computation

no new calculation

## First answer

**Suggested elementary pathway (verified in the pool, step 1)**

A single concerted four-centre *retro-urethane* step, drawn as a cyclic TS [H19–O6–C7–N9]:

| Change | Bond-order change |
|---|---|
| N9–H19 breaks | 1 → 0 |
| O6–H19 forms | 0 → 1 |
| C7–O6 breaks | 1 → 0 |
| C7–N9 becomes a double bond | 1 → 2 |

The C7=O8 carbonyl stays a double bond. Net result from the urethane C7(=O8)(N9H)–O6:

- Atom 7 (C) is now double-bonded to O8 and double-bonded to N9 → a genuine **–N=C=O isocyanate chain end** (mol_3, atoms 7/8/9), with N9 still attached to the hexamethylene segment.
- Atom 6 (O) keeps its bond to C5 and picks up H19 → a **–OH hydroxyl chain end** (mol_2).

Electron bookkeeping: broke 2 σ bonds, formed 1 σ + 1 π bond; no radicals, no formal charges generated, one molecule → two molecules; carbon/hydrogen/nitrogen/oxygen counts and the hexamethylene and butanediol chain segments are all conserved. Nothing in this step requires photons or O₂, so it is consistent with dark, oxygen-free heating.

**Verification record**
- check_steps: ok, monocyclic 4-centre TS, no hypercoordination; accepted by commit_step as step 1.
- confirm_path (before the last user turn): confirmed; cleaved bond C7–O6 matched, isocyanate [N&H0]=C=O matched on atoms 7, 8, 9 and hydroxyl [O&H1] matched on atom 6.
- Operation counts: 1 committed step, 0 expansions, 0 supplies, 0 withdrawals, 0 rejected checks.

**What remains unchecked / uncertain**
- No barrier or activation energy was computed. Retro-urethane dissociation is normally a high-barrier process, so the temperature needed is a genuine open question; the calculation above verifies connectivity and electron bookkeeping only.
- This is a plausible route, not a demonstrated exclusive one. Stepwise alternatives (e.g. prior N–H transfer to the carbonyl/alkoxy oxygen, or radical pathways in a real hot polymer melt) were not explored or excluded.
- The actual heating temperature, polymer crystallinity/melt state and any neighbours that could assist the proton transfer were not specified.
