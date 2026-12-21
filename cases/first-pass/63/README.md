# Case 63

[All questions](../README.md) · [Operation record](record.json)

**reported** · declared target matched · 31 requests

## Original question

Consider poly(ethylene terephthalate) (PET) exposed to light in air. Propose a plausible reaction pathway that releases terephthalic acid.

## Starting pool

Submitted SMILES · `*OCCOC(=O)c1ccc(C(=O)*)cc1.O=O`

Mapped structures in the initial material pool

`*[O:1][CH2:2][CH2:3][O:4][C:5](=[O:6])[c:7]1[cH:8][cH:9][c:10]([C:11](*)=[O:12])[cH:13][cH:14]1`

`[O:15]=[O:16]` · X3Sigma_g-

### Modelling assumptions

PET is modeled as the regular linear repeat [-OCH2CH2OC(=O)-C6H4-C(=O)-].

Air is represented only as triplet O2; ambient moisture/hydrolysis is treated as an inferred mechanistic supply if needed.

Illumination is stated without a finite photon dose.

## Retained pathway

![Retained steps](path.svg)

Each row shows the participating species. The engine checked these edits against the material pool. It did not establish kinetics, chemical preference or agreement with the original question.

1. **Homolysis ↔ recombination** · Break O4–C5 · O4 unpaired e⁻ 0→1 · C5 unpaired e⁻ 0→1

2. **Radical 3-centre relay** · Form O4–H31 · C2 implicit H 2→1 · C2 unpaired e⁻ 0→1 · O4 unpaired e⁻ 1→0

3. **Homolysis ↔ recombination** · Form C2–O15 · O15–O16 2→1 · C2 unpaired e⁻ 1→0 · O16 unpaired e⁻ 0→1 · O15–O16 triplet→∅

4. **Radical 3-centre relay** · Form O16–H32 · C3 implicit H 2→1 · C3 unpaired e⁻ 0→1 · O16 unpaired e⁻ 1→0

5. **Homolysis ↔ recombination** · Break O15–O16 · O15 unpaired e⁻ 0→1 · O16 unpaired e⁻ 0→1

6. **Homolysis ↔ recombination** · Form C5–O16 · C5 unpaired e⁻ 1→0 · O16 unpaired e⁻ 1→0

7. **Homolysis ↔ recombination** · Break C11–O22 · C11 unpaired e⁻ 0→1 · O22 unpaired e⁻ 0→1

8. **Radical 3-centre relay** · Form O22–H35 · C20 implicit H 2→1 · C20 unpaired e⁻ 0→1 · O22 unpaired e⁻ 1→0

9. **Homolysis ↔ recombination** · Form C20–O33 · O33–O34 2→1 · C20 unpaired e⁻ 1→0 · O34 unpaired e⁻ 0→1 · O33–O34 triplet→∅

10. **Radical 3-centre relay** · Form O34–H36 · C21 implicit H 2→1 · C21 unpaired e⁻ 0→1 · O34 unpaired e⁻ 1→0

11. **Homolysis ↔ recombination** · Break O33–O34 · O33 unpaired e⁻ 0→1 · O34 unpaired e⁻ 0→1

12. **Homolysis ↔ recombination** · Form C11–O34 · C11 unpaired e⁻ 1→0 · O34 unpaired e⁻ 1→0

### Declared endpoint

- cleaved · `[O:1]=[C:2]([O:3])c1ccc([C:4](=[O])[O:5])cc1`
- free · `OC(=O)c1ccc(C(=O)O)cc1`

## Computation

no new calculation

## First answer

A plausible photo-oxidative route was constructed and verified in the engine. It reaches free terephthalic acid, `O=C(O)c1ccc(C(=O)O)cc1`, through Norrish-type I ester cleavage plus O₂-derived hydroxyl radicals.

## Mechanism (verified steps)

1. **Photoinitiation at the first ester carbonyl.**\
   A photon is recorded and the terephthalate ester C5–O4 bond undergoes homolysis (Norrish-type I), giving an acyl radical at C5 and an alkoxy radical at O4. This cleaves the polymer chain at that ester bond.

2. **Radical relay on the glycol chain.**\
   O4• abstracts a β-H from the adjacent methylene C2, giving an alcohol at O4 and a carbon radical at C2.

3. **O₂ capture.**\
   C2• combines with triplet O₂ at O15 to give the peroxyl radical C2–O15–O16•.

4. **Hydroperoxide formation.**\
   O16• abstracts H from the neighbouring C3, giving the hydroperoxide C2–O15–O16–H and a C3 radical.

5. **O–O homolysis.**\
   The hydroperoxide O15–O16 bond cleaves, releasing the alkoxy radical C2–O15• and a free hydroxyl radical •O16–H.

6. **First carboxylic acid.**\
   •OH recombines with the acyl radical at C5, forming the first –COOH group of terephthalic acid.

7. **Second ester cleavage.**\
   The remaining ester bond C11–O22 undergoes the same photoinduced Norrish-type I homolysis, giving an acyl radical at C11 and an alkoxy radical at O22 on the next repeat unit.

8. **Second glycol-chain relay and O₂ capture.**\
   O22• abstracts a β-H from C20; the resulting C20 radical captures a second O₂ molecule at O33 to form C20–O33–O34•.

9. **Second hydroperoxide and O–O cleavage.**\
   O34• abstracts H from C21 to form the second hydroperoxide; O33–O34 homolysis releases •O34–H.

10. **Second carboxylic acid.**\
    •OH recombines with the acyl radical at C11, forming the second –COOH group and completing free terephthalic acid.

## What the engine confirmed

- `confirm_path` returned **confirmed: true**, **endpoint_verified: true**.
- The required cleavage of the terephthalate ester was matched at the original bond **O4–C5** (step 1).
- Free terephthalic acid was matched with atoms 5, 6, 7–14, 16, 34; it is present once in the final pool and has no open sites.
- Operations: **12 accepted steps, 1 chain expansion, 1 supplemental O₂ supply, 1 withdrawal, 0 rejected step checks**.
- Four photon absorptions were recorded (two Norrish-type I ester cleavages and two hydroperoxide O–O homolyses).
- The single withdrawal was an uncommitted α-H selection at O22; it was replaced by the β-H abstraction from C20 before any step was accepted. It is a withdrawal, not an engine rejection.

## Qualifications

The engine checked connectivity, bond and electron bookkeeping, and the endpoint, but **did not verify light absorption, excited-state accessibility, radical-pair spin, or kinetic barriers**. The route is therefore a chemically plausible proposal, not a kinetic proof. The final pool also contains radical-bearing oxidized glycol fragments; their termination products were not specified.
