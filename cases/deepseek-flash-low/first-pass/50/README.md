# 50 · Thermal oxidation of PVC

[All cases](../README.md)  ·  [Operation record](record.json)  ·  [← 49](../49/README.md)  ·  [51 →](../51/README.md)

**Answered** · declared target matched · 13 requests

## Original question

Poly(vinyl chloride), repeating unit –CH2–CHCl–, undergoes thermo-oxidative aging in air in the dark, with no irradiation. Propose a plausible elementary pathway that forms a hydroperoxide group (C–OOH) on the PVC backbone. The hydroperoxide must still be on the polymer chain at the end.

## Retained pathway

![Retained events in sequence](path.svg)

Brackets with ‡ show proposed bond changes. Electronic labels describe the proposed states.

## First answer

**Verified pathway (3 committed elementary steps, no photons):**

1. **Initiation — backbone C–Cl homolysis.**\
   Break C2–Cl3 to give a chain-bound carbon radical at C2 and a free Cl• radical. This supplies the initial polymer radical without light.

2. **O₂ capture — formation of a backbone peroxyl radical.**\
   The C2 radical combines with one end of triplet O₂ (O4). This quenches the carbon radical and leaves the chain-bound peroxyl radical\
   **–C2–O4–O5•**\
   with the O–O bond retained.

3. **H-atom transfer — formation of the hydroperoxide.**\
   The terminal peroxyl oxygen O5 abstracts a neighboring backbone hydrogen H6 from C1. This forms **O5–H6** and leaves a new carbon radical at C1, while producing the chain-bound group\
   **–C2–O4–O5–H6**, i.e. **C–OOH**.

The final hydroperoxide is attached at backbone carbon C2, and the polymer continues through open sites s1 on C1 and s2 on C2; it is therefore still on the PVC chain. The final verified motif is **C2–O4–[O5&H1]**.

**Bookkeeping and limitations:** The engine confirmed all three steps, the product linkage, charge balance, atom balance and retention of the chain ports. Two earlier exploratory proposals were withdrawn before commitment; they are not part of the path, and there were no rejected step checks. The engine did not calculate barriers or prove that C–Cl homolysis is the dominant initiation route under a particular aging temperature. Spin relaxation for capture of triplet O₂ by the carbon radical is assumed in the condensed medium, not established by the engine. The detached chlorine atom and the resulting C1 radical are left as radical byproducts; their further reactions were not followed because they are not required for the hydroperoxide endpoint.

<details>
<summary>Starting pool, declared endpoint and event ledger</summary>

### Starting pool

Submitted SMILES · `[*:1]CC(Cl)[*:2].O=O`

Mapped structures in the initial material pool

`*[CH2:1][CH:2](*)[Cl:3]`

`[O:4]=[O:5]` · X3Sigma_g-

### Modelling assumptions

PVC is modeled as a regular –CH2–CHCl– linear repeat in an open chain whose continuation is retained at both ports.

Atmospheric oxygen is represented by one molecule of triplet dioxygen, O=O; nitrogen and other air components are treated as inert.

No photoexcitation or irradiation is included because the process is stated to occur in the dark.

Water and other additives are omitted unless needed by the proposed elementary pathway.

### Declared endpoint

- chain · `C-O-[O&H1]`

### Event ledger

1. **Homolysis ↔ recombination** · Break C2–Cl3 · C2 unpaired e⁻ 0→1 · Cl3 unpaired e⁻ 0→1
2. **Homolysis ↔ recombination** · Form C2–O4 · O4–O5 2→1 · C2 unpaired e⁻ 1→0 · O5 unpaired e⁻ 0→1 · O4–O5 triplet→∅
3. **Radical 3-centre relay** · Form O5–H6 · C1 implicit H 2→1 · C1 unpaired e⁻ 0→1 · O5 unpaired e⁻ 1→0

</details>
