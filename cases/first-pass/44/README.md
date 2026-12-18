# Case 44

[All questions](../README.md) · [Operation record](record.json)

**reported** · declared target matched · 11 requests

## Original question

Consider polyethylene (PE) heated in air without irradiation. Propose a plausible sequence of elementary reactions that forms a hydroperoxide group (–OOH) on the polymer.

## Starting pool

Submitted SMILES · `[*:1]CC[*:2].O=O`

Mapped structures in the initial material pool

`*[CH2:1][CH2:2]*`

`[O:3]=[O:4]` · X3Sigma_g-

### Modelling assumptions

Polyethylene is represented as a regular linear -CH2-CH2- chain.

Air is represented solely by molecular oxygen O2.

The stated absence of irradiation means a thermal process, with photon count set to zero.

## Retained pathway

![Retained steps](path.svg)

Each row shows the participating species. The engine checked these edits against the material pool. It did not establish kinetics, chemical preference or agreement with the original question.

1. **Radical 3-centre relay** · O3–O4 2→1 · Form O3–H9 · C1 implicit H 2→1 · C1 unpaired e⁻ 0→1 · O4 unpaired e⁻ 0→1 · O3–O4 triplet→∅

2. **Homolysis ↔ recombination** · Form C1–O7 · O7–O8 2→1 · C1 unpaired e⁻ 1→0 · O8 unpaired e⁻ 0→1 · O7–O8 triplet→∅

3. **Radical 3-centre relay** · Form O8–H10 · C2 implicit H 2→1 · C2 unpaired e⁻ 0→1 · O8 unpaired e⁻ 1→0

### Declared endpoint

- chain · `[CX4]-[OX2;H0]-[OX2;H1]`

## Computation

no new calculation

## First answer

A plausible thermal (dark) autoxidation sequence was constructed and the declared hydroperoxide endpoint was verified.

### Verified elementary sequence

1. **Initiation by H abstraction from PE by O₂**\
   Triplet O₂ (drawn by the engine as the diradical •O–O•) abstracts a hydrogen from polymer carbon C1:
   - C1–H breaks
   - O–H forms
   - O=O double bond becomes O–O single bond in the triplet representation\

   Products: a polymer alkyl radical at C1 and an HO₂• radical. This is chemically plausible as a thermally driven initiation step, although O₂ is a poor H-atom abstractor and the actual barrier/rate is not established by the tool operation.

2. **O₂ capture by the polymer radical**\
   The C1 polymer radical combines with a second O₂ molecule:
   - new C1–O7 bond forms
   - O7–O8 becomes a single bond
   - the terminal O8 retains the unpaired electron\

   Product: a polymer alkylperoxyl radical, –C(O–O•).

3. **Intramolecular H transfer to form the hydroperoxide**\
   Terminal radical O8 abstracts a hydrogen from the neighboring polymer carbon C2:
   - C2–H breaks
   - O8–H forms
   - the radical moves to C2\

   Product: a polymer-borne hydroperoxide group, –C–O7–O8–H, plus a new polymer carbon radical. The latter can continue chain propagation.

### Endpoint check

Calling `confirm_path` confirmed the declared structural endpoint:

- Pattern: `[CX4]-[OX2;H0]-[OX2;H1]`
- Matched atoms: 1 (carbon), 7 (inner oxygen), 8 (terminal oxygen)
- The carbon is four-coordinate, the inner O carries no H, and the terminal O carries one H.
- Operations: **3 accepted chemical steps, 1 chain expansion, 1 allowed O₂ supply addition, 0 withdrawals, 0 rejected step checks**.
- One chain expansion was made so C1 had two polymer carbon neighbors and could satisfy the required four-coordinate carbon motif.

### Scope and limitations

The engine verified bond changes, electron bookkeeping, atom conservation, and the declared hydroperoxide motif only. It did **not** verify the activation barrier, heat/temperature requirement, O₂ diffusion, radical cage effects, or whether this initiation dominates over trace-radical, defect, or impurity pathways. No alternative route was tested or excluded.
