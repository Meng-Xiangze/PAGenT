# 38 · Nylon 6 hydrolysis in the presence of acetic acid

[All cases](../README.md)  ·  [Operation record](record.json)  ·  [← 37](../37/README.md)  ·  [39 →](../39/README.md)

**Answered** · declared target matched · 7 requests

## Original question

A nylon-6 article is stored in moist air in a closed space with a material that is giving off acetic acid. Propose a plausible elementary pathway by which that acetic acid leads to cleavage of a backbone amide bond.

## Retained pathway

![Retained events in sequence](path.svg)

Brackets with ‡ show proposed bond changes. Electronic labels describe the proposed states.

## First answer

A plausible degradation pathway is **acetic acid-catalysed hydrolysis of the nylon-6 backbone**, in which atmospheric moisture supplies the water required for chain scission.

Nylon-6 has the repeating structure:

$$
\left[-\mathrm{NH-(CH_2)_5-C(=O)-}\right]_n
$$

In a closed space, acetic acid vapour can accumulate and, together with moisture, be absorbed into accessible regions of the nylon, particularly the amorphous regions.

## 1. Proposed elementary mechanism

Let $`R`$ and $`R'`$ represent the remaining nylon-6 chains on either side of an amide bond.

### Step 1 — Acetic acid-assisted nucleophilic addition of water

$$
\mathrm{R-C(=O)-NH-R' + H_2O}
\xrightarrow{\mathrm{CH_3COOH}}
\mathrm{R-C(OH)_2-NH-R'}
$$

Acetic acid acts as a proton shuttle through a hydrogen-bonded, six-centre transition structure.

The following changes occur concertedly:

- Water attacks the electrophilic carbonyl carbon.
- The carbonyl π bond breaks, with its electrons moving onto oxygen.
- Acetic acid donates a proton to the carbonyl oxygen.
- Acetic acid simultaneously accepts a proton from the attacking water molecule.

This produces a **tetrahedral intermediate** while regenerating acetic acid.

### Step 2 — Acid-assisted collapse and backbone cleavage

$$
\mathrm{R-C(OH)_2-NH-R'}
\xrightarrow{\mathrm{CH_3COOH}}
\mathrm{R-C(=O)-OH + H_2N-R'}
$$

Acetic acid again acts as a proton shuttle:

- Acetic acid transfers a proton to the nitrogen.
- One hydroxyl group transfers its proton back to acetic acid.
- The carbonyl double bond reforms.
- The backbone C–N bond breaks, with its bonding electrons moving onto nitrogen.

Proton transfer to nitrogen facilitates its departure as a neutral amine rather than an energetically unfavourable amide anion.

The result is **permanent chain scission**, producing a carboxylic acid end group and an amino end group.

## 2. Overall reaction

$$
\boxed{
\begin{aligned}
&\mathrm{\cdots-(CH_2)_5-C(=O)-NH-(CH_2)_5-\cdots}\\
&\qquad +\mathrm{H_2O}\\
&\xrightarrow{\mathrm{CH_3COOH}}\\
&\mathrm{\cdots-(CH_2)_5-COOH}\\
&\qquad+\mathrm{H_2N-(CH_2)_5-\cdots}
\end{aligned}
}
$$

| Species | Role |
|---|---|
| Acetic acid | General acid catalyst and proton shuttle |
| Water | Nucleophile and stoichiometric reactant |
| Nylon-6 amide bond | Site of hydrolytic cleavage |
| Atmospheric oxygen | Not required for this pathway |

The amino end group may subsequently become protonated by additional acetic acid, forming an ammonium acetate ion pair.

## 3. Consequences for the nylon-6 article

Repeated hydrolytic cleavage can lead to:

- Decreased number-average molecular weight.
- Increased concentrations of carboxyl and amino end groups.
- Reduced tensile strength and elongation at break.
- Progressive embrittlement.

**Mechanistic qualification:** Both proposed elementary steps have been checked for atom balance, charge balance, bond changes and catalyst regeneration. The backbone amide C–N bond (C6–N8) was confirmed to break in the second step.

The proposed proton-relay mechanism is chemically plausible without requiring fully separated ions in the partially hydrated polymer. However, acetic acid is a weak acid and amide bonds are resonance-stabilized. The actual degradation rate under storage conditions may therefore be very slow. Establishing its practical significance would require information about temperature, relative humidity, acetic acid concentration, exposure duration and nylon crystallinity, as well as kinetic or activation-barrier evidence.

<details>
<summary>Starting pool, declared endpoint and event ledger</summary>

### Starting pool

Submitted SMILES · `*CCCCCC(=O)N*.O.O=O.CC(=O)O`

Mapped structures in the initial material pool

`*[CH2:1][CH2:2][CH2:3][CH2:4][CH2:5][C:6](=[O:7])[N:8](*)[H:16]`

`[O:9]([H:17])[H:18]`

`[O:10]=[O:11]` · X3Sigma_g-

`[CH3:12][C:13](=[O:14])[O:15][H:19]`

### Modelling assumptions

Water and acetic acid sorb into an accessible region of nylon.

### Declared endpoint

- cleaved · `[C:1](=O)-[NH:2]`

### Event ledger

1. **6-centre cyclic concerted** · C6–O7 2→1 · Form C6–O9 · Form O7–H19 · Break O9–H17 · Form O15–H17 · Break O15–H19
2. **6-centre cyclic concerted** · C6–O7 1→2 · Break C6–N8 · Break O7–H19 · Form N8–H17 · Break O15–H17 · Form O15–H19

</details>
