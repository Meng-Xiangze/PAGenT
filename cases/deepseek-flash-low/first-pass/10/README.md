# 10 · Lactide release from hydroxyl-terminated PLA

[All cases](../README.md)  ·  [Operation record](record.json)  ·  [← 09](../09/README.md)  ·  [11 →](../11/README.md)

**Answered** · declared target matched · 7 requests

## Original question

A hydroxyl-terminated polylactic acid chain undergoes thermal depolymerization without added reagents. Propose a plausible reaction pathway that releases lactide.

## Retained pathway

![Retained events in sequence](path.svg)

Brackets with ‡ show proposed bond changes. Electronic labels describe the proposed states.

## First answer

**Proposed pathway: hydroxyl-end backbiting (intramolecular transesterification)**

The verified path uses the terminal OH of the PLA chain as the nucleophile and proton donor, so no added reagent is required.

**Step 1 — Ring closure with acyl–O cleavage (accepted step 1)**
- The terminal hydroxyl oxygen **O1** attacks the second ester carbonyl carbon **C9**.
- A new **O1–C9** bond forms and the **C9–O11** ester bond breaks.
- This closes the six-membered lactide ring **O1–C2–C4(=O5)–O6–C7–C9(=O10)** and releases the remainder of the chain as an alkoxide at **O11**.
- Electron bookkeeping: O1 goes 0 → +1 (oxonium) and O11 goes 0 → −1 (alkoxide); molecule count 1 → 2. No radicals are involved.

**Step 2 — Proton transfer (accepted step 2)**
- The proton **H21** originally on O1 moves to the departing alkoxide **O11** (O1–H21 breaks, O11–H21 forms).
- This neutralizes both formal charges: O1 +1 → 0 and O11 −1 → 0.

**Final state**
- **mol_4** (atoms 1–10) is neutral lactide, `CC1OC(=O)C(C)OC1=O`, matching the required free product.
- **mol_5** is the shortened neutral PLA remnant, `HO11–C12(CH3)–C14(=O15)–O16–C17(CH3)–C19(=O20)–*`, still hydroxyl-terminated at O11 and retaining the open continuation at C19 (site s1); i.e., the chain has lost two lactic-acid units as one lactide.

**Endpoint verification**
`confirm_path` confirmed the path (path_id 4844678e5721): the target cleavage **[C:9]\(=[O:10])–[O:11]** is broken in step 1, and the free lactide species is present once after the path. Operations: **2 accepted steps, 0 expansions, 0 supplements, 0 withdrawals, 0 rejected checks**. The proton-transfer step is linked to the lactide product path because it neutralizes the same atoms (O1/O11) created in the ring-closure step.

**Qualifications**
- The engine verified connectivity, electron bookkeeping and the stated endpoint; it did not compute a barrier. Whether the acyl substitution is concerted or passes through a discrete tetrahedral intermediate is a mechanistic detail not resolved here; the verified step represents the net 3-centre attack/cleavage, followed by a separate proton transfer.
- Geometry sampling before step 1 gave a large O1···C9 separation (minimum ≈ 4.6 Å in the sampled conformers), so folding of the chain end to the backbiting position is an unverified conformational prerequisite, not an established barrier.
- Chain stereochemistry was unspecified, so the lactide is shown without stereochemical labels; the real product (L,L-, D,D- or meso-lactide) depends on the chain's tacticity.
- The open site at C19 stands for the rest of the polymer; the model shows one backbiting event releasing one lactide unit, which repeated along the chain is the propagation step of thermal depolymerization.

<details>
<summary>Starting pool, declared endpoint and event ledger</summary>

### Starting pool

Submitted SMILES · `[OH:1][CH:2]([CH3:3])[C:4](=[O:5])[O:6][CH:7]([CH3:8])[C:9](=[O:10])[O:11][CH:12]([CH3:13])[C:14](=[O:15])[O:16][CH:17]([CH3:18])[C:19](=[O:20])*`

Mapped structures in the initial material pool

`*[C:19]([CH:17]([O:16][C:14]([CH:12]([O:11][C:9]([CH:7]([O:6][C:4]([CH:2]([O:1][H:21])[CH3:3])=[O:5])[CH3:8])=[O:10])[CH3:13])=[O:15])[CH3:18])=[O:20]`

### Modelling assumptions

Thermal depolymerization is taken as heating the neat hydroxyl-terminated PLA chain without added catalyst, solvent, water, or oxygen reagent.

The chain stereochemistry is not specified, so the PLA repeat and lactide product are represented without stereochemical labels.

A four-residue window with a real terminal hydroxyl group and an open continuation at the carbonyl end is sufficient to show the backbiting pathway.

The proposed pathway is intramolecular backbiting by the terminal hydroxyl group onto the second ester carbonyl, followed by proton transfer to the departing alkoxide chain end.

### Declared endpoint

- cleaved · `[C:9](=[O:10])-[O:11]`
- free · `CC1OC(=O)C(C)OC1=O`

### Event ledger

1. **Closed-shell 3-centre relay** · Form O1–C9 · Break C9–O11 · O1 charge 0→1 · O11 charge 0→-1
2. **Closed-shell 3-centre relay** · Break O1–H21 · Form O11–H21 · O1 charge 1→0 · O11 charge -1→0

</details>
