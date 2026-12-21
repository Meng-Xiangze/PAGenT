# 42 · Polybutadiene scission in aqueous base

[All cases](../README.md)  ·  [Operation record](record.json)  ·  [← 41](../41/README.md)  ·  [43 →](../43/README.md)

**Answered** · declared target matched · 10 requests

## Original question

1,4-Polybutadiene, repeating unit –CH2–CH=CH–CH2–, is placed in an aqueous alkaline medium. Water and hydroxide are in unlimited supply. The sample is kept in the dark, without oxygen. Propose a plausible elementary pathway for alkaline hydrolytic backbone scission that forms an alcohol chain end on the polybutadiene fragments.

## Retained pathway

![Retained events in sequence](path.svg)

Brackets with ‡ show proposed bond changes. Electronic labels describe the proposed states.

## First answer

## Proposed elementary pathway

The pathway was built on one numbered 1,4-polybutadiene repeat, C1–C2=C3–C4, with hydroxide O5–H7 and water O6–H8/H9. It uses **two elementary steps** and regenerates hydroxide, so the net transformation is hydrolytic:

$$
\ce{—CH2-CH=CH-CH2— + H2O ->}
$$
$$
\ce{—CH2-CH=CH2 + HO-CH2—}
$$

### Step 1 — Concerted six-centre C–C cleavage and OH incorporation

A six-membered cyclic transition structure involves, in ring order,

$$
\ce{O5-C4-C3-H8-O6-H7}.
$$

The verified atom changes are:

- **C3–C4 bond breaks:** this is the backbone scission.
- **O5–C4 bond forms:** hydroxide oxygen becomes attached to the saturated C4 end.
- **O6–H8 breaks and C3–H8 forms:** a water proton is delivered to the carbon from which C4 is detached.
- **O5–H7 breaks and O6–H7 forms:** the hydroxide proton is accepted by the relay water.

The immediate products are:

- a fragment ending in $`\ce{CH2=CH-CH2}`$ (C3 gains H8 and remains doubly bonded to C2), and
- a fragment ending in a backbone alkoxide, C4–O5$`^{-}`$, and
- water now carrying H7 instead of H8.

This concerted relay is used instead of direct attack followed by a separate vinylic carbanion. It keeps the charge at oxygen and transfers the proton through water in the same step, avoiding a discrete, poorly stabilized vinyl anion/alkoxide ion pair.

### Step 2 — Protonation of the backbone alkoxide

Water O6–H7 transfers H7 to alkoxide O5:

- **O5–H7 forms**, giving C4–O5–H, i.e. a saturated **alcohol chain end**.
- **O6–H7 breaks**, leaving hydroxide O6–H9.

Charge changes record O5 going from −1 to 0 and O6 from 0 to −1. Thus **hydroxide is regenerated**, while the water molecule supplies the OH and H incorporated across the broken C3–C4 bond.

## What was actually verified

- Confirmed cleavage: **C3–C4 became absent**, matching the requested backbone scission.
- Confirmed alcohol terminus: **C4–O5–H**, with C4 a saturated four-coordinate carbon.
- Path check: **two steps, zero expansions, zero supplements, zero withdrawals, zero rejected checks**.
- Both accepted steps are linked to the product endpoints; there are no unlinked cleavages or photon steps.
- No radicals are generated and no photon is used, consistent with dark, oxygen-free conditions and water/hydroxide as the only reagents.

## Important limitation

This is a structurally and electron-bookkeeping verified elementary proposal, **not proof of a low activation barrier**. The key six-centre transition structure has C4 pentacoordinate in the engine’s TS description, which is energetically demanding. An attempted local DFT saddle search failed at setup because the disconnected multi-fragment model had no single approach axis; that result supplies **no barrier and no inference of a zero barrier**. Consequently, the kinetics remain unresolved, and ordinary unactivated 1,4-polybutadiene is not expected to undergo this hydrolysis readily at ambient temperature. A measured absence of reaction or a very high computed saddle would argue against this route; harsher thermal conditions or a different initiator/oxidant would then be required, but those alternatives are outside the stated dark, anoxic conditions.

<details>
<summary>Starting pool, declared endpoint and event ledger</summary>

### Starting pool

Submitted SMILES · `[*:1]CC=CC[*:2].[OH-].O`

Mapped structures in the initial material pool

`*[CH2:1][CH:2]=[CH:3][CH2:4]*`

`[O-:5][H:7]`

`[O:6]([H:8])[H:9]`

### Modelling assumptions

The polymer is regular 1,4-polybutadiene with unspecified end groups; only the repeating backbone segment is represented.

Water and hydroxide ion are present as unlimited reagents, and oxygen and light are excluded.

The exact backbone bond to be broken is not specified, so the cleavage motif permits any marked adjacent backbone carbon pair in the repeat unit to lose connectivity.

The requested alcohol chain end is taken to be an OH-bearing saturated carbon attached to a polybutadiene fragment.

No catalyst, radical initiator, oxidant, or additional reagent is assumed.

### Declared endpoint

- cleaved · `[C&H2:1]-[C&H1:2]=[C&H1:3]-[C&H2:4]`
- chain · `[O&X2&H1]-[C&X4]`

### Event ledger

1. **6-centre cyclic concerted** · Break C3–C4 · Form C3–H8 · Form C4–O5 · Break O5–H7 · Form O6–H7 · Break O6–H8
2. **Closed-shell 3-centre relay** · Form O5–H7 · Break O6–H7 · O5 charge -1→0 · O6 charge 0→-1

</details>

## Computation

[failed](dft/01.json)

`1ea1b4ef02358ba161e6` · 2.7 s · [Trajectory](dft/01.path.jsonl.gz)
