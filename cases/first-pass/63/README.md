# Case 63

[All questions](../README.md) · [Operation record](record.json)

**reported** · declared target matched · 18 requests

## Original question

Consider poly(ethylene terephthalate) (PET) exposed to light in air. Propose a plausible reaction pathway that releases terephthalic acid.

## Starting pool

Submitted SMILES · `[*:1]OCCOC(=O)c1ccc(cc1)C(=O)[*:2].O=O`

Mapped structures in the initial material pool

`*[O:1][CH2:2][CH2:3][O:4][C:5](=[O:6])[c:7]1[cH:8][cH:9][c:10]([C:13](*)=[O:14])[cH:11][cH:12]1`

`[O:15]=[O:16]` · X3Sigma_g-

### Modelling assumptions

The polymer is regular linear poly(ethylene terephthalate); one shortest complete repeat -OCH2CH2OC(=O)-C6H4-C(=O)- is written with two open ports and joined copy-to-copy through the ester C-O bond.

Air is modeled as molecular triplet oxygen O=O in unspecified (large) excess; nitrogen and humidity are ignored.

Illumination is treated as a steady photoexcitation condition of unspecified dose, so photon dose is not fixed.

The photooxidation is radical chemistry; no specific added photoinitiator, wavelength, sensitizer or temperature was stated, so none is imposed.

Terephthalic acid release is taken to mean net formation of free H2C6H4(CO2H)2 from the polymer, with the ester C(acyl)-O(alkyl) bond of the polymer backbone cleaved; other fragments (ethylene glycol/oxidized alkyl fragments, CO2) are left unspecified.

## Retained pathway

![Retained steps](path.svg)

Each row shows the participating species. The engine checked these edits against the material pool. It did not establish kinetics, chemical preference or agreement with the original question.

1. **Radical 3-centre relay** · O15–O16 2→1 · Form O15–H31 · C2 implicit H 2→1 · C2 unpaired e⁻ 0→1 · O16 unpaired e⁻ 0→1 · O15–O16 triplet→∅

2. **Radical 3-centre relay** · C2–C3 1→2 · Break C3–O4 · C2 unpaired e⁻ 1→0 · O4 unpaired e⁻ 0→1

3. **Radical 3-centre relay** · Form O4–H31 · O15–O16 1→2 · Break O15–H31 · O4 unpaired e⁻ 1→0 · O16 unpaired e⁻ 1→0 · O15–O16 ∅→unknown

4. **Radical 3-centre relay** · O32–O33 2→1 · Form O32–H34 · C20 implicit H 2→1 · C20 unpaired e⁻ 0→1 · O33 unpaired e⁻ 0→1 · O32–O33 triplet→∅

5. **Radical 3-centre relay** · C20–C21 1→2 · Break C21–O22 · C20 unpaired e⁻ 1→0 · O22 unpaired e⁻ 0→1

6. **Radical 3-centre relay** · Form O22–H34 · O32–O33 1→2 · Break O32–H34 · O22 unpaired e⁻ 1→0 · O33 unpaired e⁻ 1→0 · O32–O33 ∅→unknown

### Declared endpoint

- free · `OC(=O)c1ccc(cc1)C(=O)O`

## Computation

no new calculation

## First answer

## Proposed photo-oxidative route to terephthalic acid

A minimal atom-balanced radical-chain mechanism is:

1. **Photo-initiated H abstraction at an ethylene-glycol carbon.**\
   Under illumination, an excited PET ester/aromatic chromophore or a photogenerated radical promotes abstraction of an α-H from the –O–CH₂–CH₂–O– unit. In the tracked cycle, triplet O₂ abstracts H from C2 (forming HOO• and a C2 radical). This first O₂ step should be read as the bookkeeping step for photo-initiated H abstraction; direct ground-state ³O₂ abstraction from a saturated CH₂ is slow.

2. **β-Scission of the ester bond.**\
   The C2 radical undergoes β-scission across C2–C3–O4:
   - C2–C3 becomes C2=C3,
   - C3–O4 is broken,
   - the radical moves to O4, which remains attached to the terephthalate carbonyl C5.\
   This detaches the ethylene-glycol fragment from one terephthalate ester bond.

3. **Hydrogen transfer to the acyloxy radical.**\
   O4• abstracts H from HOO•, giving C5–O4H, the first carboxylic acid OH, and closing the O–O bond to O₂. The O₂ electronic term is left unknown; it is not claimed to be regenerated as triplet ground-state O₂.

4. **The same sequence on the other ester arm.**\
   A fresh O₂ molecule abstracts H from C20 of the next –OCH₂CH₂O– segment, producing HOO• and a C20 radical.

5. **Second β-scission.**\
   Across C20–C21–O22, C20=C21 forms and C21–O22 breaks, leaving O22• attached to the other terephthalate carbonyl C13. This separates the terephthalate unit from the adjacent repeat.

6. **Second H transfer.**\
   O22• abstracts H from the second HOO•, installing C13–O22H and completing the second carboxylic acid.

The resulting central molecule is neutral terephthalic acid,\
**HOOC–C₆H₄–COOH**, containing the intact aromatic ring and both original terephthalate carbonyls.

## Verification and caveats

- The engine confirmed formation of one free terephthalic acid molecule with no charge or element-balance error.
- Recorded operations: **6 accepted elementary steps, 1 chain expansion, 1 additional O₂ supplement, 0 withdrawals, 0 rejected chemical steps**.
- The path is an atom-balanced cleavage/proton-transfer model. It does **not** establish a barrier, quantum yield, or spin conservation.
- No explicit photon-absorption event was recorded (`recorded = 0`); illumination is treated as the external initiation condition. Excited-state accessibility, triplet/singlet interconversion, and cage effects remain unverified.
- Alternative Norrish-type, hydroperoxide-decomposition, or hydrolytic routes were not tested and are not excluded. Observations such as a strong O₂ dependence, hydroperoxide buildup, or quenching of the initiating chromophore would help distinguish them.
