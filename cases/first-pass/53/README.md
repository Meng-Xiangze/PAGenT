# 53 · Thermal oxidation of a cellulose ring carbon

[All cases](../README.md)  ·  [Operation record](record.json)  ·  [← 52](../52/README.md)  ·  [54 →](../54/README.md)

**Answered** · declared target matched · 10 requests

## Original question

A cellulose chain composed of β-1,4-linked glucopyranosyl units, each bearing hydroxyl groups at C2, C3 and C6, undergoes thermo-oxidative aging in air in the dark, with no irradiation. Propose a plausible elementary pathway that forms a hydroperoxide group (C–OOH) on a ring carbon of the sugar unit. The hydroperoxide must still be on the cellulose chain at the end.

## Retained pathway

![Retained events in sequence](path.svg)

Brackets with ‡ show proposed bond changes. Electronic labels describe the proposed states.

## First answer

A plausible dark, thermal radical-autoxidation pathway is:

1. **Initiation at the ring C5–H bond.** One triplet O₂ molecule abstracts the C5 hydrogen of the glucopyranosyl ring (pool atom 3). This converts that ring carbon into a carbon radical and gives HOO•:
   $$
   \ce{Cell-H + {}^3O2 -> Cell• + HOO•}
   $$
   In the numbered pool: O12–O13 π bond becomes a single bond; O12–H19 forms, C3–H19 breaks; unpaired electrons appear on C3 and O13. This is the slow thermal initiation step in the absence of light.

2. **O₂ capture at the ring radical.** A second triplet O₂ molecule adds to the C5 radical at C3 through O17. The C3 radical and one oxygen radical pair to form C3–O17, leaving O18 as a peroxyl radical:
   $$
   \ce{Cell• + O2 -> Cell-OO•}
   $$
   The O17–O18 double bond becomes a single bond; C3–O17 forms; the unpaired electron shifts to O18. The sugar ring and both cellulose continuation sites remain intact.

3. **Intramolecular H-atom transfer to form C–OOH.** The terminal peroxyl radical O18 abstracts a hydrogen from the adjacent exocyclic C6 hydroxymethyl carbon (pool atom 4, H20). This forms O18–H20 and leaves a carbon radical at atom 4:
   $$
   \ce{Cell-OO• + Cell-CH2OH -> Cell-OOH + Cell-C•HOH}
   $$
   The resulting group on the ring carbon is C3–O17–O18–H20, i.e. a chain-bound hydroperoxide at the glucopyranosyl C5 ring carbon.

The verified endpoint match is the three-atom chain **C3–O17–O18**, corresponding to `[C&R]-[O&H0]-[O&H1]`: O17 has no H and O18 has one H. The cellulose continuation sites remain present, so the hydroperoxide has not been released from the chain. The final pool also contains the HOO• radical from initiation and a C6 carbon radical on the oxidized unit; net hydroperoxide formation is therefore part of a propagating radical chain, not a termination event. One additional O₂ supply was used, and no photons were involved.

The engine confirmed the bond and electron bookkeeping and linked all three steps to the chain-bound hydroperoxide. Operations: 3 accepted steps, 1 supply addition, 0 expansions, 0 withdrawals, and 0 rejected checks. No transcription error remains. This verifies the proposed elementary connectivity, not a barrier or overall feasibility: the thermal O₂ initiation barrier, radical-pair spin/cage behavior, and preferred conformation for the intramolecular H transfer were not calculated, and pre-existing trace radicals or hydroperoxide initiators—if present in a real aged material—could provide an alternative initiation route not tested here.

<details>
<summary>Starting pool, declared endpoint and event ledger</summary>

### Starting pool

Submitted SMILES · `[*:1][C@@H]1O[C@H](CO)[C@@H](O[*:2])[C@H](O)[C@H]1O.O=O`

Mapped structures in the initial material pool

`*[C@@H:1]1[O:2][C@H:3]([CH2:4][O:5][H:14])[C@@H:6]([O:7]*)[C@H:8]([O:9][H:15])[C@H:10]1[O:11][H:16]`

`[O:12]=[O:13]` · X3Sigma_g-

### Modelling assumptions

Air is represented by triplet dioxygen O=O as the oxidant; nitrogen and other air components are omitted as inert in this mechanism.

The dark thermo-oxidative conditions are taken as thermal radical autoxidation without photochemical excitation.

The drawn two-port glucopyranosyl unit is the minimal β-1,4-linked anhydroglucose repeat; the remaining cellulose chain continues through both * ports.

Hydroperoxide formation is considered at a ring C–H bond of a glucopyranosyl unit while the polymer backbone is retained.

### Declared endpoint

- chain · `[C&R]-[O&H0]-[O&H1]`

### Event ledger

1. **Radical 3-centre relay** · O12–O13 2→1 · Form O12–H19 · C3 implicit H 1→0 · C3 unpaired e⁻ 0→1 · O13 unpaired e⁻ 0→1 · O12–O13 triplet→∅
2. **Homolysis ↔ recombination** · Form C3–O17 · O17–O18 2→1 · C3 unpaired e⁻ 1→0 · O18 unpaired e⁻ 0→1 · O17–O18 triplet→∅
3. **Radical 3-centre relay** · Form O18–H20 · C4 implicit H 2→1 · C4 unpaired e⁻ 0→1 · O18 unpaired e⁻ 1→0

</details>
