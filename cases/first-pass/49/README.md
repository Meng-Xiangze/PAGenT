# Case 49

[All questions](../README.md) · [Operation record](record.json)

**reported** · declared target matched · 7 requests

## Original question

Polylactic acid undergoes thermo-oxidative aging in air, in the dark. Propose a plausible elementary pathway that forms a hydroperoxide group (C–OOH) on a backbone methine carbon. The hydroperoxide must still be on the polymer chain at the end.

## Starting pool

Submitted SMILES · `[*][O:1][C:2]([H:6])([C:3]([H:7])([H:8])[H:9])[C:4](=[O:5])[*].O=O`

Mapped structures in the initial material pool

`*[O:1][C:2]([H:3])([C:4]([H:5])([H:6])[H:7])[C:8](*)=[O:9]`

`[O:10]=[O:11]` · X3Sigma_g-

### Modelling assumptions

Polylactic acid is represented by its regular linear repeat -O-CH(CH3)-C(=O)-.

Air is represented by triplet dioxygen as the reactive supply; nitrogen and other minor air components are omitted.

No water, peroxides, catalysts, or illumination are assumed beyond the stated dark thermo-oxidative aging.

The backbone methine carbon is the CH(CH3) carbon of PLA; replacing its sole hydrogen by OOH gives an H-free quaternary carbon bearing the hydroperoxide.

## Retained pathway

![Retained steps](path.svg)

Each row shows the participating species. The engine checked these edits against the material pool. It did not establish kinetics, chemical preference or agreement with the original question.

1. **Radical 3-centre relay** · Break C2–H3 · Form H3–O10 · O10–O11 2→1 · C2 unpaired e⁻ 0→1 · O11 unpaired e⁻ 0→1 · O10–O11 triplet→∅

2. **Homolysis ↔ recombination** · Form C2–O11 · C2 unpaired e⁻ 1→0 · O11 unpaired e⁻ 1→0

### Declared endpoint

- chain · `[O&X2]-[C&X4&H0](-[C&H3])(-[C&X3]=[O&X1])-[O&X2]-[O&X2&H1]`

## Computation

no new calculation

## First answer

A two-step, chain-retained hydroperoxide pathway was verified in the pool.

1. **H-atom transfer to triplet O₂.** The backbone methine C2–H3 bond is broken while H3 bonds to O10 of O₂; the O10=O11 double bond becomes a single bond. This gives a PLA backbone methine radical at C2 and an HOO• radical at O11.\
   - Broken: C2–H3 and one O=O π component\
   - Formed: O10–H3\
   - Radicals created on C2 and O11

2. **Radical recombination.** C2 and the distal oxygen O11 of HOO• form a C–O single bond. This installs C2–O11–O10–H3, i.e. a hydroperoxide directly on the backbone methine carbon.

The final structure retains both original polymer continuation sites: C2 remains bonded to the backbone ether O1 and carbonyl C8, and now also bears –OOH. The confirmed endpoint was the chain motif\
`[O]-[C](CH3)(C=O)-O-OH`, so the hydroperoxide is not a detached small-molecule product.

This is a proposed radical mechanism, not a barrier calculation. The engine verified the bond changes, electron bookkeeping, and chain-retained product over **2 accepted elementary steps**, with **0 withdrawals and 0 rejected step checks**. A key unresolved issue is spin: step 1 starts from triplet O₂ and produces two radical centres, and the engine leaves their spin coupling unassigned; formation of closed-shell hydroperoxide from a triplet-correlated radical pair would require spin relaxation or another spin-allowed route. Dark thermal aging supplies no photon, and no DFT barrier or alternative initiation pathway was tested. Pre-existing polymer radicals or other defects could instead initiate the same C2 radical/HOO• intermediates; this pathway does not establish which initiation dominates.
