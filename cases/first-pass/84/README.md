# Case 84

[All questions](../README.md) · [Operation record](record.json)

**reported** · declared target matched · 19 requests

## Original question

Poly(ethylene terephthalate) (PET), repeating unit –O–CH2CH2–O–C(=O)–C6H4–C(=O)–, is exposed to superoxide anion (O₂•⁻) in the dark. Superoxide anion is in unlimited supply. Propose a plausible elementary pathway that cleaves a backbone ester linkage and leaves a carboxylate chain end (–C(=O)O⁻). The carboxylate chain end must still be on a PET fragment at the end.

## Starting pool

Submitted SMILES · `[*:1]OCCOC(=O)c1ccc(cc1)C(=O)[*:2].[O-][O]`

Mapped structures in the initial material pool

`*[O:1][CH2:2][CH2:3][O:4][C:5](=[O:6])[c:7]1[cH:8][cH:9][c:10]([C:13](*)=[O:14])[cH:11][cH:12]1`

`[O-:15][O:16]`

### Modelling assumptions

The written PET repeat is a regular linear chain; one repeat is enough to expose the backbone ester bond, while * marks the two continuations.

Superoxide is represented as [O-][O] (radical anion) and its 'unlimited supply' means further superoxide molecules may be introduced as needed; it is not a product requirement.

No water, oxygen, sensitizer or light is added unless the elementary step itself generates a species; dark conditions are taken literally.

The PET window is not capped; both asterisks remain polymer continuations.

## Retained pathway

![Retained steps](path.svg)

Each row shows the participating species. The engine checked these edits against the material pool. It did not establish kinetics, chemical preference or agreement with the original question.

1. **Radical 3-centre relay** · C5–O6 2→1 · Form C5–O16 · O6 unpaired e⁻ 0→1 · O16 unpaired e⁻ 1→0

2. **Homolysis ↔ recombination** · Break O4–C5 · O4 unpaired e⁻ 0→1 · C5 unpaired e⁻ 0→1

3. **Radical 3-centre relay** · C5–O6 1→2 · Break C5–O16 · O6 unpaired e⁻ 1→0 · O16 unpaired e⁻ 0→1

4. **Homolysis ↔ recombination** · Form C5–O16 · C5 unpaired e⁻ 1→0 · O16 unpaired e⁻ 1→0

5. **Homolysis ↔ recombination** · Break O15–O16 · O15 unpaired e⁻ 0→1 · O16 unpaired e⁻ 0→1

6. **Homolysis ↔ recombination** · Form O4–O15 · O4 unpaired e⁻ 1→0 · O15 unpaired e⁻ 1→0

7. **Single-electron transfer** · O15 charge -1→0 · O15 unpaired e⁻ 0→1 · O16 charge 0→-1 · O16 unpaired e⁻ 1→0

### Declared endpoint

- cleaved · `[C:1](=[O])[O:2]`
- chain · `c-C(=O)-[O&-]`

## Computation

no new calculation

## First answer

## Proposed verified elementary pathway

In the dark, with no photons, no added water, and no additional superoxide molecules needed, one superoxide anion cleaves one backbone ester bond of PET. The engine confirmed the declared endpoint: **C5–O4 is broken**, and a **carboxylate chain end `c–C(=O)–O⁻` remains on the aromatic PET fragment**.

### Atom-level steps

Atom numbering from the established pool: PET carbonyl carbon **C5**, carbonyl oxygen **O6**, original ester oxygen **O4**, superoxide oxygens **O15(-)** and **O16(•)**.

1. **Superoxide radical addition to the carbonyl** — radical 3-centre relay.\
   O16 forms a bond to C5 while C5=O6 is reduced to C5–O6; the unpaired electron shifts from O16 to O6. O15 remains as the peroxide charge-bearing oxygen.

2. **Homolysis of the backbone ester C5–O4 bond** — homolysis/recombination.\
   This is the cleavage matched to endpoint `cleaved`. O4 and C5 become radicals, separating the ethylene-glycol-derived PET fragment from the aromatic PET fragment.

3. **β-Scission/re-formation of the carbonyl** — radical 3-centre relay.\
   O6–C5 becomes a double bond again while the C5–O16 bond breaks. This regenerates superoxide O16–O15 and leaves an acyl radical at C5 on the aromatic PET fragment.

4. **Radical recombination of C5• with O16•** — homolysis/recombination in reverse.\
   Forms C5–O16, giving an acyl peroxide anion `C5(=O6)–O16–O15⁻`.

5. **O15–O16 homolysis** — homolysis/recombination.\
   Gives the acyloxy radical at O16 on the aromatic PET fragment and an oxygen radical anion O15⁻.

6. **Radical recombination of O4• with O15⁻** — homolysis/recombination in reverse.\
   Forms O4–O15 on the ethylene-glycol-derived PET fragment, producing an alkyl peroxide anion.

7. **Single-electron transfer O15 → O16** — single-electron transfer.\
   O15⁻ becomes a neutral peroxy radical (`–O4–O15•`) on the ethylene-glycol fragment, while O16 becomes **O16⁻** attached to C5. The final aromatic PET fragment therefore contains **C5(=O6)–O16⁻**, the required carboxylate chain end.

### Final confirmed structures

- **Aromatic PET fragment, mol_13:** retains the aromatic ring and the second ester carbonyl; the cleaved end is now **C5(=O6)–O16⁻**.\
  The endpoint chain match uses atoms **[5, 6, 7, 16]**, with C5–O6 double and C5–O16 single bearing charge −1 on O16. C5–C7 is retained, so the carboxylate remains on a PET fragment.

- **Ethylene-glycol-derived PET fragment, mol_12:** retains O4 and the O–CH₂CH₂ backbone, now extended as **–O4–O15•**, a neutral alkylperoxy radical.

- **Original ester bond C5–O4:** remains absent.

### Engine accounting

- Confirmed path: **`confirmed: true`**, `endpoint_verified: true`
- Cleavage match: **bond [4, 5]**, broken in step 2
- Chain match: **atoms [5, 6, 7, 16]**
- Product steps linked: **1–7**
- Operations: **7 committed steps, 0 expansions, 0 supplies, 0 rejected step checks, 1 withdrawal**
- The withdrawal was only a discarded draft proposal for C5–O6 homolysis; it was **not a rejected chemical step**. The path was refined using the radical 3-centre step instead.
- No unlinked cleavages and no photon steps.

### Mechanistic qualification

The engine verifies connectivity, charge/electron bookkeeping, and the declared structural endpoint. It does **not** establish activation barriers, cage lifetimes, spin coupling, or whether this radical chain is kinetically faster than other dark superoxide pathways. In particular, steps 2, 3, and 5 involve unassigned spin coupling among radical centres, and step 7 is formulated as electron transfer between two caged fragments. Those are plausible elementary proposals but remain subject to experimental or computational verification.
