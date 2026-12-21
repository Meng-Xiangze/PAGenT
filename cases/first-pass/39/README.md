# Case 39

[All questions](../README.md) · [Operation record](record.json)

**reported** · declared target matched · 5 requests

## Original question

Poly(vinyl acetate) (PVAc), repeating unit –CH2–CH(OCOCH3)–, is heated under nitrogen, with no O2, in the presence of a trace of acetic acid already formed. Propose a plausible elementary pathway that forms a C=C bond on the polymer backbone and releases a free acetic acid molecule, so that acetic acid is still present at the end.

## Starting pool

Submitted SMILES · `[*:1]CC([*:2])OC(=O)C.CC(=O)O`

Mapped structures in the initial material pool

`*[CH2:1][CH:2](*)[O:3][C:4](=[O:5])[CH3:6]`

`[CH3:7][C:8](=[O:9])[O:10][H:11]`

### Modelling assumptions

Nitrogen is an inert atmosphere and is not represented as a reacting molecule.

The stated trace of acetic acid already present is represented by one intact acetic acid molecule in addition to the polymer.

The reaction is taken as thermal condensed-phase pyrolysis without illumination; no bulk gas phase or solvent is implied by the nitrogen blanket.

The polymer is represented by one shortest PVAc repeat period with two open continuation sites; the actual chain continues at both sites.

The C=C bond is assumed to form between a backbone CH2 carbon and the adjacent CH(OAc) carbon within the polymer.

## Retained pathway

![Retained steps](path.svg)

Each row shows the participating species. The engine checked these edits against the material pool. It did not establish kinetics, chemical preference or agreement with the original question.

1. **6-centre cyclic concerted** · C1–C2 1→2 · Break C2–O3 · O3–C4 1→2 · C4–O5 2→1 · Form O5–H12 · C1 implicit H 2→1

### Declared endpoint

- cleaved · `[C&H1:1]-[O:2]`
- chain · `[C&H1]=[C&H1]`
- free · `CC(=O)O`
- present · `CC(=O)O`

## Computation

no new calculation

## First answer

A plausible route is a single concerted intramolecular **six-membered syn-elimination** (ester pyrolysis) within one PVAc repeat unit. It needs no O₂, no radical and no ionic intermediate.

**Verified atom changes (step 1, `primitive.cyclic_6center`)**

Numbering from the pool: C1 = backbone CH₂, C2 = backbone CH(OAc), O3 = ester alkoxy O, C4 = acetyl carbonyl C, O5 = acetyl carbonyl O, H12 = one H on C1.

- C1–C2 single → **double** (backbone C=C formed)
- C1–H12 single → none (β-H removed)
- C2–O3 single → none (acetate detached from the backbone)
- O3–C4 single → double
- C4–O5 double → single
- O5–H12 none → single
- Product: backbone alkene unit (`C1=C2`, both continuation sites retained) + one free acetic acid molecule (`O3=C4(-C6)–O5–H12`).

This is the usual cyclic-TS formalism for thermal elimination from a vinyl-acetate-type ester: the β-H is delivered to the carbonyl oxygen while the acyl–O bond order shifts to restore the carboxylic acid. The transition state is a neutral 6-center ring [C1–C2–O3–C4–O5–H12]; electron bookkeeping is conserved (charge 0, zero unpaired electrons, one intramolecular molecule → two molecules).

**Acetic acid balance**

Before the step the pool already contained one acetic acid molecule from the stated trace; the step releases one additional free acetic acid. The `free` and `present` targets were both confirmed (CC(=O)O count 1 → 2), so acetic acid remains at the end as required. The pre-existing molecule (atoms 7–11) was not consumed.

**Engine record**

`confirm_path` confirmed: backbone C=C chain motif, C–O cleavage, free acetic acid, and retained acetic acid; no unlinked cleavages. Operations: 1 accepted step, 0 expansions, 0 supplies, 0 withdrawn steps, 0 rejected step checks. The reaction was treated as dark thermal pyrolysis; the check verifies bonds, electron bookkeeping and targets only.

**Unchecked requirements**

The barrier and absolute rate were not calculated here, so this is a chemically plausible pathway rather than a demonstrated feasible one under the user's exact temperature; the ester-pyrolysis analogy is a precedent, not a measured barrier for this polymer. Chain-length and packing effects beyond one repeat unit are also outside the checked scope.
