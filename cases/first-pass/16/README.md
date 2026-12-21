# Case 16

[All questions](../README.md) · [Operation record](record.json)

**reported** · declared target matched · 7 requests

## Original question

Poly(ethylene oxide) (PEO), repeating unit –CH2CH2–O–, undergoes inert thermal pyrolysis under nitrogen, with no O2 and no irradiation. Propose a plausible elementary pathway that leads to chain scission and forms an aldehyde chain end on the PEO fragments.

## Starting pool

Submitted SMILES · `[*:1]CCO[*:2]`

Mapped structures in the initial material pool

`*[CH2:1][CH2:2][O:3]*`

### Modelling assumptions

The polymer is represented by its regular oxyethylene repeat; the nitrogen atmosphere is inert and is not incorporated into products.

No oxygen, water, catalyst, initiator, or irradiation participates unless generated internally by the polymer itself.

Pyrolysis is thermal, so light exposure is zero.

## Retained pathway

![Retained steps](path.svg)

Each row shows the participating species. The engine checked these edits against the material pool. It did not establish kinetics, chemical preference or agreement with the original question.

1. **4-centre cyclic concerted** · C1–O6 1→2 · Break C4–O6 · Form C4–H7 · C1 implicit H 2→1

### Declared endpoint

- chain · `[C&H1](=O)-[C&H2]`
- cleaved · `[CH2:1]-[O:2]`

## Computation

no new calculation

## First answer

A plausible elementary route is an **intramolecular disproportionative C–O cleavage** of the PEO chain, executed as one concerted four-centre step under thermal, dark, oxygen-free conditions.

**Verified atom-level change**\
Using the numbered pool segment \( \ce{C5-C4-O6-C1-C2-O3} \):

\[
\ce{C5-CH2(C4)-O6-CH2(C1)-C2...}
\;\longrightarrow\;
\ce{C5-CH3(C4)} \;+\; \ce{O=CH(C1)-C2...}
\]

- The \(\ce{C4-O6}\) bond breaks, so the parent chain is severed into two molecules.
- One hydrogen, H7, originally on C1, transfers to C4. C4 therefore becomes a saturated \(\ce{CH3}\) terminus.
- The C1–O6 bond increases from single to double: C1 keeps one hydrogen and remains bonded to C2, giving the aldehyde terminus \(\ce{O=CH-C2H2-}\).
- Atom and electron balance stay closed-shell; no external oxidant, radical initiator, water, or photon is required.

The engine confirmed both declared outcomes:
- cleavage matched the broken bond **C4–O6**;
- the aldehyde motif \(\ce{[C&H1]\(=O)-[C&H2]}\) matched atoms **C1–C2–O6**.

**Assessment and limitations**\
The checked transition structure is a tight four-centre ring \(\ce{C1-H-C4-O6}\), with five-coordinate carbon at C4 in the TS view. That is a high-barrier-looking geometry, so this route is more credible at pyrolysis temperatures than under mild heating. The check verified connectivity and bookkeeping; it did **not** compute a barrier or establish that this path outcompetes radical C–O homolysis, β-scission, or unzipping. Those alternatives remain untested and are not excluded.

Operations: **1 accepted elementary step, 1 chain expansion, 0 added supplies, 0 withdrawals, 0 rejected step checks**. One initial parallel expansion call was merely deferred because it depended on the first expansion result; it was completed sequentially and is not a rejection or withdrawal.
