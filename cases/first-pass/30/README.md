# Case 30

[All questions](../README.md) · [Operation record](record.json)

**reported** · declared target matched · 7 requests

## Original question

Consider bisphenol-A polycarbonate undergoing hydrolysis in alkaline aqueous solution. Propose a plausible sequence of elementary reactions that cleaves a carbonate linkage and gives a polymer fragment bearing a phenoxide terminus.

## Starting pool

Submitted SMILES · `[*:1]Oc1ccc(cc1)C(C)(C)c1ccc(cc1)OC(=O)[*:2].[OH-].O`

Mapped structures in the initial material pool

`*[O:1][c:2]1[cH:3][cH:4][c:5]([C:8]([CH3:9])([CH3:10])[c:11]2[cH:12][cH:13][c:14]([O:17][C:18](*)=[O:19])[cH:15][cH:16]2)[cH:6][cH:7]1`

`[O-:20][H:22]`

`[O:21]([H:23])[H:24]`

### Modelling assumptions

The alkaline medium is represented by hydroxide ion (OH-) in bulk water.

The polymer is treated as a regular linear bisphenol-A polycarbonate chain, and one repeat period is shown with open continuation sites.

The requested cleavage is taken as acyl-oxygen cleavage of a carbonate C-OAr bond to give a phenoxide terminus on the BPA-containing polymer fragment.

No illumination or oxygen electronic state was specified.

## Retained pathway

![Retained steps](path.svg)

Each row shows the participating species. The engine checked these edits against the material pool. It did not establish kinetics, chemical preference or agreement with the original question.

1. **Closed-shell 3-centre relay** · C18–O19 2→1 · Form C18–O20 · O19 charge 0→-1 · O20 charge -1→0

2. **Closed-shell 3-centre relay** · Break O17–C18 · C18–O19 1→2 · O17 charge 0→-1 · O19 charge -1→0

### Declared endpoint

- cleaved · `[C:1](=[O])-[O:2]-c`
- chain · `[O&-&H0]-c`

## Computation

no new calculation

## First answer

A plausible two-step alkaline hydrolysis is:

1. **Hydroxide addition to the carbonate carbonyl.**\
   Hydroxide oxygen O20 attacks carbonate carbon C18. The C18=O19 π bond becomes a single bond, placing the negative charge on O19:
   \[
   \ce{C18=O19 + OH^- -> C18-O19^- \quad (with new C18-O20H)}
   \]
   This gives a tetrahedral monoanionic carbonate intermediate. The verified edit was C18–O19 \(2\to1\) and C18–O20 \(0\to1\), with O19 \(0\to-1\) and O20 \(-1\to0\).

2. **Collapse with aryloxide expulsion.**\
   O19 reforms the C=O bond while the carbonate C18–O17 bond breaks. The bonding electrons remain on O17, so O17 becomes an anionic phenoxide oxygen still bonded to aromatic C14:
   \[
   \ce{C18-O17 -> C18=O19 + O17^-}
   \]
   The verified edit was C18–O17 \(1\to0\), C18–O19 \(1\to2\), and O17 \(0\to-1\).

**Confirmed outcome.** The engine matched the required carbonate cleavage to broken bond C17–C18? More precisely, to the pair **[17, 18]**, and matched a phenoxide terminus as O17 bonded to aromatic C14. The products are:

- a BPA-containing polymer fragment ending in \(\ce{Ar-O^-}\) at O17; and
- a neutral carbonic-acid-derived acyl fragment containing C18, O19, O20 and H22, with its polymer continuation site retained.

The run used **2 accepted steps, 0 expansions, 0 supplemental molecules, 0 withdrawals and 0 rejected step checks**. Water remained a spectator; hydroxide was the nucleophile. The endpoint confirmed structural connectivity and charge/electron bookkeeping only. No barriers or energetic preference were computed, and alternative pathways were not excluded. In strongly alkaline water the phenoxide terminus is reasonable, although proton transfer from water could subsequently give phenol under less basic conditions.
