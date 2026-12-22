# 19 · Acrylonitrile–itaconic acid copolymer cyclization

[All cases](../README.md)  ·  [Operation record](record.json)  ·  [← 18](../18/README.md)  ·  [20 →](../20/README.md)

**Answered** · declared target matched · 7 requests

## Original question

A copolymer of acrylonitrile and itaconic acid, with one itaconic acid unit followed by two acrylonitrile units along the chain, is heated in the dark without oxygen. Propose a plausible elementary pathway in which the carboxylic acid group of the itaconic acid unit reacts with the nitrile group of the neighbouring acrylonitrile unit and forms a six-membered ring that contains a C=N bond. The six-membered ring with the C=N bond must still be in the polymer at the end.

## Retained pathway

![Retained events in sequence](path.svg)

Brackets with ‡ show proposed bond changes. Electronic labels describe the proposed states.

## First answer

**Pathway confirmed (path_id `dbbe27cea8ba`, 2 accepted steps, 0 withdrawals, 0 rejected step checks, 0 expansions, 0 additional supplies).**

**Starting point.** The pool was built from the open triad `*-ItA-AN-AN-*`. The relevant atoms are: carboxyl carbon C3(=O4)(O5–H18) attached to backbone quaternary C2; backbone C2–C10(CH₂)–C11(CH)–C12≡N13 of the first acrylonitrile. The second –COOH (C7) and second –C16≡N17 stay untouched. Dark, O₂-free heating means no photon and no O₂ steps were used (max_photons = 0).

**Step 1 — O–H addition across the neighbouring nitrile (4-centre cyclic, concerted).**
Roles: v1 = O5, v2 = C12, v3 = N13, v4 = H18.
- O5–C12 formed (0 → 1)
- C12–N13 lowered (3 → 2)
- N13–H18 formed (0 → 1)
- O5–H18 broken (1 → 0)

This closes the first six-membered ring C2–C10–C11–C12–O5–C3 and gives the cyclic *O*-acyl imidate with an exocyclic C12=N13–H. Check facts: monocyclic 4-centre TS [C12–O5–H18–N13], closed-shell, neutral, atom balance unchanged; sampled O5···C12 approach down to 1.6 Å.

**Step 2 — O→N acyl transfer / proton shift (Mumm-type rearrangement, 4-centre cyclic).**
Roles: v1 = N13, v2 = C3, v3 = O5, v4 = H18.
- C3–O5 broken (1 → 0)
- C3–N13 formed (0 → 1)
- O5–H18 formed (0 → 1)
- N13–H18 broken (1 → 0)

This opens the O-containing ring and closes the N-containing six-membered ring **C2–C10–C11–C12=N13–C3**. The product is the cyclic *N*-acyl imidate: C3(=O4)–N13=C12–O5H. Note the overall transformation is an isomerisation: no atom is lost, and no water is released, because the original carboxyl OH oxygen O5 is retained as the enolic OH on C12; only H18 migrates from O5 to N13 and then back to O5.

**Endpoint verification.** `confirm_path` returned confirmed = true with endpoint_verified = true:
- cleaved requirement `[C:1](=[O])[O:2]`: matched, bond **C3–O5** broken in step 2.
- chain requirement ring size 6, path `C-C-C-C=N-C`, from the carboxylic acid and nitrile groups: matched on atoms **[2, 3, 10, 11, 12, 13]**, i.e. C2–C3–N13=C12–C11–C10. Both steps 1 and 2 feed this product (product_steps = [1, 2]); unlinked cleavages = none.
- The ring stays in the polymer: C2 is the itaconic-acid backbone quaternary carbon and C10–C11 is backbone of the adjacent acrylonitrile unit, with open chain ports s1 (C1) and s2 (C15) still present; chain retention holds.

**Uncertainty / what was not established.** The engine verified connectivity, valence, closed-shell charge bookkeeping and the recorded targets; it does not give barriers. Step 2's TS is a tight bridged 4-centre arrangement (C3···N13 ≈ 3.5 Å), so its barrier could be significant; a stepwise zwitterionic acyl transfer or a relay through the second –COOH (O9–H19) or trace water might lower it, but neither was tested here and no DFT was run. No spin or excited-state issue arises (no radicals, no photons).

<details>
<summary>Starting pool, declared endpoint and event ledger</summary>

### Starting pool

Submitted SMILES · `[*:1][CH2:1][C:2]([C:3](=[O:4])[OH:5])([CH2:6][C:7](=[O:8])[OH:9])[CH2:10][CH:11]([C:12]#[N:13])[CH2:14][CH:15]([C:16]#[N:17])[*:2]`

Mapped structures in the initial material pool

`*[CH2:1][C:2]([C:3](=[O:4])[O:5][H:18])([CH2:6][C:7](=[O:8])[O:9][H:19])[CH2:10][CH:11]([C:12]#[N:13])[CH2:14][CH:15](*)[C:16]#[N:17]`

### Modelling assumptions

The specified local sequence is represented as an open vinyl-polymer triad window *-itaconic acid-acrylonitrile-acrylonitrile-*; the continuations beyond the two * ports are unspecified.

The carboxyl group directly attached to the itaconic acid backbone quaternary carbon is the one able to form a six-membered ring with the nitrile of the immediately following acrylonitrile unit.

No tacticity or other stereochemistry was specified, so none is imposed.

Dark, oxygen-free heating is treated as a purely thermal process without O2 or photochemical excitation.

Proton transfers and any condensation water are left to the mechanistic proposal and are not asserted as separate requested products.

### Declared endpoint

- chain · `{'ring_size': 6, 'path': 'C-C-C-C=N-C', 'from_groups': ['[CX3](=[OX1])[OX2H1]', '[CX2]#[NX1]']}`
- cleaved · `[C:1](=[O])[O:2]`

### Event ledger

1. **4-centre cyclic concerted** · Form O5–C12 · Break O5–H18 · C12–N13 3→2 · Form N13–H18
2. **4-centre cyclic concerted** · Break C3–O5 · Form C3–N13 · Form O5–H18 · Break N13–H18

</details>
