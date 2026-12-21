# Case 64

[All questions](../README.md) · [Operation record](record.json)

**reported** · declared target matched · 18 requests

## Original question

Consider poly(ethylene terephthalate) (PET) exposed to light in air. Propose a plausible sequence of elementary reactions that releases free terephthalic acid. The pathway must include a Norrish type I cleavage.

## Starting pool

Submitted SMILES · `[*:1]OCCOC(=O)c1ccc(C(=O)[*:2])cc1.O=O`

Mapped structures in the initial material pool

`*[O:1][CH2:2][CH2:3][O:4][C:5](=[O:6])[c:7]1[cH:8][cH:9][c:10]([C:11](*)=[O:12])[cH:13][cH:14]1`

`[O:15]=[O:16]` · X3Sigma_g-

### Modelling assumptions

PET is modeled as a regular linear polyester repeat; chain ends and crystallinity are ignored.

Air is represented only by triplet O2 written as O=O; no bulk water is supplied.

The stated light is assumed to include the UV component required for ester-carbonyl n-to-pi-star excitation.

The required Norrish type I step is taken as alpha cleavage of an ester C(=O)-O bond in the PET backbone.

Hydrogen for conversion of acyl radicals to carboxylic acids is assumed available by H abstraction from the polymer or trace atmospheric donors.

## Retained pathway

![Retained steps](path.svg)

Each row shows the participating species. The engine checked these edits against the material pool. It did not establish kinetics, chemical preference or agreement with the original question.

1. **Homolysis ↔ recombination** · Break O4–C5 · O4 unpaired e⁻ 0→1 · C5 unpaired e⁻ 0→1

2. **Homolysis ↔ recombination** · Break C11–O22 · C11 unpaired e⁻ 0→1 · O22 unpaired e⁻ 0→1

3. **Radical 3-centre relay** · O15–O16 2→1 · Form O15–H31 · C2 implicit H 2→1 · C2 unpaired e⁻ 0→1 · O16 unpaired e⁻ 0→1 · O15–O16 triplet→∅

4. **Radical 3-centre relay** · Form O16–H32 · O16 unpaired e⁻ 1→0 · C20 implicit H 2→1 · C20 unpaired e⁻ 0→1

5. **Homolysis ↔ recombination** · Break O15–O16 · O15 unpaired e⁻ 0→1 · O16 unpaired e⁻ 0→1

6. **Homolysis ↔ recombination** · Form C5–O15 · C5 unpaired e⁻ 1→0 · O15 unpaired e⁻ 1→0

7. **Homolysis ↔ recombination** · Form C11–O16 · C11 unpaired e⁻ 1→0 · O16 unpaired e⁻ 1→0

### Declared endpoint

- cleaved · `[O:2][C:1](=[O])[#6]`
- free · `OC(=O)c1ccc(C(=O)O)cc1`

## Computation

no new calculation

## First answer

A structurally valid radical pathway can be written for light-exposed PET in air. The verified path has **7 elementary steps, 1 chain expansion, 0 added supplies, 0 withdrawals, and 0 rejected checks**; `confirm_path` matched both the required ester C–O cleavage and free terephthalic acid (`OC(=O)c1ccc(C(=O)O)cc1`).

## Proposed sequence

Using the numbered PET segment:

1. **Photochemical Norrish type I cleavage, first ester**
   - Break **C5–O4** of a terephthalate ester carbonyl.
   - Products: acyl radical at **C5** and alkoxy radical at **O4**.
   - This is the required Norrish type I α-cleavage. One photon was recorded on the step.

2. **Photochemical Norrish type I cleavage, second ester**
   - Break **C11–O22** of the same terephthalate unit.
   - Products: a second acyl radical at **C11** and alkoxy radical **O22**.
   - The terephthalate core is now detached from both chain fragments as the diacyl radical containing C5 and C11.

3. **O₂ captures a polymer hydrogen**
   - One terminus of triplet O₂ abstracts hydrogen **H31 from C2** of a polymer fragment.
   - Gives hydroperoxyl radical **HOO•** and leaves a radical at **C2**.

4. **Second hydrogen abstraction**
   - The hydroperoxyl radical abstracts hydrogen **H32 from C20**.
   - Gives **H₂O₂** and leaves a radical at **C20**.

5. **O–O homolysis of H₂O₂**
   - Break **O15–O16**, giving two hydroxyl radicals, one on **O15** and one on **O16**.

6. **First carboxylate formation**
   - Couple **O15–H31 hydroxyl radical** to the acyl radical at **C5**.
   - Forms **C5–O15**; this is the first C(=O)OH group, retaining carbonyl oxygen O6.

7. **Second carboxylate formation**
   - Couple **O16–H32 hydroxyl radical** to the acyl radical at **C11**.
   - Forms **C11–O16**; this is the second C(=O)OH group, retaining carbonyl oxygen O12.

The final molecule is neutral **terephthalic acid**, atoms **5–16 plus H31/H32**, with the aromatic ring intact and no open sites. The two original carbonyl oxygens remain, while the new hydroxyl oxygens come from O₂ and the hydroxyl hydrogens ultimately come from polymer C–H positions C2 and C20. Both original ester links, C5–O4 and C11–O22, have been severed, so TPA is genuinely free rather than merely still attached to a chain end.

## What is verified and what is not

- **Verified structurally:** atom connectivity, bond cleavage/formation, charge and electron bookkeeping, the required cleavage pattern, and the final free-TPA structure. The confirmed product path links all seven steps and both recorded photon steps to the product.
- **Not verified:** photon absorption by the ester carbonyl, excited-state evolution, radical-pair spin coupling, diffusion/cage effects, quantum yield, and whether any proposed step is kinetically competitive. No barrier or local DFT calculation was performed.
- The pathway assumes that the stated light includes a UV component capable of ester-carbonyl excitation and that polymer C–H bonds can supply the two hydrogens. No bulk water was introduced.
- The final pool retains radical-bearing polymer fragments: alkoxy/radical centers at **O4/C2** and **C20/O22**. Those were not quenched in this chain; in real PET they would undergo further O₂ addition, hydrogen transfer, recombination, crosslinking, or other termination reactions. That affects yield and product mixture but not the verified structural release of TPA.
- This is therefore a **plausible structural mechanism**, not a claim that this route is uniquely favored or that competing Norrish, oxidation, or hydrolysis channels have been excluded.
