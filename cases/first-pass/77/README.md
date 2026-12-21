# Case 77

[All questions](../README.md) · [Operation record](record.json)

**reported** · declared target matched · 10 requests

## Original question

Polyamide 6 (PA6, nylon 6), repeating unit –(CH2)5–C(=O)–NH–, is exposed to hydroxyl radicals (HO•) in air. The hydroxyl radicals are in unlimited supply. Propose a plausible elementary pathway, initiated by HO•, that forms an N-vicinal backbone hydroperoxide, that is a –CH(OOH)–NH–C(=O)– group on the polyamide chain. The hydroperoxide must still be on the PA6 chain at the end.

## Starting pool

Submitted SMILES · `[*:1]NCCCCCC(=O)[*:2].O=O.[OH]`

Mapped structures in the initial material pool

`*[N:1]([CH2:2][CH2:3][CH2:4][CH2:5][CH2:6][C:7](*)=[O:8])[H:12]`

`[O:9]=[O:10]` · X3Sigma_g-

`[O:11][H:13]`

### Modelling assumptions

PA6 is represented as one regular repeat –NH–(CH2)5–C(=O)– with continuation ports at the amide C–N junction; each period has formula C6H11NO.

Air supplies molecular oxygen, represented as triplet O=O; hydroxyl radicals are included as a radical supply because the user states they are unlimited.

The requested hydroperoxide is a hydroperoxy substituent –OOH on a backbone CH adjacent to an amide NH, with no particular stereochemistry specified.

## Retained pathway

![Retained steps](path.svg)

Each row shows the participating species. The engine checked these edits against the material pool. It did not establish kinetics, chemical preference or agreement with the original question.

1. **Radical 3-centre relay** · Form O11–H14 · C2 implicit H 2→1 · C2 unpaired e⁻ 0→1 · O11 unpaired e⁻ 1→0

2. **Homolysis ↔ recombination** · Form C2–O9 · O9–O10 2→1 · C2 unpaired e⁻ 1→0 · O10 unpaired e⁻ 0→1 · O9–O10 triplet→∅

3. **Radical 3-centre relay** · Form O10–H15 · C3 implicit H 2→1 · C3 unpaired e⁻ 0→1 · O10 unpaired e⁻ 1→0

### Declared endpoint

- chain · `[C&H1](-O-[O&H1])-[N&H1]-C=O`

## Computation

no new calculation

## First answer

**Proposed pathway (all three steps verified and the endpoint confirmed)**

The PA6 repeat was represented as `[*:1]N1–C2–C3–C4–C5–C6–C7(=O8)[*:2]` (amide N is atom 1; C2 is the N-vicinal backbone CH₂; the C7–N junction is an open continuation site). HO• was atom 11, and triplet O₂ was atoms 9–10.

1. **Initiation — H abstraction by HO•**\
   `primitive.radical_3center_relay`, forward: roles a = O11, b = H@2, c = C2.\
   O11–H14 formed; C2–H14 broken; O11 radical consumed; C2 becomes a carbon-centred radical. The hydroxyl radical is converted to water (O11 with H13 and H14). This is the N-vicinal methylene radical.

2. **O₂ capture — peroxyl radical formation**\
   `primitive.homolysis_recombination`, reverse: roles a = C2, b = O9.\
   C2–O9 formed and the C2 radical was quenched; the O₂ unit became the chain-bound peroxyl radical C2–O9–O10• with the unpaired electron on terminal O10. The O–O linkage remained. The check recorded the triplet O₂ being consumed and one unpaired electron retained on O10.

3. **Hydroperoxide formation — H transfer to the peroxyl radical**\
   `primitive.radical_3center_relay`, forward: roles a = O10, b = H@3, c = C3.\
   O10–H15 formed and C3–H15 broken; the peroxyl radical was converted to a hydroperoxide, while a carbon-centred radical remains at the neighbouring backbone C3 (a propagation-type radical).

**Resulting verified motif**

On the PA6 chain, atom C2 now carries one remaining H, is bonded to N1, C3, and O9–O10–H15, so the chain contains the requested N-vicinal group:

`–C2(H)(O9–O10–H15)–N1(H12)–C(=O)–`

The N1–carbonyl connection is across the repeat-unit continuation, and `confirm_path` matched the declared chain pattern `[C&H1](-O-[O&H1])-[N&H1]-C=O` with `across_units: true` (matched atoms 1, 2, 9, 10). The hydroperoxide remains attached to the PA6 backbone; water (O11H13H14) is the other pool species.

**Bookkeeping and limits**

Path operations: 3 accepted steps, 0 expansions, 0 extra supplies, 0 withdrawals, 0 rejected step checks. The engine verified the bond changes, electron bookkeeping, charge balance, and the declared structural endpoint. No barrier or rate calculation was performed, and the engine did not test alternative H donors or pathways; the stepwise radical mechanism is proposed on the basis of the verified atom changes and the stated HO•/air conditions.
