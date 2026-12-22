# 27 · PDMS hydrolysis with acid regeneration

[All cases](../README.md)  ·  [Operation record](record.json)  ·  [← 26](../26/README.md)  ·  [28 →](../28/README.md)

**Answered** · declared target matched · 10 requests

## Original question

Poly(dimethylsiloxane) (PDMS), repeating unit –Si(CH3)2–O–, is in contact with a trace of acid and water (hydronium and water) in the dark, under anaerobic conditions. Propose a plausible elementary pathway that cleaves a siloxane (Si–O) linkage, forms silanol chain ends, and leaves the acid still present at the end.

## Retained pathway

![Retained events in sequence](path.svg)

Brackets with ‡ show proposed bond changes. Electronic labels describe the proposed states.

## First answer

A verified acid-catalysed hydrolysis pathway is:

1. **Protonation of the bridging siloxane oxygen.** Hydronium O5 donates H7 to the inter-unit oxygen O15: O5–H7 breaks and O15–H7 forms. O15 becomes the protonated bridge O15(H)⁺ while O5 becomes neutral water.
2. **Water attack and Si–O cleavage.** Water O6 attacks Si1 as the Si1–O15 bond breaks. O6 becomes attached to Si1 as a protonated silanol, while O15 loses its positive charge and remains on Si13 as neutral Si13–OH.
3. **Deprotonation and catalyst regeneration.** Water O5 removes H10 from the protonated silanol O6, forming O5–H10 and leaving neutral Si1–O6H. This regenerates hydronium [OH3]⁺.

Thus the cleaved bond is the Si1–O15 siloxane linkage. The two fragments end as neutral silanols, Si1–O6–H and Si13–O15–H, and the acid is back as hydronium. Net result: one water is consumed in hydrolysing the linkage while the acid is catalytic and retained.

The engine confirmed the endpoint: one Si–O cleavage, one Si–OH motif, and hydronium present before and after. Operations: 3 committed steps, 1 chain expansion, no supplies, withdrawals or rejected step checks.

Limits: this is a connectivity/electron-bookkeeping verification, not a claim about barrier heights. No DFT or energy comparison was run, and a six-centre proton-relay alternative was not tested.

<details>
<summary>Starting pool, declared endpoint and event ledger</summary>

### Starting pool

Submitted SMILES · `[*:1][Si](C)(C)O[*:2].[OH3+].O`

Mapped structures in the initial material pool

`*[Si:1]([CH3:2])([CH3:3])[O:4]*`

`[O+:5]([H:7])([H:8])[H:9]`

`[O:6]([H:10])[H:11]`

### Modelling assumptions

PDMS is represented by its regular –Si(CH3)2–O– repeat with an inter-unit Si–O junction.

The trace acid/water supply is represented minimally by one hydronium ion and one water molecule; proton exchange between these species is allowed.

Dark and anaerobic conditions mean no photochemical activation and no O2 is included.

No stoichiometric consumption of the acid catalyst is intended; it may be transiently protonated/deprotonated during the mechanism.

### Declared endpoint

- cleaved · `[Si:1]-[O:2]`
- chain · `[#14]-[O&H1]`
- present · `[OH3+]`

### Event ledger

1. **Closed-shell 3-centre relay** · Break O5–H7 · Form H7–O15 · O5 charge 1→0 · O15 charge 0→1
2. **Closed-shell 3-centre relay** · Form Si1–O6 · Break Si1–O15 · O6 charge 0→1 · O15 charge 1→0
3. **Closed-shell 3-centre relay** · Form O5–H10 · Break O6–H10 · O5 charge 0→1 · O6 charge 1→0

</details>
