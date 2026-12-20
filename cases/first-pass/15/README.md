# Case 15

[All questions](../README.md) · [Operation record](record.json)

**reported** · declared target matched · 5 requests

## Original question

A cellulose chain composed of β-1,4-linked glucopyranosyl units, each bearing hydroxyl groups at C2, C3 and C6, undergoes inert thermal pyrolysis under nitrogen, with no O2 and no irradiation. Propose a plausible elementary pathway that thermally eliminates water from a glucose unit, losing the C6 hydroxyl and forming a carbon–carbon double bond between C5 and C6. Water must be released as a product, and the double bond must remain on the polymer.

## Starting pool

Submitted SMILES · `OC[C@H]1O[C@@H](O[*:1])[C@H](O)[C@@H](O)[C@@H]1[*:2]`

Mapped structures in the initial material pool

`*[O:6][C@@H:5]1[O:4][C@H:3]([CH2:2][O:1][H:12])[C@@H:11](*)[C@H:9]([O:10][H:14])[C@H:7]1[O:8][H:13]`

### Modelling assumptions

The drawn window is one internal anhydroglucose residue of cellulose with open glycosidic continuations at C1-O and C4; no chain ends are included.

The nitrogen atmosphere is inert and no nitrogen-containing species is incorporated into the polymer or products.

The C6 hydroxyl is eliminated together with the C5 hydrogen, giving an exocyclic C5=C6 double bond on the same polymer chain.

## Retained pathway

![Retained steps](path.svg)

Each row shows the participating species. The engine checked these edits against the material pool. It did not establish kinetics, chemical preference or agreement with the original question.

1. **4-centre cyclic concerted** · Break O1–C2 · Form O1–H15 · C2–C3 1→2 · C3 implicit H 1→0

### Declared endpoint

- cleaved · `[CH2:1]-[OH:2]`
- chain · `[C&H0](=[C&H2])(-O)-C`
- free · `O`

## Computation

no new calculation

## First answer

## Confirmed pathway: one concerted four-centre dehydration

**Path `d0ac3dbaeda8` is confirmed** — endpoint verified in one elementary step (`primitive.cyclic_4center`, accepted step 1). No step was rejected and nothing was withdrawn; the single check was committed as proposed. Operations: 1 step, 0 expansions, 0 supplies, 0 withdrawals, 0 rejected checks.

### Atlas of the numbered pool (as used)

| atom | meaning |
|---|---|
| 1 (O) + 12 (H) | the C6 hydroxyl, O–H |
| 2 (C, 2 H) | C6, the CH₂OH carbon |
| 3 (C, 1 H) | C5 of the pyranose ring |
| 4 / 11 / 5,6,7,8,9,10 | ring O5 and the glycosidic window (open sites s1 at O6, s2 at C4) |

### The elementary step actually recorded

Concerted 1,2-elimination of water across C5–C6, in a monocyclic four-centre TS (O1–C2–C3–H15):

- **broken:** O1–C2 (1→0) — the C6–OH bond; C3–H15 (1→0) — the C5 hydrogen
- **formed:** O1–H15 (0→1) — the second O–H of water; **C2=C3 (1→2)** — the new π bond
- two σ bonds broken, one σ + one π formed; formal charge sum 0→0, unpaired electrons 0→0, closed-shell singlet throughout; 1 molecule → 2 molecules, element counts C₆H₁₀O₅ unchanged

Products in the pool now:
- **mol_2** = H₂O (O1 with H12 and the relayed H15), a genuinely free molecule — the required net water release;
- **mol_3** = the same polymer residue with the exocyclic **C5=C6** double bond (C3 now carries 0 H, C2 still CH₂), ring O5 intact, both continuations retained at s1 (O6) and s2 (C4), i.e. the double bond stays on the chain.

The engine's target checks matched: the C6–O bond is fully gone (cleavage [1–2]), the `[CH2]=[C](-O)-C` motif is present, and water appears as a product (1 after, 0 before).

### What is and is not established

- Verified by the engine: connectivity, atom/charge/radical bookkeeping, that all changed bonds lie on one path, and that the product is linked to the cleavage through shared edited atoms (C2, C3, O1).
- **Not** computed: any barrier or rate. The four-centre TS is geometrically tight, and in a real gas-phase pyrolysis a competing radical route (C–O homolysis to a C6 radical plus •OH, then •OH abstraction of the C5–H, then radical recombination) or a water-assisted six-centre relay may well be lower in energy. None of these was tested here, so their exclusion is not claimed. The geometry check for the key O···H contact was inconclusive ("capping loses a declared stereochemical relation"), so the required syn-periplanar alignment of C5–H with C6–O is an assumption, not a verified distance.
- The cited comparison cases involve different systems (aqueous base hydrolysis of methyl acetate, aqueous amide hydrolysis, alkane peroxyl H-shifts) and give no number applicable here; they were not used to rank this step.
- Irradiation, O₂ and excited-state terms are irrelevant: the recorded conditions remain dark (0 photons), gas medium, no oxygen.
