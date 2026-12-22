# 05 · PVDF dehydrofluorination

[All cases](../README.md)  ·  [Operation record](record.json)  ·  [← 04](../04/README.md)  ·  [06 →](../06/README.md)

**Deemed infeasible** · unconfirmed · 11 requests

## Original question

Poly(vinylidene fluoride) is heated in the dark without oxygen. Propose a plausible elementary pathway that releases a free hydrogen fluoride molecule and leaves a carbon–carbon double bond in the polymer backbone. Free hydrogen fluoride must be present at the end.

## Retained pathway

![Retained events in sequence](path.svg)

Brackets with ‡ show proposed bond changes. Electronic labels describe the proposed states.

## First answer

The chemistry itself is viable, but the recorded endpoint cannot be verified because its backbone chain pattern is malformed by transcription: "[C&H1]=[C&F&1*]". In SMARTS, putting C and F in the same bracketed atom requires one atom to be both carbon and fluorine (and the "1*" token has no valid role here), so it cannot match the real product, which is a C(H)=C(F) backbone double bond. The accepted step does produce that double bond (C1=C2) plus free HF, and the two required cleavages and free HF checks pass. The permitted refinement can add only an H count or formal charge to this pattern; adding H0 to atom 2 was tried and does not remove the impossible C&F conjunction. The pool was also expanded at both open sites to expose real backbone neighbours, and the pattern still cannot match. The first committed step locks this endpoint against replacement, so confirm_path cannot succeed without a corrected endpoint pattern such as one specifying a carbon–carbon double bond with a separate fluorine substituent. This is a stored-endpoint transcription failure, not a chemical impossibility; no withdrawal or rejection is being claimed. Exploration operations: 1 committed elementary step, 2 chain expansions, 0 withdrawals, 0 supplies. The unverified residue is the chain-motif check only; no barrier or kinetics were computed.

<details>
<summary>Starting pool, declared endpoint and event ledger</summary>

### Starting pool

Submitted SMILES · `[*:1]CC(F)(F)[*:2]`

Mapped structures in the initial material pool

`*[CH2:1][C:2](*)([F:3])[F:4]`

### Modelling assumptions

Treat the polymer as a regular linear PVDF chain heated in the dark with no oxygen present.

Dehydrofluorination occurs between adjacent CH2 and CF2 backbone carbons.

The released hydrogen fluoride is neutral free HF.

### Declared endpoint

- cleaved · `[C&H0:1]-[F:2]`
- cleaved · `[C&H2:1]-[#1:2]`
- free · `[H]F`
- chain · `[C&H1]=[C&F&1*]`

### Event ledger

1. **4-centre cyclic concerted** · C1–C2 1→2 · Break C2–F3 · Form F3–H5 · C1 implicit H 2→1

</details>
