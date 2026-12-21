# Case 39

[All questions](../README.md) · [Operation record](record.json)

**reported** · declared target matched · 5 requests

## Original question

Poly(vinyl acetate) (PVAc), repeating unit –CH2–CH(OCOCH3)–, is heated under nitrogen, with no O2, in the presence of a trace of acetic acid already formed. Propose a plausible elementary pathway that forms a C=C bond on the polymer backbone and releases a free acetic acid molecule, so that acetic acid is still present at the end.

## Starting pool

Submitted SMILES · `[*:1][CH2:1][CH:2]([*:2])[O:3][C:4](=[O:5])[CH3:6].[CH3:7][C:8](=[O:9])[OH:10]`

Mapped structures in the initial material pool

`*[CH2:1][CH:2](*)[O:3][C:4](=[O:5])[CH3:6]`

`[CH3:7][C:8](=[O:9])[O:10][H:11]`

### Modelling assumptions

Nitrogen is an inert blanket and O2 is excluded throughout, so no oxidation step is included.

Heating is purely thermal; no illumination is stated.

The trace acetic acid is already present before heating, as a residue of earlier deacetylation.

The polymer is treated as a regular linear PVAc chain; the elimination site is unspecified along the backbone.

The released acetic acid is a separate, neutral molecule, identical to the supplied trace acid.

Tactic/stereochemical configuration of PVAc is not specified and is not required.

## Retained pathway

![Retained steps](path.svg)

Each row shows the participating species. The engine checked these edits against the material pool. It did not establish kinetics, chemical preference or agreement with the original question.

1. **6-centre cyclic concerted** · C1–C2 1→2 · Break C2–O3 · O3–C4 1→2 · C4–O5 2→1 · Form O5–H12 · C1 implicit H 2→1

### Declared endpoint

- cleaved · `[CH:1]([C])[O:2][C](=O)C`
- chain · `[C&H1]=[C&H1]`
- free · `CC(=O)O`
- present · `CC(=O)O`

## Computation

no new calculation

## First answer

## Plausible pathway: thermal six-centre syn-elimination of acetic acid from PVAc

**One elementary step** was checked, committed and confirmed against the endpoint.

### Atom changes (numbered pool)

Starting repeat unit: C1 (CH₂)–C2 (CH bearing OAc)–O3–C4(=O5)–C6 (CH₃); trace acetic acid (atoms 7–11) is separate.

In a single cyclic six-centre transition state:

- C1–C2 single bond → double bond, forming the backbone C=C.
- One hydrogen on C1 transfers to the ester carbonyl oxygen O5.
- The C2–O3 ester bond breaks.
- O3–C4 single bond → double bond.
- C4=O5 double bond → single bond.

Net result: the acetate fragment becomes free acetic acid, O3=C4(–O5–H12)–C6, while the polymer backbone retains its two open sites and becomes –CH=CH–.

### What was verified

- **Cleaved:** bond C2–O3 is absent in the product (matched, atoms 2 and 3).
- **Chain:** C1=C2 double bond with both carbons bearing one H (matched, atoms 1 and 2).
- **Free acetic acid:** CC(=O)O count rises from 1 to 2 (matched, atoms 3–6 and H12).
- **Present acetic acid:** still present at the end because the pre-existing trace molecule (atoms 7–11) is untouched.
- Element balance C₄H₆O₂ → C₂H₂ fragment + C₂H₄O₂; neutral, closed-shell, no radicals or charges.
- Operations: 1 accepted step, 0 expansions, 0 supplements, 0 withdrawals, 0 rejected checks.

### Mechanistic character and uncertainty

This is a concerted, neutral, retro-ene-like β-H transfer to the carbonyl oxygen coupled with C–O cleavage, giving a six-membered TS. Because it creates no ion pair, it is reasonable in the nonpolar polymer melt under N₂. The supplied trace acetic acid is not consumed in this step; it simply remains as the residual acid, and the newly released molecule adds to it.

The engine checked connectivity, valence and electron bookkeeping only. It did not compute a barrier or establish that this concerted route is kinetically preferred over radical or acid-assisted alternatives; the sampled geometry (C1···O5 ≈ 3.3 Å) is a distance clue, not evidence of a TS energy.
