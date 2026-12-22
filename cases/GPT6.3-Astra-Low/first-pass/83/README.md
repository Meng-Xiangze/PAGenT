# 83 · Superoxide protonation by PLA

[All cases](../README.md)  ·  [Operation record](record.json)  ·  [← 82](../82/README.md)  ·  [84 →](../84/README.md)

**Answered** · declared target matched · 5 requests

## Original question

Consider a polylactic acid (PLA) chain with a carboxylic acid chain end (–COOH), in contact with superoxide anion (O₂•⁻). Superoxide anion is in unlimited supply. Propose a plausible elementary pathway that forms the hydroperoxyl radical (HOO•). The hydroperoxyl radical must be present at the end.

## Retained pathway

![Retained events in sequence](path.svg)

Brackets with ‡ show proposed bond changes. Electronic labels describe the proposed states.

## First answer

## Proposed pathway: Proton transfer from PLA to superoxide

The hydroperoxyl radical (HOO•) can be formed in **one elementary step** through an acid–base reaction between the terminal carboxylic acid group of PLA and the superoxide radical anion.

### Step 1 — Protonation of superoxide

$$
\boxed{
\mathrm{PLA{-}COOH + O_2^{\bullet-}
\longrightarrow
PLA{-}COO^- + HOO^\bullet}
}
$$

More explicitly, showing the terminal PLA repeat unit:

$$
\begin{aligned}
&\mathrm{{-}O{-}CH(CH_3){-}C(=O){-}OH}
+\mathrm{{^-}O{-}O^\bullet}\\
&\quad\longrightarrow
\mathrm{{-}O{-}CH(CH_3){-}C(=O){-}O^-}
+\mathrm{H{-}O{-}O^\bullet}
\end{aligned}
$$

### Elementary mechanism

- The negatively charged oxygen of superoxide acts as a **proton acceptor**.
- A lone pair on this oxygen forms a bond with the acidic hydrogen of the terminal –COOH group.
- Simultaneously, the electrons from the original carboxylic O–H bond remain on the carboxylic oxygen, generating a resonance-stabilized carboxylate anion.
- The unpaired electron remains on the oxygen-containing radical, yielding **HOO•**.

### Verified bond and charge changes

| Change | Description |
|---|---|
| Bond broken | O6–H9 (carboxylic acid) |
| Bond formed | O7–H9 (hydroperoxyl radical) |
| Formal charge on O6 | 0 → −1 |
| Formal charge on O7 | −1 → 0 |
| Unpaired electron on O8 | Retained |
| PLA backbone | Remains intact |

### Chemical plausibility

This pathway is plausible because superoxide is the conjugate base of the hydroperoxyl radical, whose aqueous $`pK_a`$ is approximately 4.8. A terminal carboxylic acid group can therefore serve as a proton donor. The actual equilibrium will depend on the local polymer environment, solvation and ion pairing.

This is a **proton-transfer reaction, not a hydrogen-atom abstraction or electron-transfer reaction**.

### Final products

- **PLA–COO⁻:** carboxylate-terminated PLA.
- **HOO•:** free hydroperoxyl radical.

**Pathway verification: Successful.** One elementary step was accepted, with atom balance, charge balance and radical bookkeeping preserved. The formation and final presence of HOO• were both confirmed. No additional reaction is performed that would consume it. This verification establishes structural consistency, not a kinetic barrier or radical lifetime.

<details>
<summary>Starting pool, declared endpoint and event ledger</summary>

### Starting pool

Submitted SMILES · `*OC(C)C(=O)O.[O-][O]`

Mapped structures in the initial material pool

`*[O:1][CH:2]([CH3:3])[C:4](=[O:5])[O:6][H:9]`

`[O-:7][O:8]`

### Modelling assumptions

PLA stereochemistry is unspecified.

One superoxide is shown from the unlimited supply.

### Declared endpoint

- free · `O[O]`
- present · `O[O]`

### Event ledger

1. **Closed-shell 3-centre relay** · Break O6–H9 · Form O7–H9 · O6 charge 0→-1 · O7 charge -1→0

</details>
