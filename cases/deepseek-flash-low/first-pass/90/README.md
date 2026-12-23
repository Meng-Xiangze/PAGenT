# 90 · Photosensitized oxidation of cis-polyisoprene

[All cases](../README.md)  ·  [Operation record](record.json)  ·  [← 89](../89/README.md)  ·  [91 →](../91/README.md)

**Answered** · declared target matched · 11 requests

## Original question

Consider cis-1,4-polyisoprene in air in the presence of benzophenone as a photosensitizer under irradiation. Propose a plausible reaction pathway for the formation of an allylic hydroperoxide group on the polymer via singlet oxygen.

## Retained pathway

![Retained events in sequence](path.svg)

Brackets with ‡ show proposed bond changes. Electronic labels describe the proposed states.

## First answer

## Plausible verified pathway

The proposed sequence is a triplet-energy-transfer route to singlet oxygen followed by a concerted singlet-oxygen ene reaction:

1. **Benzophenone absorbs one photon**, $`n \rightarrow \pi^*`$ at its C=O group (pool atoms O6–C7). The engine records one absorbed photon and represents the excitation by lowering C=O from order 2 to 1 with one unpaired electron on O6 and C7.
2. **Intersystem crossing** converts the $`n,\pi^*`$ singlet into the corresponding triplet, using the same O6/C7 pair.
3. **Triplet energy transfer to ground-state $`^3\mathrm O_2`$** (O20–O21) restores benzophenone’s C=O bond and pairs the two O2 electrons, producing singlet oxygen in the $`a^1\Delta_g`$ term. Benzophenone is regenerated, consistent with its role as a photosensitizer.
4. **Singlet-oxygen ene reaction with cis-1,4-polyisoprene.** A six-center cyclic step transfers one allylic C1–H hydrogen to O21, forms C3–O20, converts O20–O21 from double to single, shifts C2=C3 to C1=C2, and leaves the hydroperoxide as C3–O20–O21–H. This is one plausible regioisomer: a secondary allylic hydroperoxide on the polymer chain. The polymer’s two open continuation ports remain intact, so no chain scission or crosslinking is introduced.

The resulting hydroperoxide-bearing repeat is conceptually:

$$
\ce{...-C1H=C2(CH3)-C3H(OOH)-C4H2-...}
$$

## Verification and scope

`confirm_path` confirmed the path with **4 elementary/steps operations**, **0 expansions**, **0 supplemental additions**, and **0 withdrawals**; no step check was rejected. The required polymer chain motif matched atoms **1, 2, 3, 20, 21**, and benzophenone matched as present both before and after. All four steps are linked to the product, and no cleavage remained unlinked.

Unchecked points:

- The engine **does not verify the absorption wavelength, molar absorptivity, ISC rate, triplet energy gap, or energy-transfer rate**. The irradiation must supply light absorbed by benzophenone, typically its near-UV band; ordinary sunlight alone is not established here.
- The engine treats the ene step as a six-center topology and verifies atom, bond, charge, radical and state bookkeeping, but **does not calculate its activation barrier** and does not prove that a concerted ene path is kinetically preferred over stepwise or competing radical/sensitizer pathways.
- Singlet-oxygen lifetime, solvent/air effects, cis/trans isomerization, and possible attack at other allylic positions were not modeled; no alternative mechanism is excluded by this construction.

<details>
<summary>Starting pool, declared endpoint and event ledger</summary>

### Starting pool

Submitted SMILES · `[*:1]C/C(=C\C[*:2])C.O=C(c1ccccc1)c1ccccc1.O=O`

Mapped structures in the initial material pool

`*[CH2:1]/[C:2](=[CH:3]\[CH2:4]*)[CH3:5]`

`[O:6]=[C:7]([c:8]1[cH:9][cH:10][cH:11][cH:12][cH:13]1)[c:14]1[cH:15][cH:16][cH:17][cH:18][cH:19]1`

`[O:20]=[O:21]` · X3Sigma_g-

### Modelling assumptions

Air is modeled as ground-state triplet O2 written as O=O; light excitation is taken from the question, not set as a separate condition field.

Benzophenone is included as the supplied photosensitizer and may be regenerated after triplet energy transfer to O2.

The polymer is represented by one complete cis-1,4-polyisoprene repeat with open continuation ports joined head-to-tail through a C-C single bond.

The exact allylic hydroperoxide regioisomer is not specified, so the motif permits OOH on an allylic carbon of the polymer with the double bond shifted adjacent to it.

### Declared endpoint

- chain · `C(-[O&H0]-[O&H1])-C=C`
- present · `O=C(c1ccccc1)c1ccccc1`

### Event ledger

1. **hν · Absorption · n→π*** · ground → S* · 6, 7
2. **Intersystem crossing · n→π*** · S* → T* · 6, 7
3. **Energy transfer (spin flip)** · Excitation from step 1 · O6–C7 1→2 · O6 unpaired e⁻ 1→0 · C7 unpaired e⁻ 1→0 · O20–O21 triplet→a1Delta_g
4. **6-centre cyclic concerted** · C1–C2 1→2 · C2–C3 2→1 · Form C3–O20 · O20–O21 2→1 · Form O21–H22 · C1 implicit H 2→1 · O20–O21 a1Delta_g→∅

</details>
