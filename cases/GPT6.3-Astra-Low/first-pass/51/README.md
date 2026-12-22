# 51 · Oxidation next to nitrogen in nylon 6

[All cases](../README.md)  ·  [Operation record](record.json)  ·  [← 50](../50/README.md)  ·  [52 →](../52/README.md)

**Answered** · declared target matched · 11 requests

## Original question

Polyamide 6 (PA6, nylon 6), repeating unit –(CH2)5–C(=O)–NH–, undergoes thermo-oxidative aging in air in the dark, with no irradiation. Propose a plausible elementary pathway that forms an N-vicinal backbone hydroperoxide, that is a –CH(OOH)–NH–C(=O)– group on the polyamide chain. The hydroperoxide must still be on the PA6 chain at the end.

## Retained pathway

![Retained events in sequence](path.svg)

Brackets with ‡ show proposed bond changes. Electronic labels describe the proposed states.

## First answer

A plausible pathway is **thermal radical autoxidation at the methylene carbon adjacent to the amide nitrogen (α-N carbon)**, followed by oxygen addition and hydrogen abstraction.

The relevant PA6 backbone segment is:

$$
\mathrm{-CH_2-CH_2-NH-C(=O)-}
$$

The methylene group directly bonded to nitrogen is the oxidation site.

## Step 1 — Thermal initiation: hydrogen abstraction

Ground-state molecular oxygen abstracts a hydrogen atom from the N-vicinal methylene group, generating a carbon-centered macroradical and a hydroperoxyl radical.

$$
\begin{aligned}
&\mathrm{-CH_2-CH_2-NH-C(=O)-}+{}^3\mathrm{O_2}\\
&\xrightarrow{\Delta}
\mathrm{-CH_2-\dot{C}H-NH-C(=O)-}
+\mathrm{HOO^\bullet}
\end{aligned}
$$

The N-adjacent C–H bond is particularly susceptible to oxidation because the neighboring nitrogen can stabilize the resulting carbon-centered radical.

**Mechanistic caveat:** Direct hydrogen abstraction by molecular oxygen is energetically demanding. It is proposed here as a possible slow thermal initiation event, rather than an established dominant initiation mechanism. In real PA6 samples, pre-existing oxidation products or processing defects may facilitate initiation.

## Step 2 — Oxygen addition: peroxyl radical formation

The carbon-centered macroradical captures another molecule of atmospheric oxygen.

$$
\begin{aligned}
&\mathrm{-CH_2-\dot{C}H-NH-C(=O)-}+{}^3\mathrm{O_2}\\
&\longrightarrow
\mathrm{-CH_2-CH(OO^\bullet)-NH-C(=O)-}
\end{aligned}
$$

This produces a **polymer-bound peroxyl radical**. Oxygen capture by alkyl radicals is generally favorable when oxygen is accessible.

## Step 3 — Propagation: hydroperoxide formation

The peroxyl radical abstracts a hydrogen atom from an N-vicinal methylene group on a neighboring PA6 chain.

$$
\begin{aligned}
&\mathrm{-CH_2-CH(OO^\bullet)-NH-C(=O)-}\\
&+\mathrm{-CH_2-CH_2-NH-C(=O)-}\\
&\longrightarrow\\
&\mathrm{-CH_2-CH(OOH)-NH-C(=O)-}\\
&+\mathrm{-CH_2-\dot{C}H-NH-C(=O)-}
\end{aligned}
$$

This elementary step simultaneously:

- Forms the hydroperoxide O–H bond.
- Retains the hydroperoxide on the original PA6 backbone.
- Generates another carbon-centered macroradical capable of propagating oxidation.

## Final product

The resulting oxidized PA6 segment is:

$$
\boxed{\mathrm{-(CH_2)_4-CH(OOH)-NH-C(=O)-}}
$$

The requested **N-vicinal backbone hydroperoxide** is therefore obtained without backbone scission or hydroperoxide decomposition.

### Mechanism verification

The three elementary steps were structurally verified in the material pool.

| Requirement | Result |
|---|---|
| N-vicinal hydroperoxide formation | ✓ Confirmed |
| Hydroperoxide retained on PA6 chain | ✓ Confirmed |
| Amide linkage preserved | ✓ Confirmed |
| Backbone scission | None |
| Irradiation or photon absorption | None |
| Atom and charge conservation | ✓ Confirmed |
| Accepted elementary steps | 3 |

The verified product contains the connectivity **C8–O13–O14–H24**, with C8 directly bonded to amide nitrogen N7.

The pathway is structurally and electronically consistent with radical autoxidation. Its verification does not establish activation barriers, radical-pair spin dynamics, or the kinetic dominance of the proposed thermal initiation step.

<details>
<summary>Starting pool, declared endpoint and event ledger</summary>

### Starting pool

Submitted SMILES · `*CCCCC(=O)NC*.O=O`

Mapped structures in the initial material pool

`*[CH2:1][CH2:2][CH2:3][CH2:4][C:5](=[O:6])[N:7]([CH2:8]*)[H:11]`

`[O:9]=[O:10]` · X3Sigma_g-

### Modelling assumptions

Model air by molecular oxygen; no added initiator.

### Declared endpoint

- chain · `[CH]([O][OH])-[NH]-C(=O)`

### Event ledger

1. **Radical 3-centre relay** · O9–O10 2→1 · Form O9–H12 · C8 implicit H 2→1 · C8 unpaired e⁻ 0→1 · O10 unpaired e⁻ 0→1 · O9–O10 triplet→∅
2. **Homolysis ↔ recombination** · Form C8–O13 · O13–O14 2→1 · C8 unpaired e⁻ 1→0 · O14 unpaired e⁻ 0→1 · O13–O14 triplet→∅
3. **Radical 3-centre relay** · Form O14–H24 · O14 unpaired e⁻ 1→0 · C22 implicit H 2→1 · C22 unpaired e⁻ 0→1

</details>
