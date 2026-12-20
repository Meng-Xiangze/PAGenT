# Case 80

[All questions](../README.md) · [Operation record](record.json)

**reported** · declared target matched · 9 requests

## Original question

Polypropylene is in contact with water containing ample hydroxyl radicals, in the dark and without oxygen. The hydroxyl radicals are in unlimited supply. Propose a plausible elementary pathway in which the chain is cut and a C=C double bond is left at one new chain end. The chain end carrying the C=C double bond must be present at the end.

## Starting pool

Submitted SMILES · `[*:1][CH2:2][CH:3]([CH3:4])[*:5].O.[OH]`

Mapped structures in the initial material pool

`*[CH2:1][CH:2](*)[CH3:3]`

`[O:4]([H:6])[H:7]`

`[O:5][H:8]`

### Modelling assumptions

The polymer is regular head-to-tail linear polypropylene; its degree of polymerization and end groups are unspecified.

One hydroxyl radical and one water molecule are represented initially; hydroxyl radical is treated as continuously replenished, as stated.

No molecular oxygen is included because the stated conditions are oxygen-free and dark.

## Retained pathway

![Retained steps](path.svg)

Each row shows the participating species. The engine checked these edits against the material pool. It did not establish kinetics, chemical preference or agreement with the original question.

1. **Radical 3-centre relay** · Form O5–H15 · C2 implicit H 1→0 · C2 unpaired e⁻ 0→1 · O5 unpaired e⁻ 1→0

2. **Radical 3-centre relay** · C1–C2 1→2 · Break C1–C10 · C2 unpaired e⁻ 1→0 · C10 unpaired e⁻ 0→1

### Declared endpoint

- cleaved · `[CH2:1][CH:2]`
- chain · `[CH2]=[C]([CH3])[CH2]`

## Computation

no new calculation

## First answer

## Plausible pathway (verified in the model pool)

The verified sequence uses two elementary steps and requires no light or O₂.

### Step 1 — Hydroxyl-radical H abstraction at a tertiary C–H
A hydroxyl radical (`O5•`, bearing H8) abstracts the methine hydrogen `H15` from the polypropylene repeat carbon `C2`:

- `O5–H15` forms
- `C2–H15` breaks
- The unpaired electron moves from `O5` to `C2`
- `O5` becomes water (`O5H8H15`)

This produces a chain-bound tertiary polypropylene radical at `C2`. No charge is created.

### Step 2 — β-Scission cuts the chain and forms the terminal alkene
The tertiary radical at `C2` undergoes a three-centre β-scission involving `C2–C1–C10`:

- `C1–C2` single bond → double bond
- `C1–C10` inter-repeat C–C bond breaks
- The unpaired electron is transferred from `C2` to `C10`

The chain is therefore cut at the `C1–C10` bond. One resulting chain fragment contains the new terminal alkene end:

`CH₂=C(CH₃)–CH₂–…`

Specifically, the verified motif contains atoms `1=2`, with `C1` as the terminal `CH₂`, `C2` bearing `CH3` (atom 3), and the continuing chain through atom 14. The other fragment retains a radical at `C10` (`CH` centre, atoms 9–11).

## Verification and scope

`confirm_path` returned **confirmed**:

- Cleavage: `[CH2:1][CH:2]`, matched for broken bond **C1–C10**
- Required alkene chain end: `[CH2]=[C]([CH3])[CH2]`, matched by atoms **1, 2, 3, 14**
- Operations: **2 committed steps**, **2 chain expansions**, **0 additional supplies**, **0 withdrawals**, **0 rejected step checks**
- No photons or oxygen were used

Two chain expansions were only material setup to expose neighbouring repeat units, not chemical steps. No pathway step was withdrawn or rejected.

This is a structurally checked qualitative mechanism. It does not establish a calculated barrier, site-selectivity over secondary C–H abstraction, or the subsequent fate of the chain-bound radical. The unlimited hydroxyl-radical supply is treated as replenished rather than explicitly counted; only one radical is consumed in the verified sequence.
