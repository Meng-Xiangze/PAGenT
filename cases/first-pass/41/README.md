# Case 41

[All questions](../README.md) · [Operation record](record.json)

**not_achievable** · unconfirmed · 2 requests

## Original question

Saturated polyethylene (PE), repeating unit –CH2CH2–, is in contact with a trace of acetic acid, in the dark, under anaerobic conditions. Propose a plausible elementary pathway in which acetic acid catalyzes backbone chain scission of the polyethylene chain.

## Starting pool

Submitted SMILES · `[*:1][CH2:1][CH2:2][*:2].[CH3:3][C:4](=[O:5])[OH:6]`

Mapped structures in the initial material pool

`*[CH2:1][CH2:2]*`

`[CH3:3][C:4](=[O:5])[O:6][H:7]`

### Modelling assumptions

The polyethylene is an otherwise clean, saturated linear chain represented by one open –CH2CH2– repeat with continuations at both ports.

Acetic acid is present only in trace catalytic amount and must be regenerated intact.

Anaerobic means no O2 or other oxygen/radical initiator is supplied.

Dark means no photochemical initiation; no temperature or other energy input is stated.

No adventitious hydroperoxides, unsaturation, catalysts, or impurities are assumed.

No reaction steps retained.

### Declared endpoint

- cleaved · `[CH2:1]-[CH2:2]`
- present · `CC(=O)O`

## Computation

no new calculation

## First answer

The requested dark, anaerobic, acetic-acid-catalyzed backbone C–C scission of saturated polyethylene is not elementary-feasible in this system. PE contains only strong C–C and C–H sigma bonds; the pool provides no radical, unsaturation, O2, peroxide, photochemical excitation, or other initiator. A C–C homolysis would demand cleavage of a ~90 kcal/mol bond to form two carbon radicals, and acetic acid cannot supply radicals or a low-energy path to generate them under dark anaerobic conditions. Heterolytic C–C cleavage would produce an unstabilized primary carbocation/carbanion pair; acetic acid is a weak acid and cannot protonate an alkane C–C bond or stabilize such a pair in a nonpolar polyethylene phase. The only closed-shell acid/base chemistry available to acetic acid is proton transfer, which cannot cleave the PE backbone. No listed elementary rule can create the required radical or ionic initiator while regenerating intact acetic acid, so the endpoint [CH2:1]-[CH2:2] cleavage with retained CC(=O)O cannot be reached by a plausible elementary pathway under the stated conditions. This is a mechanistic infeasibility of the stated system, not a claim that all conceivable initiated PE degradation routes are impossible.
