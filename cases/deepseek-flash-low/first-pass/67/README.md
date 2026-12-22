# 67 · Photooxidation of PEO with tert-butyl hydroperoxide

[All cases](../README.md)  ·  [Operation record](record.json)  ·  [← 66](../66/README.md)  ·  [68 →](../68/README.md)

**Answered** · declared target matched · 14 requests

## Original question

Poly(ethylene oxide) (PEO, repeating unit *CCO*) undergoes photo-oxidation under UV light in air. Assume a discrete trace of tert-butyl hydroperoxide (t-BuOOH, CC(C)(C)OO) is already present as a peroxide photoinitiator. Propose a plausible elementary pathway that forms a backbone α-ether hydroperoxide group (–CH(OOH)–O–) on the PEO chain. The hydroperoxide must still be on the polymer at the end.

## Retained pathway

![Retained events in sequence](path.svg)

Brackets with ‡ show proposed bond changes. Electronic labels describe the proposed states.

## First answer

## Plausible pathway (verified in the material pool)

The declared target was confirmed: the PEO chain contains the backbone motif **–C(H)(OOH)–O–** at atoms C2–O3–O10–O11–H17, with the hydroperoxide still covalently attached to the polymer. The path used **5 accepted elementary steps, 1 chain expansion, 0 added supplies, 0 withdrawals, and 0 rejected step checks**. The PEO backbone remained connected throughout.

1. **Photoexcitation of t-BuOOH.** One UV photon excites the peroxide O8–O9 bond in an $`n\to\sigma^*`$ transition (step 1). The engine records the excitation; it does not verify a UV wavelength, extinction coefficient, or quantum yield.

2. **O–O homolysis.** The excited peroxide cleaves O8–O9 to give t-BuO• at O8 and HO• at O9 (step 2). This is the standard photoinitiation mode of an alkyl hydroperoxide. Radical-pair spin evolution and cage escape were not verified.

3. **α-Ether H abstraction from PEO.** t-BuO• abstracts an α-ether hydrogen from backbone carbon C2, forming t-BuOH (O8–H16) and a polymer carbon radical at C2 (step 3). C2 is bonded to the backbone ether oxygen O3, so this is the reactive α-ether position.

4. **O₂ trapping.** Triplet O₂ adds at the C2 radical: C2–O10 forms, the O10–O11 $`\pi`$ bond is reduced to a single bond, and the unpaired electron moves to terminal O11 (step 4). This gives the polymer-bound peroxyl radical **PEO–C2–O10–O11•**.

5. **Hydroperoxide formation by propagation.** That peroxyl radical abstracts a hydrogen from a neighboring α-ether backbone carbon, C14 (which is also bonded to O3), forming O11–H17 and leaving a radical at C14 (step 5). The product at C2 is therefore **–CH(O10–O11–H17)–O3–**, i.e. a polymer-bound α-ether hydroperoxide. The radical is transferred to C14 rather than the OOH being released, so the hydroperoxide stays on the polymer.

## Remaining species and caveats

- The final pool also retains the C14 backbone radical and the HO• radical from peroxide homolysis. These would normally undergo further O₂ trapping, propagation, or termination; termination was not required to reach the requested polymer-bound hydroperoxide and was not included.
- The engine verified bond changes, electron bookkeeping, chain retention, the hydroperoxide connectivity, and the light-count/primary-step linkage. It did **not** verify excited-state accessibility, radical-pair spin, cage branching, actual UV absorption, or kinetic barriers. The result is a mechanistically plausible elementary route under the stated assumptions, not a computed barrier or a claim that alternatives are excluded.

<details>
<summary>Starting pool, declared endpoint and event ledger</summary>

### Starting pool

Submitted SMILES · `[*:1]CCO[*:2].CC(C)(C)OO.O=O`

Mapped structures in the initial material pool

`*[CH2:1][CH2:2][O:3]*`

`[CH3:4][C:5]([CH3:6])([CH3:7])[O:8][O:9][H:12]`

`[O:10]=[O:11]` · X3Sigma_g-

### Modelling assumptions

The displayed PEO segment [*:1]CCO[*:2] is one repeat of the regular chain, with open ports denoting chain continuation; its copies join through the C-O inter-unit bond.

Air is represented by triplet O2 (O=O), and UV illumination supplies photolysis/excitation energy.

Trace tert-butyl hydroperoxide acts as a photoinitiator and is not required to be incorporated into the polymer.

The requested modification places OOH on a methylene carbon adjacent to a backbone ether oxygen, giving an alpha-ether hydroperoxide -CH(OOH)-O- motif.

Byproducts and radical termination steps are not constrained unless needed to reach the requested polymer-bound hydroperoxide.

### Declared endpoint

- chain · `[C&H1](-[O&H0])-[O&H0]-[O&H1]`

### Event ledger

1. **hν · Absorption · n→σ*** · ground → S* · 8, 9
2. **Homolysis ↔ recombination** · Excitation from step 1 · Break O8–O9 · O8 unpaired e⁻ 0→1 · O9 unpaired e⁻ 0→1
3. **Radical 3-centre relay** · Form O8–H16 · C2 implicit H 2→1 · C2 unpaired e⁻ 0→1 · O8 unpaired e⁻ 1→0
4. **Homolysis ↔ recombination** · Form C2–O10 · O10–O11 2→1 · C2 unpaired e⁻ 1→0 · O11 unpaired e⁻ 0→1 · O10–O11 triplet→∅
5. **Radical 3-centre relay** · Form O11–H17 · O11 unpaired e⁻ 1→0 · C14 implicit H 2→1 · C14 unpaired e⁻ 0→1

</details>
