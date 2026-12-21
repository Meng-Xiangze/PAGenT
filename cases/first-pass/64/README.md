# 64 · Norrish type I cleavage of PET

[All cases](../README.md)  ·  [Operation record](record.json)  ·  [← 63](../63/README.md)  ·  [65 →](../65/README.md)

**Answered** · declared target matched · 23 requests

## Original question

Consider poly(ethylene terephthalate) (PET) exposed to light in air. Propose a plausible sequence of elementary reactions that releases free terephthalic acid. The pathway must include a Norrish type I cleavage.

## Retained pathway

![Retained events in sequence](path.svg)

Brackets with ‡ show proposed bond changes. Electronic labels describe the proposed states.

## First answer

A plausible light-initiated route is:

1. **First ester excitation (Norrish I precursor).**\
   Light absorption at a terephthalate ester carbonyl, modeled as an $`n\to\pi^*`$ excitation of C5=O6.

2. **Norrish type I ester α-cleavage.**\
   The excited ester reforms C5=O6 while breaking the acyl–O bond O4–C5. This gives an arylacyl radical at C5 and an alkoxy radical at O4. The polymer is now detached on that side of the terephthalate unit.

3. **Second ester excitation.**\
   A second $`n\to\pi^*`$ excitation at the para ester carbonyl C11=O12.

4. **Second Norrish type I cleavage.**\
   C11=O12 reforms and C11–O22 breaks, giving a second arylacyl radical at C11 and an alkoxy radical at O22. The terephthalate fragment is now a detached diacyl radical, $`\mathrm{Ar(CO^\bullet)_2}`$.

5. **Air oxidation of the first alkoxy radical.**\
   O4• transfers an α-hydrogen from C3 to triplet O2, with electronic relaxation to C3=O4. This gives a carbonyl-terminated polymer fragment and HO2•.

6. **Formation of H2O2.**\
   The remaining HO2• oxygen abstracts a hydrogen from C21 adjacent to the second alkoxy radical O22•, with C21=O22 formation. This produces H2O2 and a second carbonyl-terminated polymer fragment.

7. **O–O homolysis.**\
   H2O2 homolysis gives two HO• radicals.

8. **First acid-forming radical recombination.**\
   The C5 acyl radical combines with one HO• radical to give the first Ar–C(=O)OH group.

9. **Second acid-forming radical recombination.**\
   The C11 acyl radical combines with the second HO• radical to give the second Ar–C(=O)OH group.

The final detached species is **terephthalic acid**, `OC(=O)c1ccc(C(=O)O)cc1`, with atoms C5/C11 carrying the two carboxyl groups and O15/H31 and O16/H32 supplying the two acid O–H groups. Both polymer ester attachments—C5–O4 and C11–O22—were broken. No bulk water was added: the two acid hydrogens originate from the polymer α-CH2 hydrogens at C3 and C21.

**Verification status.** The path was confirmed: 9 accepted elementary steps, 1 chain expansion, 0 supplements, 0 withdrawals, and 1 rejected preliminary step check. The rejected check was the first attempt to write the Norrish cleavage directly as simple homolysis; it did not consume the active excitation, so it was replaced by the accepted excited-state three-centre α-cleavage. The engine verified the final free terephthalic acid and required acyl–O cleavage, and confirmed linkage back through the edited atoms.

**Limits.** The light steps are modeled as $`n\to\pi^*`$ excitations with unspecified wavelength/intensity; the engine records two absorbed photons but does not verify an actual absorption spectrum or excited-state lifetime. Spin coupling during radical steps and the feasibility of H2O2 homolysis under ambient light are not established computationally. No barriers or local DFT calculations were run, so this is a structurally and electron-bookkeeping-validated proposal, not a kinetic demonstration.

<details>
<summary>Starting pool, declared endpoint and event ledger</summary>

### Starting pool

Submitted SMILES · `[*:1]OCCOC(=O)c1ccc(C(=O)[*:2])cc1.O=O`

Mapped structures in the initial material pool

`*[O:1][CH2:2][CH2:3][O:4][C:5](=[O:6])[c:7]1[cH:8][cH:9][c:10]([C:11](*)=[O:12])[cH:13][cH:14]1`

`[O:15]=[O:16]` · X3Sigma_g-

### Modelling assumptions

Air is represented as triplet dioxygen only; other air components are treated as inert spectators and no bulk water is supplied.

The PET is an undrawn regular linear terephthalate/ethylene-glycol homopolymer; the repeat boundary is between the glycol oxygen and the terephthalate carbonyl carbon.

Illumination means light absorbed by the PET ester chromophore or by photooxidized defect carbonyls; wavelength and intensity are unspecified.

The Norrish type I event is represented as photoinduced alpha homolysis of an ester acyl C(=O)-O bond, the ester analogue of carbonyl alpha-cleavage, generating an arylacyl radical and an alkoxy radical.

Oxygen addition, H abstraction and subsequent hydrolysis/perester chemistry occur at ordinary ambient temperature in a polymer film or fiber surface.

### Declared endpoint

- free · `OC(=O)c1ccc(C(=O)O)cc1`
- cleaved · `[C:1](=[O])-[O:2]`

### Event ledger

1. **hν · Absorption · n→π*** · ground → S* · 5, 6
2. **Radical 3-centre relay** · Excitation from step 1 · Break O4–C5 · C5–O6 1→2 · O4 unpaired e⁻ 0→1 · O6 unpaired e⁻ 1→0
3. **hν · Absorption · n→π*** · ground → * · 11, 12
4. **Radical 3-centre relay** · Excitation from step 3 · C11–O12 1→2 · Break C11–O22 · O12 unpaired e⁻ 1→0 · O22 unpaired e⁻ 0→1
5. **Radical 3-centre relay** · C3–O4 1→2 · O15–O16 2→1 · Form O15–H31 · C3 implicit H 2→1 · O4 unpaired e⁻ 1→0 · O16 unpaired e⁻ 0→1 · O15–O16 triplet→∅
6. **Radical 3-centre relay** · Form O16–H32 · C21–O22 1→2 · O16 unpaired e⁻ 1→0 · C21 implicit H 2→1 · O22 unpaired e⁻ 1→0
7. **Homolysis ↔ recombination** · Break O15–O16 · O15 unpaired e⁻ 0→1 · O16 unpaired e⁻ 0→1
8. **Homolysis ↔ recombination** · Form C5–O15 · C5 unpaired e⁻ 1→0 · O15 unpaired e⁻ 1→0
9. **Homolysis ↔ recombination** · Form C11–O16 · C11 unpaired e⁻ 1→0 · O16 unpaired e⁻ 1→0

</details>
