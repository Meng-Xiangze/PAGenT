# Case 54

[All questions](../README.md) · [Operation record](record.json)

**reported** · declared target matched · 11 requests

## Original question

Consider isotactic polypropylene heated in air, without irradiation. Propose a plausible reaction pathway in which the polymer backbone breaks and forms a ketone end group.

## Starting pool

Submitted SMILES · `[*:1]C[C@H](C)[*:2].O=O`

Mapped structures in the initial material pool

`*[CH2:1][C@@H:2](*)[CH3:3]`

`[O:4]=[O:5]` · X3Sigma_g-

### Modelling assumptions

Isotactic polypropylene is represented by one all-same-configuration repeat, [*:1]CH2-CH(CH3)-[*:2]; the opposite enantiomorphic all-same chain is equivalent here.

Air is modeled as a supply of triplet O2; N2 and other air components are not structural participants.

Heating supplies thermal energy for autoxidation; the stated absence of irradiation means no photons are supplied.

The requested ketone end group is taken to be the terminal methyl ketone -CH2-C(=O)-CH3 produced on the ketone-bearing fragment after backbone scission.

## Retained pathway

![Retained steps](path.svg)

Each row shows the participating species. The engine checked these edits against the material pool. It did not establish kinetics, chemical preference or agreement with the original question.

1. **Radical 3-centre relay** · O4–O5 2→1 · Form O4–H9 · C2 implicit H 1→0 · C2 unpaired e⁻ 0→1 · O5 unpaired e⁻ 0→1 · O4–O5 triplet→∅

2. **Radical 3-centre relay** · Form C2–O5 · Break O4–O5 · C2 unpaired e⁻ 1→0 · O4 unpaired e⁻ 0→1

3. **Radical 3-centre relay** · C2–O5 1→2 · Break C2–C8 · O5 unpaired e⁻ 1→0 · C8 unpaired e⁻ 0→1

### Declared endpoint

- cleaved · `[CH2:1][CH:2]`
- chain · `[C&H2]-C(=O)-[C&H3]`

## Computation

no new calculation

## First answer

A plausible dark, thermal autoxidation route is:

1. **Initiation by tertiary H abstraction.** The weak tertiary backbone C–H bond is attacked by triplet O₂, giving a tertiary macroradical and HO₂•. In the tracked atoms: C2–H is broken, O4–H forms, and the O4–O5 bond order falls from 2 to 1.
2. **Chain branching to an alkoxy radical.** The tertiary macroradical reacts with HO₂• at the terminal oxygen. O–O cleavage forms C2–O5 and releases •OH, giving a tertiary alkoxy radical. This is the high-temperature R• + HO₂• → RO• + •OH channel; no singlet O₂ is required.
3. **β-Scission and backbone cleavage.** The tertiary alkoxy radical undergoes β-scission: C2–O5 becomes a C=O double bond and the adjacent backbone bond C2–C8 breaks. C8 remains a carbon radical on the detached polymer fragment, while the retained end is the ketone –CH₂–C(=O)–CH₃.

I expanded one neighboring repeat at the open site to represent the backbone bond being broken by β-scission.

The engine confirmed both requested structural outcomes: the backbone cleavage matched the loss of bond **2–8**, and the ketone end matched atoms **1, 2, 3, and 5** as [CH₂]–C(=O)–[CH₃]. The path used **3 committed steps, 1 chain expansion, 1 pool supplement, 0 withdrawals, and 0 rejected step checks**. One extra triplet O₂ remained unused in the pool as part of the modeled air supply.

This confirms connectivity, electron bookkeeping, and the declared endpoints only. It does not establish barriers, radical-pair spin evolution, cage escape, or kinetics; no local DFT calculation was run. Subsequent trapping of •OH and the detached carbon radical is not specified, and the engine does not exclude alternative autoxidation or hydroperoxide-decomposition routes.
