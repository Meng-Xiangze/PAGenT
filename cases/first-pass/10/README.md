# Case 10

[All questions](../README.md) · [Operation record](record.json)

**reported** · declared target matched · 7 requests

## Original question

A hydroxyl-terminated polylactic acid chain undergoes thermal depolymerization without added reagents. Propose a plausible reaction pathway that releases lactide.

## Starting pool

Submitted SMILES · `[OH:1][CH:2]([CH3:3])[C:4](=[O:5])[O:6][CH:7]([CH3:8])[C:9](=[O:10])[O:11][CH:12]([CH3:13])[C:14](=[O:15])[O:16]*`

Mapped structures in the initial material pool

`*[O:16][C:14]([CH:12]([O:11][C:9]([CH:7]([O:6][C:4]([CH:2]([O:1][H:17])[CH3:3])=[O:5])[CH3:8])=[O:10])[CH3:13])=[O:15]`

### Modelling assumptions

The unspecified PLA chain length and stereochemistry are represented by a three-lactate hydroxyl-terminated window with one open continuation at the acyl-oxygen end.

The unspecified lactide stereochemistry is left unassigned.

Thermal depolymerization without added reagents is taken to mean heat alone, with no photochemical excitation.

The plausible pathway is assumed to begin by intramolecular backbiting of the terminal hydroxyl group.

## Retained pathway

![Retained steps](path.svg)

Each row shows the participating species. The engine checked these edits against the material pool. It did not establish kinetics, chemical preference or agreement with the original question.

1. **4-centre cyclic concerted** · Form O1–C9 · Break O1–H17 · C9–O10 2→1 · Form O10–H17

2. **4-centre cyclic concerted** · C9–O10 1→2 · Break C9–O11 · Break O10–H17 · Form O11–H17

### Declared endpoint

- cleaved · `[C:1](=[O:2])([#6:3])[O:4][#6:5]`
- free · `CC1OC(=O)C(C)OC1=O`

## Computation

no new calculation

## First answer

The pathway is verified and confirmed. Summary of what was executed in the material pool (starting from the three‑lactate hydroxyl‑terminated window `[OH:1][CH:2]([CH3:3])[C:4](=[O:5])[O:6][CH:7]([CH3:8])[C:9](=[O:10])[O:11][CH:12]([CH3:13])[C:14](=[O:15])[O:16]*`):

**Mechanism — intramolecular "backbiting" of the terminal OH onto the second ester carbonyl**

Step 1 (primitive.cyclic_4center, accepted): the terminal hydroxyl O1–H17 adds across the C9=O10 carbonyl of the second lactate unit.
- O1–C9 forms (0→1); O1–H17 breaks; O10–H17 forms; C9–O10 drops 2→1.
- Product: neutral, closed‑shell tetrahedral intermediate, with the 6‑membered ring [O1,C2,C4,O6,C7,C9] now closed; no charges, no radicals (sum |charge| 0→0, unpaired 0→0).

Step 2 (primitive.cyclic_4center, accepted): collapse of that tetrahedral intermediate with proton transfer to the departing oxygen.
- C9–O10 returns 1→2; C9–O11 breaks; O10–H17 breaks; O11–H17 forms.
- Products: mol_3 = lactide, `CC1OC(=O)C(C)OC1=O` (atoms 1–10, ring O1–C2–C4(=O5)–O6–C7–C9(=O10)–O1); mol_4 = shortened HO‑terminated residue O11(H17)–C12(CH3 13)–C14(=O15)–O16* (open site s1 retained on O16).

Net transformation: HO–(lactate)₃–O* → lactide + HO–(lactate)–O* , i.e. two lactate units are excised as the cyclic dimer and the chain keeps its hydroxyl end and its continuation.

**Engine accounting**: 2 committed steps, 0 expansions, 0 supplements, 0 withdrawals, 0 rejected checks. `confirm_path` returned confirmed = true with endpoint_verified = true: the required ester cleavage pattern matched the broken bond C9–O11 (step 2), and free lactide went from 0 → 1 copy (atoms 1–10); no unlinked cleavages.

**Scope and open points** (so as not to overstate): both steps are 4‑centre cyclic proposals; the engine checked valence, Lewis bookkeeping and topology, not barriers. Geometry sampling of the reactant confirmed the O1···C9 contact is reachable only by chain folding (sampled heavy‑atom min/median ≈ 4.6/5.0 Å), and in the intermediate O10···O11 is ≈ 2.25/2.33 Å — plausible for collapse, but no transition state or barrier was computed. I did not use a water/acid relay (none is present, and none may be added under "without added reagents"); a stepwise ionic addition/elimination was not attempted, and this exploration does not exclude it — in a neat melt without charge stabilization the neutral concerted route was preferred. Lactide and chain stereochemistry were left unassigned, chain length beyond the drawn window was not expanded, and depolymerization feasibility at a given temperature (ceiling temperature, catalyst traces) is outside what was verified here.
