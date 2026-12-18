# Case 69

[All questions](../README.md) · [Operation record](record.json)

**reported** · declared target matched · 10 requests

## Original question

Bisphenol A polycarbonate is irradiated with ultraviolet light in the absence of oxygen, in contact with liquid water that contains acetic acid. Water and acetic acid are in unlimited supply. Propose a plausible elementary pathway for the photo-Fries rearrangement that forms a phenyl salicylate unit in the polymer. The phenyl salicylate unit must still be in the polymer at the end.

## Starting pool

Submitted SMILES · `[*:1]Oc1ccc(C(C)(C)c2ccc(OC(=O)[*:2])cc2)cc1.O.CC(=O)O`

Mapped structures in the initial material pool

`*[O:1][c:2]1[cH:3][cH:4][c:5]([C:6]([CH3:7])([CH3:8])[c:9]2[cH:10][cH:11][c:12]([O:13][C:14](*)=[O:15])[cH:16][cH:17]2)[cH:18][cH:19]1`

`[O:20]([H:25])[H:26]`

`[CH3:21][C:22](=[O:23])[O:24][H:27]`

### Modelling assumptions

The polymer is represented by one regular bisphenol A carbonate repeat with two open continuations; the actual chain is long and otherwise unsubstituted.

Ultraviolet irradiation is continuous photochemical excitation with no stated photon dose.

Water and acetic acid are present in unlimited supply as the liquid aqueous medium; oxygen is absent as stated.

The phenyl salicylate unit is interpreted as a polymer-bound ortho-hydroxybenzoate ester whose two aromatic rings remain incorporated through their para bisphenol A/backbone continuations.

## Retained pathway

![Retained steps](path.svg)

Each row shows the participating species. The engine checked these edits against the material pool. It did not establish kinetics, chemical preference or agreement with the original question.

1. **Homolysis ↔ recombination** · Break C14–O44 · C14 unpaired e⁻ 0→1 · O44 unpaired e⁻ 0→1

2. **Radical 3-centre relay** · Form C14–C45 · C43–O44 1→2 · C43–C45 2→1 · C14 unpaired e⁻ 1→0 · O44 unpaired e⁻ 1→0

3. **6-centre cyclic concerted** · Break O20–H26 · Form O20–H47 · Form H26–O44 · C43–O44 2→1 · C43–C45 1→2 · C45 implicit H 1→0

### Declared endpoint

- cleaved · `[c:1][O:2][C:3](=O)[O:4][c:5]`
- chain · `[OH]c1ccc(C(C)(C)*)cc1C(=O)Oc1ccc(C(C)(C)*)cc1`

## Computation

no new calculation

## First answer

The pathway is committed and the declared endpoint is confirmed.

**Verified elementary sequence**

1. **Photochemical aryl–O homolysis**\
   One UV photon is recorded as the absorption hypothesis for breaking the inter-unit carbonate bond **C14–O44**. This produces an acyl radical at **C14** and an aryloxy radical at **O44**. No charge is generated.

2. **Ortho radical addition and cyclohexadienone formation**\
   The acyl radical **C14** adds to the ortho carbon **C45** of the adjacent BPA ring, forming **C14–C45** and consuming the **C43=C45** π bond. The resulting radical at **C43** pairs with the **O44** radical in the same step’s electron rearrangement, giving **C43=O44**. This is the ortho-acylated cyclohexadienone intermediate.

3. **Water-relayed tautomerization**\
   A six-centre relay with water **O20** transfers the hydrogen from **C45** and delivers a hydrogen to **O44**. The net changes are:
   - **C43=O44 → C43–O44**
   - **C43–C45 → C43=C45**
   - **O44–H** formed, while water remains water with its hydrogens exchanged.

   This restores the aromatic ring and gives the ortho-hydroxybenzoate ester: the phenyl salicylate unit.

**Endpoint checks**

- The required carbonyl–aryl ether cleavage pattern was matched at **C14–O44**.
- The polymer-bound phenyl salicylate chain pattern was matched.
- Both BPA para continuations and the polymer open sites remained present, so the salicylate unit remains part of the polymer.
- Operations: **3 accepted steps, 1 chain expansion, 0 supplements, 0 withdrawals, 0 rejected step checks**.
- The acetic acid molecule remained unchanged; it was not required in this verified path. Water supplied the tautomerization relay.

**Scope and uncertainty**

The engine verified connectivity, electron and charge bookkeeping, and the declared endpoint. It did **not** verify actual UV absorption, excited-state accessibility, radical-pair spin/cage dynamics, or activation barriers. The single absorbed photon is recorded as a mechanistic hypothesis, not a verified photophysical event. No alternative mechanism was excluded.
