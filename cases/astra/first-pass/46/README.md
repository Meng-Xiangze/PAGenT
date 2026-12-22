# 46 · Tertiary hydroperoxide formation in isotactic PP

[All cases](../README.md)  ·  [Operation record](record.json)  ·  [← 45](../45/README.md)  ·  [47 →](../47/README.md)

**Answered** · declared target matched · 11 requests

## Original question

Isotactic polypropylene undergoes thermo-oxidative aging in air, in the dark. Propose a plausible elementary pathway that forms a tertiary hydroperoxide group (C–OOH) on a backbone carbon that bears a methyl group. The hydroperoxide must still be on the polypropylene chain at the end.

## Retained pathway

![Retained events in sequence](path.svg)

Brackets with ‡ show proposed bond changes. Electronic labels describe the proposed states.

## First answer

A plausible pathway is **thermally initiated free-radical autoxidation**, involving tertiary hydrogen abstraction, oxygen addition, and hydrogen transfer to a polymer-bound peroxyl radical. No light is required.

The starting isotactic polypropylene (iPP) segment is:

$$
\mathrm{-CH_2-CH(CH_3)-CH_2-CH(CH_3)-}
$$

The methyl-bearing backbone carbons are tertiary carbons, making their C–H bonds particularly susceptible to radical abstraction.

### Step 1 — Thermal initiation

Molecular oxygen abstracts a tertiary hydrogen atom, generating a tertiary polypropylene macroradical and a hydroperoxyl radical.

$$
\begin{aligned}
&\mathrm{-CH_2-CH(CH_3)-CH_2-CH(CH_3)-}
+\mathrm{O_2}\\
&\xrightarrow{\Delta}
\mathrm{-CH_2-C^{\bullet}(CH_3)-CH_2-CH(CH_3)-}
+\mathrm{HOO^{\bullet}}
\end{aligned}
$$

This is a possible but energetically demanding initiation event. Direct hydrogen abstraction by ground-state oxygen may be very slow at moderate aging temperatures. In real polypropylene, pre-existing oxidation products or processing-induced defects often facilitate initiation.

### Step 2 — Oxygen addition (propagation)

The tertiary carbon-centered radical captures another oxygen molecule from air, forming a polymer-bound tertiary peroxyl radical.

$$
\begin{aligned}
&\mathrm{-CH_2-C^{\bullet}(CH_3)-CH_2-CH(CH_3)-}
+\mathrm{O_2}\\
&\longrightarrow
\mathrm{-CH_2-C(CH_3)(OO^{\bullet})-CH_2-CH(CH_3)-}
\end{aligned}
$$

Oxygen trapping is generally rapid when oxygen is locally available.

### Step 3 — Hydrogen abstraction and hydroperoxide formation

The terminal oxygen of the peroxyl radical abstracts a tertiary hydrogen from the neighboring repeat unit on the same chain.

$$
\begin{aligned}
&\mathrm{-CH_2-C(CH_3)(OO^{\bullet})-CH_2-CH(CH_3)-}\\
&\longrightarrow
\mathrm{-CH_2-C(CH_3)(OOH)-CH_2-C^{\bullet}(CH_3)-}
\end{aligned}
$$

This intramolecular hydrogen transfer can proceed through a six-membered transition-state arrangement, provided the local chain conformation permits it. It generates the desired hydroperoxide while transferring the radical center to another backbone carbon, allowing oxidation to propagate.

### Final product

The required tertiary hydroperoxide-containing structural motif is:

$$
\boxed{\mathrm{-CH_2-C(CH_3)(OOH)-CH_2-}}
$$

```text
          CH₃
           |
  — CH₂ — C — CH₂ —
           |
           O
           |
           O
           |
           H
```

**Structural verification:**

| Requirement | Result |
|---|---|
| Hydroperoxide group (–OOH) formed | ✓ |
| Attached to a tertiary backbone carbon | ✓ |
| Methyl substituent retained | ✓ |
| Hydroperoxide remains polymer-bound | ✓ |
| Backbone remains intact | ✓ |
| No photochemical excitation | ✓ |

The three elementary steps were checked for atom balance, bonding and electron bookkeeping, and the final structural target was confirmed. The hydroperoxide is retained as **C2–O10–O11–H12** in the verified structure.

The pathway establishes a structurally consistent autoxidation mechanism, not a kinetic proof. In particular, the initiation rate, radical-pair spin behavior and conformational accessibility of the intramolecular hydrogen transfer remain unverified.

<details>
<summary>Starting pool, declared endpoint and event ledger</summary>

### Starting pool

Submitted SMILES · `*C[C@H](C)*.O=O`

Mapped structures in the initial material pool

`*[CH2:1][C@@H:2](*)[CH3:3]`

`[O:4]=[O:5]` · X3Sigma_g-

### Modelling assumptions

The same oriented stereocenter repeats along the head-to-tail chain.

Air supplies molecular oxygen; no initiator is added.

### Declared endpoint

- chain · `[CH2]-[CH0](-[CH3])(-[O;H0]-[OH])-[CH2]`

### Event ledger

1. **Radical 3-centre relay** · O4–O5 2→1 · Form O4–H9 · C2 implicit H 1→0 · C2 unpaired e⁻ 0→1 · O5 unpaired e⁻ 0→1 · O4–O5 triplet→∅
2. **Homolysis ↔ recombination** · Form C2–O10 · O10–O11 2→1 · C2 unpaired e⁻ 1→0 · O11 unpaired e⁻ 0→1 · O10–O11 triplet→∅
3. **Radical 3-centre relay** · Form O11–H12 · C7 implicit H 1→0 · C7 unpaired e⁻ 0→1 · O11 unpaired e⁻ 1→0

</details>
