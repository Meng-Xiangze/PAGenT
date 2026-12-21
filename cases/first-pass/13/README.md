# Case 13

[All questions](../README.md) · [Operation record](record.json)

**reported** · declared target matched · 5 requests

## Original question

Consider poly(vinyl acetate) (PVAc) heated in the dark without oxygen or added reagents. Propose a plausible elementary pathway that releases a free, closed-shell acetic acid molecule and leaves an unsaturation on the polymer backbone.

## Starting pool

Submitted SMILES · `[*:1]CC([*:2])OC(C)=O`

Mapped structures in the initial material pool

`*[CH2:1][CH:2](*)[O:3][C:4]([CH3:5])=[O:6]`

### Modelling assumptions

The polymer is represented as a regular head-to-tail PVAc chain; chain length and stereochemical configuration do not affect the local elimination motif.

The carbon bearing the acetate is treated as having an adjacent backbone CH2 that supplies the beta hydrogen in the same elementary step.

Only the stated anhydrous, dark thermal conditions are imposed; no catalyst, reagent or oxygen is supplied.

## Retained pathway

![Retained steps](path.svg)

Each row shows the participating species. The engine checked these edits against the material pool. It did not establish kinetics, chemical preference or agreement with the original question.

1. **6-centre cyclic concerted** · C1–C2 1→2 · Break C2–O3 · O3–C4 1→2 · C4–O6 2→1 · Form O6–H7 · C1 implicit H 2→1

### Declared endpoint

- free · `CC(=O)O`
- chain · `[C&H1]=[C&H1]`
- cleaved · `[CH:1][O:2]C(=O)C`

## Computation

no new calculation

## First answer

A plausible elementary route is a concerted six-center β-elimination / ester pyrolysis of a PVAc repeat unit.

**Verified atom-level change (one accepted step):**

Starting local fragment:\
`–CH₂–CH(O–C(=O)–CH₃)–`

In the numbered pool:

- C1 bears the β-H (H7) and is bonded to C2.
- C2 is the backbone carbon bearing the acetate oxygen O3.
- O3 is the alkoxy oxygen of the acetate; C4 is the acetyl carbon, doubly bonded to carbonyl oxygen O6 and singly bonded to methyl C5.

In a single cyclic six-center step, the atoms are ordered\
**C1–C2–O3–C4–O6–H7**.

The bond changes returned and committed are:

- C1–C2: single → double, forming the backbone alkene.
- C1–H7: broken.
- C2–O3: broken, releasing the acetate fragment from the backbone.
- O3–C4: single → double; the ester alkoxy O becomes the acid carbonyl O.
- C4–O6: double → single; the former carbonyl O becomes the hydroxyl O.
- O6–H7: formed, giving the acidic O–H.

Net result: one neutral, closed-shell acetic acid molecule `CC(=O)O` (O3=C4–C5, with C4–O6–H7), plus a backbone unit containing `CH=CH`. Element bookkeeping is conserved: before and after are C₄H₆O₂; radical count and total charge remain zero.

**Conditions and verification scope**

- This was tested under the stated dark, anhydrous conditions: no photons, oxygen, catalyst, or added reagent; no expansion or replenishment was needed.
- The engine accepted the electron and bond bookkeeping and confirmed the path: the released closed-shell acetic acid is structurally linked to the C2–O3 cleavage, and the newly formed backbone unsaturation is present.
- This is a plausible thermal ester-elimination motif, but the calculation did not establish a barrier or rate. PVAc pyrolysis may involve other competing channels, and the actual onset temperature and condensed-phase environment remain unresolved.
