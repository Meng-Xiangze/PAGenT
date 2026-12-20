# Case 77

[All questions](../README.md) · [Operation record](record.json)

**reported** · declared target matched · 11 requests

## Original question

Polyamide 6 (PA6, nylon 6), repeating unit –(CH2)5–C(=O)–NH–, is exposed to hydroxyl radicals (HO•) in air. The hydroxyl radicals are in unlimited supply. Propose a plausible elementary pathway, initiated by HO•, that forms an N-vicinal backbone hydroperoxide, that is a –CH(OOH)–NH–C(=O)– group on the polyamide chain. The hydroperoxide must still be on the PA6 chain at the end.

## Starting pool

Submitted SMILES · `[*][NH:1][CH2:2][CH2:3][CH2:4][CH2:5][CH2:6][C:7](=[O:8])[*].O=O.[OH]`

Mapped structures in the initial material pool

`*[N:1]([CH2:2][CH2:3][CH2:4][CH2:5][CH2:6][C:7](*)=[O:8])[H:12]`

`[O:9]=[O:10]` · X3Sigma_g-

`[O:11][H:13]`

### Modelling assumptions

Air is represented by molecular oxygen O=O, with unlimited HO• as stated by the user.

The PA6 is modeled as a regular linear chain using one –NH–(CH2)5–C(=O)– repeat; continuations are left open.

No temperature, pressure, solvent, or illumination was stated, so no additional condition is imposed.

The final hydroperoxide is assumed to be a covalent –CH(OOH)– group on the PA6 backbone; the OOH hydrogen may come from the medium or from radical/H-atom transfer.

## Retained pathway

![Retained steps](path.svg)

Each row shows the participating species. The engine checked these edits against the material pool. It did not establish kinetics, chemical preference or agreement with the original question.

1. **Radical 3-centre relay** · Form O11–H14 · C2 implicit H 2→1 · C2 unpaired e⁻ 0→1 · O11 unpaired e⁻ 1→0

2. **Homolysis ↔ recombination** · Form C2–O9 · O9–O10 2→1 · C2 unpaired e⁻ 1→0 · O10 unpaired e⁻ 0→1 · O9–O10 triplet→∅

3. **Radical 3-centre relay** · Form O10–H15 · C4 implicit H 2→1 · C4 unpaired e⁻ 0→1 · O10 unpaired e⁻ 1→0

### Declared endpoint

- chain · `[C&H1](-[N&H1]-C=O)(-O-[O&H1])-[C&H2]`

## Computation

no new calculation

## First answer

A three-step radical pathway was verified, and the final PA6 chain contains the required N-vicinal hydroperoxide.

**Verified elementary steps**

1. **HO• abstracts the N-vicinal C2–H.**\
   The hydroxyl radical O11 removes hydrogen H14 from C2, forming water and a C2-centred polymer radical.\
   - O11–H14 formed; C2–H14 broken\
   - O11 radical consumed; C2 radical generated

2. **Triplet O₂ adds to the C2 polymer radical.**\
   C2 bonds to O9 of O₂, giving a chain-bound peroxyl radical –CH(OO•)–NH–C(=O)–.\
   - C2–O9 formed\
   - O9–O10 bond order decreases from 2 to 1\
   - C2 radical consumed; terminal O10 remains radical

3. **Intramolecular 1,6-H transfer makes the hydroperoxide.**\
   H15 transfers from C4 to the terminal peroxyl oxygen O10.\
   - O10–H15 formed; C4–H15 broken\
   - O10 radical consumed; C4 radical generated\
   - The resulting group is C2–O9–O10–H, i.e. –CH(OOH)–

**Final structural outcome**

The confirmed motif is:

`[C&H1](-[N&H1]-C=O)(-O-[O&H1])-[C&H2]`

This corresponds to an intact PA6 backbone containing –CH(OOH)–NH–C(=O)–. The C–O–O–H group is covalently attached to the same polymer chain; the amide N–H and carbonyl are retained, and C3 remains a CH₂ group.

**Checks and limitations**

- Path confirmation succeeded: 3 steps, 0 expansions, 0 supplements, 0 withdrawals, and 0 rejected step checks.
- The first step released one water molecule; the second consumed one O₂ molecule.
- A carbon radical remains at C4. This is a radical-chain product, not a closed-shell quenched structure; further hydrogen donation or radical termination could quench it without removing the hydroperoxide.
- The sampled O10···C4 separation was 3.15 Å minimum (4.06 Å median) across generated conformers. This is geometric information only; no transition-state barrier was calculated.
- Alternatives such as intermolecular hydrogen donation to the peroxyl radical were not excluded. Spin/radical-pair effects and reaction rates under unstated temperature, medium, or oxygen conditions remain unverified.
