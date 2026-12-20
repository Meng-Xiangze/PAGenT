# Case 64

[All questions](../README.md) · [Operation record](record.json)

**reported** · declared target matched · 29 requests

## Original question

Consider poly(ethylene terephthalate) (PET) exposed to light in air. Propose a plausible sequence of elementary reactions that releases free terephthalic acid. The pathway must include a Norrish type I cleavage.

## Starting pool

Submitted SMILES · `[*:1]OCCOC(=O)c1ccc(cc1)C(=O)[*:2].O=O`

Mapped structures in the initial material pool

`*[O:1][CH2:2][CH2:3][O:4][C:5](=[O:6])[c:7]1[cH:8][cH:9][c:10]([C:13](*)=[O:14])[cH:11][cH:12]1`

`[O:15]=[O:16]` · X3Sigma_g-

### Modelling assumptions

PET is represented as one shortest regular repeat unit with open ester C-O chain continuations.

Air is modeled as gas-phase triplet O2 as the only added small-molecule reagent; nitrogen and other air components are omitted.

Light is modeled as unspecified illumination (photons null), without a stated finite dose.

No bulk aqueous phase is assumed; ester hydrolysis steps would require adventitious water and are stated as assumptions in the mechanism.

## Retained pathway

![Retained steps](path.svg)

Each row shows the participating species. The engine checked these edits against the material pool. It did not establish kinetics, chemical preference or agreement with the original question.

1. **Homolysis ↔ recombination** · Break O4–C5 · O4 unpaired e⁻ 0→1 · C5 unpaired e⁻ 0→1

2. **Radical 3-centre relay** · Break C2–C3 · C3–O4 1→2 · C2 unpaired e⁻ 0→1 · O4 unpaired e⁻ 1→0

3. **Homolysis ↔ recombination** · Form C2–O15 · O15–O16 2→1 · C2 unpaired e⁻ 1→0 · O16 unpaired e⁻ 0→1 · O15–O16 triplet→∅

4. **Radical 3-centre relay** · Form O16–H31 · O16 unpaired e⁻ 1→0 · C24 implicit H 1→0 · C24 unpaired e⁻ 0→1

5. **Homolysis ↔ recombination** · Break O15–O16 · O15 unpaired e⁻ 0→1 · O16 unpaired e⁻ 0→1

6. **Homolysis ↔ recombination** · Form C5–O16 · C5 unpaired e⁻ 1→0 · O16 unpaired e⁻ 1→0

7. **Homolysis ↔ recombination** · Break C13–O22 · C13 unpaired e⁻ 0→1 · O22 unpaired e⁻ 0→1

8. **Radical 3-centre relay** · Break C20–C21 · C21–O22 1→2 · C20 unpaired e⁻ 0→1 · O22 unpaired e⁻ 1→0

9. **Homolysis ↔ recombination** · Form C20–O32 · O32–O33 2→1 · C20 unpaired e⁻ 1→0 · O33 unpaired e⁻ 0→1 · O32–O33 triplet→∅

10. **Radical 3-centre relay** · Form O33–H34 · C29 implicit H 1→0 · C29 unpaired e⁻ 0→1 · O33 unpaired e⁻ 1→0

11. **Homolysis ↔ recombination** · Break O32–O33 · O32 unpaired e⁻ 0→1 · O33 unpaired e⁻ 0→1

12. **Homolysis ↔ recombination** · Form C13–O33 · C13 unpaired e⁻ 1→0 · O33 unpaired e⁻ 1→0

### Declared endpoint

- free · `OC(=O)c1ccc(cc1)C(=O)O`
- cleaved · `[CH2:1][CH2:2]`
- cleaved · `[C:1](=[O])([c])[O:2]`
- cleaved · `[C:1](=[O])([c])[O:2]`

## Computation

no new calculation

## First answer

## Plausible PET photo-oxidation sequence

The engine-verified pathway has **12 elementary steps**, one chain expansion, and one additional O₂ supply. It produces free terephthalic acid, `O=C(O)c1ccc(C(=O)O)cc1`, while retaining the original aromatic ring and both original terephthalate carbonyl carbons.

### 1. First Norrish type I cleavage and glycol fragmentation
1. **Light-induced Norrish type I acyl–O homolysis** of the ester bond C5–O4 breaks that bond and gives an aryl acyl radical at C5 and an alkoxy radical at O4. This is the required Norrish type I event.
2. **β-Scission of O4•** breaks C2–C3 and forms formaldehyde C3=O4, moving the radical to C2. This accounts for the verified loss of the CH₂–CH₂ connection.

### 2. First air-oxidation relay makes the C5 carboxylic acid
3. C2• captures triplet O₂ at O15, forming the peroxyl radical C2–O15–O16•.
4. O16• abstracts an aromatic C–H hydrogen from a neighbouring PET unit (H31 from C24), giving a hydroperoxide and an aryl radical.
5. Photolytic O–O homolysis gives an alkoxy radical at O15 and hydroxyl radical O16–H.
6. O16–H combines with the acyl radical C5•, forming C5–O16 and thus the first –C(=O)OH group.

### 3. Second Norrish type I cleavage and second acid group
7. After expansion revealed the next ester oxygen O22, a second light-induced Norrish type I cleavage breaks C13–O22, giving the second aryl acyl radical C13• and alkoxy radical O22•.
8. β-Scission of O22• breaks C20–C21 and forms formaldehyde C21=O22, leaving a radical at C20.
9. C20• captures a second O₂ molecule (O32–O33), forming C20–O32–O33•.
10. O33• abstracts H34 from aromatic C29–H, giving the second hydroperoxide.
11. Photolytic O–O homolysis produces O32-centred alkoxy radical and hydroxyl radical O33–H.
12. O33–H combines with C13•, forming C13–O33 and the second –C(=O)OH group.

The retained atoms C5, C6, C7–C12, C13, C14, O16, O33, H31 and H34 constitute free terephthalic acid. Both original ester C–O links, C5–O4 and C13–O22, are gone, so the diacid is no longer attached to the ethylene-glycol fragments.

## Verification and qualifications

`confirm_path` returned **confirmed** with:
- C2–C3 cleavage matched at step 2;
- C5–O4 cleavage at step 1;
- C13–O22 cleavage at step 7;
- free terephthalic acid matched at step 12;
- all 12 steps linked to the product and no unlinked cleavages.

Operation counts were **12 accepted steps, 1 expansion, 1 supplemental O₂, 0 withdrawals, 0 rejected step checks**. Four photon absorptions were recorded as hypotheses, but light absorption and excited-state evolution were not engine-verified. The checks establish declared connectivity and electron bookkeeping only: they do not establish barriers, excited-state accessibility, spin conversion, cage escape, or quantitative branching. The medium is gas-phase with O₂ as the added small molecule; no water hydrolysis route is invoked. The aromatic C–H abstractions are proposed propagation steps, not barrier-verified events.
