# 60 · Photolysis of a PE ketone to acyl and alkyl radicals

[All cases](../README.md)  ·  [Operation record](record.json)  ·  [← 59](../59/README.md)  ·  [61 →](../61/README.md)

**Answered** · declared target matched · 9 requests

## Original question

Consider a polyethylene chain containing one ketone group, –CH2–C(=O)–CH2–, in its backbone, exposed to sunlight. Propose a plausible elementary pathway that cleaves the chain at that ketone, leaving a chain-end acyl radical on one fragment and an alkyl radical end on the other.

## Retained pathway

![Retained events in sequence](path.svg)

Brackets with ‡ show proposed bond changes. Electronic labels describe the proposed states.

## First answer

The plausible mechanism is **Norrish Type I photochemical cleavage (α-cleavage)** of the backbone ketone.

### Step 1: Photoexcitation

The ketone absorbs a UV photon from sunlight, promoting a nonbonding electron on the carbonyl oxygen into the antibonding π* orbital.

$$
\mathrm{-CH_2-C(=O)-CH_2-}
\xrightarrow{h\nu}
{}^{1}\mathrm{[-CH_2-C(=O)-CH_2-]^*}
$$

This produces an excited singlet state ($`n\rightarrow\pi^*`$).

### Step 2: Intersystem crossing

The excited singlet undergoes intersystem crossing (ISC) to form an excited triplet ketone.

$$
{}^{1}\mathrm{[-CH_2-C(=O)-CH_2-]^*}
\xrightarrow{\mathrm{ISC}}
{}^{3}\mathrm{[-CH_2-C(=O)-CH_2-]^*}
$$

### Step 3: α-Cleavage and chain scission

The excited ketone undergoes homolytic cleavage of a C–C bond adjacent to the carbonyl group, restoring the carbonyl π bond and generating two radical-ended polymer fragments.

$$
{}^{3}\mathrm{[-CH_2-C(=O)-CH_2-]^*}
\xrightarrow{\alpha\text{-cleavage}}
\underbrace{\mathrm{-CH_2^{\bullet}}}_{\text{Alkyl radical}}
+
\underbrace{\mathrm{{}^{\bullet}C(=O)-CH_2-}}_{\text{Acyl radical}}
$$

### Overall reaction

$$
\boxed{
\mathrm{-CH_2-C(=O)-CH_2-}
\xrightarrow{h\nu}
\mathrm{-CH_2^{\bullet}}
+
\mathrm{{}^{\bullet}C(=O)-CH_2-}
}
$$

**Mechanistic verification:** The three-step pathway was structurally confirmed with one absorbed photon, one backbone C–C bond cleavage, and two neutral radical-ended fragments. No additional reactants are required.

This is a plausible mechanism for the photodegradation of carbonyl-containing polyethylene. The actual sunlight absorption efficiency, intersystem-crossing probability, and radical recombination kinetics remain unverified.

<details>
<summary>Starting pool, declared endpoint and event ledger</summary>

### Starting pool

Submitted SMILES · `*CC(=O)C*`

Mapped structures in the initial material pool

`*[CH2:1][C:2](=[O:3])[CH2:4]*`

### Modelling assumptions

Both continuations are unmodified polyethylene; either alpha bond can represent the cleavage.

### Declared endpoint

- cleaved · `[CH2:1]-[C:2](=O)-[CH2]`
- chain · `[CH2]-[C;X2;H0;+0]=O`
- chain · `[CH2;X3;+0]`

### Event ledger

1. **hν · Absorption · n→π*** · ground → S* · 3, 2
2. **Intersystem crossing · n→π*** · S* → T* · 3, 2
3. **Radical 3-centre relay** · Excitation from step 1 · Break C1–C2 · C2–O3 1→2 · C1 unpaired e⁻ 0→1 · O3 unpaired e⁻ 1→0

</details>
