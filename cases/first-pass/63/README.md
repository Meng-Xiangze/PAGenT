# Case 63

[All questions](../README.md) · [Operation record](record.json)

**reported** · declared target matched · 25 requests

## Original question

Consider poly(ethylene terephthalate) (PET) exposed to light in air. Propose a plausible reaction pathway that releases terephthalic acid.

## Starting pool

Submitted SMILES · `*OCCOC(=O)c1ccc(cc1)C(=O)*.O=O`

Mapped structures in the initial material pool

`*[O:1][CH2:2][CH2:3][O:4][C:5](=[O:6])[c:7]1[cH:8][cH:9][c:10]([C:13](*)=[O:14])[cH:11][cH:12]1`

`[O:15]=[O:16]` · X3Sigma_g-

### Modelling assumptions

Ambient air is represented by triplet dioxygen, O=O.

The light wavelength, dose and temperature are unspecified; illumination is treated as photo-oxidative stress rather than a specified photon dose.

The pathway is illustrative and is not claimed to be the unique photodegradation route.

The polymer is represented by its regular para-linked ethylene terephthalate repeat with open continuation sites.

## Retained pathway

![Retained steps](path.svg)

Each row shows the participating species. The engine checked these edits against the material pool. It did not establish kinetics, chemical preference or agreement with the original question.

1. **Homolysis ↔ recombination** · Break O4–C5 · O4 unpaired e⁻ 0→1 · C5 unpaired e⁻ 0→1

2. **Homolysis ↔ recombination** · Form C5–O15 · O15–O16 2→1 · C5 unpaired e⁻ 1→0 · O16 unpaired e⁻ 0→1 · O15–O16 triplet→∅

3. **Radical 3-centre relay** · Form O16–H33 · C2 implicit H 2→1 · C2 unpaired e⁻ 0→1 · O16 unpaired e⁻ 1→0

4. **Homolysis ↔ recombination** · Break O15–O16 · O15 unpaired e⁻ 0→1 · O16 unpaired e⁻ 0→1

5. **Radical 3-centre relay** · Form O15–H34 · O15 unpaired e⁻ 1→0 · C21 implicit H 2→1 · C21 unpaired e⁻ 0→1

6. **Homolysis ↔ recombination** · Break C13–O22 · C13 unpaired e⁻ 0→1 · O22 unpaired e⁻ 0→1

7. **Homolysis ↔ recombination** · Form C13–O31 · O31–O32 2→1 · C13 unpaired e⁻ 1→0 · O32 unpaired e⁻ 0→1 · O31–O32 triplet→∅

8. **Radical 3-centre relay** · Form O32–H35 · C3 implicit H 2→1 · C3 unpaired e⁻ 0→1 · O32 unpaired e⁻ 1→0

9. **Homolysis ↔ recombination** · Break O31–O32 · O31 unpaired e⁻ 0→1 · O32 unpaired e⁻ 0→1

10. **Radical 3-centre relay** · Form O31–H36 · C20 implicit H 2→1 · C20 unpaired e⁻ 0→1 · O31 unpaired e⁻ 1→0

### Declared endpoint

- cleaved · `[C:1](=[O])[O:2]`
- cleaved · `[C:1](=[O])[O:2]`
- free · `OC(=O)c1ccc(cc1)C(=O)O`

## Computation

no new calculation

## First answer

A plausible photo-oxidative route is a Norrish-I-type scission of both ester bonds, followed by O₂ trapping and hydroperoxide decomposition to carboxylic acids.

## Verified pathway

Using the numbered PET fragment:

1. **First ester cleavage (step 1):** absorption of a photon cleaves the ester bond **C5–O4**, giving an acyl radical at C5 and an alkoxy radical at O4.
2. **First O₂ capture (step 2):** triplet O₂ (O15–O16) adds to the C5 acyl radical, giving the acylperoxy radical **C5–O15–O16•**.
3. **Hydroperoxide formation (step 3):** O16 abstracts hydrogen H33 from C2, giving **C5–O15–O16–H33** and a carbon radical at C2.
4. **O–O homolysis (step 4):** the hydroperoxide O15–O16 bond breaks into the acyloxy radical at O15 and hydroxyl radical **•O16–H33**.
5. **First carboxylic acid formation (step 5):** O15 abstracts H34 from C21, producing **C5–O15–H34**.
6. **Second ester cleavage (step 6):** a second photon-promoted acyl–O homolysis cleaves **C13–O22**, producing the second acyl radical at C13 and an alkoxy radical at O22.
7. **Second O₂ capture (step 7):** triplet O₂ (O31–O32) adds to C13, giving **C13–O31–O32•**.
8. **Second hydroperoxide formation (step 8):** O32 abstracts H35 from C3.
9. **Second O–O homolysis (step 9):** O31–O32 breaks into the acyloxy radical at O31 and hydroxyl radical **•O32–H35**.
10. **Second carboxylic acid formation (step 10):** O31 abstracts H36 from C20, producing **C13–O31–H36**.

The resulting closed-shell molecule is terephthalic acid, containing atoms **[5–14, 15, 31, 34, 36]**, detected as `O=C(O)c1ccc(C(=O)O)cc1`.

## What was confirmed

- Both required ester-bond losses were verified:
  - **[4,5]** broken in step 1.
  - **[13,22]** broken in step 6.
- A free terephthalic acid molecule was present after the pathway.
- Operations recorded: **10 accepted steps, 1 chain expansion, 1 additional O₂ supply, 0 withdrawals, 0 rejected checks**.
- The endpoint check confirmed the declared cleavage patterns and product, and linked every product step to the verified pathway.
- Two photon events were recorded, with no stated photon cap.

## Limitations and unresolved points

- The engine verifies connectivity and electron bookkeeping, not barriers, excited-state accessibility, quantum yield, radical-pair spin, or cage recombination.
- The initial C–O cleavages are proposed as Norrish-I-like photolysis; the engine did not establish that the excited state is accessible.
- O–O homolysis of the hydroperoxides is plausible, but its barrier and possible photo-assistance were not calculated.
- The pathway deliberately avoids ionic proton transfers in the gas-phase model; the acid hydrogens are supplied by H-atom abstraction from polymer C–H bonds.
- Radical fragments remain at the endpoint: hydroxyl radicals and carbon/oxygen radicals on the truncated glycol-derived fragments. In real air these would terminate or propagate through further O₂/H-abstraction chemistry; that termination sequence was not modeled.
- This is one plausible route, not a claim that it is the only or dominant photodegradation pathway.
