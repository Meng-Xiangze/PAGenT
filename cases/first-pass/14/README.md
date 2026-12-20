# Case 14

[All questions](../README.md) · [Operation record](record.json)

**reported** · declared target matched · 6 requests

## Original question

Poly(vinyl alcohol) is heated in the dark without oxygen. Propose a plausible elementary pathway that eliminates a water molecule from the backbone and leaves a carbon–carbon double bond in the main chain. Free water must be present at the end.

## Starting pool

Submitted SMILES · `[*:1][CH2:1][CH:2]([OH:3])[*:2]`

Mapped structures in the initial material pool

`*[CH2:1][CH:2](*)[O:3][H:4]`

### Modelling assumptions

The polymer is modeled as a regular linear poly(vinyl alcohol) chain with no tacticity or end-group specification.

Thermal heating is taken as ordinary heating without a specified temperature or bulk medium.

Neither oxygen nor initial water is included in the starting pool because the request specifies dark, oxygen-free heating and only requires free water at the end.

## Retained pathway

![Retained steps](path.svg)

Each row shows the participating species. The engine checked these edits against the material pool. It did not establish kinetics, chemical preference or agreement with the original question.

1. **6-centre cyclic concerted** · C1–C2 1→2 · Break C2–O3 · Form O3–H8 · Break O5–H8 · Form O5–H9 · C1 implicit H 2→1

### Declared endpoint

- cleaved · `[C&H1:1]-[O&H1:2]`
- chain · `[C&H1]=[C&H1]`
- free · `O`

## Computation

no new calculation

## First answer

**Proposed pathway: concerted six-centre dehydration relayed by a neighbouring hydroxyl**

The polymer was expanded at one open site to expose an adjacent repeat unit. One elementary step then dehydrates the backbone without ions or radicals:

- The backbone bond **C1–C2** increases from order 1 to 2, giving the required main-chain **C=C**.
- The leaving **C2–O3** bond is broken.
- The neighbouring hydroxyl oxygen **O5** donates its hydrogen **H8** to **O3**, forming **O3–H8**.
- The hydrogen **H9** originally on **C1** transfers to **O5**, forming **O5–H9** and breaking **C1–H9**.
- Thus O5 is regenerated as a hydroxyl after exchanging its hydrogen; it acts as a proton shuttle rather than being consumed.
- Neutral water **O3H2** (atoms 3, 4 and 8 in mol_3) is released as a separate molecule.

All atoms remain neutral with zero unpaired electrons; there are no separated ions and no photons are used. The polymer chain remains intact apart from the C2–O3 cleavage, and the new C1=C2 double bond is in the main chain.

**Verification and counts**

- Accepted steps: **1**
- Chain expansions: **1**
- Added supplies: **0**
- Withdrawals: **0**
- Rejected step checks: **0**
- Endpoint checks all matched: cleaved bond **2–3**, chain atoms **1–2**, and free water species **O** (after one molecule, atoms 3/4/8).
- No unlinked cleavages or photon steps.

The engine verified connectivity, atom balance, charge and electron bookkeeping. It did **not** establish a barrier. The calculated geometry description flags the six-centre transition structure as bridged because the relay oxygen is tethered through the adjacent carbon; this does not prove infeasibility, but solid-state conformational strain and the actual dehydration temperature remain unchecked. Nor does this exploration show that a direct four-centre elimination or an acid/base-catalysed route is excluded.
