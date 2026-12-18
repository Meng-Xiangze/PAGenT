# Case 49

[All questions](../README.md) · [Operation record](record.json)

**reported** · declared target matched · 12 requests

## Original question

Polylactic acid undergoes thermo-oxidative aging in air, in the dark. Propose a plausible elementary pathway that forms a hydroperoxide group (C–OOH) on a backbone methine carbon. The hydroperoxide must still be on the polymer chain at the end.

## Starting pool

Submitted SMILES · `[*:1]OC(C)C(=O)[*:2].O=O`

Mapped structures in the initial material pool

`*[O:1][CH:2]([CH3:3])[C:4](*)=[O:5]`

`[O:6]=[O:7]` · X3Sigma_g-

### Modelling assumptions

Polylactic acid is represented by the regular linear repeat -O-CH(CH3)-C(=O)-, whose methine carbon is the CH bearing the methyl group.

Air is modeled as a supply of triplet molecular oxygen (O=O); other air components and water are not included.

Dark conditions mean no photochemical initiation, while thermal radical processes remain allowed.

Only polymer-bound hydroperoxide formation is required; radical initiation, propagation, termination and inferred co-products are left unrestricted.

## Retained pathway

![Retained steps](path.svg)

Each row shows the participating species. The engine checked these edits against the material pool. It did not establish kinetics, chemical preference or agreement with the original question.

1. **Radical 3-centre relay** · O6–O7 2→1 · Form O6–H20 · C2 implicit H 1→0 · C2 unpaired e⁻ 0→1 · O7 unpaired e⁻ 0→1 · O6–O7 triplet→∅

2. **Homolysis ↔ recombination** · Form C2–O18 · O18–O19 2→1 · C2 unpaired e⁻ 1→0 · O19 unpaired e⁻ 0→1 · O18–O19 triplet→∅

3. **Radical 3-centre relay** · Form O19–H21 · C14 implicit H 1→0 · C14 unpaired e⁻ 0→1 · O19 unpaired e⁻ 1→0

### Declared endpoint

- chain · `[C;X4;H0]([O;X2][O;X2;H1])([CH3])([O;X2][#6])[C;X3](=[O;X1])[O;X2][#6]`

## Computation

no new calculation

## First answer

A three-step elementary sequence is verified and retained the hydroperoxide on the PLA backbone.

**Mechanism (verified atom changes)**

1. **Hydrogen abstraction from the backbone methine by triplet O₂.**\
   Triplet O₂ (O6–O7) abstracts H20 from methine C2 through a three-centre radical relay:
   - C2–H20: 1 → 0
   - O6–O7: 2 → 1
   - O6–H20: 0 → 1\
   Products: polymer radical at C2 and hydroperoxyl radical HO–O7•. The O2 electronic term becomes unspecified after this radical step; the radical-pair spin coupling was not assigned.

2. **O₂ capture by the polymer radical.**\
   A second triplet O₂ molecule (O18–O19, supplied as additional air oxygen) adds at C2:
   - C2–O18: 0 → 1
   - O18–O19: 2 → 1\
   The unpaired electron ends on O19, giving the chain-bound peroxyl radical C2–O18–O19•. This is the verified analogue of radical capture of O₂ to give ROO•; no free superoxide is invoked.

3. **Hydrogen transfer from a neighbouring polymer methine to the peroxyl radical.**\
   O19• abstracts H21 from the adjacent lactyl methine C14 via a three-centre radical relay:
   - C14–H21: 1 → 0
   - O19–H21: 0 → 1\
   This produces C2–O18–O19–H21, a hydroperoxide on the backbone methine, and leaves a new polymer radical at C14.

**Endpoint check**

`confirm_path` succeeded with one matched chain requirement. The matched product contains C2 bonded to O1–C11, CH₃ C3, carbonyl C4(=O5)–O15–C14, and the hydroperoxide O18–O19–H21. Both chain continuation sites (s1 at O10 and s2 at C16) remain, so the hydroperoxide is still on the polymer chain.

**Operation record**

- 3 accepted elementary steps
- 2 chain expansions
- 1 additional O₂ supply
- 0 withdrawals; 0 rejected step checks
- Dark condition retained; no photons were used.

**Limitations and unresolved points**

The connectivity and electron bookkeeping are verified, but kinetic dominance is not. The first step—direct H abstraction from a C–H bond by ground-state triplet O₂—is expected to be much slower than initiation from trace radicals or pre-existing hydroperoxides in real thermo-oxidative aging; no barrier calculation for that step was supplied. Radical-pair spin and cage recombination, and whether this route competes effectively with alternative initiation or termination channels, remain unverified. The engine confirmed only the declared structural endpoint and bond changes, not an energy barrier or exclusion of untested alternatives.
