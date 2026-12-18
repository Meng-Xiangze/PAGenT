# Case 70

[All questions](../README.md) · [Operation record](record.json)

**reported** · declared target matched · 10 requests

## Original question

Bisphenol A polycarbonate is irradiated with ultraviolet light in the absence of oxygen. The sample is dry, and no water, acid or base is present. Propose a plausible elementary pathway for the photo-Fries rearrangement that forms a phenyl salicylate unit in the polymer. The phenyl salicylate unit must still be in the polymer at the end.

## Starting pool

Submitted SMILES · `[*:1]Oc1ccc(cc1)C(C)(C)c1ccc(OC(=O)[*:2])cc1`

Mapped structures in the initial material pool

`*[O:1][c:2]1[cH:3][cH:4][c:5]([C:8]([CH3:9])([CH3:10])[c:11]2[cH:12][cH:13][c:14]([O:15][C:16](*)=[O:17])[cH:18][cH:19]2)[cH:6][cH:7]1`

### Modelling assumptions

The material is represented by one regular bisphenol A polycarbonate repeat with open continuation sites at the carbonate oxygen and carbonyl carbon; the polymer is linear and finite-sample continuation is not specified.

Ultraviolet irradiation is stated without a finite dose or wavelength, so photons is left unspecified (null).

The photo-Fries pathway proceeds by acyl–oxygen homolysis followed by ortho radical recombination and an intramolecular hydrogen shift to the phenolic oxygen; no external water, acid or base participates.

The sample is dry and oxygen-free; no O2, water or other medium species is included.

## Retained pathway

![Retained steps](path.svg)

Each row shows the participating species. The engine checked these edits against the material pool. It did not establish kinetics, chemical preference or agreement with the original question.

1. **Homolysis ↔ recombination** · Break O15–C16 · O15 unpaired e⁻ 0→1 · C16 unpaired e⁻ 0→1

2. **Radical 3-centre relay** · C12–C13 2→1 · Form C13–C16 · C12 unpaired e⁻ 0→1 · C16 unpaired e⁻ 1→0

3. **Radical 3-centre relay** · C12–C13 1→2 · Form O15–H39 · C12 unpaired e⁻ 1→0 · C13 implicit H 1→0 · O15 unpaired e⁻ 1→0

### Declared endpoint

- cleaved · `[c:1][O:2][C:3](=O)[O:4]`
- chain · `[OH]c1c(C(=O)Oc2ccccc2)cc(C(C)(C)c2ccccc2)cc1`

## Computation

no new calculation

## First answer

The engine accepted a three-step elementary pathway and confirmed the declared endpoints. No withdrawal or rejected step occurred.

**Verified pathway (pool atom numbers)**

1. **Photochemical aryloxy–carbonyl bond homolysis** — O15–C16, order 1 → 0, gives one unpaired electron on O15 and one on C16. One photon was recorded at this absorption hypothesis; the engine does not verify that absorption or the excited-state evolution. This is the carbonate acyl–oxygen bond, not an aryl–O bond.

2. **Ortho radical addition** — the acyl radical C16 adds to the ortho aromatic carbon C13. The C13=C12 π bond opens: C13–C16 forms and C12–C13 goes from order 2 to 1, leaving the odd electron on C12 and O15 as a non-adjacent radical pair.

3. **Intramolecular H-atom relay and rearomatization** — O15 abstracts H39 from C13: O15–H39 forms and C13–H39 breaks. The resulting adjacent radicals on C12 and C13 are then paired into C12=C13 (order 1 → 2), restoring the aromatic ring. This is the tautomeric rearomatization of the ortho-adduct.

The net bond change is cleavage of O15–C16 and formation of C13–C16, with O15 becoming the phenolic oxygen and C16 remaining the carbonate carbonyl carbon. Because the carbonyl retains its bond to O36 and the next aromatic ring, and the rest of the chain remains connected through the isopropylidene bridge, the resulting phenyl salicylate motif is still incorporated in the polymer. Both original open continuation sites remain, and endpoint checking confirmed the retained salicylate chain pattern and the required loss of the original aryloxy–carbonyl connectivity.

**Operation record:** 3 accepted steps, 1 chain expansion, 0 supplements, 0 withdrawals, 0 rejected step checks. The endpoint check passed only for the declared structures; absorption/electronic evolution, radical-pair spin coupling, and barriers were not verified by the engine. No water, acid, base, or oxygen participates in this pathway.
