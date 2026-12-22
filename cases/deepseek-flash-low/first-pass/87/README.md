# 87 · Hydroperoxide reduction by triphenyl phosphite

[All cases](../README.md)  ·  [Operation record](record.json)  ·  [← 86](../86/README.md)  ·  [88 →](../88/README.md)

**Answered** · declared target matched · 7 requests

## Original question

A polyethylene chain bears a secondary hydroperoxide group, –CH2–CH(OOH)–CH2–, and triphenyl phosphite is present in unlimited supply, in the dark, without oxygen. Propose a plausible elementary pathway by which the chain hydroperoxide is converted to an alcohol group, –CH2–CH(OH)–CH2–, and triphenyl phosphite is converted to triphenyl phosphate.

## Retained pathway

![Retained events in sequence](path.svg)

Brackets with ‡ show proposed bond changes. Electronic labels describe the proposed states.

## First answer

**Proposed pathway (confirmed by the engine)**

The starting pool treated the chain as the local window –CH₂–CH(O–OH)–CH₂– (proximal hydroperoxide O = atom 3, terminal O–H oxygen = atom 4, its H = atom 28) plus triphenyl phosphite (P = atom 6). No photons, O₂, or other reagents were supplied.

**Step 1 — Nucleophilic attack of P(III) on the terminal hydroperoxide oxygen (polar 3-centre relay)**
The phosphorus lone pair on atom 6 attacks the terminal oxygen O4, and the O3–O4 bond breaks:
- Formed P6–O4 (new O–P bond), broken O3–O4.
- Charge bookkeeping: O3 becomes the chain alkoxide (−1), P6 becomes a hydroxyphosphonium (+1), while O4 retains H28.

**Step 2 — Proton shift to the chain alkoxide, then P=O formation**
H28 moves from O4 to O3 (polar 3-centre relay, forming O3–H28 and breaking O4–H28), which neutralizes the alkoxide to the secondary alcohol and leaves a P(+)/O(−) zwitterion. The P6–O4 bond order is then increased from 1 to 2, with charges relaxed to zero, giving neutral triphenyl phosphate.

**Net verified atom changes**
- O–O bond of the hydroperoxide is cleaved (engine matched cleaved bond [3,4]).
- The proximal oxygen O3 ends as the chain –CH(OH)– oxygen; the terminal oxygen O4 is transferred to phosphorus as the P=O oxygen.
- The chain motif matches –CH₂–CH(OH)–CH₂– (atoms 1,2,3,5, with H28 on O3), and free triphenyl phosphate O=P(OPh)₃ is produced (atoms 4,6–27).
- Closed-shell, no radicals, no photon steps, no oxygen consumed.

**Operation counts:** 2 accepted elementary steps, 0 chain expansions, 0 supplements, 0 withdrawals, 0 rejected checks; `confirm_path` returned confirmed with both linked steps feeding the products.

**Unresolved / unchecked**
- This is a connectivity-and-electron-bookkeeping verification; the engine did not compute barriers. Whether proton transfer and P=O collapse are truly stepwise or concerted (or water/solvent-relayed in a condensed medium) is not established here.
- A direct four-centre proton transfer plus P=O formation was not tested; the two-step ionic/zwitterionic representation was chosen because it matches standard P(III) → P(V) hydroperoxide reduction in the dark.
- No local DFT or experimental evidence was invoked, so any claim about reaction rate is unqualified.

<details>
<summary>Starting pool, declared endpoint and event ledger</summary>

### Starting pool

Submitted SMILES · `[*:1][CH2:1][CH:2]([O:3][OH:4])[CH2:5][*:2].P(Oc1ccccc1)(Oc1ccccc1)Oc1ccccc1`

Mapped structures in the initial material pool

`*[CH2:1][CH:2]([O:3][O:4][H:28])[CH2:5]*`

`[P:6]([O:7][c:8]1[cH:9][cH:10][cH:11][cH:12][cH:13]1)([O:14][c:15]1[cH:16][cH:17][cH:18][cH:19][cH:20]1)[O:21][c:22]1[cH:23][cH:24][cH:25][cH:26][cH:27]1`

### Modelling assumptions

The polyethylene chain is represented by a minimal local window -CH2-CH(OOH)-CH2- with * as continuations of the same linear chain.

Triphenyl phosphite is supplied in unlimited amount as stated; no oxygen is present and the reaction is kept in the dark.

The terminal hydroperoxide oxygen is the O-H oxygen and the proximal oxygen is bonded to the secondary carbon.

### Declared endpoint

- cleaved · `[O:1]-[O:2]`
- chain · `[C&H1](-[O&H1])(-[C&H2])-[C&H2]`
- free · `O=P(Oc1ccccc1)(Oc1ccccc1)Oc1ccccc1`

### Event ledger

1. **Closed-shell 3-centre relay** · Break O3–O4 · Form O4–P6 · O3 charge 0→-1 · P6 charge 0→1
2. **Closed-shell 3-centre relay** · Form O3–H28 · O4–P6 1→2 · Break O4–H28 · O3 charge -1→0 · P6 charge 1→0

</details>
