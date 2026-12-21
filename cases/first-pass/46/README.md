# 46 · Tertiary hydroperoxide formation in isotactic PP

[All cases](../README.md)  ·  [Operation record](record.json)  ·  [← 45](../45/README.md)  ·  [47 →](../47/README.md)

**Answered** · declared target matched · 10 requests

## Original question

Isotactic polypropylene undergoes thermo-oxidative aging in air, in the dark. Propose a plausible elementary pathway that forms a tertiary hydroperoxide group (C–OOH) on a backbone carbon that bears a methyl group. The hydroperoxide must still be on the polypropylene chain at the end.

## Retained pathway

![Retained events in sequence](path.svg)

Brackets with ‡ show proposed bond changes. Electronic labels describe the proposed states.

## First answer

A confirmed three-step formal pathway forms a backbone tertiary hydroperoxide while retaining the hydroperoxide on the polypropylene chain.

**Verified pathway**

1. **Initiation by H-atom transfer to O₂.**\
   The backbone tertiary C–H at atom 2 is transferred by a radical 3-centre relay to O4 of triplet O₂ (O4–O5). This gives:
   - a tertiary polypropylene radical at C2,
   - HO₂• with the transferred H11 on O4 and the radical on O5.\
   Bond changes: C2–H11 1→0, O4–H11 0→1, O4–O5 2→1.

2. **O₂ capture by the tertiary chain radical.**\
   A second triplet O₂ (O6–O7) combines with C2 through the reverse of homolytic cleavage/recombination:
   - C2–O6 forms,
   - C2 radical is consumed,
   - O6–O7 becomes order 1,
   - the remaining radical is on terminal O7.\
   This gives the tertiary polypropylene peroxyl radical C2–O6–O7•.

3. **Hydroperoxide formation by H transfer from HO₂•.**\
   H11 is transferred from O4 to the peroxyl radical O7 by a radical 3-centre relay:
   - O4–H11 breaks,
   - O7–H11 forms,
   - O4–O5 becomes order 2, regenerating O₂.\
   The final chain contains C2–O6–O7–H11, i.e. a tertiary C–OOH group.

**Final verified structure**

Atom 2 is retained in the backbone and has no H. It is bonded to:
- CH₂ atom 1,
- CH₂ atom 10,
- methyl atom 3,
- hydroperoxide O6–O7–H11.

Thus C2 is a backbone carbon bearing both a methyl group and a hydroperoxide group, and the group remains covalently attached to the polypropylene chain.

**Path confirmation**

- Confirmed path: `d6d4bd8e7f1f`
- Matched endpoint atoms: `[1, 2, 3, 6, 7, 10]`
- Operations: 3 committed steps, 1 chain expansion, 0 additions of new supplies, 0 withdrawals, 0 rejected step checks.
- Net formal result: one O₂ molecule is incorporated as the chain hydroperoxide oxygens, while the HO₂-derived O₂ is returned as O=O.

**Qualifications**

The engine verified atom connectivity, bond-order changes and electron bookkeeping. It did not establish a barrier. In particular, direct H abstraction from the tertiary C–H by triplet O₂ in step 1 is the uncertain initiation choice when no initiator or prior hydroperoxide is specified; dark thermo-oxidative aging commonly involves initiation from pre-existing defects or hydroperoxide decomposition. Spin coupling after step 1 and the electronic state of the regenerated O₂ in step 3 were not assigned by the engine, and no alternative initiation pathway was tested or excluded.

<details>
<summary>Starting pool, declared endpoint and event ledger</summary>

### Starting pool

Submitted SMILES · `[*:1]C[C@@H](C)[*:2].O=O.O=O`

Mapped structures in the initial material pool

`*[CH2:1][C@H:2](*)[CH3:3]`

`[O:4]=[O:5]` · X3Sigma_g-

`[O:6]=[O:7]` · X3Sigma_g-

### Modelling assumptions

The polymer is isotactic polypropylene; the stereocentre is written with one consistent configuration in the shortest repeat period.

Air is represented by ground-state O2; two O2 molecules are included as a representative oxygen supply, with further O2 available as air.

Thermo-oxidative aging is assumed to occur at an unspecified elevated temperature in the dark, with no photochemical excitation.

Air oxygen is treated as the oxidant; no water, initiator or catalyst was specified.

### Declared endpoint

- chain · `[C&H0](-[C&H3])(-[C&H2])(-[C&H2])-[O&H0]-[O&H1]`

### Event ledger

1. **Radical 3-centre relay** · O4–O5 2→1 · Form O4–H11 · C2 implicit H 1→0 · C2 unpaired e⁻ 0→1 · O5 unpaired e⁻ 0→1 · O4–O5 triplet→∅
2. **Homolysis ↔ recombination** · Form C2–O6 · O6–O7 2→1 · C2 unpaired e⁻ 1→0 · O7 unpaired e⁻ 0→1 · O6–O7 triplet→∅
3. **Radical 3-centre relay** · O4–O5 1→2 · Break O4–H11 · Form O7–H11 · O5 unpaired e⁻ 1→0 · O7 unpaired e⁻ 1→0 · O4–O5 ∅→unknown

</details>
