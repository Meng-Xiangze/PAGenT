# Case 71

[All questions](../README.md) · [Operation record](record.json)

**reported** · declared target matched · 5 requests

## Original question

Consider a polybutadiene chain reacting with singlet molecular oxygen (¹O₂). Singlet oxygen is in unlimited supply. Propose a plausible elementary pathway that forms an allylic hydroperoxide on the chain.

## Starting pool

Submitted SMILES · `[*]CC=CC[*].O=O`

Mapped structures in the initial material pool

`*[CH2:1][CH:2]=[CH:3][CH2:4]*`

`[O:5]=[O:6]` · a1Delta_g

### Modelling assumptions

The polybutadiene is treated as a regular 1,4-addition chain; cis/trans geometry and any 1,2-units are unspecified.

The allylic hydroperoxide is assumed to form at an allylic CH2 of the 1,4-polybutadiene repeat by an ene-type reaction with singlet oxygen.

Singlet oxygen is supplied in unlimited excess; no initiator or other reagent is specified.

## Retained pathway

![Retained steps](path.svg)

Each row shows the participating species. The engine checked these edits against the material pool. It did not establish kinetics, chemical preference or agreement with the original question.

1. **6-centre cyclic concerted** · C1–C2 1→2 · C2–C3 2→1 · Form C3–O5 · O5–O6 2→1 · Form O6–H7 · C1 implicit H 2→1 · O5–O6 a1Delta_g→∅

### Declared endpoint

- chain · `[#6]=[#6]-[#6]-[O&X2]-[O&X2&H1]`

## Computation

no new calculation

## First answer

## Verified pathway

The exploration is complete: the one-step, concerted 6-centre ene reaction between the 1,4-polybutadiene repeat unit and singlet oxygen (a1Δg) was checked and committed, and the declared chain endpoint—an allylic hydroperoxide—was confirmed (`confirm_path`, path bd2c2bd645c9, 1 step, 0 expansions, 0 withdrawals).

## Mechanism

In the four-carbon window C1(H2)–C2(H)=C3(H)–C4(H2), C1 is the allylic CH2. Singlet O₂ is a closed-shell electrophile whose O=O π bond is the ene acceptor. Allowing the engine to supply the singlet-term O₂, a single cyclic six-centre transition state closes the ring C1–C2–C3–O5–O6–H(7):

- The C1–H bond breaks, and that hydrogen forms O6–H (H7 becomes an oxygen-bound H).
- The O5=O6 double bond drops to a single bond, giving the O–O unit of the hydroperoxide.
- O5 forms a new bond to C3.
- The original C2=C3 π bond is consumed, and a new π bond is made between C1 and C2.

So the double bond migrates one position along the chain and the peroxide unit lands on C3, which is now the allylic carbon next to the shifted C1=C2 double bond. Net result:

C4–C3(O5–O6–H)–C2=C1, i.e. an allylic hydroperoxide on the chain, with the chain's open ports (s1 at C1, s2 at C4) untouched—no chain cleavage, no net change in element or charge balance (C₄H₆O₂ before and after), and every atom remains a closed-shell singlet (0 unpaired electrons, 0 formal charge).

The verified atom changes were: C1–C2 1→2, C2–C3 2→1, C1–H 1→0, C3–O5 0→1, O5–O6 2→1, O6–H 0→1.

## What was and was not checked

- Checked: element/charge/radical bookkeeping, the alternating bond edits of the six-membered TS, consumption of the a1Δg term, and that the final chain motif [#6]=[#6]-[#6]-O-O-H is present (endpoint_verified true).
- Not checked: no barrier, no DFT, no rate comparison. The singlet-oxygen ene reaction is the textbook route, but the engine did not exclude alternatives. In particular, an open perepoxide-type or stepwise biradical/zwitterionic pathway is conceivable in principle; this proposal does not claim the concerted 6-centre path is the only one, nor that it is lowest in energy.
- The geometric question of which allylic CH2 (C1 vs. C4) reacts is a symmetry/statistics matter for a regular 1,4-polybutadiene; the two ends are equivalent here.
- Unspecified: stereochemistry (cis/trans of the original chain and of the new double bond), and any solvent effect. The medium was not stated, and none was assumed.
