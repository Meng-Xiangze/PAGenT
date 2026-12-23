# 93 · Polyethylene crosslinking and hydrogen evolution

[All cases](../README.md)  ·  [Operation record](record.json)  ·  [← 92](../92/README.md)  ·  [94 →](../94/README.md)

**Answered** · declared target matched · 11 requests

## Original question

Polyethylene is exposed to gamma irradiation under nitrogen in the absence of oxygen. Propose a plausible reaction pathway accounting for both hydrogen gas evolution and a covalent crosslink between two different polymer chains.

## Retained pathway

![Retained events in sequence](path.svg)

Brackets with ‡ show proposed bond changes. Electronic labels describe the proposed states.

## First answer

A plausible mechanism is **radiation-induced free-radical crosslinking of polyethylene**, accompanied by hydrogen gas evolution through hydrogen abstraction.

Consider two neighboring polyethylene chains, A and B.

### 1. Radiation-induced excitation

Gamma irradiation deposits energy in the polymer, primarily through secondary electrons, producing electronically excited sites.

$$
\mathrm{-CH_2-CH_2-CH_2-}
\xrightarrow{\gamma}
\mathrm{[-CH_2-CH_2-CH_2-]^*}
$$

### 2. Homolytic cleavage of a C–H bond

The excited polymer undergoes C–H bond homolysis, generating a carbon-centered macroradical on chain A and a hydrogen atom radical.

$$
\mathrm{[-CH_2-CH_2-CH_2-]^*}
\rightarrow
\mathrm{-CH_2-\dot{C}H-CH_2-}
+\mathrm{H^\bullet}
$$

### 3. Hydrogen abstraction and hydrogen gas evolution

The hydrogen atom abstracts a hydrogen from a neighboring polymer chain B, forming molecular hydrogen and a second macroradical.

$$
\mathrm{H^\bullet + {-}CH_2-CH_2-CH_2{-}}
\rightarrow
\mathrm{H_2\uparrow + {-}CH_2-\dot{C}H-CH_2{-}}
$$

This step accounts for **hydrogen gas evolution**.

### 4. Interchain radical recombination

The two carbon-centered macroradicals recombine, forming a new covalent C–C bond between the two polymer chains.

```text
Chain A:  —CH₂—CH•—CH₂—
                   +
Chain B:  —CH₂—CH•—CH₂—

                  ↓

Chain A:  —CH₂—CH—CH₂—
                |
Chain B:  —CH₂—CH—CH₂—
```

The vertical C–C bond represents the **covalent interchain crosslink**.

### Overall reaction

```text
  —CH₂—CH₂—CH₂—                —CH₂—CH—CH₂—
                      γ              |
                    ─────→                    + H₂↑
                      N₂             |
  —CH₂—CH₂—CH₂—                —CH₂—CH—CH₂—
```

### Role of the nitrogen atmosphere

- Nitrogen acts as an inert atmosphere.
- The absence of oxygen prevents competitive trapping of carbon-centered radicals as peroxyl radicals.
- Consequently, radical–radical recombination can produce crosslinks without requiring oxidative intermediates.

**Net result:** Two C–H bonds are broken, one H–H bond is formed, and one interchain C–C bond is formed.

The four-step pathway has been structurally verified for atom balance, hydrogen formation, and covalent crosslinking between distinct chains. It represents a plausible mechanism rather than an experimentally established branching ratio; actual crosslinking efficiency depends on radical proximity, spin compatibility, polymer morphology, and competing reactions.

<details>
<summary>Starting pool, declared endpoint and event ledger</summary>

### Starting pool

Submitted SMILES · `*C*.*C*.N#N`

Mapped structures in the initial material pool

`*[CH2:1]*`

`*[CH2:2]*`

`[N:3]#[N:4]`

### Modelling assumptions

Nitrogen is an inert atmosphere.

Two distinct chains are represented by their shortest methylene periods.

The crosslink is modeled as a direct carbon-carbon bond between backbone methines.

### Declared endpoint

- free · `[H][H]`
- chain · `[CH;X4]-[CH;X4]`

### Event ledger

1. **Radiation excitation · σ→σ*** · ground → S* · 1, H@1
2. **Homolysis ↔ recombination** · Excitation from step 1 · C1 implicit H 2→1 · C1 unpaired e⁻ 0→1 · H5 unpaired e⁻ 0→1
3. **Radical 3-centre relay** · Form H5–H6 · C2 implicit H 2→1 · C2 unpaired e⁻ 0→1 · H5 unpaired e⁻ 1→0
4. **Homolysis ↔ recombination** · Form C1–C2 · C1 unpaired e⁻ 1→0 · C2 unpaired e⁻ 1→0

</details>
