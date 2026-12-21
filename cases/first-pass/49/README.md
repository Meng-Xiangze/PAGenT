# Case 49

[All questions](../README.md) · [Operation record](record.json)

**reported** · declared target matched · 11 requests

## Original question

Polylactic acid undergoes thermo-oxidative aging in air, in the dark. Propose a plausible elementary pathway that forms a hydroperoxide group (C–OOH) on a backbone methine carbon. The hydroperoxide must still be on the polymer chain at the end.

## Starting pool

Submitted SMILES · `[*:1]OC(C)C(=O)[*:2].O=O`

Mapped structures in the initial material pool

`*[O:1][CH:2]([CH3:3])[C:4](*)=[O:5]`

`[O:6]=[O:7]` · X3Sigma_g-

### Modelling assumptions

The PLA tacticity/stereochemistry is unspecified, so the repeat unit is drawn without stereochemical marks.

One lactate repeat period is written with open ports; the chain continues through the inter-unit C-O junction.

Air is represented by triplet O2 as a separate supply; no water is added.

The hydroperoxide may form at any backbone methine site; its location along the chain is unrestricted.

Thermo-oxidative dark aging means photons = 0 and oxygen is the oxidizing supply.

## Retained pathway

![Retained steps](path.svg)

Each row shows the participating species. The engine checked these edits against the material pool. It did not establish kinetics, chemical preference or agreement with the original question.

1. **Radical 3-centre relay** · O6–O7 2→1 · Form O6–H15 · C2 implicit H 1→0 · C2 unpaired e⁻ 0→1 · O7 unpaired e⁻ 0→1 · O6–O7 triplet→∅

2. **Homolysis ↔ recombination** · Form C2–O13 · O13–O14 2→1 · C2 unpaired e⁻ 1→0 · O14 unpaired e⁻ 0→1 · O13–O14 triplet→∅

3. **Radical 3-centre relay** · Form O14–H16 · C9 implicit H 1→0 · C9 unpaired e⁻ 0→1 · O14 unpaired e⁻ 1→0

### Declared endpoint

- chain · `[O&X2&H0]-[C&X4&H0](-[C&H3])(-[C&X3&H0]=[O&X1&H0])-[O&H0]-[O&H1]`

## Computation

no new calculation

## First answer

The pathway has been executed in the polymer pool and the endpoint is confirmed (`path_id` e092a755b856). It uses **three elementary steps**, with **one chain expansion**, **one additional O₂ supply**, **zero withdrawals**, and **zero rejected step checks**.

### Verified pathway

Using the pool atom numbers, the hydroperoxide is installed on backbone methine **C2** of the expanded PLA segment.

1. **Initiation by H abstraction**
   - A triplet-O₂ oxygen **O6** abstracts the methine hydrogen **H15** from **C2**.
   - Changes: `C2–H15` breaks; `O6–H15` forms; the O–O bond is reduced to single order.
   - Products: backbone radical at **C2** and hydroperoxyl radical **HOO•** on O6–O7.

2. **O₂ capture by the backbone radical**
   - ``C2•`` captures a second O₂ at **O13**.
   - Changes: new `C2–O13` bond forms; O13–O14 becomes single order.
   - Products: backbone peroxyl radical attached at C2, with the radical at terminal oxygen **O14**.

3. **Hydrogen transfer to the peroxyl radical**
   - **O14•** abstracts a hydrogen **H16** from the neighbouring backbone methine **C9**.
   - Changes: `O14–H16` forms; `C9–H16` breaks.
   - Products: `C2–O13–O14–H16`, i.e. a **C–OOH hydroperoxide on the backbone methine**; the resulting radical remains at C9.

### What was verified

- The final hydroperoxide is still covalently attached to the polymer chain at methine **C2**.
- The endpoint check matched the required chain motif on atoms **1, 2, 3, 4, 5, 13, 14**.
- The polymer backbone remains connected through the original ester linkage; the chain was not cleaved.
- Total oxygen bookkeeping is conserved: two O₂ molecules were used; one becomes the C–OOH group, while the other remains as **HOO•**. The radical at C9 persists and could continue propagation.

### Scope and uncertainty

This is a plausible dark thermo-oxidative radical route, but the first step—direct H abstraction from a backbone C–H by triplet O₂—is expected to be slow and has no calculated barrier here. O₂ capture by the carbon radical follows the expected radical/O₂ association precedent. Radical-pair spin coupling, cage recombination, and possible competing propagation channels were not assessed by the engine. The isolated H-transfer geometry is only a geometric sampling, not evidence of a barrier. No withdrawn or rejected proposal is being counted as part of the path.
