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

PET is represented by its regular linear repeat unit with open continuation sites.

Air is modeled by triplet molecular oxygen at ordinary ambient illumination; no finite photon dose is specified.

Only the release of terephthalic acid is required; other photooxidation products and detailed quantum yield are left open.

## Retained pathway

![Retained steps](path.svg)

Each row shows the participating species. The engine checked these edits against the material pool. It did not establish kinetics, chemical preference or agreement with the original question.

1. **Homolysis ↔ recombination** · Break O4–C5 · O4 unpaired e⁻ 0→1 · C5 unpaired e⁻ 0→1

2. **Homolysis ↔ recombination** · Break C13–O22 · C13 unpaired e⁻ 0→1 · O22 unpaired e⁻ 0→1

3. **Homolysis ↔ recombination** · Form C5–O15 · O15–O16 2→1 · C5 unpaired e⁻ 1→0 · O16 unpaired e⁻ 0→1 · O15–O16 triplet→∅

4. **Radical 3-centre relay** · Form O16–H31 · C2 implicit H 2→1 · C2 unpaired e⁻ 0→1 · O16 unpaired e⁻ 1→0

5. **Homolysis ↔ recombination** · Break O15–O16 · O15 unpaired e⁻ 0→1 · O16 unpaired e⁻ 0→1

6. **Radical 3-centre relay** · Form O15–H32 · C3 implicit H 2→1 · C3 unpaired e⁻ 0→1 · O15 unpaired e⁻ 1→0

7. **Homolysis ↔ recombination** · Form C13–O16 · C13 unpaired e⁻ 1→0 · O16 unpaired e⁻ 1→0

### Declared endpoint

- free · `OC(=O)c1ccc(cc1)C(=O)O`
- cleaved · `[C:1](=[O])-[O:2]`

## Computation

no new calculation

## First answer

The proposed pathway is verified in the pool and the declared endpoint is confirmed.

## What the engine accepted

**Endpoint checks**
- `cleaved` `[C:1](=[O])-[O:2]` matched: the original acyl–oxygen bond `C5–O4` is completely absent in the final pool (broken bond `[4,5]`).
- `free` terephthalic acid `OC(=O)c1ccc(cc1)C(=O)O` matched: absent before, one molecule after. It is `mol_14` (atoms 5–16, 31, 32), with C5(=O6)(O15–H32) and C13(=O14)(O16–H31).

**Operation counts:** 7 accepted steps, 1 chain expansion (`s2`), 0 supplements, 0 withdrawals, 0 rejected step checks. Light: no photon cap, 2 absorbed photons recorded.

## Elementary steps

1. **Acyl–O homolysis at the first ester (1 photon):** `C5–O4` (order 1→0) breaks into the terephthalate acyl radical on C5 and an alkoxy radical on O4. This is a Norrish-I-type α-cleavage of the aromatic ester chromophore.
2. **Acyl–O homolysis at the second ester (1 photon):** after expanding the chain at `s2`, the repaired ester bond `C13–O22` (order 1→0) breaks, giving the diacyl diradical `•C5(=O6)–Ar–C13(=O14)•` and an alkoxy radical on O22. Both original polymer–terephthalate ester bonds are now severed.
3. **O₂ capture:** acyl radical `C5•` pairs with one O of triplet O₂, forming the acylperoxy radical `C5–O15–O16•` (O15–O16 order 2→1).
4. **H transfer:** `O16•` abstracts an α-oxy H (`H@2`) from the glycol fragment, giving the acyl hydroperoxide `C5–C(=O)–O15–O16–H31` and a C2 radical.
5. **O–O homolysis:** `O15–O16` (order 1→0) breaks, giving the acyloxy radical `C5–C(=O)–O15•` and free hydroxyl radical `O16–H31•`.
6. **H transfer:** `O15•` abstracts `H@3` from the glycol fragment, completing the first acid group: `C5(=O6)(O15–H32)`.
7. **OH recombination:** the hydroxyl radical `O16–H31•` recombines with the remaining acyl radical `C13•`, forming `C13–O16` and completing the second acid group, `C13(=O14)(O16–H31)`.

Net result: `C5(=O)O–C3` and `C13(=O)O–C21` were both cleaved by acyl–O homolysis; triplet O₂ supplied the two OH oxygens, and two glycol C–H hydrogens supplied the acid protons. The carbon-centred radical fragments (`mol_12`, `mol_6`) remain as byproducts; no water is required.

## Caveats

The engine verified atom connectivity, electron bookkeeping, photon dose accounting and the declared endpoint. It did **not** verify light absorption or excited-state evolution (`absorption_verified=false`, `electronic_evolution_verified=false`), radical-pair spin, cage branching or barriers for these steps. The value of this route rests on the photolability of the aromatic ester C(=O)–O bond and on rapid O₂ trapping of acyl radicals; other photooxidation channels (Norrish II on the glycol segment, hydrolysis by adventitious water, etc.) were not excluded by these checks.
