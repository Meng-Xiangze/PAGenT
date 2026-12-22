# 52 · Thermal oxidation of PMMA

[All cases](../README.md)  ·  [Operation record](record.json)  ·  [← 51](../51/README.md)  ·  [53 →](../53/README.md)

**Answered** · declared target matched · 8 requests

## Original question

Poly(methyl methacrylate) (PMMA), repeating unit –CH2–C(CH3)(COOCH3)–, undergoes thermo-oxidative aging in air in the dark, with no irradiation. Propose a plausible elementary pathway that forms a hydroperoxide group (C–OOH) on the PMMA backbone. The hydroperoxide must still be on the polymer at the end.

## Retained pathway

![Retained events in sequence](path.svg)

Brackets with ‡ show proposed bond changes. Electronic labels describe the proposed states.

## First answer

A plausible dark thermo-oxidative route is a two-step radical sequence on a backbone methylene carbon.

1. **Thermal initiation by H abstraction from the PMMA backbone**\
   A triplet O₂ molecule abstracts one H from a backbone –CH₂– carbon (C1 in the pool). The C1–H bond breaks, O8–H forms, and the O–O π component is lost. This produces:
   - a PMMA backbone radical at C1, now bearing one H and bonded to two backbone carbons;
   - a hydroperoxyl radical, HOO•, with the unpaired electron on the terminal oxygen O9.\
   The radicals are left as separate species after this step; cleavage and trapping were not combined.

2. **Radical recombination to the polymer-bound hydroperoxide**\
   The backbone radical C1 and HOO• oxygen O9 recombine to form the C1–O9 σ bond. Both unpaired electrons are removed. The product contains\
   **–C1(H)–O9–O8–H**, i.e. a C–OOH group attached directly to the PMMA backbone while both chain continuations remain attached. The hydroperoxide is therefore still on the polymer.

The verified endpoint matched the required chain motif `[C&H1](-C)(-C)-[O&H0]-[O&H1]` through atoms **C1, C2, O8, O9, C14**.\

Operation record: **2 committed steps, 1 chain expansion, 0 added supplies, 0 withdrawals, 0 rejected step checks**; the photon limit remained **0**. Both steps are linked to the endpoint, with no unlinked cleavage or photon step.

Limits and uncertainties:
- The engine verifies connectivity, electron bookkeeping and the declared endpoint, not barriers or kinetics.
- Direct H abstraction from PMMA by ground-state O₂ is a viable formal initiation route in this minimal pool, but its thermal barrier was not calculated; real aging may be initiated by background radicals or impurity-derived species.
- Triplet O₂ starts the sequence, whereas recombination requires a singlet radical pair; spin relaxation and cage effects in solid PMMA are not verified by the engine. Gas-phase alkyl-radical/HOO• association is only an analogy and does not establish the barrier or spin dynamics in this polymer.
- Alternative propagation such as C• + O₂ → C–OO• followed by H transfer was not tested and is not excluded.

<details>
<summary>Starting pool, declared endpoint and event ledger</summary>

### Starting pool

Submitted SMILES · `[*:1]CC(C)(C(=O)OC)[*:2].O=O`

Mapped structures in the initial material pool

`*[CH2:1][C:2](*)([CH3:3])[C:4](=[O:5])[O:6][CH3:7]`

`[O:8]=[O:9]` · X3Sigma_g-

### Modelling assumptions

Air is represented by molecular O2 as the oxidant supply.

The polymer is treated as a regular head-to-tail PMMA chain; the hydroperoxide site is not fixed in advance.

The dark condition means no photoexcitation; initiation is by thermal/background radical processes.

### Declared endpoint

- chain · `[C&H1](-C)(-C)-[O&H0]-[O&H1]`

### Event ledger

1. **Radical 3-centre relay** · O8–O9 2→1 · Form O8–H17 · C1 implicit H 2→1 · C1 unpaired e⁻ 0→1 · O9 unpaired e⁻ 0→1 · O8–O9 triplet→∅
2. **Homolysis ↔ recombination** · Form C1–O9 · C1 unpaired e⁻ 1→0 · O9 unpaired e⁻ 1→0

</details>
