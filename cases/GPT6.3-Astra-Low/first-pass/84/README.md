# 84 · PET ester cleavage by superoxide

[All cases](../README.md)  ·  [Operation record](record.json)  ·  [← 83](../83/README.md)  ·  [85 →](../85/README.md)

**Answered** · declared target matched · 5 requests

## Original question

Poly(ethylene terephthalate) (PET), repeating unit –O–CH2CH2–O–C(=O)–C6H4–C(=O)–, is exposed to superoxide anion (O₂•⁻) in the dark. Superoxide anion is in unlimited supply. Propose a plausible elementary pathway that cleaves a backbone ester linkage and leaves a carboxylate chain end (–C(=O)O⁻). The carboxylate chain end must still be on a PET fragment at the end.

## Retained pathway

![Retained events in sequence](path.svg)

Brackets with ‡ show proposed bond changes. Electronic labels describe the proposed states.

## First answer

## Proposed mechanism: Superoxide-induced nucleophilic chain scission

A plausible elementary pathway is **direct nucleophilic substitution (Sₙ2-type cleavage)** by superoxide at the primary methylene carbon adjacent to the ester oxygen of PET.

This pathway involves **alkyl–oxygen cleavage** of the ester rather than acyl–oxygen cleavage.

### 1. Elementary reaction

Let $`P_L`$ and $`P_R`$ represent the remaining PET chains on either side of the reacting segment.

$$
\begin{aligned}
&\mathrm{P_L{-}O{-}CH_2{-}CH_2{-}O{-}C(=O){-}C_6H_4{-}C(=O){-}P_R}\\
&\qquad+\mathrm{O_2^{\bullet-}}\\[4pt]
&\xrightarrow{\text{dark}}\\[4pt]
&\mathrm{P_L{-}O{-}CH_2{-}CH_2{-}O{-}O^{\bullet}}\\
&\qquad+\mathrm{{}^{-}O{-}C(=O){-}C_6H_4{-}C(=O){-}P_R}
\end{aligned}
$$

### 2. Electron movement

The reaction proceeds through a single concerted substitution:

- The negatively charged oxygen of superoxide attacks the primary methylene carbon of the PET ethylene glycol segment.
- Simultaneously, the alkyl C–O ester bond breaks heterolytically.
- The bonding electron pair moves onto the departing ester oxygen, generating a resonance-stabilized carboxylate.
- The unpaired electron remains on the terminal oxygen of the newly formed peroxyl group.

The verified atom-level changes are:

| Change | Atom numbers | Result |
|---|---|---|
| Bond cleavage | C3–O4 | PET backbone scission |
| Bond formation | C3–O15 | Peroxyl chain-end formation |
| Formal charge change | O4: 0 → −1 | Carboxylate formation |
| Formal charge change | O15: −1 → 0 | Neutralization of attacking oxygen |
| Radical retention | O16 | Terminal peroxyl radical |

### 3. Resulting chain ends

**Fragment A — Peroxyl radical chain end**

$$
\boxed{\mathrm{P_L{-}O{-}CH_2{-}CH_2{-}OO^{\bullet}}}
$$

**Fragment B — Carboxylate chain end (requested product)**

$$
\boxed{\mathrm{P_R{-}C(=O){-}C_6H_4{-}C(=O)O^-}}
$$

The carboxylate remains covalently attached to the terephthalate-containing PET fragment. It is not released as a free small molecule.

### 4. Chemical plausibility

This pathway is chemically reasonable as a candidate because:

- Superoxide can exhibit nucleophilic character in addition to its radical character.
- The attacked carbon is a primary methylene carbon, which is comparatively accessible to backside substitution.
- The departing carboxylate is resonance-stabilized.
- No photochemical excitation, proton donor, water, or additional oxidant is required.

The actual kinetic accessibility will depend on superoxide solvation, counterion association, polymer crystallinity, and accessibility of the ester linkage. The activation barrier has not been established.

### 5. Pathway verification

| Requirement | Status |
|---|---|
| Backbone ester linkage cleaved | ✅ Verified |
| Carboxylate chain end formed | ✅ Verified |
| Carboxylate retained on a PET fragment | ✅ Verified |
| Atom conservation | ✅ Verified |
| Charge conservation | ✅ Verified |
| Unpaired-electron conservation | ✅ Verified |
| Dark conditions maintained | ✅ Verified |
| Elementary steps | 1 |
| Superoxide molecules consumed | 1 |
| Photons consumed | 0 |

**Conclusion:** A single superoxide-mediated Sₙ2-type alkyl–oxygen cleavage provides a structurally and electronically balanced pathway to the requested PET carboxylate chain end, with a peroxyl radical on the complementary PET fragment. The pathway is structurally verified, although its kinetic feasibility and dominance over competing reactions remain to be established.

<details>
<summary>Starting pool, declared endpoint and event ledger</summary>

### Starting pool

Submitted SMILES · `*OCCOC(=O)c1ccc(C(=O)*)cc1.[O-][O]`

Mapped structures in the initial material pool

`*[O:1][CH2:2][CH2:3][O:4][C:5](=[O:6])[c:7]1[cH:8][cH:9][c:10]([C:11](*)=[O:12])[cH:13][cH:14]1`

`[O-:15][O:16]`

### Modelling assumptions

No additional reagents are assumed.

### Declared endpoint

- cleaved · `[C:1](=O)-[O:2]-[CH2:3]`
- chain · `c-C(=O)[O-]`

### Event ledger

1. **Closed-shell 3-centre relay** · Break C3–O4 · Form C3–O15 · O4 charge 0→-1 · O15 charge -1→0

</details>
