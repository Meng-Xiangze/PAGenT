# 57 · Oxidative release of formaldehyde from PDMS

[All cases](../README.md)  ·  [Operation record](record.json)  ·  [← 56](../56/README.md)  ·  [58 →](../58/README.md)

**Answered** · declared target matched · 11 requests

## Original question

Consider poly(dimethylsiloxane) (PDMS) heated in air without irradiation. Propose a plausible sequence of elementary reactions that releases free formaldehyde (CH₂O).

## Retained pathway

![Retained events in sequence](path.svg)

Brackets with ‡ show proposed bond changes. Electronic labels describe the proposed states.

## First answer

A plausible mechanism is **thermo-oxidative degradation of the methyl side groups of PDMS**, followed by β-scission of an alkoxy radical to release formaldehyde.

The PDMS repeating unit is:

$$
\left[-\mathrm{Si(CH_3)_2-O}-\right]_n
$$

For simplicity, let $`\mathrm{\equiv Si-}`$ represent a silicon atom connected to the two backbone oxygens and its remaining methyl group.

## Proposed elementary reaction mechanism

### Step 1. Thermal initiation — hydrogen abstraction

At sufficiently elevated temperature, molecular oxygen abstracts a hydrogen atom from a silicon-bound methyl group.

$$
\mathrm{\equiv Si-CH_3 + O_2
\xrightarrow{\Delta}
\equiv Si-CH_2^{\bullet}+HO_2^{\bullet}}
$$

This produces a carbon-centred radical and a hydroperoxyl radical.

### Step 2. Hydroperoxide formation

The two radicals recombine to form a pendant hydroperoxide group.

$$
\mathrm{\equiv Si-CH_2^{\bullet}+HO_2^{\bullet}
\longrightarrow
\equiv Si-CH_2-OOH}
$$

This recombination requires a suitable radical-pair spin configuration.

### Step 3. Thermal decomposition of the hydroperoxide

The relatively weak peroxide O–O bond undergoes homolytic cleavage upon heating.

$$
\mathrm{\equiv Si-CH_2-O-OH
\xrightarrow{\Delta}
\equiv Si-CH_2-O^{\bullet}+{}^{\bullet}OH}
$$

This generates a polymer-bound alkoxy radical and a hydroxyl radical.

### Step 4. β-Scission — formaldehyde release

The alkoxy radical undergoes β-scission, breaking the Si–C bond while simultaneously forming a carbonyl double bond.

$$
\boxed{
\mathrm{\equiv Si-CH_2-O^{\bullet}
\longrightarrow
\equiv Si^{\bullet}+H_2C=O}
}
$$

**This is the key formaldehyde-releasing elementary step.** It produces free formaldehyde and leaves a silicon-centred radical on the polymer backbone.

## Overall reaction

Summing the four elementary reactions gives:

$$
\boxed{
\mathrm{\equiv Si-CH_3+O_2
\xrightarrow{\Delta}
\equiv Si^{\bullet}+CH_2O+{}^{\bullet}OH}
}
$$

The remaining radicals can participate in subsequent oxidation, propagation or termination reactions.

## Mechanistic significance

- **Carbon source:** a pendant methyl group of PDMS.
- **Oxygen source:** atmospheric molecular oxygen.
- **Key intermediate:** the polymer-bound alkoxy radical, $`\mathrm{\equiv Si-CH_2-O^{\bullet}}`$.
- **Key bond cleavage:** Si–C rather than backbone Si–O.
- **Energy source:** thermal activation; no irradiation is required.

All four elementary steps have been structurally verified for atom balance, charge balance and electronic bookkeeping. The resulting formaldehyde was confirmed as a separate, neutral molecule.

**Kinetic qualification:** Direct hydrogen abstraction by ground-state oxygen is energetically demanding, and subsequent radical recombination is spin-dependent. Thus, this is a plausible proposed pathway at sufficiently elevated temperatures, not proof that it is the dominant degradation pathway under all heating conditions.

<details>
<summary>Starting pool, declared endpoint and event ledger</summary>

### Starting pool

Submitted SMILES · `*O[Si](C)(C)*.O=O`

Mapped structures in the initial material pool

`*[O:1][Si:2](*)([CH3:3])[CH3:4]`

`[O:5]=[O:6]` · X3Sigma_g-

### Modelling assumptions

Air supplies molecular oxygen; no added initiator is assumed.

### Declared endpoint

- free · `C=O`

### Event ledger

1. **Radical 3-centre relay** · O5–O6 2→1 · Form O5–H7 · C3 implicit H 3→2 · C3 unpaired e⁻ 0→1 · O6 unpaired e⁻ 0→1 · O5–O6 triplet→∅
2. **Homolysis ↔ recombination** · Form C3–O6 · C3 unpaired e⁻ 1→0 · O6 unpaired e⁻ 1→0
3. **Homolysis ↔ recombination** · Break O5–O6 · O5 unpaired e⁻ 0→1 · O6 unpaired e⁻ 0→1
4. **Radical 3-centre relay** · Break Si2–C3 · C3–O6 1→2 · Si2 unpaired e⁻ 0→1 · O6 unpaired e⁻ 1→0

</details>
