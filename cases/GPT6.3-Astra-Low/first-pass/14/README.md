# 14 · PVA dehydration

[All cases](../README.md)  ·  [Operation record](record.json)  ·  [← 13](../13/README.md)  ·  [15 →](../15/README.md)

**Answered** · declared target matched · 7 requests

## Original question

Poly(vinyl alcohol) is heated in the dark without oxygen. Propose a plausible elementary pathway that eliminates a water molecule from the backbone and leaves a carbon–carbon double bond in the main chain. Free water must be present at the end.

## Retained pathway

![Retained events in sequence](path.svg)

Brackets with ‡ show proposed bond changes. Electronic labels describe the proposed states.

## First answer

## Proposed mechanism: Thermal dehydration of poly(vinyl alcohol)

Under oxygen-free conditions in the dark, poly(vinyl alcohol) (PVA) can undergo **thermal β-elimination of water**, producing unsaturation in the polymer backbone.

### 1. Overall reaction

$$
\boxed{
\mathrm{
{-}CH_2{-}CH(OH){-}CH_2{-}CH(OH){-}
\xrightarrow{\Delta}
{-}CH_2{-}CH{=}CH{-}CH(OH){-}
+H_2O
}
}
$$

The carbon backbone remains intact.

### 2. Elementary reaction pathway

A plausible pathway is a **concerted, hydroxyl-assisted elimination through a six-centre cyclic transition state**. A hydroxyl group on a neighbouring PVA chain acts as a proton relay.

The following changes occur simultaneously in a single elementary step:

- The neighbouring hydroxyl oxygen accepts a β-hydrogen from the backbone methylene carbon.
- The electrons from the breaking C–H bond form the C=C π bond.
- The neighbouring hydroxyl group donates its original proton to the departing hydroxyl group.
- The backbone C–O bond breaks, releasing neutral water.

The assisting hydroxyl group is regenerated, although its hydrogen has been exchanged.

### 3. Verified bond changes

| Bond | Initial state | Final state |
|---|---|---|
| C1–C6 | Single | Double |
| C6–O5 | Single | Broken |
| C1–H13 | Single | Broken |
| O11–H12 | Single | Broken |
| O5–H12 | Absent | Formed |
| O11–H13 | Absent | Formed |

The released water molecule consists of **O5, H8 and H12**.

### 4. Why this pathway is plausible

- PVA contains abundant hydroxyl groups capable of forming intermolecular hydrogen bonds.
- Proton assistance avoids the need to generate an isolated hydroxide ion or carbocation.
- A six-centre proton relay avoids the geometrically tighter unassisted four-centre elimination.
- Neither molecular oxygen nor photoexcitation is required.

Repeated dehydration at adjacent positions could subsequently generate conjugated polyene sequences in the backbone.

### 5. Endpoint verification

| Requirement | Result |
|---|---|
| Backbone C–O bond cleavage | ✅ Confirmed |
| Main-chain C=C formation | ✅ Confirmed |
| Net release of one free H₂O molecule | ✅ Confirmed |
| Carbon backbone continuity | ✅ Preserved |
| Atom and charge conservation | ✅ Confirmed |
| Oxygen or photon consumption | ✅ None |
| Elementary reaction steps | 1 |

**Conclusion:** The proposed hydroxyl-assisted thermal dehydration satisfies all requested structural and stoichiometric requirements. The pathway is mechanically plausible, although its activation barrier and kinetic preference over alternative dehydration mechanisms have not been established.

<details>
<summary>Starting pool, declared endpoint and event ledger</summary>

### Starting pool

Submitted SMILES · `*CC(O)*`

Mapped structures in the initial material pool

`*[CH2:1][CH:2](*)[O:3][H:4]`

### Modelling assumptions

Assume regular head-to-tail PVA with unspecified tacticity and no added catalyst.

### Declared endpoint

- cleaved · `[CH:1]-[OH:2]`
- chain · `[#6]-[CH]=[CH]-[#6]`
- free · `O`

### Event ledger

1. **6-centre cyclic concerted** · C1–C6 1→2 · Break O5–C6 · Form O5–H12 · Break O11–H12 · Form O11–H13 · C1 implicit H 2→1

</details>
