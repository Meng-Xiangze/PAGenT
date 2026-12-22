# 80 · Hydroxyl radical scission of PP in oxygen-free water

[All cases](../README.md)  ·  [Operation record](record.json)  ·  [← 79](../79/README.md)  ·  [81 →](../81/README.md)

**Answered** · declared target matched · 10 requests

## Original question

Polypropylene is in contact with water containing ample hydroxyl radicals, in the dark and without oxygen. The hydroxyl radicals are in unlimited supply. Propose a plausible elementary pathway in which the chain is cut and a C=C double bond is left at one new chain end. The chain end carrying the C=C double bond must be present at the end.

## Retained pathway

![Retained events in sequence](path.svg)

Brackets with ‡ show proposed bond changes. Electronic labels describe the proposed states.

## First answer

## Plausible elementary pathway

The engine confirmed this two-step radical pathway and the requested chain-end alkene.

1. **Hydrogen abstraction by •OH** — The hydroxyl radical O5 abstracts the tertiary backbone hydrogen H15 from C2, the CH carbon bearing CH3 (C3). The O5–H15 bond forms while C2–H15 breaks; O5 becomes water and C2 becomes a tertiary macroradical.\
   - Bond changes: C2–H15 1→0; O5–H15 0→1\
   - Electron changes: O5 unpaired 1→0; C2 unpaired 0→1

2. **β-Scission of the tertiary macroradical** — The C1–C10 backbone bond breaks while C1–C2 increases from single to double. The unpaired electron moves from C2 to C10. This cuts the polymer chain and leaves C1 as CH2, so the product fragment contains **CH2=C(CH3)–C14H2–**.\
   - Bond changes: C1–C10 1→0; C1–C2 1→2\
   - Electron changes: C2 unpaired 1→0; C10 unpaired 0→1

## Final structural outcome

The C=C bond is between C1 and C2, with C1 carrying two hydrogens and C2 carrying CH3 (C3) and CH2 (C14). Thus the chain end is **CH2=C(CH3)–CH2–**, satisfying the required terminal alkene motif. The chain is simultaneously cut at the former C1–C10 bond, and C10 remains radical on the other fragment.

## Verification scope

- Accepted steps: **2**
- Chain expansions: **2**
- Supplies added: **0**
- Withdrawals/rejected step checks: **0**
- Photon steps: **0**, consistent with dark conditions and no oxygen
- Confirmed endpoint matches: cleavage of **C1–C10** in step 2 and the alkene chain motif through **C1, C2, C3, C14**

The engine verified atom connectivity, electron bookkeeping and the declared endpoint. It did not compute a barrier or prove kinetic selectivity; this route is chemically plausible because tertiary polypropylene C–H abstraction followed by β-scission is the standard radical-chain fragmentation pattern. Other hydroxyl-radical abstracts remain possible and were not excluded.

<details>
<summary>Starting pool, declared endpoint and event ledger</summary>

### Starting pool

Submitted SMILES · `[*:1]CC(C)[*:2].O.[OH]`

Mapped structures in the initial material pool

`*[CH2:1][CH:2](*)[CH3:3]`

`[O:4]([H:6])[H:7]`

`[O:5][H:8]`

### Modelling assumptions

The written propylene repeat is the regular head-to-tail polypropylene period -CH2-CH(CH3)-; the remainder of the chain lies beyond the two continuation sites.

Water is the bulk medium and hydroxyl radicals are supplied in unlimited excess as neutral hydroxyl radicals [OH].

No molecular oxygen, ozone, or photoexcitation is present; any oxygen incorporated into products comes from water/hydroxyl radical under the stated dark conditions.

### Declared endpoint

- cleaved · `[C&H2:1]-[C&H1:2]`
- chain · `[C&H2]=C(-[C&H3])-[C&H2]`

### Event ledger

1. **Radical 3-centre relay** · Form O5–H15 · C2 implicit H 1→0 · C2 unpaired e⁻ 0→1 · O5 unpaired e⁻ 1→0
2. **Radical 3-centre relay** · C1–C2 1→2 · Break C1–C10 · C2 unpaired e⁻ 1→0 · C10 unpaired e⁻ 0→1

</details>
