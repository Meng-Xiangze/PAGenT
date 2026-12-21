# Case 50

[All questions](../README.md) · [Operation record](record.json)

**reported** · declared target matched · 10 requests

## Original question

Poly(vinyl chloride), repeating unit –CH2–CHCl–, undergoes thermo-oxidative aging in air in the dark, with no irradiation. Propose a plausible elementary pathway that forms a hydroperoxide group (C–OOH) on the PVC backbone. The hydroperoxide must still be on the polymer chain at the end.

## Starting pool

Submitted SMILES · `[*:1]CC(Cl)[*:2].O=O`

Mapped structures in the initial material pool

`*[CH2:1][CH:2](*)[Cl:3]`

`[O:4]=[O:5]` · X3Sigma_g-

### Modelling assumptions

The PVC chain is represented by one regular -CH2-CHCl- repeat with open continuation ports; its actual degree of polymerization and tacticity are unspecified.

Air is modeled by an explicit triplet dioxygen supply; no water or other medium is added because the request does not state one.

The required hydroperoxide is on a backbone carbon; no specific chain-end or side-chain site is intended.

## Retained pathway

![Retained steps](path.svg)

Each row shows the participating species. The engine checked these edits against the material pool. It did not establish kinetics, chemical preference or agreement with the original question.

1. **Radical 3-centre relay** · O4–O5 2→1 · Form O4–H8 · C1 implicit H 2→1 · C1 unpaired e⁻ 0→1 · O5 unpaired e⁻ 0→1 · O4–O5 triplet→∅

2. **Homolysis ↔ recombination** · Form C1–O6 · O6–O7 2→1 · C1 unpaired e⁻ 1→0 · O7 unpaired e⁻ 0→1 · O6–O7 triplet→∅

3. **Radical 3-centre relay** · O4–O5 1→2 · Break O4–H8 · Form O7–H8 · O5 unpaired e⁻ 1→0 · O7 unpaired e⁻ 1→0 · O4–O5 ∅→unknown

### Declared endpoint

- chain · `C-O-[O&H1]`

## Computation

no new calculation

## First answer

The confirmed path is a neutral radical chain sequence in the dark (no photons). The engine accepted all three elementary steps and verified the chain endpoint **C–O–[O&H]** on the PVC molecule.

### Verified pathway

Initial PVC repeat: backbone atoms **C1** (the CH₂ carbon, open at s1) and **C2** (the CHCl carbon, open at s2), with Cl3. Triplet O₂ is O4–O5. A second triplet O₂, O6–O7, was added as the air supply required for propagation.

1. **Initiation / H abstraction from the backbone**\
   O4 of triplet O₂ abstracts a hydrogen from C1. Verified edits: C1–H → 0, O4–O5 2 → 1, O4–H → 1. This gives the backbone radical **C1•** and hydroperoxyl radical **H–O4–O5•** (the hydrogen becomes H8). This is the slow, high-barrier initiation step expected for direct attack of triplet O₂ on a saturated C–H bond.

2. **Backbone radical capture of O₂**\
   C1• adds to O6 of the second O₂ molecule. Verified edits: C1–O6 0 → 1 and O6–O7 2 → 1, quenching the C1 radical and leaving the terminal O7 radical. The product is the chain-bound secondary peroxyl radical **C1–O6–O7•**. This is the standard radical capture of O₂ and keeps the polymer backbone intact.

3. **Chain transfer to give the hydroperoxide**\
   Terminal peroxyl O7• abstracts H8 from H–O4–O5•. Verified edits: O4–H8 1 → 0, O7–H8 0 → 1, and O4–O5 1 → 2. The products are **C1–O6–O7–H8**, i.e. a backbone **C–OOH**, plus regenerated **O4=O5**.

Thus the net transformation is effectively one backbone C–H bond converted to **C–OOH**, while the first O₂ molecule is regenerated and the second provides the hydroperoxide oxygens. The PVC chain retains both open continuation sites s1 and s2; no backbone C–C bond is broken.

### Verification and limitations

- Operations: **3 accepted steps, 0 expansions, 1 supplemented O₂, 0 withdrawals, 0 rejected steps**. One initial check was deferred and then retried after the supply receipt; it was not a rejected or withdrawn step.
- Endpoint check matched atoms **C1–O6–O7** for **C–O–[O&H]**, and all three product steps trace back to that same chain-bound hydroperoxide.
- No DFT or barrier calculation was run. The engine checked connectivity, bond/electron bookkeeping and the declared endpoint, not kinetics.
- The direct O₂/H-abstraction step is expected to be slow; real PVC aging may initiate more readily from defects, impurities or prior dehydrochlorination, none of which were modeled here.
- The final O₂ molecule is written as a closed-shell O=O, but its electronic term was left **unknown** by the engine. Radical-pair spin and cage effects were not resolved.
- The hydroperoxide is placed on the methylene-derived C1 site; an otherwise plausible attack at the CHCl carbon was not tested, and no claim is made that the engine excluded it.
