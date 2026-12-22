# 13 · Acetic acid elimination from PVAc

[All cases](../README.md)  ·  [Operation record](record.json)  ·  [← 12](../12/README.md)  ·  [14 →](../14/README.md)

**Answered** · declared target matched · 6 requests

## Original question

Consider poly(vinyl acetate) (PVAc) heated in the dark without oxygen or added reagents. Propose a plausible elementary pathway that releases a free, closed-shell acetic acid molecule and leaves an unsaturation on the polymer backbone.

## Retained pathway

![Retained events in sequence](path.svg)

Brackets with ‡ show proposed bond changes. Electronic labels describe the proposed states.

## First answer

## Proposed pathway: concerted six-centred elimination

For a PVAc repeat unit, `–CH₂–CH(OAc)–`, the most economical closed-shell elementary step consistent with the request is an intramolecular **six-centred retro-ene/ester-pyrolysis-type elimination**. It uses only thermal energy and no oxygen, photons, catalyst, or added reagent.

### Verified atom-level changes (one accepted elementary step)

Using the numbered atoms of the repeat unit:

| Change | Atoms |
|---|---|
| Backbone β-C–H bond broken | C1–H7 → 0 |
| Backbone C=C formed | C1–C2: 1 → 2 |
| Ester C–O bond broken | C2–O3: 1 → 0 |
| Ester oxygen becomes carbonyl | O3–C4: 1 → 2 |
| Original carbonyl becomes hydroxyl | C4–O5: 2 → 1 |
| Proton transferred to oxygen | O5–H7: 0 → 1 |

The six atoms in the cyclic transition state are **C1–C2–O3–C4–O5–H7**. In effect, the two acetate oxygens exchange roles: the former ester oxygen O3 becomes the acetic-acid carbonyl, while the former carbonyl oxygen O5 becomes the hydroxyl oxygen. This is why the process needs no external proton relay.

### Products

- **Polymer-bound unsaturation:** C1=C2 retained in the chain, with both open sites s1 and s2 still present on atoms 1 and 2. This is the polyene-type unsaturation left on the backbone.
- **Free acetic acid:** atoms 3–7 form `CH₃–C(=O3)–O5–H7`, i.e. `CC(=O)O`, disconnected from the polymer by loss of the C2–O3 bond.

The accepted step is net neutral and closed-shell: formal charges remain zero, no unpaired electrons are created, and the element count is conserved (C₄H₆O₂ before and after), while the number of molecules increases from one to two.

### Verification and scope

`confirm_path` confirmed all three declared endpoint items against the accepted step:

- cleavage of the C2–O3 bond,
- formation of C1=C2 on the chain,
- net formation of free `CC(=O)O`.

Recorded operations: **1 accepted step, 0 expansions, 0 supplements, 0 withdrawals, 0 rejected step checks**. No step was withdrawn, so the committed pathway is the single accepted elimination above.

The engine checked connectivity, atom and electron bookkeeping, and the declared targets; it did not establish a bulk barrier, nor did it exclude radical, ionic, or defect-initiated alternatives. The sampled geometry (C1···O5 ≈ 3.3 Å in the truncated model) is only a geometric plausibility check. The claim here is a chemically plausible elementary pathway, not a computed rate or proof of the dominant mechanism in bulk PVAc.

<details>
<summary>Starting pool, declared endpoint and event ledger</summary>

### Starting pool

Submitted SMILES · `[*:1]CC(OC(=O)C)[*:2]`

Mapped structures in the initial material pool

`*[CH2:1][CH:2](*)[O:3][C:4](=[O:5])[CH3:6]`

### Modelling assumptions

PVAc is treated as a regular linear chain of -CH2-CH(OAc)- repeat units; stereochemistry (tacticity) and chain ends are unspecified.

No oxygen, no added reagents, and no light are present; thermal energy alone drives a unimolecular six-centred elimination.

Bulk polymer environment; no solvent is specified.

### Declared endpoint

- cleaved · `[C&H1:1]-[O:2]-[C:3](=[O:4])-[C:5]`
- chain · `[C:1]=[C:2]`
- free · `CC(=O)O`

### Event ledger

1. **6-centre cyclic concerted** · C1–C2 1→2 · Break C2–O3 · O3–C4 1→2 · C4–O5 2→1 · Form O5–H7 · C1 implicit H 2→1

</details>
