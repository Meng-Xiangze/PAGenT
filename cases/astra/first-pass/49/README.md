# 49 · Methine oxidation in PLA

[All cases](../README.md)  ·  [Operation record](record.json)  ·  [← 48](../48/README.md)  ·  [50 →](../50/README.md)

**Answered** · declared target matched · 14 requests

## Original question

Polylactic acid undergoes thermo-oxidative aging in air, in the dark. Propose a plausible elementary pathway that forms a hydroperoxide group (C–OOH) on a backbone methine carbon. The hydroperoxide must still be on the polymer chain at the end.

## Retained pathway

![Retained events in sequence](path.svg)

Brackets with ‡ show proposed bond changes. Electronic labels describe the proposed states.

## First answer

A plausible pathway is **free-radical autoxidation of polylactic acid (PLA)**, involving methine hydrogen abstraction, oxygen addition, and hydrogen abstraction by a peroxyl radical.

The PLA repeat unit is:

$$
\mathrm{[-O-CH(CH_3)-C(=O)-]_n}
$$

The oxidation site is the backbone methine carbon, whose radical is stabilized by the adjacent ester oxygen and carbonyl group.

### Step 1 — Thermal initiation

At sufficiently elevated temperature, molecular oxygen can abstract a methine hydrogen, generating a carbon-centered macroradical and a hydroperoxyl radical.

$$
\begin{aligned}
&\mathrm{-O-CH(CH_3)-C(=O)- + O_2}\\
&\xrightarrow{\Delta}
\mathrm{-O-C^{\bullet}(CH_3)-C(=O)- + HOO^{\bullet}}
\end{aligned}
$$

Direct hydrogen abstraction by ground-state oxygen is energetically demanding. This is a possible but uncertain initiation event; in practical PLA aging, pre-existing radicals or peroxide impurities may facilitate initiation.

### Step 2 — Oxygen addition

The carbon-centered macroradical reacts with another oxygen molecule from air, producing a polymer-bound peroxyl radical.

$$
\begin{aligned}
&\mathrm{-O-C^{\bullet}(CH_3)-C(=O)- + O_2}\\
&\longrightarrow
\mathrm{-O-C(CH_3)(OO^{\bullet})-C(=O)-}
\end{aligned}
$$

This is a characteristic propagation step in polymer autoxidation.

### Step 3 — Hydroperoxide formation

The peroxyl radical abstracts a methine hydrogen from a neighboring PLA chain, denoted by $`\mathrm{P'-H}`$.

$$
\begin{aligned}
&\mathrm{-O-C(CH_3)(OO^{\bullet})-C(=O)- + P'-H}\\
&\longrightarrow
\mathrm{-O-C(CH_3)(OOH)-C(=O)- + P'^{\bullet}}
\end{aligned}
$$

This produces the desired hydroperoxide and generates another carbon-centered macroradical capable of continuing the oxidation cycle.

### Final product

$$
\boxed{\mathrm{-O-C(CH_3)(OOH)-C(=O)-O-}}
$$

The local structural transformation is:

$$
\underbrace{\mathrm{-O-CH(CH_3)-C(=O)-}}_{\text{Original PLA}}
\quad\longrightarrow\quad
\underbrace{\mathrm{-O-C(CH_3)(OOH)-C(=O)-}}_{\text{Hydroperoxidized PLA}}
$$

**Structural verification:** All three elementary steps were checked for atom, charge, and electronic bookkeeping, and the requested endpoint was confirmed.

- The hydroperoxide is attached to the original backbone methine carbon.
- The C–O–O–H connectivity is intact.
- No polymer backbone bond has been cleaved.
- No photochemical excitation is required.
- The hydroperoxide remains polymer-bound at the end.

The pathway stops before subsequent hydroperoxide decomposition. The structural verification establishes the requested product connectivity, not the kinetic predominance of the proposed thermal initiation step.

<details>
<summary>Starting pool, declared endpoint and event ledger</summary>

### Starting pool

Submitted SMILES · `*OC(C)C(=O)*.O=O`

Mapped structures in the initial material pool

`*[O:1][CH:2]([CH3:3])[C:4](*)=[O:5]`

`[O:6]=[O:7]` · X3Sigma_g-

### Modelling assumptions

PLA stereochemistry is unspecified.

Air supplies molecular oxygen; no added initiator is assumed.

### Declared endpoint

- chain · `[O;X2]-[C;H0]([CH3])([O;X2]-[OH])-[C](=O)-[O;X2]`

### Event ledger

1. **Radical 3-centre relay** · O6–O7 2→1 · Form O6–H13 · C2 implicit H 1→0 · C2 unpaired e⁻ 0→1 · O7 unpaired e⁻ 0→1 · O6–O7 triplet→∅
2. **Homolysis ↔ recombination** · Form C2–O14 · O14–O15 2→1 · C2 unpaired e⁻ 1→0 · O15 unpaired e⁻ 0→1 · O14–O15 triplet→∅
3. **Radical 3-centre relay** · Form O15–H21 · O15 unpaired e⁻ 1→0 · C17 implicit H 1→0 · C17 unpaired e⁻ 0→1

</details>
