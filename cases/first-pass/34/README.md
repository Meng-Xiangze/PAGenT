# Case 34

[All questions](../README.md) · [Operation record](record.json)

**reported** · declared target matched · 10 requests

## Original question

Consider poly(dimethylsiloxane) (PDMS) in contact with aqueous base, without light. Water and hydroxide are in unlimited supply. Propose a plausible elementary pathway that cleaves a siloxane linkage and leaves silanolate chain ends.

## Starting pool

Submitted SMILES · `[*][Si](C)(C)O[*].O.[OH-]`

Mapped structures in the initial material pool

`*[Si:1]([CH3:2])([CH3:3])[O:4]*`

`[O:5]([H:7])[H:8]`

`[O-:6][H:9]`

### Modelling assumptions

PDMS is represented as the regular linear repeat -[Si(CH3)2-O]-, ignoring chain end groups, branching, cycles and additives.

Water and hydroxide are supplied as unlimited aqueous-base reactants; no atmospheric O2 or other species are included.

Without light means dark/thermal conditions, so no photons are supplied.

Silanolate chain ends are terminal PDMS Si-O^- groups on the resulting fragments.

## Retained pathway

![Retained steps](path.svg)

Each row shows the participating species. The engine checked these edits against the material pool. It did not establish kinetics, chemical preference or agreement with the original question.

1. **Closed-shell 3-centre relay** · Break Si1–O4 · Form Si1–O6 · O4 charge 0→-1 · O6 charge -1→0

2. **Closed-shell 3-centre relay** · Break O6–H9 · Form H9–O18 · O6 charge 0→-1 · O18 charge -1→0

### Declared endpoint

- cleaved · `[Si:1]-[O:2]`
- chain · `[O-;D1]-[Si](C)(C)-O`

## Computation

no new calculation

## First answer

A two-step, dark, aqueous-base mechanism was verified for cleavage of a linear PDMS siloxane linkage:

\[
\ce{Si-O-Si + 2 OH^- -> Si-O^- + Si-O^- + H2O}
\]

**Step 1 — Hydroxide attack and siloxane cleavage.**\
Hydroxide oxygen O6 attacks the saturated silicon Si1 while the bridging Si1–O4 bond breaks in a single closed-shell, three-centre step. Si1 is four-coordinate before and after and five-coordinate at the transition-state geometry. The edits were:

- form Si1–O6;
- break Si1–O4;
- O6: charge −1 → 0, giving neutral Si1–OH;
- O4: charge 0 → −1, giving a silanolate on the other fragment.

No radicals or photons are involved.

**Step 2 — Deprotonation of the neutral silanol.**\
Because the medium contains excess hydroxide, a second hydroxide oxygen O18 removes H9 from O6:

- break O6–H9;
- form O18–H9;
- O6: charge 0 → −1;
- O18: charge −1 → 0, producing water.

Thus both fragments end with a bonded silanolate oxygen: O4 on Si15 in one fragment and O6 on Si1 in the other.

The path confirmation matched the requested siloxane cleavage as loss of the Si1–O4 bond and matched the required chain motif `[O-;D1]-[Si](C)(C)-O` at atoms O6–Si1(C2,C3)–O13. The second step is linked to the first through the O6 created as the silanol in step 1.

**Recorded operations:** 2 accepted elementary steps, 2 chain expansions, 1 additional hydroxide supply, 0 withdrawals and 0 rejected step checks. The engine verified connectivity, charge and electron bookkeeping; it did not compute an activation barrier or establish kinetic preference over other possible mechanisms.
