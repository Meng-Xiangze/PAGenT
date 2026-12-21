# Case 44

[All questions](../README.md) · [Operation record](record.json)

**reported** · declared target matched · 7 requests

## Original question

Consider polyethylene (PE) heated in air without irradiation. Propose a plausible sequence of elementary reactions that forms a hydroperoxide group (–OOH) on the polymer.

## Starting pool

Submitted SMILES · `*CC*.O=O`

Mapped structures in the initial material pool

`*[CH2:1][CH2:2]*`

`[O:3]=[O:4]` · X3Sigma_g-

### Modelling assumptions

Polyethylene is modeled as a regular linear -CH2- chain with unspecified continuation at both ends.

Air is represented by triplet O2; N2 and other air components are treated as inert and omitted.

No irradiation means initiation occurs by trace radicals/defects or thermal weak-bond homolysis rather than photolysis.

The hydroperoxide location along the polyethylene chain is unrestricted.

## Retained pathway

![Retained steps](path.svg)

Each row shows the participating species. The engine checked these edits against the material pool. It did not establish kinetics, chemical preference or agreement with the original question.

1. **Radical 3-centre relay** · O3–O4 2→1 · Form O3–H5 · C1 implicit H 2→1 · C1 unpaired e⁻ 0→1 · O4 unpaired e⁻ 0→1 · O3–O4 triplet→∅

2. **Homolysis ↔ recombination** · Form C1–O4 · C1 unpaired e⁻ 1→0 · O4 unpaired e⁻ 1→0

### Declared endpoint

- chain · `[C&H1]-[O&H0]-[O&H1]`

## Computation

no new calculation

## First answer

Yes. A chemically plausible two-step radical-pair sequence is:

1. **Hydrogen abstraction by triplet O₂**
   - Triplet O₂ (O3–O4) abstracts a hydrogen from a polyethylene methylene carbon, C1.
   - The verified changes are: C1–H bond broken; an O–H bond formed to one oxygen; the O–O bond order reduced from 2 to 1; C1 becomes a carbon radical and the other oxygen remains a radical.
   - This produces a polymers carbon radical, –C•H–, and a hydroperoxyl radical, HO–O•.

2. **Radical recombination at oxygen**
   - The polymer carbon radical C1 and the terminal oxygen radical O4 combine, forming C1–O4.
   - Both unpaired electrons are paired, giving a closed-shell hydroperoxide group: C1–O4–O3–H5, i.e. a polymer bearing –C(H)(OOH)–.

The engine verified the endpoint motif `[C&H1]-[O&H0]-[O&H1]` as a hydroperoxide attached to the polyethylene chain. Both accepted steps feed that product, with **2 elementary steps**, **0 withdrawals**, **0 rejected step checks**, and no photons. The product is a singlet closed-shell species with normal valences, charge 0, and the original C–C chain and open continuation sites retained.

This is consistent with the general radical autoxidation picture: formation of a polymer radical, reaction with O₂, and generation of a polymer hydroperoxide. The exact pairing depicted here is a geminate radical-cage route: the same O₂ that acquired the abstracted hydrogen is captured by the adjacent polymer radical.

Remaining uncertainties:
- The pool represents the medium as **gas** and dark; real heated PE is a condensed-phase polymer where cage effects and O₂ diffusion matter.
- The direct abstraction of a strong C–H bond by ground-state O₂ is normally much slower than initiation by trace radicals or pre-existing defects. The calculation therefore establishes a structurally valid sequence, not the dominant thermal initiation rate.
- Competing pathways such as radical separation, H transfer back to reform C–H plus O₂, or peroxyl-radical attack on another chain segment are not excluded.
- No barrier, spin-crossing probability, temperature dependence, or branching ratio was verified by the engine.
