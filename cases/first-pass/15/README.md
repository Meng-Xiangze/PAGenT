# Case 15

[All questions](../README.md) · [Operation record](record.json)

**reported** · declared target matched · 6 requests

## Original question

A cellulose chain composed of β-1,4-linked glucopyranosyl units, each bearing hydroxyl groups at C2, C3 and C6, undergoes inert thermal pyrolysis under nitrogen, with no O2 and no irradiation. Propose a plausible elementary pathway that thermally eliminates water from a glucose unit, losing the C6 hydroxyl and forming a carbon–carbon double bond between C5 and C6. Water must be released as a product, and the double bond must remain on the polymer.

## Starting pool

Submitted SMILES · `OC[C@H]1O[C@@H]([*:1])[C@H](O)[C@@H](O)[C@@H]1O[*:2]`

Mapped structures in the initial material pool

`*[C@@H:5]1[O:4][C@H:3]([CH2:2][O:1][H:12])[C@@H:10]([O:11]*)[C@H:8]([O:9][H:14])[C@H:6]1[O:7][H:13]`

### Modelling assumptions

The polymer is regular linear cellulose modeled by one β-D-glucopyranosyl residue; the C1-to-O4 glycosidic junction between adjacent copies is C–O.

The hydroxyl oxygen at C6 is the oxygen retained in the released water, with the second hydrogen supplied by the C5 position in a formal β-elimination.

No catalyst or additional chemical reagent is supplied by the stated inert thermal conditions; unspecified temperature is not fixed.

## Retained pathway

![Retained steps](path.svg)

Each row shows the participating species. The engine checked these edits against the material pool. It did not establish kinetics, chemical preference or agreement with the original question.

1. **4-centre cyclic concerted** · Break O1–C2 · Form O1–H15 · C2–C3 1→2 · C3 implicit H 1→0

### Declared endpoint

- cleaved · `[CH2:1][OH:2]`
- chain · `[O;R][C;R](=[CH2])[C;R]`
- free · `O`

## Computation

no new calculation

## First answer

The pathway was accepted and the structural endpoint confirmed as a single elementary step.

**Verified elementary step (concerted 4-centre elimination):**

- The C6 hydroxyl oxygen, atom O1, is bonded to the C6 carbon, atom C2.
- The adjacent C5 carbon, atom C3, supplies its hydrogen, H15.
- In one cyclic four-centre transition state:
  - O1–C2 breaks: bond order 1 → 0;
  - C3–H15 breaks: 1 → 0;
  - O1–H15 forms: 0 → 1;
  - C2–C3, the C5–C6 bond, increases from single to double: 1 → 2.

The resulting O1 bears its original hydrogen H12 plus H15 and is released as neutral water. The C5–C6 double bond remains in the polymer: C2 is now the terminal =CH₂ carbon at C6, while C3 remains in the pyranose ring at C5. No ring was formed or opened, no charges or radicals were produced, and both polymer open sites were retained.

**Recorded endpoint checks:**

- Cleavage of the C6 hydroxyl C–O bond: matched, with broken bond O1–C2.
- Retention of the polymer double bond: matched against the C5–C6 alkene environment.
- Release of water: matched as free H₂O.

**Conditions and execution record:**

- Dark conditions with zero allowed photons; no O₂ was supplied.
- Operations: 1 accepted chemical step, 0 chain expansions, 0 supplements, 0 withdrawals, 0 rejected step checks.
- The step was committed, not rejected or withdrawn.

The engine verifies connectivity, atom balance, charge and electron bookkeeping; it does not establish the actual activation barrier. Thus this is a formally valid neutral thermal β-elimination route, but its practical high-temperature feasibility relative to competing radical or surface-mediated pyrolysis channels remains uncalculated here.
