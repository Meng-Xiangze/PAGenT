# Case 70

[All questions](../README.md) · [Operation record](record.json)

**reported** · declared target matched · 9 requests

## Original question

Bisphenol A polycarbonate is irradiated with ultraviolet light in the absence of oxygen. The sample is dry, and no water, acid or base is present. Propose a plausible elementary pathway for the photo-Fries rearrangement that forms a phenyl salicylate unit in the polymer. The phenyl salicylate unit must still be in the polymer at the end.

## Starting pool

Submitted SMILES · `[*:1]OC(=O)Oc1ccc(C(C)(C)c2ccc([*:2])cc2)cc1`

Mapped structures in the initial material pool

`*[O:1][C:2](=[O:3])[O:4][c:5]1[cH:6][cH:7][c:8]([C:9]([CH3:10])([CH3:11])[c:12]2[cH:13][cH:14][c:15](*)[cH:16][cH:17]2)[cH:18][cH:19]1`

### Modelling assumptions

The written window is one repeat of linear bisphenol A polycarbonate, with both chain continuations retained as * ports.

The specified UV irradiation is taken as illumination without a stated finite photon dose.

Because the sample is dry and oxygen-free, no water or O2 is included in the pool.

## Retained pathway

![Retained steps](path.svg)

Each row shows the participating species. The engine checked these edits against the material pool. It did not establish kinetics, chemical preference or agreement with the original question.

1. **Homolysis ↔ recombination** · Break C2–O4 · C2 unpaired e⁻ 0→1 · O4 unpaired e⁻ 0→1

2. **Radical 3-centre relay** · Form O4–H20 · O4 unpaired e⁻ 1→0 · C6 implicit H 1→0 · C6 unpaired e⁻ 0→1

3. **Homolysis ↔ recombination** · Form C2–C6 · C2 unpaired e⁻ 1→0 · C6 unpaired e⁻ 1→0

### Declared endpoint

- cleaved · `[C:1](=[O])([O])[O:2][c]`
- chain · `[O&H1]-c:c-C(=O)-O`

## Computation

no new calculation

## First answer

The verified pathway is the photo-Fries cleavage/recombination sequence recorded as path `7e9408367589` (3 accepted elementary steps, 0 expansions, 0 supplies, 0 withdrawals, 0 rejected step checks).

1. **Photoinduced homolysis of the aryl carbonate.**\
   One photon is recorded at step 1. The bond between carbonyl carbon **C2** and phenolic oxygen **O4** (order 1) is broken. Both fragments become radicals: **C2•** on the carbonate side and **O4•** on the phenylene–BPA–arylene side. The C2–O4 bond is the required bond lost from the carbonate linkage.

2. **Intramolecular ortho H-atom relay.**\
   The phenoxy radical **O4•** abstracts the ortho hydrogen **H20** from aromatic carbon **C6**. This forms **O4–H20** and leaves the radical at **C6**. No external proton donor, water, acid or base is used.

3. **Radical recombination at the ortho carbon.**\
   The acyl radical **C2•** and the ring radical **C6•** combine to form the new **C2–C6** sigma bond. Both radicals are consumed. The resulting aromatic ring carries **–OH** at C5 (through O4–H20) ortho to the ester carbonyl **C2(=O3)–O1**, which is the phenyl salicylate motif.

The confirmed endpoint checks are:

- Required cleavage matched: **C2–O4** has no bond in the final pool.
- Required salicylate chain matched: an ortho-hydroxy aromatic unit bearing **C(=O)–O** was found.
- The whole conversion stays in the same connected polymer repeat at the end: both original chain continuation sites **s1** and **s2** remain on the final single molecule. The temporary two-fragment stage is the radical pair seen in the finite repeat window, and recombination restores a single polymer-bound unit. No free salicylate molecule is produced.

What is and is not established: the engine verified bond changes, atom/charge balance, radical bookkeeping and the declared structural endpoint. It did **not** verify photon absorption, excited-state evolution, radical-pair spin coupling or a kinetic barrier. The sampled O4···C6 distance (about 2.36 Å) is only a geometric sanity clue for the intramolecular relay. A different route through an ortho-cyclohexadienone followed by tautomerization was not tested here and is not claimed to be excluded.
