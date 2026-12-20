# Case 30

[All questions](../README.md) · [Operation record](record.json)

**reported** · declared target matched · 7 requests

## Original question

Consider bisphenol-A polycarbonate undergoing hydrolysis in alkaline aqueous solution. Propose a plausible sequence of elementary reactions that cleaves a carbonate linkage and gives a polymer fragment bearing a phenoxide terminus.

## Starting pool

Submitted SMILES · `[*:1]OC1=CC=C(C=C1)C(C)(C)C1=CC=C(OC(=O)[*:2])C=C1.[OH-].O`

Mapped structures in the initial material pool

`*[O:1][c:2]1[cH:3][cH:4][c:5]([C:8]([CH3:9])([CH3:10])[c:11]2[cH:12][cH:13][c:14]([O:15][C:16](*)=[O:17])[cH:18][cH:19]2)[cH:6][cH:7]1`

`[O-:20][H:22]`

`[O:21]([H:23])[H:24]`

### Modelling assumptions

The polymer is treated as a regular linear bisphenol-A polycarbonate chain represented by one complete period.

The alkaline medium supplies hydroxide and bulk water; no specific counterion or concentration is asserted.

Either of the two carbonate C–O(aryl) bonds may cleave; the requested fragment is one of the emerging polymer chains.

The phenoxide terminus remains deprotonated under the stated alkaline aqueous conditions.

## Retained pathway

![Retained steps](path.svg)

Each row shows the participating species. The engine checked these edits against the material pool. It did not establish kinetics, chemical preference or agreement with the original question.

1. **Closed-shell 3-centre relay** · C16–O17 2→1 · Form C16–O20 · O17 charge 0→-1 · O20 charge -1→0

2. **Closed-shell 3-centre relay** · Break O15–C16 · C16–O17 1→2 · O15 charge 0→-1 · O17 charge -1→0

### Declared endpoint

- cleaved · `[O;X2:1][C:2](=[O:3])[O;X2:4][c:5]`
- chain · `[O-;H0][c]`

## Computation

no new calculation

## First answer

**Plausible elementary sequence (verified structurally in the pool):**

1. **Hydroxide addition to the carbonate carbon.**\
   Hydroxide O20 attacks carbonate carbon C16 in water. The C16=O17 π bond is reduced to a single bond, and the electron pair localizes on O17.\
   - C16–O20 forms; C16=O17 becomes C16–O17.\
   - O20 changes from −1 to 0; O17 becomes −1.\
   This gives a monoanionic tetrahedral intermediate, not a neutral tetrahedral species.

2. **Collapse of the tetrahedral intermediate with aryloxide expulsion.**\
   O17 reforms the C16=O17 carbonyl while the C16–O15(aryl) σ bond breaks.\
   - C16–O17 becomes a double bond; C16–O15 is lost.\
   - O17 returns from −1 to 0; O15 becomes −1.\
   O15 remains bonded to aryl carbon C14, so the left polymer fragment **mol_5** now carries a phenoxide terminus, `[O-][c]` (matched atoms 14–15). The other fragment **mol_6** retains the carbonate carbon with the added OH, giving an aryl hydrogen-carbonate-type terminus on the continuing chain.

**Bookkeeping and scope:**\
- The explicit water molecule remained unchanged.\
- Net charge is conserved at every step; the final phenoxide fragment carries −1.\
- `confirm_path` matched both the required carbonate cleavage and the phenoxide chain terminus. It recorded the broken bond as **15–16** in step 2 across the repeat-unit boundary.\
- Operations: 2 accepted steps, 0 expansions, 0 supplemental supplies, 0 withdrawals, 0 rejected step checks.\
- The engine verifies connectivity, electron/charge bookkeeping, and declared targets. It does **not** establish barriers, rates, or transition-state energies, and it does not rule out competing hydrolysis at the other carbonate C–O bond or other alkaline hydrolysis routes. No proton-transfer relay was required here because direct hydroxide addition followed by aryloxide departure accounts for the observed phenoxide without protonating it.
