# Case 69

[All questions](../README.md) · [Operation record](record.json)

**reported** · declared target matched · 14 requests

## Original question

Bisphenol A polycarbonate is irradiated with ultraviolet light in the absence of oxygen, in contact with liquid water that contains acetic acid. Water and acetic acid are in unlimited supply. Propose a plausible elementary pathway for the photo-Fries rearrangement that forms a phenyl salicylate unit in the polymer. The phenyl salicylate unit must still be in the polymer at the end.

## Starting pool

Submitted SMILES · `[*:1]Oc1ccc(cc1)C(C)(C)c1ccc(cc1)OC(=O)[*:2].O.CC(=O)O`

Mapped structures in the initial material pool

`*[O:1][c:2]1[cH:3][cH:4][c:5]([C:8]([CH3:9])([CH3:10])[c:11]2[cH:12][cH:13][c:14]([O:17][C:18](*)=[O:19])[cH:15][cH:16]2)[cH:6][cH:7]1`

`[O:20]([H:25])[H:26]`

`[CH3:21][C:22](=[O:23])[O:24][H:27]`

### Modelling assumptions

The polymer is represented by one regular BPA polycarbonate repeat; the two * marks are chain continuations opened at phenoxy O and carbonate carbonyl C.

Water and acetic acid are included as separate unlimited supply species in the stated liquid aqueous medium.

Ultraviolet irradiation is unspecified in dose, so photons is left null; no O2 is present because oxygen is explicitly absent.

The phenyl salicylate unit is assumed to arise at an internal carbonate linkage while both sides retain covalent continuation into the polycarbonate chain.

## Retained pathway

![Retained steps](path.svg)

Each row shows the participating species. The engine checked these edits against the material pool. It did not establish kinetics, chemical preference or agreement with the original question.

1. **Homolysis ↔ recombination** · Break O17–C18 · O17 unpaired e⁻ 0→1 · C18 unpaired e⁻ 0→1

2. **Radical 3-centre relay** · C12–C13 2→1 · Form C13–C18 · C12 unpaired e⁻ 0→1 · C18 unpaired e⁻ 1→0

3. **Radical 3-centre relay** · Form O17–H27 · Break O24–H27 · O17 unpaired e⁻ 1→0 · O24 unpaired e⁻ 0→1

4. **Radical 3-centre relay** · Form O24–H28 · C13 implicit H 1→0 · C13 unpaired e⁻ 0→1 · O24 unpaired e⁻ 1→0

5. **Homolysis ↔ recombination** · C12–C13 1→2 · C12 unpaired e⁻ 1→0 · C13 unpaired e⁻ 1→0

### Declared endpoint

- chain · `[OH]c1ccc(C(C)(C)c2ccc(OC(=O))cc2)cc1C(=O)Oc1ccc(C(C)(C)c2ccc(OC(=O))cc2)cc1`

## Computation

no new calculation

## First answer

The pathway is confirmed (`path_id 71b21fe8f059`): 5 committed steps, endpoint chain matched across the repeat, all steps linked to the product, no withdrawals and no rejected checks.

## Proposed elementary mechanism (photo-Fries of the aryl carbonate)

Atoms are numbered in the pool: ring B = C11–C16 (C14 carries the aryloxy O17), ring A = C2–C7, carbonate bridge = O17–C18(=O19)–O1, with O1 and C18 the two chain continuations (s1, s2).

1. **Photoinduced homolysis** (1 photon recorded): O17–C18 → O17• + •C18(=O19)–O1. This is the only bond change; the aryloxy radical stays on the aromatic ring, the alkoxycarbonyl radical stays attached to the chain through O1 (both chain ends retained).
2. **Ortho recombination of the radical pair**: •C18 adds to the ortho ring carbon C13 while the π bond C12=C13 is consumed — C13–C18 formed (0→1), C12–C13 2→1, unpaired electron moves to C12. Product: cyclohexadienyl-type intermediate with radicals at C12 and O17.
3. **H-atom relay, part 1**: O17• takes H27 from the O–H of an acetic acid molecule → ring O17–H27 (the future phenol OH), giving the acetoxy radical •O24–C22(=O23)CH3.
4. **H-atom relay, part 2**: •O24 abstracts the hydrogen from the now‑sp³ ortho carbon C13 (H28) → acetic acid is regenerated (O24–H28) and the radical sits on C13, α to the ester.
5. **Rearomatization**: the two ring radicals C12 and C13 close the π bond (C12–C13 1→2), restoring the aromatic sextet.

**Net verification:** the product ring B is aromatic again, with O17–H on C14 and C18(=O19)–O1 attached at the adjacent C13 — an ortho‑hydroxy aryl ester, i.e. a phenyl salicylate unit. O1 remains bonded to ring A (C2) and C18 remains the carbonyl carbon, so both open sites s1 and s2 survive: the salicylate sits *inside* the polycarbonate chain rather than being a released small molecule. Acetic acid enters and leaves unchanged (its O–H oxygen is the shuttle); water was not consumed. No net charge, no element imbalance.

## What this argument does and does not establish

- Steps 3 and 4 were chosen as a **two-step H-atom relay through acetic acid** rather than a single intramolecular O•••H–C 1,3-shift (which would be a strained three-membered TS). Each relay step is itself a three-centre TS; the relay relies on the large excess of acid specified. A water-mediated relay or an intramolecular shift is an untested alternative — the engine did not exclude it.
- The engine checked only bond order, electron bookkeeping and the declared endpoint. **Spin coupling of the radical pair, cage escape, and the actual electronic excited state are unverified** (the light record is a dose count, absorption_verified false, electronic_evolution_verified false). Whether the homolysis is truly reached from the excited state, and the real barrier heights of steps 2–5, are not established; no calculation was run.
- Step 3 is individually uphill in bond strength terms (aryloxy radical abstracting from a carboxylic O–H), plausible only because steps 3–4 together complete the aromatization; the ordering of the two H transfers is a proposal, not a demonstrated kinetic preference.
- Acetate/acetic acid and water can also hydrogen-bond and ion-pair the polar sites; that medium stabilization was invoked qualitatively, not computed.
