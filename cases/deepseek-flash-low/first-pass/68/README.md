# 68 · Photooxidation of cellulose with tert-butyl hydroperoxide

[All cases](../README.md)  ·  [Operation record](record.json)  ·  [← 67](../67/README.md)  ·  [69 →](../69/README.md)

**Answered** · declared target matched · 14 requests

## Original question

A cellulose chain composed of β-1,4-linked glucopyranosyl units, each bearing hydroxyl groups at C2, C3 and C6, undergoes photo-oxidation under UV light in air. A discrete amount of tert-butyl hydroperoxide is already present as a peroxide photoinitiator and is not replenished. Propose a plausible elementary pathway that forms a hydroperoxide group (C–OOH) on a ring carbon of the sugar unit. The hydroperoxide must still be on the cellulose chain at the end.

## Retained pathway

![Retained events in sequence](path.svg)

Brackets with ‡ show proposed bond changes. Electronic labels describe the proposed states.

## First answer

A structurally verified five-step route is:

1. **UV absorption by tert-butyl hydroperoxide.** The peroxide O–O bond (O18–O19) is excited through an $`n\!\to\!\sigma^*`$ transition. One photon is recorded; $`\sigma`$ connectivity is unchanged at the absorption step.
2. **O–O homolysis.** Excited $`t`$-BuOOH cleaves O18–O19, giving $`t`$-BuO• (O18) and •OH (O19–H23).
3. **Hydrogen abstraction from the cellulose ring.** •OH abstracts the C–H hydrogen H24 from ring carbon C4, which is the C5 carbon of the glucopyranosyl unit. This gives water (O19–H23/H24) and a carbon-centred radical at C4. The glycosidic sites and ring skeleton remain intact.
4. **O₂ capture.** The C4 radical combines with one oxygen of triplet O₂ (O12–O13), forming C4–O12 and reducing the O–O bond to a single bond. The result is the chain-bound peroxyl radical C4–O12–O13•.
5. **Hydroperoxide formation by hydrogen transfer.** O13 abstracts H25 from ring carbon C8 (the C3 carbon bearing an OH group), converting the peroxyl radical into C4–O12–O13–H25. The resulting C–OOH group is attached to the ring carbon, and the cellulose chain remains connected at both open glycosidic sites. A radical remains at C8; it was not quenched in this minimal pathway.

The path check confirmed the target motif **[C&R]–O–[O&H1]** at atoms **[4, 12, 13]**. The sequence used five committed elementary steps, one absorbed photon, no chain expansions or replenishments, and no withdrawals or rejected steps.

Assumptions and limits: O₂ was treated as triplet dioxygen; peroxide $`n\!\to\!\sigma^*`$ absorption under the stated UV is a spectral assumption rather than a calculated excitation energy; spin evolution after homolysis was not assigned by the engine. The intramolecular H transfer has a geometrically plausible six-membered topology, but no barrier was calculated and the geometry preview failed for a stereochemical-capping reason. Intermolecular H abstraction from a neighbouring cellulose unit is an untested alternative in bulk material. The tert-butoxyl radical and the C3 radical are left for unspecified subsequent chemistry.

<details>
<summary>Starting pool, declared endpoint and event ledger</summary>

### Starting pool

Submitted SMILES · `[*:1]O[C@@H]1O[C@H](CO)[C@@H]([*:2])[C@H](O)[C@H]1O.O=O.CC(C)(C)OO`

Mapped structures in the initial material pool

`*[O:1][C@@H:2]1[O:3][C@H:4]([CH2:5][O:6][H:20])[C@@H:7](*)[C@H:8]([O:9][H:21])[C@H:10]1[O:11][H:22]`

`[O:12]=[O:13]` · X3Sigma_g-

`[CH3:14][C:15]([CH3:16])([CH3:17])[O:18][O:19][H:23]`

### Modelling assumptions

Air supplies triplet dioxygen, written as O=O; no explicit singlet oxygen state is assumed.

The tert-butyl hydroperoxide is a finite, discrete photoinitiator supply and is not replenished.

UV illumination can photolyze the O-O bond of tert-butyl hydroperoxide to give tert-butoxyl and hydroxyl radicals.

The hydroperoxide site is left unrestricted among carbon-bound hydrogens of ring carbons; a plausible elementary route is H abstraction at a ring C-H followed by O2 addition and H transfer.

The cellulose backbone remains beta-1,4-linked and the C2, C3 and C6 hydroxyl substituents are preserved except for the new hydroperoxide formed at the selected ring carbon without breaking the polymer backbone.

### Declared endpoint

- chain · `[C&R]-O-[O&H1]`

### Event ledger

1. **hν · Absorption · n→σ*** · ground → S* · 18, 19
2. **Homolysis ↔ recombination** · Excitation from step 1 · Break O18–O19 · O18 unpaired e⁻ 0→1 · O19 unpaired e⁻ 0→1
3. **Radical 3-centre relay** · Form O19–H24 · C4 implicit H 1→0 · C4 unpaired e⁻ 0→1 · O19 unpaired e⁻ 1→0
4. **Homolysis ↔ recombination** · Form C4–O12 · O12–O13 2→1 · C4 unpaired e⁻ 1→0 · O13 unpaired e⁻ 0→1 · O12–O13 triplet→∅
5. **Radical 3-centre relay** · Form O13–H25 · C8 implicit H 1→0 · C8 unpaired e⁻ 0→1 · O13 unpaired e⁻ 1→0

</details>
