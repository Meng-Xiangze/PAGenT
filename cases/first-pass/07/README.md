# Case 07

[All questions](../README.md) · [Operation record](record.json)

**reported** · declared target matched · 11 requests

## Original question

Polystyrene is heated in the dark without oxygen. Propose a plausible reaction pathway that releases styrene.

## Starting pool

Submitted SMILES · `[*]CC([*])c1ccccc1`

Mapped structures in the initial material pool

`*[CH2:1][CH:2](*)[c:3]1[cH:4][cH:5][cH:6][cH:7][cH:8]1`

### Modelling assumptions

The polymer is treated as a regular linear polystyrene chain with no initiator, solvent, or added radical source specified.

The temperature is high enough for homolytic backbone scission and radical unzipping, but no exact temperature or heating time is stated.

## Retained pathway

![Retained steps](path.svg)

Each row shows the participating species. The engine checked these edits against the material pool. It did not establish kinetics, chemical preference or agreement with the original question.

1. **Homolysis ↔ recombination** · Break C1–C2 · C1 unpaired e⁻ 0→1 · C2 unpaired e⁻ 0→1

2. **Radical 3-centre relay** · C1–C13 1→2 · Break C13–C14 · C1 unpaired e⁻ 1→0 · C14 unpaired e⁻ 0→1

3. **Radical 3-centre relay** · C2–C22 1→2 · Break C21–C22 · C2 unpaired e⁻ 1→0 · C21 unpaired e⁻ 0→1

### Declared endpoint

- cleaved · `[CH2:1]-[CH:2](c1ccccc1)`
- free · `C=Cc1ccccc1`

## Computation

no new calculation

## First answer

## Result: pathway confirmed

Endpoint verified — `confirmed: true`, path `2db218a83d99`. Operations: 3 committed steps, 2 chain expansions, 0 supplies, 0 withdrawals, 0 rejected step checks.

### What the numbered pool actually did

The pool was built as a three-unit styrene window: CH₂(14)–CH(13)Ph–CH₂(1)–CH(2)Ph–CH₂(22)–CH(21)Ph, open at both ports.

1. **Thermal initiation — backbone homolysis** (`primitive.homolysis_recombination`, a = C1, b = C2): bond C1–C2 went 1 → 0, leaving one unpaired electron on each carbon, and the single molecule split into two fragments (mol_2, mol_3). In the dark, with no photons (max_photons = 0), this is the only reasonable way into the radical manifold: saturated C–C bonds are not photolysed, so scission is thermal, at a "weak link" in the backbone.
2. **First unzipping — β-scission** (`primitive.radical_3center_relay`, a = C1•, b = C13, c = C14): C1–C13 went 1 → 2 (the styrene C=C) and C13–C14 went 1 → 0; the unpaired electron moved from C1 to C14. mol_4 is styrene (C₈H₈: CH₂=CH–Ph from atoms 1, 13 and ring 9–12, 15, 16); the continuing chain is mol_5 (C14•).
3. **Second unzipping** (`primitive.radical_3center_relay`, a = C2•, b = C22, c = C21): C2–C22 went 1 → 2, C21–C22 went 1 → 0, unpaired electron C2 → C21. mol_6 is a second styrene; mol_7 retains the benzylic radical at C21 with its phenyl still attached and the chain continuing through its open port.

Endpoint check: the CH₂–CH(Ph) connectivity between C1 and C2 is gone (cleaved: matched, broken bond [1,2]), and styrene `C=Cc1ccccc1` went from 0 to 2 copies in the final pool.

### Why this is the plausible mechanism

The key point is that β-scission of a chain-end radical is *degenerate* for polystyrene: whether the radical sits on the terminal CH₂ or on the terminal benzylic CH(Ph), breaking the β C–C bond extrudes exactly one styrene unit and puts a radical back on the new chain end (steps 2 and 3 show both variants, one from each fragment of the scission). No hydrogen has to be shuttled in or out, so no proton relay or added donor/acceptor is needed — this is why styrene, not a hydrogenated or oxidised by-product, is the extruded unit. Because the radical is regenerated at each turn, this is a chain process: the same relay repeats down the real chain and styrene leaves unit by unit, with the residue becoming the other radical fragment (mol_7) or, in this truncated window, a one-carbon methylene radical stub (mol_5).

### What remains unchecked

- The engine checks bonds, electron bookkeeping, charge/radical counts and the declared endpoint only. Initiation barriers, the endothermicity of homolysis, the ceiling-temperature balance for depolymerisation, and the relative rates of β-scission versus competing channels were **not** computed here.
- Spin coupling of the radical pair (step 1 returns "spin coupling on 1,2 unassigned") and any cage effects are unverified.
- Untested alternatives are not excluded: random scission at other backbone bonds, intramolecular H-transfer/methylene loss, transfer to another chain, radical recombination, and cross-linking or char formation all remain possible competing fates; nothing here rules them out.
- The window holds three repeat units; the two styrene molecules are representative extrusions, not a stoichiometric mass balance for a real polymer, and the one-carbon fragment mol_5 is an artefact of truncating the chain rather than a chemical product.
