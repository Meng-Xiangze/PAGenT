# 02 · PP pyrolysis to a backbone alkene

[All cases](../README.md)  ·  [Operation record](record.json)  ·  [← 01](../01/README.md)  ·  [03 →](../03/README.md)

**Answered** · declared target matched · 12 requests

## Original question

Consider polypropylene (PP) undergoing thermal degradation in the dark without oxygen. Propose a plausible sequence of elementary reactions that forms a carbon–carbon double bond on the polymer backbone.

## Retained pathway

![Retained events in sequence](path.svg)

Brackets with ‡ show proposed bond changes. Electronic labels describe the proposed states.

## First answer

### Plausible dark, oxygen-free PP degradation sequence

A thermally-generated carbon radical can eliminate a β C–C bond to install a backbone C=C by β-scission. The verified pathway uses two elementary steps.

1. **Thermal initiation by backbone C–C homolysis**\
   The expanded PP segment contains\
   `C6–C5(CH3, C4)–C1H2–C2H(CH3, C3)–chain`.\
   Homolysis of the **C1–C2** bond (order 1 → 0) produces two carbon radicals:
   - C1: unpaired electron 0 → 1\
   - C2: unpaired electron 0 → 1\

   This is a heat-driven bond homolysis; it uses no photon and no O₂.

2. **β-Scission of the C1 radical to form backbone C=C**\
   Using the radical 3-centre relay with roles **C1(radical)–C5–C4**:\
   - C1–C5 bond order **1 → 2** (new π bond)
   - C5–C4 bond order **1 → 0** (methyl expelled)
   - C1 unpaired electron **1 → 0**
   - C4 unpaired electron **0 → 1**, giving `·CH3`

   Thus the system contains the chain-attached alkene fragment\
   **C1H2=C5H–C6H2–** with the continuation at C6 still open. The target backbone double bond is the **C1=C5** pair.

### What was verified

`confirm_path` succeeded and matched the required chain motif at atoms **[1, 5]**. The operation counts were:

- elementary steps: **2**
- chain expansions: **1**
- added supplies: **0**
- withdrawals: **1**
- rejected step checks: **0**
- photons supplied: **0**

The final pool retains the polymer-attached alkene, plus the radical fragments at C2 and the expelled `·CH3`.

### Scope and audit

This verifies atom connectivity, bond-order changes, unpaired-electron bookkeeping, absence of photons, and the declared C=C endpoint. It does **not** establish a barrier, rate, cage fate, tacticity dependence, or the preferred β-scission branch; no local DFT was run. The engine did not exclude alternative pathways.

An earlier trial that broke C5–C6 was **withdrawn** because it placed the alkene in a detached fragment without a polymer continuation. The first `confirm_path` call was **rejected** for that unmet chain requirement. Neither event is a chemical impossibility; after the withdrawal and the refined C5–C4 β-scission, the path confirmed successfully.

<details>
<summary>Starting pool, declared endpoint and event ledger</summary>

### Starting pool

Submitted SMILES · `[*:1]CC(C)[*:2]`

Mapped structures in the initial material pool

`*[CH2:1][CH:2](*)[CH3:3]`

### Modelling assumptions

The polypropylene tacticity is unspecified, so the repeat is treated as the ordinary [-CH2-CH(CH3)-] unit without stereochemical specification.

The system is thermally driven in the dark with no oxygen or water; initiation is assumed to be rare homolytic backbone C-C or C-H bond cleavage that supplies a trace of carbon radicals.

No added reagent or catalyst is present beyond polypropylene; propagation is by intramolecular or intermolecular H transfer and beta-scission of carbon radicals.

The requested structural target is backbone unsaturation produced by radical chemistry, with possible chain scission; oxidation products are excluded because oxygen is absent.

### Declared endpoint

- chain · `C=C`

### Event ledger

1. **Homolysis ↔ recombination** · Break C1–C2 · C1 unpaired e⁻ 0→1 · C2 unpaired e⁻ 0→1
2. **Radical 3-centre relay** · C1–C5 1→2 · Break C4–C5 · C1 unpaired e⁻ 1→0 · C4 unpaired e⁻ 0→1

</details>
