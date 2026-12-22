# 59 · Photolysis of a PE ketone to vinyl and methyl ketone ends

[All cases](../README.md)  ·  [Operation record](record.json)  ·  [← 58](../58/README.md)  ·  [60 →](../60/README.md)

**Answered** · declared target matched · 11 requests

## Original question

A polyethylene chain containing one ketone group, –CH2–C(=O)–CH2–, in its backbone is left in sunlight. Propose a plausible elementary pathway by which the chain breaks at that ketone, giving a methyl-ketone chain end on one fragment and a vinyl chain end on the other.

## Retained pathway

![Retained events in sequence](path.svg)

Brackets with ‡ show proposed bond changes. Electronic labels describe the proposed states.

## First answer

The proposed mechanism is a **Norrish Type II photochemical reaction**, a characteristic chain-scission pathway for polymers containing backbone ketone groups.

Let $`P`$ and $`P'`$ represent the remaining polyethylene chain segments.

### 1. Photoexcitation of the ketone

The carbonyl group absorbs near-UV radiation from sunlight, promoting a nonbonding electron on oxygen into the carbonyl antibonding orbital ($`n\rightarrow\pi^*`$).

$$
\mathrm{P-C(=O)-CH_2-CH_2-CH_2-P'}
\xrightarrow{h\nu}
\mathrm{P-C^{\bullet}(-O^{\bullet})-CH_2-CH_2-CH_2-P'}
$$

The excited carbonyl has radical-like reactivity. Intersystem crossing to a triplet state is also possible.

### 2. Intramolecular γ-hydrogen abstraction

The excited carbonyl oxygen abstracts a hydrogen atom from the γ-carbon through a favorable **six-membered cyclic arrangement**, producing a 1,4-biradical.

$$
\mathrm{P-C^{\bullet}(-O^{\bullet})-
\underbrace{CH_2}_{\alpha}-
\underbrace{CH_2}_{\beta}-
\underbrace{CH_2}_{\gamma}-P'}
$$

$$
\downarrow\quad \text{γ-H abstraction}
$$

$$
\mathrm{P-C^{\bullet}(OH)-CH_2-CH_2-CH^{\bullet}-P'}
$$

### 3. β-Scission of the biradical

The bond between the α- and β-carbons breaks, with simultaneous formation of two double bonds on a spin-compatible surface.

$$
\mathrm{P-C^{\bullet}(OH)-CH_2-CH_2-CH^{\bullet}-P'}
$$

$$
\downarrow\quad \text{Chain scission}
$$

$$
\underbrace{\mathrm{P-C(OH)=CH_2}}_{\text{Enol chain end}}
+
\underbrace{\mathrm{CH_2=CH-P'}}_{\text{Vinyl chain end}}
$$

### 4. Keto–enol tautomerization

The enol rearranges to the thermodynamically more stable methyl ketone.

$$
\mathrm{P-C(OH)=CH_2}
\longrightarrow
\mathrm{P-C(=O)-CH_3}
$$

This represents the net proton transfer. In practice, trace proton-transfer catalysts can facilitate tautomerization; the direct, unassisted hydrogen shift has a high barrier.

### Overall reaction

$$
\boxed{
\begin{aligned}
&\mathrm{P-C(=O)-CH_2-CH_2-CH_2-P'}\\
&\qquad\xrightarrow{h\nu}\quad
\underbrace{\mathrm{P-C(=O)-CH_3}}_{\text{Methyl-ketone end}}
+
\underbrace{\mathrm{CH_2=CH-P'}}_{\text{Vinyl end}}
\end{aligned}
}
$$

The four-step pathway has been structurally verified for atom conservation, backbone cleavage and both requested chain ends. Excited-state accessibility, spin evolution and reaction barriers remain unverified.

**The key mechanistic signature is γ-hydrogen abstraction followed by α–β bond cleavage**, distinguishing Norrish Type II photodegradation from Norrish Type I cleavage. This reaction reduces the polymer's molecular weight and contributes to its embrittlement during sunlight exposure.

<details>
<summary>Starting pool, declared endpoint and event ledger</summary>

### Starting pool

Submitted SMILES · `*CC(=O)CCC*`

Mapped structures in the initial material pool

`*[CH2:1][C:2](=[O:3])[CH2:4][CH2:5][CH2:6]*`

### Modelling assumptions

The right side represents an uninterrupted polyethylene segment through the gamma carbon.

No atmospheric reactant is assumed.

### Declared endpoint

- cleaved · `[CH2]-C(=O)-[CH2:1]-[CH2:2]`
- chain · `[CH2]-C(=O)-[CH3]`
- chain · `[CH]=[CH2]`

### Event ledger

1. **hν · Absorption · n→π*** · ground → S* · 3, 2
2. **Radical 3-centre relay** · Excitation from step 1 · Form O3–H7 · O3 unpaired e⁻ 1→0 · C6 implicit H 2→1 · C6 unpaired e⁻ 0→1
3. **Radical 3-centre relay** · C2–C4 1→2 · Break C4–C5 · C5–C6 1→2 · C2 unpaired e⁻ 1→0 · C6 unpaired e⁻ 1→0
4. **4-centre cyclic concerted** · C2–O3 1→2 · C2–C4 2→1 · Break O3–H7 · Form C4–H7

</details>
