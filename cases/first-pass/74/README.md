# 74 · Ozonolysis of polybutadiene

[All cases](../README.md)  ·  [Operation record](record.json)  ·  [← 73](../73/README.md)  ·  [75 →](../75/README.md)

**Answered** · declared target matched · 9 requests

## Original question

A polybutadiene rubber is exposed, in the dark, to air containing a trace of ozone that is continuously replenished. Propose a plausible elementary pathway by which ozone cuts the chain and leaves an aldehyde chain end.

## Retained pathway

![Retained events in sequence](path.svg)

Brackets with ‡ show proposed bond changes. Electronic labels describe the proposed states.

## First answer

The pathway was verified on the declared 1,4-polybutadiene fragment in the dark, with triplet O₂ left unchanged.

**Verified elementary sequence**

1. **Ozone cycloaddition to the C=C bond.**\
   Ozone O5⁻–O6⁺=O7 adds in a five-centre dipolar fashion to C2=C3. The C2=C3 double bond becomes single, C2–O5 and C3–O7 bonds form, and O6–O7 becomes single; the O5/O6 formal charges are neutralized. This gives a five-membered 1,2,3-trioxolane (molozonide).

2. **Ring-opening O–O homolysis.**\
   The weak O5–O6 bond breaks, leaving one unpaired electron on O5 and one on O6. This opens the trioxolane ring while the C2–C3 bond still joins the two halves of the repeat unit.

3. **C–C scission with aldehyde formation.**\
   The C2–C3 bond breaks. Simultaneously, the C2 and O5 radical electrons pair while C2–O5 changes from single to double. This produces the closed-shell aldehyde end group C1–C2(=O5)H; C2 retains its hydrogen and its bond to C1. The other fragment, containing C3–C4–O7–O6, retains unpaired electrons on C3 and O6.

The confirmed endpoint therefore matches both requested features:

- cleaved bond: **C2–C3**;
- aldehyde chain end: **[C1–C2(=O5)H]**, matching `[C&H1](=O)-C`.

**Scope and qualifications**

- The confirmed path used **3 accepted steps**, **0 expansions**, **0 added supplies**, **0 withdrawals**, and **0 rejected step checks**.
- No photon was used; excitation and photolysis play no role. The separate triplet O₂ molecule was not consumed or electronically excited.
- The engine verified connectivity, electron bookkeeping, charge balance, and the declared structural target. It did not establish activation barriers or prove that this homolytic route is kinetically preferred.
- In particular, O–O and C–C homolysis are high-energy descriptions; ordinary ozonolysis is often represented instead by concerted cycloreversion to a carbonyl plus a Criegee intermediate. The present result does not exclude that alternative.
- The fate of the remaining C3/O6 radical pair and its spin coupling are unresolved, and no closed-shell second aldehyde or full oxidative work-up is claimed. No water was present in the recorded conditions.

<details>
<summary>Starting pool, declared endpoint and event ledger</summary>

### Starting pool

Submitted SMILES · `[*:1]CC=CC[*:2].[O-][O+]=O.O=O`

Mapped structures in the initial material pool

`*[CH2:1][CH:2]=[CH:3][CH2:4]*`

`[O-:5][O+:6]=[O:7]`

`[O:8]=[O:9]` · X3Sigma_g-

### Modelling assumptions

The rubber is represented by a regular 1,4-polybutadiene repeat; no cis/trans stereochemistry is specified in the question.

Air supplies triplet O2, written as O=O; trace ozone is supplied as O3 and is continuously replenished.

Dark conditions mean no photolysis or excited-state oxygen participation is assumed.

No bulk water or post-reaction oxidative workup is stated, so none is added.

### Declared endpoint

- cleaved · `[CH:1]=[CH:2]`
- chain · `[C&H1](=O)-C`

### Event ledger

1. **5-centre dipolar [3+2]** · C2–C3 2→1 · Form C2–O5 · Form C3–O7 · O6–O7 2→1 · O5 charge -1→0 · O6 charge 1→0
2. **Homolysis ↔ recombination** · Break O5–O6 · O5 unpaired e⁻ 0→1 · O6 unpaired e⁻ 0→1
3. **Homolysis ↔ recombination** · Break C2–C3 · C2–O5 1→2 · C3 unpaired e⁻ 0→1 · O5 unpaired e⁻ 1→0

</details>
