# Case 59

[All questions](../README.md) · [Operation record](record.json)

**reported** · declared target matched · 17 requests

## Original question

A polyethylene chain containing one ketone group, –CH2–C(=O)–CH2–, in its backbone is left in sunlight. Propose a plausible elementary pathway by which the chain breaks at that ketone, giving a methyl-ketone chain end on one fragment and a vinyl chain end on the other.

## Starting pool

Submitted SMILES · `[*:1]CCCC(=O)CCCC[*:2]`

Mapped structures in the initial material pool

`*[CH2:1][CH2:2][CH2:3][C:4](=[O:5])[CH2:6][CH2:7][CH2:8][CH2:9]*`

### Modelling assumptions

The written window is a local segment of a regular linear polyethylene chain; the actual degree of polymerization and end groups are unspecified and are represented by the two continuation sites.

Sunlight is treated as supplying excitation for ketone photochemistry; the photon dose is unspecified, and no oxygen, water, or other reagent is assumed unless explicitly supplied.

The Norrish-II gamma-H abstraction is taken from a backbone methylene three bonds beyond the carbonyl on one side; the two sides of the centrosymmetric local window are equivalent for the requested pathway.

No scission other than the alpha-beta backbone bond accompanying the Norrish-II fragmentation is required.

## Retained pathway

![Retained steps](path.svg)

Each row shows the participating species. The engine checked these edits against the material pool. It did not establish kinetics, chemical preference or agreement with the original question.

1. **Homolysis ↔ recombination** · C4–O5 2→1 · C4 unpaired e⁻ 0→1 · O5 unpaired e⁻ 0→1

2. **Radical 3-centre relay** · Form O5–H12 · C1 implicit H 2→1 · C1 unpaired e⁻ 0→1 · O5 unpaired e⁻ 1→0

3. **Radical 3-centre relay** · C1–C2 1→2 · Break C2–C3 · C1 unpaired e⁻ 1→0 · C3 unpaired e⁻ 0→1

4. **Radical 3-centre relay** · C4–O5 1→2 · Break O5–H12 · C4 unpaired e⁻ 1→0 · H12 unpaired e⁻ 0→1

5. **Homolysis ↔ recombination** · Form C3–H12 · C3 unpaired e⁻ 1→0 · H12 unpaired e⁻ 1→0

### Declared endpoint

- chain · `[C&H3]-C(=O)-[C&H2]`
- chain · `[C&H2]=[C&H1]-[C&H2]`
- cleaved · `O=C-[CH2:1]-[CH2:2]`

## Computation

no new calculation

## First answer

This is a Norrish Type II pathway for the backbone ketone.

### Elementary steps verified

1. **Light absorption / carbonyl excitation (step 1)**\
   Sunlight excites the ketone. In the atom-and-bond bookkeeping this was represented by changing the carbonyl bond C4=O5 from double to single with one unpaired electron on C4 and one on O5. One photon was recorded as an absorption hypothesis; this is a representation of n,π* biradical character, not evidence for a particular excited-state lifetime or surface crossing.

2. **Intramolecular γ-H abstraction (step 2)**\
   The oxygen radical O5 abstracts a hydrogen from the backbone methylene C1, three bonds from the carbonyl, through the six-membered O–C–C–C–C–H arrangement characteristic of Norrish II chemistry. This forms O5–H12 and leaves radical centers at C1 and C4—a 1,4-biradical.

3. **β-scission and backbone cleavage (step 3)**\
   The C1 radical forms the C1=C2 π bond while the C2–C3 σ bond breaks. The radical is transferred to C3. This is the actual chain-breaking step: C2–C3 becomes disconnected, and C1=C2 is the vinyl end. In the numbered structure, C2H2=C1H–C10H2– continues into the polymer.

4. **Restoration of the carbonyl (step 4)**\
   The O5–H12 bond is converted back into the C4=O5 carbonyl bond, leaving C4 as a ketone carbon and releasing H12 as a hydrogen radical.

5. **Methyl formation at the ketone end (step 5)**\
   H12 recombines with the radical at C3. C3 therefore becomes CH3 attached to C4=O5, producing the methyl-ketone chain end C3H3–C4(=O)–C6H2–.

### Endpoint verification

The confirmed path used **5 committed steps, 1 chain expansion, 0 added supplies, 1 withdrawn pending proposal, and 0 rejected step checks**. The expansion created the neighboring methylene needed to verify the vinyl chain-end environment; it was not a chemical step.

- Cleavage check matched the broken bond **[2,3]** at step 3.
- Methyl-ketone check matched atoms **[3,4,5,6]**.
- Vinyl check matched atoms **[1,2,10]**.
- All five steps fed the products; there were no unlinked cleavages or photon steps.
- The withdrawn proposal was an uncommitted forward C3–C4 homolysis that would have produced an unwanted diradical pair. It was discarded by withdrawal, not chemically rejected as an impossible route.

### Limits of the verification

The engine checked connectivity, hydrogen and electron bookkeeping, photon accounting, and the stated structural targets. It did not verify the excited-state absorption, spin coupling, conformational population, surface crossing, or kinetic barrier. The sampled open-chain geometry is a conformational clue only; folding into a reactive γ-H abstraction geometry is assumed. No alternative mechanism is claimed to have been excluded.
