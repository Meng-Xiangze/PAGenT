# Case 60

[All questions](../README.md) · [Operation record](record.json)

**reported** · declared target matched · 10 requests

## Original question

Consider a polyethylene chain containing one ketone group, –CH2–C(=O)–CH2–, in its backbone, exposed to sunlight. Propose a plausible elementary pathway that cleaves the chain at that ketone, leaving a chain-end acyl radical on one fragment and an alkyl radical end on the other.

## Starting pool

Submitted SMILES · `[*]CC(=O)CC[*]`

Mapped structures in the initial material pool

`*[CH2:1][C:2](=[O:3])[CH2:4][CH2:5]*`

### Modelling assumptions

The open * sites represent the continuation of a symmetric polyethylene backbone beyond the locally drawn window.

Sunlight supplies photons absorbed by the ketone; no oxygen or water is explicitly supplied by the question.

The two alpha CH2 groups flanking the ketone are treated as equivalent for the proposed alpha-cleavage event.

The fragments remain open to further chain continuation at their remote * sites.

## Retained pathway

![Retained steps](path.svg)

Each row shows the participating species. The engine checked these edits against the material pool. It did not establish kinetics, chemical preference or agreement with the original question.

1. **Homolysis ↔ recombination** · C2–O3 2→1 · C2 unpaired e⁻ 0→1 · O3 unpaired e⁻ 0→1

2. **Radical 3-centre relay** · Break C1–C2 · C2–O3 1→2 · C1 unpaired e⁻ 0→1 · O3 unpaired e⁻ 1→0

### Declared endpoint

- cleaved · `[CH2;D2:1][C;H0;D3:2](=[O])[#6]`
- chain · `[C;H0;D2;+0](=[O])[#6]`
- chain · `[CH2;D1;+0][#6]`

## Computation

no new calculation

## First answer

A plausible pathway is Norrish type I α-cleavage of the in-chain ketone. It was checked in the polymer pool and the declared endpoint was confirmed.

### Verified elementary steps

1. **Ketone photoexcitation**\
   The ketone carbonyl absorbs one photon, represented as excitation of the C=O π bond:
   - C2–O3 bond order: 2 → 1\
   - Unpaired electrons appear on both C2 and O3\
   This is the two-centre excited carbonyl diradical representation.

2. **α-C–C cleavage with carbonyl re-formation**\
   A radical three-centre relay was executed with O3 as the radical donor, C2 as the relay centre, and C1 as the departing α-carbon:
   - C1–C2 σ bond: 1 → 0, cleaving the backbone
   - C2–O3 bond: 1 → 2, restoring the carbonyl π bond
   - The O3 unpaired electron is consumed
   - C1 gains an unpaired electron
   - C2 retains an unpaired electron as the acyl radical centre

### Final fragments

- **Alkyl radical fragment:** atom C1 is a terminal CH₂ radical still bonded to the next chain carbon C6.
- **Acyl radical fragment:** atom C2 is an acyl radical, bonded to O3 by a C=O double bond and to C4 by the retained polymer-chain bond.

The confirmed checks were:
- cleaved original C1–C2 bond;
- acyl-radical chain motif matched at atoms [2, 3, 4];
- terminal CH₂ alkyl-radical motif matched at atoms [1, 6].

### Operations

- 2 chemical steps
- 1 chain expansion
- 0 added external supplies
- 1 withdrawal of an uncommitted proposal; this was a drafting correction, not a rejected chemical step
- 0 rejected step checks
- Path confirmed successfully.

The engine verified the bond changes, electron bookkeeping, fragment connectivity, and declared structural endpoint. It did **not** verify photon absorption efficiency, excited-state dynamics, spin coupling, intersystem crossing, or whether the radical pair escapes the cage. Those remain mechanistic assumptions behind the proposed Norrish-type α-cleavage.
