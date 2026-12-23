# 89 · Photoexcitation and recovery of 2-hydroxybenzophenone

[All cases](../README.md)  ·  [Operation record](record.json)  ·  [← 88](../88/README.md)  ·  [90 →](../90/README.md)

**Answered** · declared target matched · 7 requests

## Original question

Polyethylene is present with 2-hydroxybenzophenone in unlimited supply, under UV light, under nitrogen, without oxygen. Propose a plausible elementary pathway in which 2-hydroxybenzophenone absorbs one photon and returns to the ground state, with no chemical change to the molecule itself and no chemical change to the polyethylene chain.

## Retained pathway

![Retained events in sequence](path.svg)

Brackets with ‡ show proposed bond changes. Electronic labels describe the proposed states.

## First answer

A plausible pathway is **UV absorption followed by nonradiative relaxation**, in which 2-hydroxybenzophenone acts as a UV stabilizer for polyethylene.

Let $`A`$ represent 2-hydroxybenzophenone, $`\mathrm{o\!-\!HO{-}C_6H_4{-}C(=O){-}C_6H_5}`$.

### Step 1 — UV photon absorption

$$
\mathrm{A}(S_0)+h\nu
\xrightarrow{\pi\rightarrow\pi^*}
\mathrm{A}^{*}(S_n)
$$

- 2-Hydroxybenzophenone absorbs one UV photon.
- An electron is promoted to an antibonding orbital of the conjugated chromophore, producing an excited singlet state.
- No covalent σ bonds are broken, and polyethylene remains unchanged.

### Step 2 — Nonradiative relaxation

$$
\mathrm{A}^{*}(S_n)
\xrightarrow{\text{internal conversion}}
\mathrm{A}(S_0)+\text{heat}
$$

- The excited molecule returns to its electronic ground state.
- The absorbed energy is converted into vibrational energy and subsequently dissipated as heat into the surrounding polymer matrix.
- The original electronic structure and chemical identity of the absorber are restored.

The ortho-hydroxyl group allows intramolecular hydrogen bonding with the carbonyl oxygen, which can facilitate efficient nonradiative energy dissipation. The two-step model represents this relaxation without explicitly resolving any transient excited-state proton motion.

### Overall process

$$
\boxed{
\mathrm{PE}+A+h\nu
\longrightarrow
\mathrm{PE}+A+\text{heat}
}
$$

### Verified pathway outcome

| Requirement | Result |
|---|---|
| UV photons absorbed | Exactly 1 |
| Elementary events | 2 |
| 2-Hydroxybenzophenone regenerated | Yes |
| Ground electronic state restored | Yes |
| Polyethylene chain unchanged | Yes |
| Oxygen required | No |
| Nitrogen consumed | No |
| Residual radicals or chemical byproducts | None |

The structural and electronic bookkeeping of this pathway has been confirmed. The precise excitation wavelength and microscopic excited-state relaxation dynamics have not been independently established.

**This is a photophysical stabilization cycle rather than a chemical degradation reaction.** The UV absorber intercepts radiation and dissipates its energy without being consumed or chemically modifying the polyethylene.

<details>
<summary>Starting pool, declared endpoint and event ledger</summary>

### Starting pool

Submitted SMILES · `*CC*.Oc1ccccc1C(=O)c1ccccc1.N#N`

Mapped structures in the initial material pool

`*[CH2:1][CH2:2]*`

`[O:3]([c:4]1[cH:5][cH:6][cH:7][cH:8][c:9]1[C:10](=[O:11])[c:12]1[cH:13][cH:14][cH:15][cH:16][cH:17]1)[H:20]`

`[N:18]#[N:19]`

### Modelling assumptions

One absorber represents the unlimited supply.

Nitrogen is inert.

### Declared endpoint

- same · `True`

### Event ledger

1. **hν · Absorption · π→π*** · ground → S* · 10, 11
2. **Relaxation · π→π*** · S* → ground · 10, 11

</details>
