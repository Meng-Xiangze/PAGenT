# 48 · Oxidation next to an ether oxygen in PEO

[All cases](../README.md)  ·  [Operation record](record.json)  ·  [← 47](../47/README.md)  ·  [49 →](../49/README.md)

**Answered** · declared target matched · 13 requests

## Original question

Poly(ethylene oxide), with the repeating unit –CH2CH2–O–, undergoes thermo-oxidative aging in air, in the dark. Propose a plausible elementary pathway that forms a hydroperoxide group (C–OOH) on a CH2 carbon next to an ether oxygen. The hydroperoxide must still be on the poly(ethylene oxide) chain at the end.

## Retained pathway

![Retained events in sequence](path.svg)

Brackets with ‡ show proposed bond changes. Electronic labels describe the proposed states.

## First answer

The proposed pathway was executed and confirmed (`path_id` `4cc14d2c6fb4`).

**Verified pathway**

1. **Initiation by H-atom abstraction at an α-ether CH₂**\
   The ether-adjacent carbon **C2** (bonded to ether **O3**) transfers a hydrogen to one oxygen of triplet O₂ (**O4–O5**). This produces a chain carbon radical at **C2** and hydroperoxyl radical **H–O4–O5•** (atom **11** is the transferred H).

2. **O₂ addition to the chain radical**\
   A second O₂ molecule (**O9–O10**) adds to the **C2** radical through **O9**, forming the chain-bound peroxy radical **C2–O9–O10•**. This is the standard propagation step in thermo-oxidative radical aging.

3. **Hydroperoxide formation by chain transfer**\
   The peroxy oxygen **O10** abstracts a hydrogen (**H15**) from an α-ether CH₂ carbon (**C13**) of a neighboring PEO chain. This gives the hydroperoxide **C2–O9–O10–H15** on the original PEO chain and leaves a carbon radical at **C13** on the second chain.

**Confirmed product motif**

The final pool contains, on the original PEO chain, **C2** bearing one hydrogen and bonded to:
- ether oxygen **O3**;
- carbon **C1**, a CH₂;
- hydroperoxide oxygen **O9** of **O9–O10–H15**;
- with the other side of **O3** bonded to carbon **C7**, a CH₂.

`confirm_path` matched the required chain motif at atoms **[1, 2, 3, 7, 9, 10]**, so the hydroperoxide remains on the PEO chain and is on a CH carbon next to an ether oxygen, formed from the original CH₂.

**Operations and scope**

- Steps accepted: **3**
- Chain expansions: **1** (to include the other carbon neighbor of the ether oxygen)
- Supplies added: **2** — one additional O₂ and one neighboring PEO chain
- Withdrawals: **0**
- Rejected step checks: **0**
- Photon steps: **0**; the dark/triplet-O₂ condition was retained

The engine verified bond changes, electron bookkeeping, chain connectivity and the declared endpoint. It did not establish absolute barriers, kinetics, radical-pair spin/cage branching, or whether a different initiation route would be faster; those remain unverified. A hydroperoxyl radical byproduct and a chain radical on the neighboring PEO chain remain in the final pool and would need termination or further propagation in a complete aging network.

<details>
<summary>Starting pool, declared endpoint and event ledger</summary>

### Starting pool

Submitted SMILES · `[*:1]CCO[*:2].O=O`

Mapped structures in the initial material pool

`*[CH2:1][CH2:2][O:3]*`

`[O:4]=[O:5]` · X3Sigma_g-

### Modelling assumptions

Poly(ethylene oxide) is modeled as a regular linear chain of –CH2CH2–O– repeat units.

Air is represented by ground-state triplet O2 and the reaction is carried out in the dark, so no photoexcitation of O2 is included.

Only one O2 molecule is initially supplied; further oxygen can be supplied later as the oxidation proceeds.

### Declared endpoint

- chain · `[O&X2](-[C&X4&H1](-[C&X4&H2])-[O&X2]-[O&H1])-[C&X4&H2]`

### Event ledger

1. **Radical 3-centre relay** · O4–O5 2→1 · Form O4–H11 · C2 implicit H 2→1 · C2 unpaired e⁻ 0→1 · O5 unpaired e⁻ 0→1 · O4–O5 triplet→∅
2. **Homolysis ↔ recombination** · Form C2–O9 · O9–O10 2→1 · C2 unpaired e⁻ 1→0 · O10 unpaired e⁻ 0→1 · O9–O10 triplet→∅
3. **Radical 3-centre relay** · Form O10–H15 · O10 unpaired e⁻ 1→0 · C13 implicit H 2→1 · C13 unpaired e⁻ 0→1

</details>
