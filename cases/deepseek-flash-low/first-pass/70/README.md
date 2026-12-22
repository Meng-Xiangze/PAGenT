# 70 · Photo-Fries rearrangement in dry polycarbonate

[All cases](../README.md)  ·  [Operation record](record.json)  ·  [← 69](../69/README.md)  ·  [71 →](../71/README.md)

**Answered** · declared target matched · 13 requests

## Original question

Bisphenol A polycarbonate is irradiated with ultraviolet light in the absence of oxygen. The sample is dry, and no water, acid or base is present. Propose a plausible elementary pathway for the photo-Fries rearrangement that forms a phenyl salicylate unit in the polymer. The phenyl salicylate unit must still be in the polymer at the end.

## Retained pathway

![Retained events in sequence](path.svg)

Brackets with ‡ show proposed bond changes. Electronic labels describe the proposed states.

## First answer

## Plausible elementary pathway

The confirmed path keeps the rearranged unit attached at both polymer ports (open site **s1** on O1 and **s2** on carbonyl C16). No atom is added or lost; the repeat composition remains C₁₆H₁₄O₃.

1. **Local carbonate excitation.**\
   A UV photon excites the aryl carbonate carbonyl C16=O17 by an **n→π\*** transition. This prepares a singlet locally excited carbonate while leaving the σ framework unchanged.

2. **Excited-state acyl–oxygen cleavage, in a cage.**\
   The excited carbonate undergoes α-cleavage: the O15–C16 bond breaks while C16–O17 re-forms its π bond. This leaves a geminate radical pair:
   - phenoxy/aryloxy radical at **O15**, still attached to the BPA ring;
   - acyl radical at **C16**, still carrying the carbonyl O17 and the polymer continuation at s2.\

   This is the step that uses the excitation energy. In the dry glassy polymer the pair is held in the same cage rather than escaping or reacting with oxygen.

3. **Ortho recombination with hydrogen translocation.**\
   The acyl radical C16 bonds to **C18**, the aromatic carbon ortho to O15. Simultaneously, the C18–H bond is broken and that hydrogen is carried away as a radical (H20). Because the aromatic π system is retained during this substitution, this gives the ortho-acyl phenol connectivity directly. The para position would give a different regioisomer; the ortho choice is the one that produces the salicylate motif.

4. **Phenolic O–H restoration.**\
   The O15 radical and H20 radical recombine to make the O15–H bond. This closes the shell and gives the ortho hydroxy aryl ester:
   **–O(H)–C₆H₃(C(=O)–O–)–**\
   with the original carbonate O15 now a phenolic OH and C16 now the salicylate carbonyl carbon. The other ester oxygen is supplied by the continuation at s2, so the phenyl salicylate unit remains part of the polymer chain.

## What the engine confirmed

- Four accepted steps, including one recorded photon absorption.
- The required cleavage **O15–C16** occurred in step 2.
- The final structure contains the connected phenyl-salicylate motif **`[OH]c1ccccc1C(=O)Oc`** across atoms 11–19.
- Both polymer continuation sites remain open, and the final repeat is again one connected molecule.
- No expansions, supplementary molecules or withdrawals were needed. One provisional check was rejected because its first cleavage proposal did not explicitly use the active excited state; it was corrected by the three-centre relay. A rejection is not a withdrawal.

## Qualifications

- The UV wavelength and flux were unspecified, so carbonate n→π* absorption is an assumption, not a verified spectrum.
- Cage recombination and the ortho/para branching ratio were not calculated. Competing para attack, cage escape, or alternative excited states are not excluded.
- The radical-pair spin evolution was not verified; recombination to the closed-shell product requires suitable spin pairing.
- No barrier or rate constant was computed. The argument rests on connectivity, electron bookkeeping and the dry, oxygen-free cage environment.

<details>
<summary>Starting pool, declared endpoint and event ledger</summary>

### Starting pool

Submitted SMILES · `[*:1]Oc1ccc(cc1)C(C)(C)c1ccc(OC(=O)[*:2])cc1`

Mapped structures in the initial material pool

`*[O:1][c:2]1[cH:3][cH:4][c:5]([C:8]([CH3:9])([CH3:10])[c:11]2[cH:12][cH:13][c:14]([O:15][C:16](*)=[O:17])[cH:18][cH:19]2)[cH:6][cH:7]1`

### Modelling assumptions

The starting polymer is a regular high-molecular-weight bisphenol A polycarbonate chain; one complete repeat is shown and continuations are left open at both ports.

The UV wavelength and photon flux are not specified; absorption is assumed to excite the polymer carbonate/aryl carbonate chromophore.

The sample is irradiated neat and dry, with no O2, water, acid, base, or added solvent present.

### Declared endpoint

- cleaved · `c[O:1][C:2](=[O])[O]`
- chain · `[OH]c1ccccc1C(=O)Oc`

### Event ledger

1. **hν · Absorption · n→π*** · ground → S* · 17, 16
2. **Radical 3-centre relay** · Excitation from step 1 · Break O15–C16 · C16–O17 1→2 · O15 unpaired e⁻ 0→1 · O17 unpaired e⁻ 1→0
3. **Radical 3-centre relay** · Form C16–C18 · C16 unpaired e⁻ 1→0 · C18 implicit H 1→0 · H20 unpaired e⁻ 0→1
4. **Homolysis ↔ recombination** · Form O15–H20 · O15 unpaired e⁻ 1→0 · H20 unpaired e⁻ 1→0

</details>
