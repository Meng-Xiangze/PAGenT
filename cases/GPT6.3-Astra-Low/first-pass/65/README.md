# 65 · Benzylic photooxidation of PS

[All cases](../README.md)  ·  [Operation record](record.json)  ·  [← 64](../64/README.md)  ·  [66 →](../66/README.md)

**Answered** · declared target matched · 14 requests

## Original question

Polystyrene is exposed to sunlight in air. Propose a plausible elementary pathway that forms a hydroperoxide group (C–OOH) on a backbone benzylic carbon, the carbon that carries the phenyl ring. The hydroperoxide must still be on the polystyrene chain at the end.

## Retained pathway

![Retained events in sequence](path.svg)

Brackets with ‡ show proposed bond changes. Electronic labels describe the proposed states.

## First answer

A possible pathway is **photoinduced oxidation of the benzylic C–H bond**, followed by radical recombination to form a chain-bound hydroperoxide.

Let Ph denote the phenyl group ($`\mathrm{C_6H_5}`$). The desired overall transformation is:

$$
\boxed{
\mathrm{-CH_2-CH(Ph)-CH_2-}
\xrightarrow[\mathrm{O_2}]{h\nu}
\mathrm{-CH_2-C(Ph)(OOH)-CH_2-}
}
$$

### Proposed elementary mechanism

**Step 1 — Photoexcitation**

An oxygen molecule in close contact with a polystyrene phenyl ring forms a weak donor–acceptor complex. Absorption of a UV photon from sunlight excites this complex.

$$
\mathrm{[PS-H\cdots O_2]}
\xrightarrow{h\nu}
\mathrm{[PS-H\cdots O_2]^*}
$$

Here, PS–H denotes the polymer with its benzylic hydrogen.

**Step 2 — Photoinduced electron transfer**

The excited complex undergoes electron transfer from the aromatic group to oxygen, generating a radical-ion pair.

$$
\mathrm{[PS-H\cdots O_2]^*}
\longrightarrow
\mathrm{(PS-H)^{\bullet+}+O_2^{\bullet-}}
$$

The two species can remain close together within the polymer matrix.

**Step 3 — Benzylic proton transfer**

Superoxide accepts the benzylic proton from the polymer radical cation, producing a resonance-stabilized benzylic polymer radical and a hydroperoxyl radical.

$$
\mathrm{(PS-H)^{\bullet+}+O_2^{\bullet-}}
\longrightarrow
\mathrm{PS^\bullet+HO_2^\bullet}
$$

The polymer radical has the structure:

$$
\mathrm{-CH_2-C^\bullet(Ph)-CH_2-}
$$

The benzylic position is favorable because the adjacent phenyl ring stabilizes the carbon-centered radical through resonance.

**Step 4 — Radical recombination**

If the radical pair attains the appropriate singlet spin coupling, the benzylic radical and hydroperoxyl radical recombine through formation of a C–O bond.

$$
\mathrm{-CH_2-C^\bullet(Ph)-CH_2-}
+
\mathrm{{}^\bullet O-O-H}
\longrightarrow
\mathrm{-CH_2-C(Ph)(OOH)-CH_2-}
$$

### Final product

```text
             Ph
              |
    — CH₂ — C — CH₂ —
              |
              O
              |
              O
              |
              H
```

The product is a **tertiary benzylic hydroperoxide attached to the polystyrene backbone**.

### Verification and limitations

The four-step pathway was structurally verified:

- The hydroperoxide is attached to the backbone carbon carrying the phenyl ring.
- Both oxygen atoms originate from molecular oxygen.
- The hydroperoxide hydrogen originates from the original benzylic C–H bond.
- Both backbone C–C bonds remain intact.
- Atom balance, charge balance and electron bookkeeping are satisfied.

**Photochemical caveat:** This is a proposed pathway, not an established dominant mechanism under sunlight. Its initiation assumes that the phenyl–oxygen charge-transfer complex absorbs accessible solar UV radiation. That spectral accessibility, competition with back electron transfer, and the spin conversion required for radical recombination remain unverified. The structural result is confirmed, but the kinetics and photochemical efficiency are not.

<details>
<summary>Starting pool, declared endpoint and event ledger</summary>

### Starting pool

Submitted SMILES · `*CC(c1ccccc1)*.O=O`

Mapped structures in the initial material pool

`*[CH2:1][CH:2](*)[c:3]1[cH:4][cH:5][cH:6][cH:7][cH:8]1`

`[O:9]=[O:10]` · X3Sigma_g-

### Modelling assumptions

Tacticity is unspecified.

### Declared endpoint

- chain · `[CH2]-[CH0](-c1ccccc1)(-[O;H0;+0]-[O;H1;+0])-[CH2]`

### Event ledger

1. **hν · Absorption · CT** · ground → * · 3, 9
2. **Single-electron transfer** · Excitation from step 1 · C3–C4 2→1 · O9–O10 2→1 · C3 unpaired e⁻ 0→1 · C4 charge 0→1 · O9 charge 0→-1 · O10 unpaired e⁻ 0→1 · O9–O10 triplet→∅
3. **Closed-shell 3-centre relay** · C3–C4 1→2 · Form O9–H19 · C2 implicit H 1→0 · C2 unpaired e⁻ 0→1 · C3 unpaired e⁻ 1→0 · C4 charge 1→0 · O9 charge -1→0
4. **Homolysis ↔ recombination** · Form C2–O10 · C2 unpaired e⁻ 1→0 · O10 unpaired e⁻ 1→0

</details>
