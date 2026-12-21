# 59 · Photolysis of a PE ketone to vinyl and methyl ketone ends

[All cases](../README.md)  ·  [Operation record](record.json)  ·  [← 58](../58/README.md)  ·  [60 →](../60/README.md)

**Answered** · declared target matched · 15 requests

## Original question

A polyethylene chain containing one ketone group, –CH2–C(=O)–CH2–, in its backbone is left in sunlight. Propose a plausible elementary pathway by which the chain breaks at that ketone, giving a methyl-ketone chain end on one fragment and a vinyl chain end on the other.

## Retained pathway

![Retained events in sequence](path.svg)

Brackets with ‡ show proposed bond changes. Electronic labels describe the proposed states.

## First answer

A plausible elementary route is a **Norrish type II cleavage** of the backbone ketone. It was verified structurally in the numbered pool as five accepted steps, with one chain expansion, no added supplies, no withdrawals, and no rejected checks.

### Mechanism traced through the numbered atoms

1. **Light absorption — n→π\* excitation of the ketone**\
   Sunlight excites O3–C2 by an n→π\* transition. Sigma connectivity is unchanged; in the engine’s Lewis bookkeeping the carbonyl becomes a radical pair at C2 and O3. This is the required distinct photochemical step and accounts for one absorbed photon.

2. **Intramolecular γ-hydrogen abstraction**\
   The excited carbonyl oxygen O3 abstracts a γ-hydrogen from C6 through a six-membered Norrish type II geometry. O3–H9 forms and C6–H9 breaks, leaving unpaired electrons at C2 and C6—the 1,4-biradical.

3. **α–β C–C scission**\
   The C4–C5 bond breaks while the C2–C4 bond rises from single to double. This splits the chain and produces an enol fragment containing C2(OH)=C4 and a radical at C5. This is the verified chain-breaking step: **bond C4–C5 is lost**.

4. **Vinyl-end formation**\
   The C5 and C6 radicals pair, raising C5–C6 from single to double. The right-hand fragment now has the vinyl end\
   **C5H₂=C6H–C7H₂–**, matching [C&H2]=[C&H1]-[C&H2]. C7 was revealed by expanding the original continuation at s2.

5. **Enol-to-keto tautomerization**\
   H9 transfers from O3 to C4 together with movement of the π bond: C2–O3 becomes double and C2–C4 becomes single. The left-hand fragment is therefore\
   **polymer–C1H₂–C2(=O3)–C4H₃**, whose C4 is a methyl terminus and matches [C&H3]-C(=O)-[C&H2].

### Verified outcome

`confirm_path` confirmed:

- cleavage of **C4–C5** in step 3;
- methyl-ketone chain-end atoms **[1,2,3,4]**;
- vinyl chain-end atoms **[5,6,7]**;
- all five steps, including the photon step, linked to the products;
- no unlinked cleavage or photon step.

### Qualifications

This establishes a structurally and electron-bookkeeping-consistent Norrish type II pathway, not a computed barrier. The carbonyl n→π\* absorption is treated as singlet excitation; the spin coupling of the intermediate radical pair and any intersystem crossing were not verified. The engine also does not establish excited-state accessibility, solar intensity or wavelength adequacy, surface crossings, or kinetics. The final tautomerization is represented as a formal four-centre proton/π shift; whether a catalyst or neighboring medium assists it would require separate energetic study.

<details>
<summary>Starting pool, declared endpoint and event ledger</summary>

### Starting pool

Submitted SMILES · `*CC(=O)CCC*`

Mapped structures in the initial material pool

`*[CH2:1][C:2](=[O:3])[CH2:4][CH2:5][CH2:6]*`

### Modelling assumptions

The two * marks are continuations of the same linear polyethylene backbone, not terminal groups.

The written window is long enough on the carbonyl's right side to provide an intramolecular gamma-hydrogen; the left side is kept only as a continuation.

Sunlight is treated as electronic excitation of the ketone; no oxygen, water, or other reagent is added because none was specified.

The proposed elementary route is Norrish type II: gamma-H abstraction followed by alpha-beta C-C scission and enol tautomerization, chosen because it directly gives the requested methyl-ketone and vinyl chain ends.

### Declared endpoint

- cleaved · `[CH2:2]-[CH2:1]-[C](=O)`
- chain · `[C&H3]-C(=O)-[C&H2]`
- chain · `[C&H2]=[C&H1]-[C&H2]`

### Event ledger

1. **hν · Absorption · n→π*** · ground → S* · 3, 2
2. **Radical 3-centre relay** · Excitation from step 1 · Form O3–H9 · O3 unpaired e⁻ 1→0 · C6 implicit H 2→1 · C6 unpaired e⁻ 0→1
3. **Radical 3-centre relay** · C2–C4 1→2 · Break C4–C5 · C2 unpaired e⁻ 1→0 · C5 unpaired e⁻ 0→1
4. **Homolysis ↔ recombination** · C5–C6 1→2 · C5 unpaired e⁻ 1→0 · C6 unpaired e⁻ 1→0
5. **Closed-shell 3-centre relay** · C2–O3 1→2 · C2–C4 2→1 · Break O3–H9 · Form C4–H9

</details>
