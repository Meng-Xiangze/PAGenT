# Case 24

[All questions](../README.md) · [Operation record](record.json)

**reported** · declared target matched · 10 requests

## Original question

A cellulose chain composed of β-1,4-linked glucopyranosyl units, each bearing hydroxyl groups at C2, C3 and C6, is in contact with aqueous acid. Propose a plausible elementary pathway by which a backbone β-1,4-glycosidic bond is cleaved and forms a new hemiacetal (reducing) chain end and a new hydroxyl chain end.

## Starting pool

Submitted SMILES · `OC[C@H]1O[C@@H](O[*:2])[C@H](O)[C@@H](O)[C@@H]1[*:1].O.[OH3+]`

Mapped structures in the initial material pool

`*[O:6][C@@H:5]1[O:4][C@H:3]([CH2:2][O:1][H:14])[C@@H:11](*)[C@H:9]([O:10][H:16])[C@H:7]1[O:8][H:15]`

`[O:12]([H:17])[H:18]`

`[O+:13]([H:19])([H:20])[H:21]`

### Modelling assumptions

The aqueous acid is represented as excess water plus a catalytic hydronium ion; an unspecified spectator counteranion is omitted.

The shortest cellulose period is one β-D-anhydroglucopyranose residue carrying its C1 glycosidic oxygen, with open continuations at O(C1) and C4.

The β-D-glucopyranosyl stereochemistry and the C2, C3, and C6 hydroxyl groups are retained in the written repeat.

## Retained pathway

![Retained steps](path.svg)

Each row shows the participating species. The engine checked these edits against the material pool. It did not establish kinetics, chemical preference or agreement with the original question.

1. **Closed-shell 3-centre relay** · Form O6–H19 · Break O13–H19 · O6 charge 0→1 · O13 charge 1→0

2. **Closed-shell 3-centre relay** · Break C5–O6 · Form C5–O12 · O6 charge 1→0 · O12 charge 0→1

3. **Closed-shell 3-centre relay** · Break O12–H17 · Form O13–H17 · O12 charge 1→0 · O13 charge 0→1

### Declared endpoint

- cleaved · `[C;H1;R:1]([O;R])[O;H0;X2:2]`
- chain · `[C;H1;R]([O;R])[O;H1]`
- chain · `[C;H1;R]([O;H1])([C;H1;R]([C;H2][O;H1])[O;R])[C;H1;R]([O;H1])`

## Computation

no new calculation

## First answer

The pathway is confirmed. Here is what was built and what it does and does not establish.

## What was verified (3 elementary steps on the pooled atoms)

Starting pool: a two‑residue β‑1,4‑cellobiosyl window (after `expand_chain` at the C1‑oxygen port s2, which supplied the neighbouring residue's C4, atom 32), plus one water (O12) and one hydronium ion (O13H₃⁺).

1. **Protonation of the glycosidic oxygen** (closed‑shell 3‑centre relay). Hydronium O13 donates H19 to the bridging glycosidic oxygen O6; O13 becomes H₂O, O6 becomes the oxonium O6(+1)–H19. Bond changes: O13–H19 1→0, O6–H19 0→1.
2. **Water attack at the anomeric carbon with C1–O cleavage** (closed‑shell 3‑centre relay). The water O12 forms C5–O12 while the C5–O6 bond breaks with the electron pair going to oxygen: O12 gains the bond (0→ +1 oxonium), O6 becomes neutral and stays bonded to C32 and H19 — i.e. the C4′–OH of the downstream residue. Bond changes: C5–O12 0→1, C5–O6 1→0. This is the step that actually severs the backbone β‑1,4 linkage.
3. **Deprotonation of the oxonium** (closed‑shell 3‑centre relay). The water O13 (from step 1) removes H17 from O12; O12 becomes a neutral C1–OH and O13 is regenerated as H₃O⁺. Bond changes: O12–H17 1→0, O13–H17 0→1.

Net result (confirmed endpoint, all checks matched):
- Broken bond **C5(anomeric)–O6**, matched as the cleaved glycosidic bond.
- Upstream unit now carries a **hemiacetal at C1** (ring O4–C5(H)–OH; verified atoms 4–5–12 with an explicit O–H on 12) — the new reducing chain end.
- Downstream unit now carries a **C4–OH** (O6–H19 on C4 = atom 32; verified path 32–24–...–30 carrying C3‑OH and the C6‑CH₂OH) — the new hydroxyl (non‑reducing) chain end.
- **Chain retention:** both glucopyranose rings closed and intact; the C2, C3 and C6 hydroxyls untouched; the hydronium ion is regenerated (catalytic), and overall element counts are conserved at every accepted step (net zero charges, zero radicals).

## Counting and bookkeeping
Operations: 1 expansion, 3 accepted steps, 0 supplies added, **0 withdrawals, 0 rejected step checks**. Nothing was discarded — all three proposals passed on the first check and needed no π‑bond/unpaired‑electron rearrangement (`none_needed` in each case). Withdrawal was never used, so there is no rejected alternative to report.

## What remains unchecked or assumed
- **The acid is a model, not a full solution:** one hydronium ion plus explicit waters, spectator counteranion omitted (an assumption recorded at pool definition); bulk aqueous medium is set to water.
- **No energies, no barrier, no rate.** The engine verified connectivity, charges and electron counts only. The concerted step 2 passes through a five‑coordinate carbon in the three‑centre TS, which in reality is a high‑energy path; whether a stepwise oxocarbenium‑ion (A1) route, or protonation of the ring oxygen, would be preferred was **not tested** and is not excluded by anything done here.
- **Microscopic alternatives not evaluated:** pre‑equilibrium protonation isomerism, solvent‑relay (six‑centre) proton transfers, or protonation at O4. None of these was checked, so the engine has not ruled them out.
- **Spectator chain:** the drawn two‑residue window stands for the polymer; the open continuation sites (s1 on each fragment) are representations of the rest of the chain and carry no chemistry here. The aqueous‑acid, thermal regime was taken as given; no photochemical step was involved.

In short: acid protonates the glycosidic oxygen, water displaces the aglycone at the anomeric carbon to give the protonated hemiacetal, and water then removes the extra proton, leaving a hemiacetal reducing end on one fragment and a 4‑OH on the other, with the hydronium ion restored.
