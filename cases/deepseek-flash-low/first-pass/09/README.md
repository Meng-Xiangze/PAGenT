# 09 · Tetrafluoroethylene release from PTFE

[All cases](../README.md)  ·  [Operation record](record.json)  ·  [← 08](../08/README.md)  ·  [10 →](../10/README.md)

**Answered** · declared target matched · 10 requests

## Original question

Consider poly(tetrafluoroethylene) (PTFE) heated in the dark without oxygen. Propose a plausible sequence of elementary reactions that releases a free tetrafluoroethylene (CF₂=CF₂) molecule.

## Retained pathway

![Retained events in sequence](path.svg)

Brackets with ‡ show proposed bond changes. Electronic labels describe the proposed states.

## First answer

A minimal plausible sequence is **backbone homolysis followed by radical β-scission (unzipping)**. It reproduces the requested release of free CF₂=CF₂ without O₂ or light.

### Required structural result
`confirm_path` confirmed the stored endpoint for “releases a free tetrafluoroethylene (CF₂=CF₂) molecule”:

- Cleaved connection matched: **C1–C8** in step 1.
- Free product matched: **FC(F)=C(F)F**, containing atoms **C1, F2, F3, C4, F5, F6**; present once after the path.
- Linked product steps: **1 and 2**.

### Elementary steps

1. **Backbone C–C homolysis**
   - **C1–C8 single bond → broken**
   - C1 and C8 each become carbon-centred radicals.
   - This models thermal initiation in oxygen-free PTFE in the dark. It is a homogeneous-bond homolysis, not an O₂-dependent or photochemical step.

2. **Radical β-scission / unzipping that releases TFE**
   - The C1-centred radical forms the **C1=C4 double bond** as the adjacent **C4–C14 single bond breaks**.
   - The unpaired electron is transferred from C1 to C14.
   - The detached C1–C4 fragment is neutral **CF₂=CF₂**, i.e. free tetrafluoroethylene.
   - The remaining chain stays radical-bearing at C14 and can continue unzipping in additional steps, but one free TFE molecule has already been released by this verified path.

### Scope and uncertainty
The engine verified connectivity, bond orders, radical/charge bookkeeping, and the declared endpoint. It does **not** establish a quantitative barrier or rate, and no local DFT calculation was run here. Thus this is a chemically plausible thermal radical route, not a proven lowest-energy pathway; radical-pair spin evolution and subsequent chain-depolymerisation kinetics remain unverified. No steps were withdrawn or rejected in this exploration: **2 accepted elementary steps, 2 chain expansions, 0 supplies, 0 withdrawals, 0 rejected step checks**.

<details>
<summary>Starting pool, declared endpoint and event ledger</summary>

### Starting pool

Submitted SMILES · `[*:1]C(F)(F)C(F)(F)[*:2]`

Mapped structures in the initial material pool

`*[C:1]([F:2])([F:3])[C:4](*)([F:5])[F:6]`

### Modelling assumptions

The PTFE sample is treated as the regular linear polymer -CF2-CF2- with unspecified continuation at both drawn ports.

Darkness means no photochemical excitation; the only energy input is heating.

No oxygen or other additive is supplied, so oxygenated pathways are excluded.

### Declared endpoint

- cleaved · `[C:1]-[C:2]`
- free · `FC(F)=C(F)F`

### Event ledger

1. **Homolysis ↔ recombination** · Break C1–C8 · C1 unpaired e⁻ 0→1 · C8 unpaired e⁻ 0→1
2. **Radical 3-centre relay** · C1–C4 1→2 · Break C4–C14 · C1 unpaired e⁻ 1→0 · C14 unpaired e⁻ 0→1

</details>
