# Case 30

[All questions](../README.md) · [Operation record](record.json)

**reported** · declared target matched · 8 requests

## Original question

Consider bisphenol-A polycarbonate undergoing hydrolysis in alkaline aqueous solution. Propose a plausible sequence of elementary reactions that cleaves a carbonate linkage and gives a polymer fragment bearing a phenoxide terminus.

## Starting pool

Submitted SMILES · `[*:1]Oc1ccc(cc1)C(C)(C)c1ccc(cc1)OC(=O)[*:2].[OH-]`

Mapped structures in the initial material pool

`*[O:1][c:2]1[cH:3][cH:4][c:5]([C:8]([CH3:9])([CH3:10])[c:11]2[cH:12][cH:13][c:14]([O:17][C:18](*)=[O:19])[cH:15][cH:16]2)[cH:6][cH:7]1`

`[O-:20][H:21]`

### Modelling assumptions

The polymer is taken as a regular linear bisphenol-A polycarbonate chain.

Alkaline aqueous solution is represented by a hydroxide ion plus bulk water supplied as the aqueous medium; the alkali cation is treated as a spectator.

The user did not specify temperature, concentration, or pressure.

## Retained pathway

![Retained steps](path.svg)

Each row shows the participating species. The engine checked these edits against the material pool. It did not establish kinetics, chemical preference or agreement with the original question.

1. **Closed-shell 3-centre relay** · C18–O19 2→1 · Form C18–O20 · O19 charge 0→-1 · O20 charge -1→0

2. **Closed-shell 3-centre relay** · Break O17–C18 · C18–O19 1→2 · O17 charge 0→-1 · O19 charge -1→0

### Declared endpoint

- cleaved · `[c][O:1][C:2](=[O])[O]`
- chain · `[c][O-;H0]`

## Computation

no new calculation

## First answer

A plausible two-step alkaline hydrolysis sequence was accepted and verified.

**Verified pathway**
1. **Hydroxide addition to the carbonate carbonyl.** Hydroxide O20 attacks carbonate carbon C18. The C18=O19 π bond becomes a C18–O19 single bond, forming a tetrahedral intermediate; O20 becomes neutral and O19 carries negative charge. This is a closed-shell three-centre relay, and the engine recorded the bond change C18–O19 2→1 and formation of C18–O20 0→1.
2. **Collapse with phenoxide expulsion.** The O19 lone pair reforms C18=O19 while the C18–O17 σ bond breaks. O17 retains the electron pair and becomes the phenoxide oxygen; the negative charge moves from O19 to O17. The engine recorded O17–C18 1→0 and C18–O19 1→2.

**Structural verification**
- `confirm_path` confirmed the declared carbonate cleavage: broken bond **[17,18]** in the carbonate linkage.
- It also confirmed the required phenoxide terminus: aromatic carbon **14** remains bonded to oxygen **17**, which is now O⁻ with no hydrogen.
- The phenoxide-bearing fragment is `mol_4`; the other product is the carbonate/hydrogen-carbonate-containing chain fragment.

**Operation record**
- Accepted elementary steps: **2**
- Chain expansion: **1**
- Added supplies: **0**
- Withdrawals: **0**
- Rejected step checks: **0**
- Confirmation: **confirmed**

This establishes a reasonable polar route in the recorded aqueous medium. The engine verified bonds, electron bookkeeping and the declared endpoint; it did not evaluate an activation barrier, solvation by bulk water beyond the recorded medium, counterion effects, competing hydrolysis sites, or subsequent hydrolysis of the remaining carbonate monoester to carbonate and another phenoxide.
