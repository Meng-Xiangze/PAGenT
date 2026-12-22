# 88 · Hydroperoxide reduction by dilauryl thiodipropionate

[All cases](../README.md)  ·  [Operation record](record.json)  ·  [← 87](../87/README.md)  ·  [89 →](../89/README.md)

**Answered** · declared target matched · 8 requests

## Original question

A polyethylene chain bears a secondary hydroperoxide group, –CH2–CH(OOH)–CH2–, and dilauryl thiodipropionate is present in unlimited supply, in the dark, without oxygen. Propose a plausible elementary pathway by which the chain hydroperoxide is converted to an alcohol group, –CH2–CH(OH)–CH2–, and dilauryl thiodipropionate is oxidized to the corresponding sulfoxide.

## Retained pathway

![Retained events in sequence](path.svg)

Brackets with ‡ show proposed bond changes. Electronic labels describe the proposed states.

## First answer

A plausible polar oxygen-transfer route was built and verified in two elementary steps, with no photons, oxygen, added molecules, or abstractions.

1. **Attack at the terminal peroxide oxygen.**\
   The thioether sulfur atom **S23** of dilauryl thiodipropionate attacks the terminal hydroperoxide oxygen **O4** while the weak **O3–O4** bond breaks. This forms **S23–O4** and leaves the polymer-bound oxygen **O3** as an alkoxide, giving the contact pair\
   **R–O3⁻ … S23⁺–O4H**.\
   The chain **C2–O3** bond is retained throughout.

2. **Proton transfer and sulfoxide formation.**\
   Within that pair, **O3⁻** abstracts **H41** from **O4**, forming **O3–H41**. This directly gives the secondary alcohol **–CH₂–CH(O3H)–CH₂–** and an **S23⁺–O4⁻** sulfoxide resonance form. Rearranging one oxygen lone pair into the existing **S23–O4** bond changes it from single to double, neutralizing both centers and giving the neutral **S=O** sulfoxide.

**Verified structural outcome:**\
- Original peroxide bond **O3–O4** is cleaved.\
- The polymer retains the secondary carbon framework and now bears **–CH₂–CH(OH)–CH₂–** with the original inner oxygen.\
- The transferred oxygen is bound as **S(=O)** to the thioether sulfur, giving dilauryl thiodipropionate sulfoxide while both dodecyl ester arms remain attached.

The recorded path was confirmed: **2 accepted steps, 0 expansions, 0 supplements, 0 withdrawals, 0 rejected step checks**, and the required cleavage, alcohol motif, and sulfoxide product all matched.

What remains uncertain is energetic: the engine verified connectivity and electron bookkeeping, not the activation barrier or the lifetime of the proposed contact ion pair in the polymer medium. A less polar environment could disfavor the charge-separated first step relative to an alternative route; that alternative was not tested here.

<details>
<summary>Starting pool, declared endpoint and event ledger</summary>

### Starting pool

Submitted SMILES · `[*:1]CC(OO)C[*:2].CCCCCCCCCCCCOC(=O)CCSCCC(=O)OCCCCCCCCCCCC`

Mapped structures in the initial material pool

`*[CH2:1][CH:2]([O:3][O:4][H:41])[CH2:5]*`

`[CH3:6][CH2:7][CH2:8][CH2:9][CH2:10][CH2:11][CH2:12][CH2:13][CH2:14][CH2:15][CH2:16][CH2:17][O:18][C:19](=[O:20])[CH2:21][CH2:22][S:23][CH2:24][CH2:25][C:26](=[O:27])[O:28][CH2:29][CH2:30][CH2:31][CH2:32][CH2:33][CH2:34][CH2:35][CH2:36][CH2:37][CH2:38][CH2:39][CH3:40]`

### Modelling assumptions

The polyethylene chain is represented by the smallest local window containing the secondary hydroperoxide defect, with * sites marking continuation at both ends.

Dilauryl thiodipropionate is represented by one neutral thioether molecule; its unlimited supply permits another molecule to be added later if needed.

The stated dark, oxygen-free conditions exclude photoinitiation and autoxidation; no O2 is included as a reactant.

### Declared endpoint

- cleaved · `[O;H0:1]-[O;H1:2]`
- chain · `[C&H2]-[C&H1](-[C&H2])-[O&H1]`
- free · `CCCCCCCCCCCCOC(=O)CCS(=O)CCC(=O)OCCCCCCCCCCCC`

### Event ledger

1. **Closed-shell 3-centre relay** · Break O3–O4 · Form O4–S23 · O3 charge 0→-1 · S23 charge 0→1
2. **Closed-shell 3-centre relay** · Form O3–H41 · O4–S23 1→2 · Break O4–H41 · O3 charge -1→0 · S23 charge 1→0

</details>
