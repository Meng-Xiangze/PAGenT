# Case 07

[All questions](../README.md) · [Operation record](record.json)

**reported** · declared target matched · 8 requests

## Original question

Polystyrene is heated in the dark without oxygen. Propose a plausible reaction pathway that releases styrene.

## Starting pool

Submitted SMILES · `[*:1]CC([*:2])c1ccccc1`

Mapped structures in the initial material pool

`*[CH2:1][CH:2](*)[c:3]1[cH:4][cH:5][cH:6][cH:7][cH:8]1`

### Modelling assumptions

Polystyrene is represented by the regular linear repeat unit -CH2-CH(C6H5)- with unspecified chain ends.

A plausible thermal pathway is radical backbone homolysis followed by end-depolymerization (unzipping) releasing styrene; the exact temperature and chain length are unspecified.

No oxygen means oxidative degradation pathways are excluded; the dark condition excludes photochemical initiation.

## Retained pathway

![Retained steps](path.svg)

Each row shows the participating species. The engine checked these edits against the material pool. It did not establish kinetics, chemical preference or agreement with the original question.

1. **Homolysis ↔ recombination** · Break C1–C2 · C1 unpaired e⁻ 0→1 · C2 unpaired e⁻ 0→1

2. **Radical 3-centre relay** · C2–C14 1→2 · Break C13–C14 · C2 unpaired e⁻ 1→0 · C13 unpaired e⁻ 0→1

### Declared endpoint

- free · `C=Cc1ccccc1`
- cleaved · `[CH2:1][CH:2](c1ccccc1)`

## Computation

no new calculation

## First answer

A plausible thermal route is **radical backbone homolysis followed by end-depolymerization (“unzipping”)**, which releases styrene without oxygen or light.

### Verified pathway

1. **Thermal initiation by backbone C–C homolysis**\
   Using the numbered polystyrene segment, the bond between **C1 (backbone CH₂)** and **C2 (benzylic CH bearing the phenyl ring)** is broken homolytically.\
   - C1–C2 bond order: **1 → 0**
   - C1 gains one unpaired electron; C2 gains one unpaired electron
   - Charge and hydrogen count unchanged
   - This creates a benzylic radical at C2, the species needed for unzipping.

2. **β-Scission / unzipping to release styrene**\
   The benzylic radical at **C2** is adjacent to **C14 (CH₂)**, which is bonded to the next benzylic carbon **C13**. A radical three-centre relay occurs:
   - **C2–C14: 1 → 2** (double bond formed)
   - **C14–C13: 1 → 0** (sigma bond broken)
   - Unpaired electron moves from **C2 to C13**

   The released fragment consists of **C2, C14 and the phenyl ring atoms 3–8**, which is exactly **styrene, C₆H₅–CH=CH₂**. The remaining polymer fragment retains the chain and now has a new benzylic radical at C13, allowing further unzipping.

### Outcome of the engine check

The confirmed path has:

- **2 accepted elementary steps**
- **1 chain expansion**
- **0 supplements**
- **0 withdrawals**
- **0 rejected step checks**
- Required cleavage matched: **C1–C2 broken**
- Required free product matched: **one styrene molecule, `C=Cc1ccccc1`**

Both steps are directly linked to styrene formation. No photons are used; the recorded conditions are **dark, gas phase/no oxygen stated in the setup**, so photochemical and oxidative pathways are excluded from this route.

### Scope and uncertainty

This establishes a structurally and electron-bookkeeping-consistent radical unzipping pathway, not a computed barrier or rate. No local DFT barrier was calculated here, so the relative importance of backbone homolysis versus chain-end initiation or other radical terminations is not quantitatively ranked. The remaining benzylic radical may continue unzipping or terminate by combination/disproportionation; termination was not modeled.
