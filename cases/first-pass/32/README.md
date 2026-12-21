# Case 32

[All questions](../README.md) · [Operation record](record.json)

**reported** · declared target matched · 11 requests

## Original question

Nylon 6,6 is immersed in aqueous sodium hydroxide. Propose a plausible elementary pathway by which hydroxide cleaves a backbone amide bond and forms a carboxylate chain end and an amine chain end. Both chain ends must be present at the end.

## Starting pool

Submitted SMILES · `[*]NCCCCCCNC(=O)CCCCC(=O)[*].[Na+].[OH-].O`

Mapped structures in the initial material pool

`*[N:1]([CH2:2][CH2:3][CH2:4][CH2:5][CH2:6][CH2:7][N:8]([C:9](=[O:10])[CH2:11][CH2:12][CH2:13][CH2:14][C:15](*)=[O:16])[H:21])[H:20]`

`[Na+:17]`

`[O-:18][H:22]`

`[O:19]([H:23])[H:24]`

### Modelling assumptions

The polymer is represented by one regular Nylon 6,6 period, with unspecified continuations left open at * and chain-end groups outside the local window.

Aqueous sodium hydroxide is represented by Na+ as spectator, OH- as the reactive base/nucleophile, and water as the aqueous medium.

Amide cleavage is treated as occurring at one backbone amide bond; the particular repeat or location is not specified.

## Retained pathway

![Retained steps](path.svg)

Each row shows the participating species. The engine checked these edits against the material pool. It did not establish kinetics, chemical preference or agreement with the original question.

1. **Closed-shell 3-centre relay** · C9–O10 2→1 · Form C9–O18 · O10 charge 0→-1 · O18 charge -1→0

2. **Closed-shell 3-centre relay** · Break N8–C9 · C9–O10 1→2 · N8 charge 0→-1 · O10 charge -1→0

3. **Closed-shell 3-centre relay** · Form N8–H22 · Break O18–H22 · N8 charge -1→0 · O18 charge 0→-1

### Declared endpoint

- cleaved · `[CX3:1](=[OX1])[NX3:2]`
- chain · `[C&X3](=[O&X1])(-[O&-])-C`
- chain · `[N&X3&H2]-[C&X4]`

## Computation

no new calculation

## First answer

A plausible aqueous-base hydrolysis pathway was built and verified on one Nylon 6,6 backbone amide bond, numbered around C9(=O10)–N8(H21).

1. **Hydroxide addition to the amide carbonyl.** The hydroxide oxygen O18 attacks C9. The C9=O10 double bond becomes a single bond, C9–O18 forms, O18 becomes neutral, and O10 becomes an alkoxide oxygen. This gives a tetrahedral intermediate without yet breaking the polymer backbone.

2. **Carbonyl re-formation and C–N cleavage.** O10 reforms C9=O10 while the σ-bond between C9 and amide nitrogen N8 breaks. N8 becomes an amidate anion. This is the actual bond-cleaving step: the verified cleavage is N8–C9.

3. **Proton transfer to nitrogen.** The proton H22 is transferred from O18 to N8. N8 becomes a neutral –NH₂ group, and O18 remains as the negatively charged carboxylate oxygen. The final fragments therefore contain:
   - a carboxylate chain end, C9(=O10)–O18⁻, verified as `[C&X3](=[O&X1])(-[O&-])-C`;
   - an amine chain end, –N8H₂–C7, verified as `[N&X3&H2]-[C&X4]`.

The path was confirmed: the required amide cleavage is matched at step 2, both final chain-end motifs are present, and all three product-forming steps are linked to those products. Sodium remains a spectator cation.

Operation counts were three accepted steps, zero expansions, zero added supplies, and zero withdrawals. One preliminary step check was rejected only because the rule direction was ambiguous; it was rerun with the forward direction and accepted, so it was not a withdrawn or chemically rejected elementary step. The engine verified connectivity, valence, charge and target motifs; it did not establish a barrier, and sodium-specific ion pairing or explicit solvent reorganization was not modeled.
