# 04 · PVC diene extension to a triene

[All cases](../README.md)  ·  [Operation record](record.json)  ·  [← 03](../03/README.md)  ·  [05 →](../05/README.md)

**Answered** · declared target matched · 8 requests

## Original question

Consider a PVC chain whose backbone contains the segment –CH=CH–CH=CH–CHCl–CH2–CHCl–, with hydrogen chloride present, kept in the dark without oxygen. Propose a plausible elementary pathway by which that hydrogen chloride leads to the release of another hydrogen chloride molecule and extends the diene to a triene.

## Retained pathway

![Retained events in sequence](path.svg)

Brackets with ‡ show proposed bond changes. Electronic labels describe the proposed states.

## First answer

A plausible pathway is a single concerted, closed-shell **six-center HCl relay**:

1. The external HCl molecule (Cl15–H14) approaches the allylic chloride site.
2. In one cyclic transition structure, the C9–Cl10 bond breaks while C9–C11 becomes a double bond.
3. Concerted with that elimination:
   - H14 transfers from Cl15 to the departing Cl10, forming a new HCl molecule (Cl10–H14);
   - a hydrogen H16 from C11 transfers to Cl15, regenerating HCl as Cl15–H16.

Thus the original HCl is not consumed; its H and Cl atoms are exchanged through the relay, and **two HCl molecules are present after the step**. The polymer loses the C9–Cl bond and one C11–H bond, gaining C9=C11. Together with the existing C5=C6 and C7=C8 bonds, this gives the conjugated triene C5=C6–C7=C8–C9=C11 while retaining the chain.

The verified operation record contains **one accepted elementary step**, with **0 expansions, 0 supplements, 0 withdrawals, and 0 rejected step checks**. The confirmed path matches the required C9–Cl10 cleavage, the extended `–CH=CH–CH=CH–CH=CH–` chain motif, and the net release of an additional HCl while HCl remains present. The step has no radicals, formal charges, photons, or oxygen involvement, so it is compatible with the stated dark, oxygen-free conditions.

This establishes a structurally and electron-bookkeeping-valid mechanism, not a kinetic proof: the engine did not verify a barrier, conformational accessibility, or exclude alternative acid-catalyzed or ionic routes.

<details>
<summary>Starting pool, declared endpoint and event ledger</summary>

### Starting pool

Submitted SMILES · `[*]CC(Cl)CC=CC=CC(Cl)CC(Cl)[*].[H]Cl`

Mapped structures in the initial material pool

`*[CH2:1][CH:2]([Cl:3])[CH2:4][CH:5]=[CH:6][CH:7]=[CH:8][CH:9]([Cl:10])[CH2:11][CH:12](*)[Cl:13]`

`[H:14][Cl:15]`

### Modelling assumptions

The written window includes two adjacent pristine PVC backbone atoms on the left so that both open ports have the same local orientation as one pristine PVC repeat; the requested diene/CHCl-CH2-CHCl segment remains fully present.

The continuations marked by * are ordinary PVC backbone continuations.

Dark, oxygen-free conditions mean no photoexcited or radical-chain contribution is recorded; HCl is treated as a nonconsumed acid/chloride catalyst.

The new double bond is formed between the allylic CHCl carbon and the adjacent CH2 carbon, i.e. by loss of that C-Cl and one C-H.

No other products or chain scissions are assumed.

### Declared endpoint

- cleaved · `[CH2]-[CH:1]([Cl:2])-[CH]=[CH]`
- chain · `[CH]=[CH]-[CH]=[CH]-[CH]=[CH]`
- free · `[H]Cl`
- present · `[H]Cl`

### Event ledger

1. **6-centre cyclic concerted** · Break C9–Cl10 · C9–C11 1→2 · Form Cl10–H14 · Break H14–Cl15 · Form Cl15–H16 · C11 implicit H 2→1

</details>
