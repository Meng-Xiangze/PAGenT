# Case 16

[All questions](../README.md) · [Operation record](record.json)

**reported** · declared target matched · 12 requests

## Original question

Poly(ethylene oxide) (PEO), repeating unit –CH2CH2–O–, undergoes inert thermal pyrolysis under nitrogen, with no O2 and no irradiation. Propose a plausible elementary pathway that leads to chain scission and forms an aldehyde chain end on the PEO fragments.

## Starting pool

Submitted SMILES · `[*:1]CCO[*:2]`

Mapped structures in the initial material pool

`*[CH2:1][CH2:2][O:3]*`

### Modelling assumptions

The PEO is modeled as the regular linear repeat -CH2CH2O- with open continuation at both ports.

Nitrogen is treated only as an inert atmosphere and is not a reactant.

Thermal initiation is assumed to occur by homolysis generating trace radicals that abstract a backbone hydrogen.

The required aldehyde chain end is taken as the PEO-bound -O-CH2-CHO end generated from an alpha-alkoxy backbone carbon radical.

The partner carbon radical is assumed to terminate by hydrogen abstraction or disproportionation without altering the locked aldehyde endpoint.

## Retained pathway

![Retained steps](path.svg)

Each row shows the participating species. The engine checked these edits against the material pool. It did not establish kinetics, chemical preference or agreement with the original question.

1. **Homolysis ↔ recombination** · Break C4–O6 · C4 unpaired e⁻ 0→1 · O6 unpaired e⁻ 0→1

2. **Radical 3-centre relay** · Form C4–H7 · C1 implicit H 2→1 · C1 unpaired e⁻ 0→1 · C4 unpaired e⁻ 1→0

3. **Homolysis ↔ recombination** · C1–O6 1→2 · C1 unpaired e⁻ 1→0 · O6 unpaired e⁻ 1→0

### Declared endpoint

- cleaved · `[C&H2:1]-[O:2]`
- chain · `O-[C&H2]-[C&H1]=O`

## Computation

no new calculation

## First answer

## Plausible elementary pathway

The verified path is a radical backbone-scission route involving three accepted elementary steps. The engine confirmed both the required aldehyde chain end and cleavage of the original backbone C–O bond.

### Pool and numbering

After expanding the PEO chain once at the left port, the relevant atoms were:

- **C1–C2–O3**: the central repeating unit, with C1 attached to the preceding unit through **O6**
- **O6–C4–C5**: the revealed neighbouring repeat
- implicit H transferred in the mechanism is H7

Thus the local junction was …C5–C4–O6–C1–C2–O3….

### Step 1 — Backbone C–O homolysis

The bond **C4–O6** was homolytically broken:

- C4–O6 bond order 1 → 0
- one unpaired electron created on **C4**
- one unpaired electron created on **O6**

This supplies the radical pair required for thermal initiation without O₂ or light. The resulting two fragments are the eventual aldehyde-bearing fragment and the C4–C5 fragment.

### Step 2 — Radical hydrogen transfer

The carbon radical **C4•** abstracts a hydrogen from **C1**, the carbon adjacent to O6:

- **C4–H7** formed
- **C1–H7** broken
- C4 radical consumed
- C1 becomes the carbon radical

This gives an **α-alkoxy carbon radical at C1** while O6 still carries the other unpaired electron. C4 is thereby capped by hydrogen in the partner fragment.

### Step 3 — Aldehyde formation by radical pairing

The two adjacent radicals on **C1** and **O6** pair:

- **C1–O6** bond order 1 → 2
- unpaired electron on C1 consumed
- unpaired electron on O6 consumed

C1 retains one H, so the product is **O6=C1(H)–C2H2–O3**. This is exactly the PEO-bound aldehyde chain end:

**–O–CH₂–CHO**

or, in the verified motif, **O–[C&H2]–[C&H1]=O**.

## Path confirmation

- **Steps accepted:** 3
- **Chain expansions:** 1
- **Supplemental molecules:** 0
- **Withdrawals:** 1 — an earlier, uncommitted direct C–H homolysis proposal was discarded; it was not an engine rejection and is not part of the final path
- **Rejected step checks:** 0

The cleavage requirement matched the broken bond **[C4–O6]**, and the chain requirement matched atoms **[1,2,3,6]**, giving **O3–C2–C1=O6** with C1 bearing one hydrogen. Both checks passed.

## What remains unverified

- No local DFT calculation was run, so the barrier and rate of the initiating C–O homolysis are not established. This is intentionally an assumed high-temperature initiation channel.
- Spin coupling in the intermediate radical pairs is unassigned by the engine; the check establishes atom and electron bookkeeping, not spin-surface or crossing behavior.
- Step 2 assumes the two fragments remain close enough in the melt/cage for hydrogen transfer before diffusive separation. Cage escape and competing radical reactions are unresolved.
- The pathway is consistent with dark, O₂-free thermal conditions, but it does not exclude other possible initiation or scission routes.
