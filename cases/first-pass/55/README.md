# Case 55

[All questions](../README.md) · [Operation record](record.json)

**reported** · declared target matched · 18 requests

## Original question

Consider a polyethylene chain carrying one secondary hydroperoxide group, –CH2–CH(OOH)–CH2–, heated in humid air in the dark. Propose a plausible elementary pathway that forms a carboxylic acid group on the chain.

## Starting pool

Submitted SMILES · `[*:1]CC(OO)CC[*:2].O=O.O`

Mapped structures in the initial material pool

`*[CH2:1][CH:2]([O:3][O:4][H:10])[CH2:5][CH2:6]*`

`[O:7]=[O:8]` · X3Sigma_g-

`[O:9]([H:11])[H:12]`

### Modelling assumptions

The written window *-CH2-CH(OOH)-CH2-CH2-* is a finite local fragment of the polyethylene chain; * marks continuation of the unmodified polymer backbone.

Air supplies triplet molecular oxygen, and the stated humid condition supplies water; the polymer is heated without illumination.

The carboxylic acid formed is a chain-bound -C(=O)OH motif; its precise position along the chain is unspecified by the request.

## Retained pathway

![Retained steps](path.svg)

Each row shows the participating species. The engine checked these edits against the material pool. It did not establish kinetics, chemical preference or agreement with the original question.

1. **Homolysis ↔ recombination** · Break O3–O4 · O3 unpaired e⁻ 0→1 · O4 unpaired e⁻ 0→1

2. **Radical 3-centre relay** · Break C1–C2 · C2–O3 1→2 · C1 unpaired e⁻ 0→1 · O3 unpaired e⁻ 1→0

3. **Radical 3-centre relay** · Form O4–H16 · C2 implicit H 1→0 · C2 unpaired e⁻ 0→1 · O4 unpaired e⁻ 1→0

4. **Homolysis ↔ recombination** · Form C2–O7 · O7–O8 2→1 · C2 unpaired e⁻ 1→0 · O8 unpaired e⁻ 0→1 · O7–O8 triplet→∅

5. **Radical 3-centre relay** · Form O8–H17 · C5 implicit H 2→1 · C5 unpaired e⁻ 0→1 · O8 unpaired e⁻ 1→0

6. **6-centre cyclic concerted** · C2–O3 2→1 · Form C2–O9 · Form O3–H14 · Break O9–H11 · Form H11–O13 · Break O13–H14

7. **6-centre cyclic concerted** · C2–O3 1→2 · Break C2–O7 · Break O3–H14 · Form O7–H11 · Break H11–O13 · Form O13–H14

### Declared endpoint

- formed · `[C&X3](=O)-[O&H1]`

## Computation

no new calculation

## First answer

A plausible thermal, dark-air route is a hydroperoxide homolysis/β-scission sequence followed by acyl-radical oxidation and water-assisted peracid hydrolysis. The engine confirmed the resulting chain-bound carboxylic acid motif at atoms C2(=O3)–O9H12, with C2 still bonded to the polyethylene fragment through C5–C6. It recorded 7 committed elementary steps, 1 added water supply, 0 withdrawn steps and 0 rejected checks.

### Proposed sequence

1. **O–O homolysis.**\
   Break O3–O4 of –CH(O–OH)–, giving the macromolecular alkoxy radical C2–O3• and HO• (O4–H10). This is thermal initiation; spin coupling in the radical pair is not assigned.

2. **β-Scission of the alkoxy radical.**\
   C1–C2 breaks while C2–O3 becomes a double bond. Because C2 retains its hydrogen, this produces a chain-bound aldehyde C2(=O3)H and a carbon radical on the severed C1 backbone fragment. Thus a backbone C–C bond is cleaved, but the aldehyde remains attached to the C5–C6 chain fragment.

3. **Aldehydic H abstraction.**\
   HO• abstracts the aldehydic hydrogen from C2, forming water O4–H10,H16 and the acyl radical C2•=O3.

4. **O₂ trapping.**\
   Triplet O2 adds at C2, giving the acylperoxyl radical C2(=O3)–O7–O8•. The engine tracks the Lewis connectivity; it does not establish spin evolution or barrier.

5. **Hydrogen transfer to the peroxyl terminus.**\
   O8• abstracts a hydrogen from the adjacent α-carbon C5, producing the peracid C2(=O3)–O7–O8H17 and a C5 radical. The sampled C5···O8 separation was 3.74 Å; this is a geometric check only, not a barrier.

6. **Water addition to the peracid carbonyl through a six-center relay.**\
   Water O9 adds to C2 while a second water O13 relays a proton to carbonyl O3. C2–O3 goes from double to single, C2–O9 forms, O3–H14 forms, and O13 is regenerated. This gives a neutral tetrahedral intermediate without requiring a naked zwitterion.

7. **Tetrahedral collapse and proton relay.**\
   C2–O3 reforms the carbonyl and C2–O7 breaks. The O3 hydrogen is relayed through O13 to the departing peroxide oxygen O7, giving O7–H11. The products are the chain-bound carboxylic acid C2(=O3)–O9H12 and neutral H2O2 (O7–O8H11,H17); the relay water O13 is regenerated.

### Outcome and limitations

- Verified acid motif: **C2(=O3)–O9H12**, attached through C2–C5–C6 to the polyethylene continuation.
- Coproducts in the modeled pool include H₂O₂, water from OH abstraction, and the regenerated relay water.
- Carbon radicals at C1 and C5 remain in the modeled endpoint. In real air they would be trapped further, most obviously by O₂, but those downstream reactions are not needed for the acid motif and were not included.
- The engine verified atom and electron bookkeeping and the structural target. It did **not** verify activation barriers, radical-pair spin, cage escape, temperature-dependent rates, or whether water addition/hydrolysis outcompetes other peracid reactions. The relay is motivated by the H1/H2 precedents rather than by a calculation here. This is a plausible pathway, not a claim that the engine excluded alternatives.
