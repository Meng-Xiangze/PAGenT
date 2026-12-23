# 94 · Backbone scission of aqueous poly(ethylene oxide)

[All cases](../README.md)  ·  [Operation record](record.json)  ·  [← 93](../93/README.md)  ·  [95 →](../95/README.md)

**Answered** · declared target matched · 24 requests

## Original question

A dilute, aerated aqueous solution of poly(ethylene oxide) is exposed to a short pulse of X-rays. Most energy is deposited in the solvent. Propose a plausible pathway to polymer backbone scission. Account for the transient hydrated electron observed during the pulse.

## Retained pathway

![Retained events in sequence](path.svg)

Brackets with ‡ show proposed bond changes. Electronic labels describe the proposed states.

## First answer

## Plausible pathway

The verified route is a solvent-radiolysis → hydroxyl-radical → polymer-peroxyl → alkoxyl β-scission sequence. Atom numbers below are the engine’s bookkeeping numbers, not IUPAC locants.

1. **Solvent ionization.** Ionizing radiation removes an electron from solvent water O4, giving H₂O⁺• and an emitted electron. This deposited energy is the origin of the reducing equivalent observed as the hydrated electron.

2. **Hydrated-electron capture by O₂.** The emitted electron is captured by dissolved triplet O₂ (O5–O6), giving superoxide: O5 bears −1 charge and O6 the unpaired electron, with the O–O bond retained. This accounts for the transient hydrated electron without requiring it to survive to the polymer.

3. **Oxidizing radical generation.** H₂O⁺• abstracts a hydrogen (H10) from a neighboring water O9. O4 becomes H₃O⁺ and O9 becomes OH•.

4. **Hydrogen abstraction from PEO.** OH• (O9) abstracts H14 from the polymer α-carbon C2, giving water and a polymer C-centered radical at C2.

5. **O₂ addition.** A second dissolved triplet O₂ molecule (O12–O13) adds to C2•. The C2–O12 bond forms and O13 retains the unpaired electron, giving the polymer peroxyl radical C2–O12–O13•.

6. **Reduction of the peroxyl radical by superoxide.** Superoxide transfers an electron to the peroxyl radical. O5–O6 becomes O=O, while O13 becomes the hydroperoxide anion C2–O12–O13⁻. The engine records the resulting O₂ electronic term as unknown, so its spin state is not asserted.

7. **Protonation.** H₃O⁺ (O4) protonates O13, transferring H7 and regenerating water. This gives the neutral polymer hydroperoxide C2–O12–O13–H.

8. **Peroxide O–O homolysis.** The weak O12–O13 bond breaks, giving a polymer alkoxyl radical C2–O12• and HO• (O13–H7). This is the chemically important, potentially slow post-pulse step in ambient water.

9. **Backbone β-scission.** The alkoxyl radical C2–O12• converts C2–O12 into a carbonyl double bond while breaking the backbone C2–O1 bond. O1 is left as a radical attached to its upstream continuation. This is the actual backbone scission.

## What was verified

The confirmed endpoint is cleavage of the PEO **C–O backbone bond**, matching `[CH2:1]-[O:2]`. The engine traced the broken bond to atoms **C2–O1** in step 9; the adjacent C2–O12 single bond simultaneously became a double bond to form the carbonyl end, while O1 retained its upstream chain continuation. The opposite fragment retains the C2–C3 segment and its downstream continuation.

The path used **9 accepted elementary steps**, **2 independent supply additions** (one extra water and one extra O₂), **0 chain expansions**, **0 withdrawals**, and **1 rejected step-check**. The rejection was only an electron-address error for neutral O₂; it was corrected by addressing both oxygen sites. It was not a withdrawal, and it did not alter the pool.

## Qualifications

- No barriers, rates, G values, concentrations, or dose dependence were calculated. Step 8 may be slow compared with radical trapping, so the pathway may extend beyond the excitation pulse.
- The spin coupling of radical pairs and the electronic state of O₂ produced in step 6 remain unassigned.
- The engine confirms atom and bond bookkeeping plus the requested cleavage; it does not exclude alternative sites or mechanisms. Other PEO C–H positions and competing radical fates remain possible.

<details>
<summary>Starting pool, declared endpoint and event ledger</summary>

### Starting pool

Submitted SMILES · `[*:1]OCC[*:2].O.O=O`

Mapped structures in the initial material pool

`*[O:1][CH2:2][CH2:3]*`

`[O:4]([H:7])[H:8]`

`[O:5]=[O:6]` · X3Sigma_g-

### Modelling assumptions

The polymer is modeled as a regular linear poly(ethylene oxide) repeat with open continuation ports; its degree of polymerization is unspecified.

Dilute and aerated mean bulk liquid water containing dissolved triplet ground-state O2; no radiolysis products are preloaded.

Most deposited X-ray energy is absorbed by water, so the primary radiation events are solvent radiolysis.

The requested backbone scission is unrestricted along the PEO chain; a representative C-O backbone scission is recorded.

### Declared endpoint

- cleaved · `[CH2:1]-[O:2]`

### Event ledger

1. **Ionization · e⁻ out** · O4 charge 0→1 · O4 unpaired e⁻ 0→1
2. **Electron capture · e⁻ in** · Electron from step 1 · O5–O6 2→1 · O5 charge 0→-1 · O6 unpaired e⁻ 0→1 · O5–O6 triplet→∅
3. **Radical 3-centre relay** · Form O4–H10 · Break O9–H10 · O4 unpaired e⁻ 1→0 · O9 unpaired e⁻ 0→1
4. **Radical 3-centre relay** · Form O9–H14 · C2 implicit H 2→1 · C2 unpaired e⁻ 0→1 · O9 unpaired e⁻ 1→0
5. **Homolysis ↔ recombination** · Form C2–O12 · O12–O13 2→1 · C2 unpaired e⁻ 1→0 · O13 unpaired e⁻ 0→1 · O12–O13 triplet→∅
6. **Single-electron transfer** · O5–O6 1→2 · O5 charge -1→0 · O6 unpaired e⁻ 1→0 · O13 charge 0→-1 · O13 unpaired e⁻ 1→0 · O5–O6 ∅→unknown
7. **Closed-shell 3-centre relay** · Break O4–H7 · Form H7–O13 · O4 charge 1→0 · O13 charge -1→0
8. **Homolysis ↔ recombination** · Break O12–O13 · O12 unpaired e⁻ 0→1 · O13 unpaired e⁻ 0→1
9. **Radical 3-centre relay** · Break O1–C2 · C2–O12 1→2 · O1 unpaired e⁻ 0→1 · O12 unpaired e⁻ 1→0

</details>
