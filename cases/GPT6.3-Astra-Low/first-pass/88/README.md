# 88 · Hydroperoxide reduction by dilauryl thiodipropionate

[All cases](../README.md)  ·  [Operation record](record.json)  ·  [← 87](../87/README.md)  ·  [89 →](../89/README.md)

**Answered** · declared target matched · 7 requests

## Original question

A polyethylene chain bears a secondary hydroperoxide group, –CH2–CH(OOH)–CH2–, and dilauryl thiodipropionate is present in unlimited supply, in the dark, without oxygen. Propose a plausible elementary pathway by which the chain hydroperoxide is converted to an alcohol group, –CH2–CH(OH)–CH2–, and dilauryl thiodipropionate is oxidized to the corresponding sulfoxide.

## Retained pathway

![Retained events in sequence](path.svg)

Brackets with ‡ show proposed bond changes. Electronic labels describe the proposed states.

## First answer

A plausible pathway is **non-radical hydroperoxide reduction by the thioether sulfur of dilauryl thiodipropionate (DLTDP)** through oxygen-atom transfer followed by proton transfer. This is characteristic of the action of sulfur-containing secondary antioxidants in polyethylene.

## 1. Overall reaction

Represent DLTDP as $`\mathrm{R-S-R}`$, where

$$
\mathrm{R=CH_2CH_2C(=O)OC_{12}H_{25}}
$$

The overall reaction is:

$$
\boxed{
\begin{aligned}
&\mathrm{-CH_2-CH(OOH)-CH_2-}+\mathrm{R-S-R}\\
&\qquad\longrightarrow
\mathrm{-CH_2-CH(OH)-CH_2-}+\mathrm{R-S(=O)-R}
\end{aligned}
}
$$

The hydroperoxide is reduced to a secondary alcohol, while the thioether is oxidized to a sulfoxide.

## 2. Proposed elementary mechanism

Let $`\mathrm{P-O_\alpha-O_\beta-H}`$ represent the polymer hydroperoxide, where:

- $`O_\alpha`$ is directly bonded to the polyethylene backbone.
- $`O_\beta`$ is the terminal, hydrogen-bearing oxygen.

### Step 1 — Nucleophilic attack and heterolytic O–O cleavage

The sulfur lone pair attacks the terminal hydroperoxide oxygen $`O_\beta`$, while the peroxide O–O bond breaks heterolytically.

$$
\mathrm{
P-O_\alpha-O_\beta-H + R_2S
\longrightarrow
P-O_\alpha^- + [R_2S^+-O_\beta-H]
}
$$

**Electron movement:**

- A sulfur lone pair forms the S–$`O_\beta`$ bond.
- The O–O bonding electron pair moves onto $`O_\alpha`$.

This produces a polymer alkoxide and a protonated sulfoxide as a contact ion pair.

### Step 2 — Proton transfer and sulfoxide formation

The polymer alkoxide abstracts the proton from the protonated sulfoxide.

$$
\mathrm{
P-O_\alpha^- + [R_2S^+-O_\beta-H]
\longrightarrow
P-O_\alpha-H + R_2S(=O_\beta)
}
$$

The products are the desired polymer alcohol and DLTDP sulfoxide. The sulfoxide can equivalently be represented by its charge-separated Lewis structure, $`\mathrm{R_2S^+-O^-}`$.

Because polyethylene is a low-polarity medium, freely separated ions would be unfavorable. The two steps may therefore be closely coupled, potentially approaching an asynchronous concerted oxygen- and proton-transfer process rather than involving a long-lived ionic intermediate.

## 3. Atom tracking

The two-step pathway has been structurally verified with the following atom assignments:

| Atom | Initial environment | Final environment |
|---|---|---|
| O3 ($`O_\alpha`$) | Backbone-bound peroxide oxygen | Polymer alcohol oxygen |
| O4 ($`O_\beta`$) | Terminal hydroperoxide oxygen | Sulfoxide oxygen |
| H41 | Hydroperoxide hydrogen | Polymer alcohol hydrogen |
| S23 | Thioether sulfur | Sulfoxide sulfur |

The polyethylene C–C backbone and both ester groups of DLTDP remain intact.

## 4. Why this pathway is consistent with the conditions

- **No light is required:** both proposed steps are ground-state, closed-shell transformations.
- **No molecular oxygen is required:** the oxygen incorporated into the sulfoxide originates from the polymer hydroperoxide itself.
- **No free radicals are generated:** heterolytic peroxide cleavage avoids producing alkoxyl and hydroxyl radicals.
- **Stoichiometry:** one molecule of DLTDP is consumed per hydroperoxide group reduced to an alcohol.

This explains the **secondary antioxidant function of DLTDP**: it converts potentially radical-generating polymer hydroperoxides into less reactive alcohols without inducing backbone scission.

**Verification:** Both elementary steps passed atom, charge, electron-bookkeeping and product-structure checks. The existence of a discrete contact-ion-pair intermediate and the associated activation barriers remain unverified.

<details>
<summary>Starting pool, declared endpoint and event ledger</summary>

### Starting pool

Submitted SMILES · `*CC(OO)C*.CCCCCCCCCCCCOC(=O)CCSCCC(=O)OCCCCCCCCCCCC`

Mapped structures in the initial material pool

`*[CH2:1][CH:2]([O:3][O:4][H:41])[CH2:5]*`

`[CH3:6][CH2:7][CH2:8][CH2:9][CH2:10][CH2:11][CH2:12][CH2:13][CH2:14][CH2:15][CH2:16][CH2:17][O:18][C:19](=[O:20])[CH2:21][CH2:22][S:23][CH2:24][CH2:25][C:26](=[O:27])[O:28][CH2:29][CH2:30][CH2:31][CH2:32][CH2:33][CH2:34][CH2:35][CH2:36][CH2:37][CH2:38][CH2:39][CH3:40]`

### Modelling assumptions

Lauryl denotes linear n-dodecyl; one molecule represents the unlimited supply.

### Declared endpoint

- chain · `[CH2][CH]([OH])[CH2]`
- free · `CCCCCCCCCCCCOC(=O)CCS(=O)CCC(=O)OCCCCCCCCCCCC`
- cleaved · `[CH][O:1][OH:2]`

### Event ledger

1. **Closed-shell 3-centre relay** · Break O3–O4 · Form O4–S23 · O3 charge 0→-1 · S23 charge 0→1
2. **Closed-shell 3-centre relay** · Form O3–H41 · O4–S23 1→2 · Break O4–H41 · O3 charge -1→0 · S23 charge 1→0

</details>
