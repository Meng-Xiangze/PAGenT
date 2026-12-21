# 71 · Singlet oxygen addition to polybutadiene

[All cases](../README.md)  ·  [Operation record](record.json)  ·  [← 70](../70/README.md)  ·  [72 →](../72/README.md)

**Answered** · declared target matched · 5 requests

## Original question

Consider a polybutadiene chain reacting with singlet molecular oxygen (¹O₂). Singlet oxygen is in unlimited supply. Propose a plausible elementary pathway that forms an allylic hydroperoxide on the chain.

## Retained pathway

![Retained events in sequence](path.svg)

Brackets with ‡ show proposed bond changes. Electronic labels describe the proposed states.

## First answer

**Proposed pathway: one concerted singlet-oxygen ene reaction (6-centred cyclic TS).**

Using the numbered pool from the 1,4-polybutadiene repeat `–CH₂(1)–CH(2)=CH(3)–CH₂(4)–` plus singlet O₂ (`O5=O6`, a¹Δ_g):

- One allylic hydrogen on **C1** (recorded as H7) is transferred to the terminal oxygen **O6**.
- **C3–O5** forms, so the hydroperoxide is attached at C3.
- The alkene shifts: **C1–C2** goes single → double and **C2=C3** goes double → single.
- The O₂ double bond goes **O5=O6 2 → 1**, giving the O–O single bond of the hydroperoxide.

All of these occur in a single elementary step through the monocyclic six-membered TS `[C1–C2–C3–O5–O6–H]`. Electron count is closed-shell throughout (0 unpaired electrons before and after), with no ionic intermediates — the characteristic ene chemistry of ¹O₂ with an alkene bearing an allylic C–H.

**Verified product** (step accepted, endpoint confirmed): an allylic hydroperoxide on the chain,
`–CH(1)=CH(2)–CH(3)(O5–O6–H7)–CH₂(4)–`, matching the required motif `[C&H1](-[C&H1]=[C&H1])-O-[O&H1]`.

Caveats: the engine verified bond and electron bookkeeping and atom connectivity only. It did not compute a barrier, so "plausible" rests on the known concerted ene mechanism for ¹O₂, not on a calculated energy profile here. The triplet ground-state O₂ would not follow this closed-shell route; the a¹Δ_g state recorded in the pool is the reactive species.

<details>
<summary>Starting pool, declared endpoint and event ledger</summary>

### Starting pool

Submitted SMILES · `[*:1]CC=CC[*:2].O=O`

Mapped structures in the initial material pool

`*[CH2:1][CH:2]=[CH:3][CH2:4]*`

`[O:5]=[O:6]` · a1Delta_g

### Modelling assumptions

The polybutadiene is represented as a regioregular 1,4-addition chain; cis/trans alkene geometry and chain length are unspecified.

The stated unlimited supply of singlet molecular oxygen is modeled with O=O in its a1Delta_g electronic state and allows consumption of additional O2 molecules as needed.

The allylic hydroperoxide is formed at an unspecified internal polymer site; the question does not require a particular regioisomer or stereoisomer.

### Declared endpoint

- chain · `[C&H1](-[C&H1]=[C&H1])-O-[O&H1]`

### Event ledger

1. **6-centre cyclic concerted** · C1–C2 1→2 · C2–C3 2→1 · Form C3–O5 · O5–O6 2→1 · Form O6–H7 · C1 implicit H 2→1 · O5–O6 a1Delta_g→∅

</details>
