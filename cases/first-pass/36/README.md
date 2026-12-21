# Case 36

[All questions](../README.md) · [Operation record](record.json)

**reported** · declared target matched · 9 requests

## Original question

A cellulose acetate film is stored in moist air. Acetic acid has already formed. Propose a plausible elementary pathway by which that acetic acid leads to cleavage of another acetate side group, releasing a free acetic acid molecule and leaving a hydroxyl group on the chain.

## Starting pool

Submitted SMILES · `*[C@@H]1O[C@H](COC(C)=O)[C@@H](O*)[C@H](OC(C)=O)[C@H]1OC(C)=O.CC(=O)O.O.O=O`

Mapped structures in the initial material pool

`*[C@@H:1]1[O:2][C@H:3]([CH2:4][O:5][C:6]([CH3:7])=[O:8])[C@@H:9]([O:10]*)[C@H:11]([O:12][C:13]([CH3:14])=[O:15])[C@H:16]1[O:17][C:18]([CH3:19])=[O:20]`

`[CH3:21][C:22](=[O:23])[O:24][H:28]`

`[O:25]([H:29])[H:30]`

`[O:26]=[O:27]` · X3Sigma_g-

### Modelling assumptions

The cellulose acetate segment is represented by one β-D-anhydroglucose residue carrying acetate esters at C2, C3 and C6, with open glycosidic continuations at C1 and C4.

Moist air is represented as water plus triplet O2; O2 is a spectator for the deacetylation step.

The preformed acetic acid is a separate molecule and acts as a proton shuttle/catalyst rather than being consumed in the net reaction.

The new hydroxyl oxygen is assumed to come from water, while the released acetic acid retains the cleaved acetate acetyl group.

## Retained pathway

![Retained steps](path.svg)

Each row shows the participating species. The engine checked these edits against the material pool. It did not establish kinetics, chemical preference or agreement with the original question.

1. **6-centre cyclic concerted** · C18–O20 2→1 · Form C18–O25 · Form O20–H28 · Break O24–H28 · Form O24–H30 · Break O25–H30

2. **6-centre cyclic concerted** · Break O17–C18 · Form O17–H30 · C18–O20 1→2 · Break O20–H28 · Form O24–H28 · Break O24–H30

### Declared endpoint

- cleaved · `[CH3][C:1](=[O])[O:2][C]`
- chain · `[O&H1]-C`
- free · `CC(=O)O`

## Computation

no new calculation

## First answer

The pathway was completed and `confirm_path` verified it (`path_id` 9683a51fb1d2; 2 elementary steps, 0 expansions, 0 supplements, 0 withdrawals, 0 rejected checks).

**Mechanism proposed**

Starting motif: one acetate side group on the cellulose-acetate residue, chain–C16–O17–C18(=O20)–C19, plus a separate preformed acetic acid (C21–C22(=O23)–O24–H28), water (O25, H29, H30) and spectator triplet O2. The recorded medium is gas; the film/moist-air setting is represented by water plus O2.

1. **Water addition to the acetate carbonyl, relayed by acetic acid.**\
   A neutral six-centre relay O25–C18–O20–H28–O24–H30 operates. Water O25 forms C18–O25; the C18=O20 π bond is reduced to a single bond; water's H30 moves to the acid O24; and the acid's H28 moves to O20. This gives a neutral tetrahedral intermediate at C18 bearing O17 (chain), O20–H28, O25–H29 and C19. Verified atom changes: C18–O20 2→1, C18–O25 0→1, O20–H28 0→1, O24–H28 1→0, O24–H30 0→1, O25–H30 1→0. All atoms stay neutral and closed-shell.

2. **C–O elimination with the second proton relay.**\
   A second neutral six-centre relay O17–C18–O20–H28–O24–H30 cleaves the ester C18–O17 bond. H30 moves from O24 to O17, O20–H28 returns to O24, and C18=O20 is restored. Verified changes: C18–O17 1→0, O17–H30 0→1, C18–O20 1→2, O20–H28 1→0, O24–H28 0→1, O24–H30 1→0.

**Resulting products**

- The original preformed acetic acid (atoms 21–24, 28) is regenerated unchanged: it acted as a proton shuttle, not a consumed reactant.
- One new free acetic acid molecule is produced from the cleaved acetyl fragment plus water: C19–C18(=O20)–O25–H29, i.e. CC(=O)O. `confirm_path` recorded before = 1, after = 2 acetic acid molecules.
- The cellulose chain retains its backbone and now carries C16–O17–H30, a hydroxyl group (verified chain motif [O&H1]–C).
- Endpoint cleavage verified at bond [17, 18]; other acetate side groups and O2 are unchanged.

**Qualifications**

The engine verified bond orders, connectivity, electron bookkeeping, neutrality and the recorded structural target. It did not verify barrier heights, conformational accessibility of the two six-centre rings in an amorphous or crystalline film, or kinetics. No DFT was run. Alternative stepwise ionic or four-centre routes were not excluded by the tool; the gas-phase record and the exchangeability of the tracked hydrogens mean the specific proton labels are bookkeeping rather than an observable isotope pathway.
