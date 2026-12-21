# Case 64

[All questions](../README.md) · [Operation record](record.json)

**reported** · declared target matched · 21 requests

## Original question

Consider poly(ethylene terephthalate) (PET) exposed to light in air. Propose a plausible sequence of elementary reactions that releases free terephthalic acid. The pathway must include a Norrish type I cleavage.

## Starting pool

Submitted SMILES · `[*:1][O:1][CH2:2][CH2:3][O:4][C:5](=[O:6])[c:7]1[cH:8][cH:9][c:10]([cH:11][cH:12]1)[C:13](=[O:14])[*:2].[O:15]=[O:16]`

Mapped structures in the initial material pool

`*[O:1][CH2:2][CH2:3][O:4][C:5](=[O:6])[c:7]1[cH:8][cH:9][c:10]([C:13](*)=[O:14])[cH:11][cH:12]1`

`[O:15]=[O:16]` · X3Sigma_g-

### Modelling assumptions

PET is modeled as a regular linear repeating chain with the written ester-linked repeat.

Air is represented by O2; N2 and other inert components are omitted.

Illumination is treated as an unspecified photon dose, so no finite photon count is assigned.

The required Norrish type I step is taken as alpha-cleavage of an acyl–aryl C–C bond adjacent to a PET carbonyl; other mechanistic steps are proposed as plausible.

## Retained pathway

![Retained steps](path.svg)

Each row shows the participating species. The engine checked these edits against the material pool. It did not establish kinetics, chemical preference or agreement with the original question.

1. **Homolysis ↔ recombination** · Break C18–C23 · C18 unpaired e⁻ 0→1 · C23 unpaired e⁻ 0→1

2. **Radical 3-centre relay** · Form C18–H31 · C2 implicit H 2→1 · C2 unpaired e⁻ 0→1 · C18 unpaired e⁻ 1→0

3. **Radical 3-centre relay** · C2–C3 1→2 · Break C3–O4 · C2 unpaired e⁻ 1→0 · O4 unpaired e⁻ 0→1

4. **Radical 3-centre relay** · Form O4–H32 · O4 unpaired e⁻ 1→0 · C20 implicit H 2→1 · C20 unpaired e⁻ 0→1

5. **Radical 3-centre relay** · C20–C21 1→2 · Break C21–O22 · C20 unpaired e⁻ 1→0 · O22 unpaired e⁻ 0→1

6. **Radical 3-centre relay** · Break C18–H31 · Form O22–H31 · C18 unpaired e⁻ 0→1 · O22 unpaired e⁻ 1→0

7. **Homolysis ↔ recombination** · O15–O16 2→1 · Form O15–C18 · O16 unpaired e⁻ 0→1 · C18 unpaired e⁻ 1→0 · O15–O16 triplet→∅

8. **Homolysis ↔ recombination** · Form O16–C23 · O16 unpaired e⁻ 1→0 · C23 unpaired e⁻ 1→0

### Declared endpoint

- cleaved · `[C:1](=[O])([O])[c:2]`
- free · `OC(=O)c1ccc(cc1)C(=O)O`

## Computation

no new calculation

## First answer

A plausible photo-oxidative PET route to free terephthalic acid is confirmed for the modeled gas-phase PET/O₂ system. It uses **8 accepted elementary steps**, one chain expansion to expose two terephthalate units, no added supplies, no withdrawals, and no rejected step checks.

**Confirmed sequence**

1. **Norrish type I cleavage (required step).**\
   Photoexcitation is followed by α-cleavage of the acyl–aryl bond **C18–C23** in one terephthalate unit, giving an acyl radical at C18 and an aryl radical at C23. This is the required loss of C(=O)–aryl connectivity; **C18–C23 remains broken in the final pool**.

2. **Radical relay to the glycol segment.**\
   C18• abstracts H31 from C2, forming C18–H31 and transferring the radical to C2.

3. **First β-scission / ester chain cleavage.**\
   C2• undergoes β-scission: **C2–C3 becomes C2=C3**, and **C3–O4 breaks**, leaving the terephthalate oxygen O4 as a radical.

4. **First carboxyl O–H formation.**\
   O4• abstracts H32 from C20, giving **O4–H32** and moving the radical to C20.

5. **Second β-scission.**\
   C20• gives **C20=C21** with cleavage of **C21–O22**, producing an O22 radical on the other terephthalate carboxyl group.

6. **Completion of free terephthalic acid.**\
   O22• abstracts H31 from C18–H31, giving **O22–H31** and returning the radical to C18.\
   The resulting free molecule contains atoms **[4,5,6,7,8,9,10,11,12,13,14,22]**, i.e. **HOOC–C₆H₄–COOH**.

7. **O₂ trapping of the acyl radical.**\
   Triplet O₂ traps C18• to form the acylperoxyl radical **C18–O15–O16•**.

8. **Radical termination.**\
   O16• combines with the aryl radical C23•, producing the peroxide-bridged co-product **C23–O16–O15–C18**. This terminations does not restore the original C18–C23 bond.

**Verification and limitations**

- `confirm_path` succeeded: the required cleavage matched **C18–C23**, and free terephthalic acid matched the expected product.
- Product-linked steps were **1–6**; steps 7–8 are radical-trapping/termination steps. There were no unlinked cleavages or unlinked photon steps.
- The engine checks connectivity, electron bookkeeping and the declared endpoint; it did **not** verify excited-state accessibility, spin/crossing dynamics, activation barriers, or the exact cage/diffusion behavior of the intermolecular H and radical transfers.
- The model assumes PET as a regular linear repeat, represents air by O₂ only, uses an unspecified photon dose, and treats the Norrish I step as acyl–aryl α-cleavage. Other Norrish I cleavage modes or termination pathways remain untested, not excluded.
