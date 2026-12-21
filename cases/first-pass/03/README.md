# 03 · PVC dehydrochlorination

[All cases](../README.md)  ·  [Operation record](record.json)  ·  [← 02](../02/README.md)  ·  [04 →](../04/README.md)

**Answered** · declared target matched · 5 requests

## Original question

Consider poly(vinyl chloride) (PVC) heated in the dark without oxygen. Propose a plausible elementary pathway that releases hydrogen chloride (HCl) and leaves a C=C bond on the polymer backbone.

## Retained pathway

![Retained events in sequence](path.svg)

Brackets with ‡ show proposed bond changes. Electronic labels describe the proposed states.

## First answer

A verified plausible elementary route is a **concerted four-center HCl elimination** across one PVC repeat unit:

$$
\mathrm{-CH_2-CH(Cl)-\;\rightarrow\; -CH=CH- + HCl}
$$

The pool represented the repeat as C1H₂–C2H(Cl3), with open polymer continuations. In the accepted step, the four-membered transition-array order was **C1–C2–Cl3–H**. The simultaneous bond changes were:

- C1–C2: single → double\
- C1–H: cleaved\
- C2–Cl3: cleaved\
- Cl3–H: formed\

This gives a backbone alkene (now C1H=C2H) and a separate HCl molecule. The engine reported no ions or radicals, conserved all atoms and charge, and found no hypercoordination.

**Checks and operations.** One elementary step was accepted and the path confirmed. There were zero chain expansions, zero supplements, zero withdrawals, zero rejected step proposals, and no photon steps—consistent with dark, additive-free conditions. The final path matched all required endpoints: C2–Cl3 cleavage, formation of the backbone C=C bond, and release of HCl.

**What remains unverified.** The engine establishes bonding, atom balance, and the declared structural outcome, not the energy profile. No barrier or rate was calculated, so this route’s kinetic competence under solid-state PVC heating is unresolved. The sampled C1···Cl3 distance of about 2.71 Å is a geometry clue only. Chain conformation, neighbouring-unit participation, defect-catalysed pathways, and radical or ionic alternatives were not tested or excluded by the engine. Nevertheless, the concerted neutral four-center elimination is a structurally valid elementary pathway for releasing HCl and leaving a backbone C=C bond.

<details>
<summary>Starting pool, declared endpoint and event ledger</summary>

### Starting pool

Submitted SMILES · `[*:1][CH2:1][CH:2]([Cl:3])[*:2]`

Mapped structures in the initial material pool

`*[CH2:1][CH:2](*)[Cl:3]`

### Modelling assumptions

PVC is represented as a regular linear -CH2-CHCl- repeat with open continuation sites.

The stated conditions are thermal heating in the dark with no oxygen or added reagent; no photochemical or oxidative initiation is assumed.

The proposed pathway is an inferred thermal elementary route rather than an experimentally specified radical initiator or catalyst.

### Declared endpoint

- cleaved · `[C&H1:1]-[Cl:2]`
- chain · `[C&H1]=[C&H1]`
- free · `[H]Cl`

### Event ledger

1. **4-centre cyclic concerted** · C1–C2 1→2 · Break C2–Cl3 · Form Cl3–H4 · C1 implicit H 2→1

</details>
