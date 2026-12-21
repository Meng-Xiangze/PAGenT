# Case 11

[All questions](../README.md) · [Operation record](record.json)

**reported** · declared target matched · 6 requests

## Original question

Poly(ethylene terephthalate) is heated in the dark without oxygen. Propose a plausible elementary pathway by which a backbone ester linkage is cleaved, giving a vinyl ester chain end and a carboxylic acid chain end.

## Starting pool

Submitted SMILES · `[*:1]OCCOC(=O)c1ccc(cc1)C(=O)[*:2]`

Mapped structures in the initial material pool

`*[O:1][CH2:2][CH2:3][O:4][C:5](=[O:6])[c:7]1[cH:8][cH:9][c:10]([C:13](*)=[O:14])[cH:11][cH:12]1`

### Modelling assumptions

The polymer is represented by one regular PET repeat period [-OCH2CH2O-C(=O)-C6H4-C(=O)-] with two continuation ports; copies join at the ester C-O junction.

Thermal heating excludes light; O2 is absent, so no oxidative path is required.

Only cleavage of one backbone ester linkage is required; any specific temperature, catalyst or end-group is unspecified and assumed absent.

## Retained pathway

![Retained steps](path.svg)

Each row shows the participating species. The engine checked these edits against the material pool. It did not establish kinetics, chemical preference or agreement with the original question.

1. **6-centre cyclic concerted** · C2–C3 1→2 · Break C3–O4 · O4–C5 1→2 · C5–O6 2→1 · Form O6–H15 · C2 implicit H 2→1

### Declared endpoint

- chain · `[C&H2]=[C&H1]-O-C`
- chain · `C-[O&H1]`
- cleaved · `[C:1]-[O:2]`

## Computation

no new calculation

## First answer

## Proposed pathway: concerted six-membered ester elimination

A plausible dark, oxygen-free thermal route is the classic **syn β-hydrogen ester pyrolysis**, occurring as a single concerted elementary step.

For the PET segment

\[
\cdots-\mathrm{C(=O)-O-CH_2-CH_2-O-C(=O)}-\cdots
\]

label the relevant atoms as in the pool:

\[
\mathrm{O1-C2H_2-C3H_2-O4-C5(=O6)-Ar}
\]

The six-membered transition-state ring is

\[
\mathrm{C2-C3-O4-C5-O6-H}
\]

and the step proceeds as follows:

- the β-hydrogen on **C2** is transferred to the carbonyl oxygen **O6**;
- **C2–C3** becomes a double bond;
- the alkoxy bond **C3–O4** is cleaved;
- **O4–C5** becomes the new carbonyl double bond;
- **C5=O6** becomes a single bond.

Thus one oxygen of the original ester becomes the new carbonyl oxygen and the original carbonyl oxygen becomes the hydroxyl oxygen of the acid.

### Verified atom-level result

The single accepted elementary step gave:

- **Cleavage:** C3–O4
- **Vinyl ester fragment:** O1–C2H=C3H₂, i.e. the chain retains a\
  \(\mathrm{R-C(=O)-O-CH=CH_2}\) vinyl ester end
- **Carboxylic acid fragment:** O4=C5–O6–H15, i.e.\
  \(\mathrm{HO-C(=O)-Ar}\) at the other chain end
- Net change: molecules 1 → 2; no change in C₁₀H₈O₄ atom counts
- Formal charges and unpaired-electron counts remain zero throughout

### Scope and uncertainty

The engine confirmed the bond changes, electron bookkeeping, cleavage and both requested chain-end motifs (`path_id 31673378b91c`). Operation counts were: **1 committed step, 0 expansions, 0 supplements, 0 withdrawals, 0 rejected checks**.

This confirms only a structurally and electronically consistent pathway, not its barrier or rate. The sampled C2···O6 distance was 3.07–3.21 Å, but that is geometry only, not a transition-state calculation. No DFT barrier was computed, so it does not establish that this route is faster than other dark thermal processes such as homolysis or ionic pathways; those alternatives were not tested or excluded.
