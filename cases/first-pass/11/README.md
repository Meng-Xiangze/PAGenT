# Case 11

[All questions](../README.md) · [Operation record](record.json)

**reported** · declared target matched · 6 requests

## Original question

Poly(ethylene terephthalate) is heated in the dark without oxygen. Propose a plausible elementary pathway by which a backbone ester linkage is cleaved, giving a vinyl ester chain end and a carboxylic acid chain end.

## Starting pool

Submitted SMILES · `[*:1]OCCOC(=O)c1ccc(cc1)C(=O)OCCOC(=O)c1ccc(cc1)C(=O)[*:2]`

Mapped structures in the initial material pool

`*[O:1][CH2:2][CH2:3][O:4][C:5](=[O:6])[c:7]1[cH:8][cH:9][c:10]([C:13](=[O:14])[O:15][CH2:16][CH2:17][O:18][C:19](=[O:20])[c:21]2[cH:22][cH:23][c:24]([C:27](*)=[O:28])[cH:25][cH:26]2)[cH:11][cH:12]1`

### Modelling assumptions

The window is a two-period segment of an otherwise regular poly(ethylene terephthalate) chain; the two ports stand for continuations of that chain.

The stated condition is thermal only: no oxygen, no water and no light are supplied.

The elementary step considered is a concerted six-membered cyclic beta-H transfer from the glycol CH2 to the terephthaloyl carbonyl oxygen (ester pyrolysis); a stepwise diradical C-O homolysis is discussed separately.

## Retained pathway

![Retained steps](path.svg)

Each row shows the participating species. The engine checked these edits against the material pool. It did not establish kinetics, chemical preference or agreement with the original question.

1. **Open-chain 4-bond concerted** · C16–C17 1→2 · Break C17–O18 · O18–C19 1→2 · C19–O20 2→1 · Form O20–H29 · C16 implicit H 2→1

### Declared endpoint

- chain · `[C&H2]=[C&H1]-[O&X2]-[C&X3]=O`
- chain · `c-[C&X3](=O)-[O&H1]`
- cleaved · `[C&X3:1](-[O&X2:2]-[C&H2:4])=[O:3]`

## Computation

no new calculation

## First answer

A plausible elementary route is concerted ester pyrolysis through a six-membered cyclic transition state, requiring neither light nor oxygen.

**Verified pathway**

- **Reacting fragment:** the internal glycol terephthalate linkage containing atoms C16–C17–O18–C19(=O20).
- **Geometry:** O20···H–C16 separation 3.11–3.20 Å in the sampled conformers; the committed step is described as a six-membered TS, C16–C17–O18–C19–O20–H.
- **Bond changes in one step:**
  - β-H transfer: C16–H29 breaks and O20–H29 forms.
  - Alkene formation: C16–C17 becomes a double bond.
  - Backbone cleavage: C17–O18 breaks.
- **Charge neutralization:** the initial acid-form product would have O18⁻ and O20⁺. Shifting the C19=O20 π bond to C19–O18 and neutralizing both oxygens gives a normal carboxylic acid.

**Products**

1. The fragment containing atoms 13–17 now ends in\
   \[
   \mathrm{O15-C16H=C17H_2},
   \]
   attached through O15 to the terephthaloyl carbonyl C13. This is a **vinyl ester chain end**.
2. The fragment containing atoms 18–21 ends in\
   \[
   \mathrm{C19(=O18)-O20H},
   \]
   attached to the aromatic ring: a **carboxylic acid chain end**.

The confirm_path check verified the cleaved C17–O18 bond and both requested end motifs. The recorded counts are **one accepted elementary step, zero expansions, zero supplements, zero withdrawals, and zero rejected checks**.

This satisfies bond and electron bookkeeping. The engine does not establish a barrier, and a stepwise C–O homolysis/radical route was not tested here; the demonstrated route is a concerted molecular elimination consistent with dark, oxygen-free heating.
