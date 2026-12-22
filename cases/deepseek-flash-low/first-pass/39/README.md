# 39 · Autocatalytic acetic acid elimination from PVAc

[All cases](../README.md)  ·  [Operation record](record.json)  ·  [← 38](../38/README.md)  ·  [40 →](../40/README.md)

**Answered** · declared target matched · 5 requests

## Original question

Poly(vinyl acetate) (PVAc), repeating unit –CH2–CH(OCOCH3)–, is heated under nitrogen, with no O2, in the presence of a trace of acetic acid already formed. Propose a plausible elementary pathway that forms a C=C bond on the polymer backbone and releases a free acetic acid molecule, so that acetic acid is still present at the end.

## Retained pathway

![Retained events in sequence](path.svg)

Brackets with ‡ show proposed bond changes. Electronic labels describe the proposed states.

## First answer

A plausible pathway is a single acid-assisted, six-centre cyclic β-elimination:

- **Verified elementary step:** the trace acetic acid acts as a proton shuttle. Its O–H proton (H11 on O10) is transferred to the ester alkoxy oxygen O3, while the same acid’s other oxygen O10 accepts a β-hydrogen from backbone C1.
- Concurrently:
  - **C1–C2** changes from single to double bond, forming the backbone C=C;
  - **C2–O3** is cleaved;
  - **O3–H11** is formed, giving a new acetic acid molecule from the original ester;
  - **O10–H11** is broken and **O10–H12** is formed, regenerating the original acetic acid.

Thus the net result is conversion of –CH₂–CH(OAc)– to –CH=CH– with release of one additional free acetic acid molecule, while the original trace acetic acid is regenerated and remains present. The final pool contains two acetic acid molecules. All atom numbers, bond orders, hydrogen counts and charges are balanced; no radicals or separated ions are required.

**Verification record:** one accepted elementary step, zero expansions, zero additional supplies, zero withdrawals and zero rejected step checks. `confirm_path` succeeded and matched the backbone C=C, C–O cleavage, net free acetic acid, and persistent acetic acid requirements.

This establishes structural and electron-bookkeeping plausibility within the model, not a computed activation barrier. Competing stepwise ionic pathways or surface/radical routes were not tested or excluded, and the actual barrier under the polymer heating conditions remains unverified.

<details>
<summary>Starting pool, declared endpoint and event ledger</summary>

### Starting pool

Submitted SMILES · `[*:1]CC(OC(C)=O)[*:2].CC(=O)O`

Mapped structures in the initial material pool

`*[CH2:1][CH:2](*)[O:3][C:4]([CH3:5])=[O:6]`

`[CH3:7][C:8](=[O:9])[O:10][H:11]`

### Modelling assumptions

The trace of acetic acid already formed is represented by one explicit acetic acid molecule.

PVAc is represented by one regular repeat unit with open continuation sites at both polymer ends.

The stated heating under nitrogen and absence of O2 are conditions; no oxygen or water is added.

The polymer continuation beyond the two * sites is not specified by the question and is left open.

### Declared endpoint

- chain · `[C&H1]=[C&H1]`
- cleaved · `[C&H1:1]-[O:2]`
- free · `CC(=O)O`
- present · `CC(=O)O`

### Event ledger

1. **6-centre cyclic concerted** · C1–C2 1→2 · Break C2–O3 · Form O3–H11 · Break O10–H11 · Form O10–H12 · C1 implicit H 2→1

</details>
