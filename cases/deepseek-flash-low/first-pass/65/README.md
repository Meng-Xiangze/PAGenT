# 65 · Benzylic photooxidation of PS

[All cases](../README.md)  ·  [Operation record](record.json)  ·  [← 64](../64/README.md)  ·  [66 →](../66/README.md)

**Answered** · declared target matched · 13 requests

## Original question

Polystyrene is exposed to sunlight in air. Propose a plausible elementary pathway that forms a hydroperoxide group (C–OOH) on a backbone benzylic carbon, the carbon that carries the phenyl ring. The hydroperoxide must still be on the polystyrene chain at the end.

## Retained pathway

![Retained events in sequence](path.svg)

Brackets with ‡ show proposed bond changes. Electronic labels describe the proposed states.

## First answer

## Verified elementary pathway

A four-step atom-mapped route converts a benzylic backbone C–H of polystyrene into a chain-bound hydroperoxide. The final product retains the polystyrene backbone and the phenyl ring.

1. **Light absorption**\
   One photon is absorbed by a weak phenyl–O₂ contact charge-transfer complex: aromatic π donor C6 → O₂ oxygen O9. This is the only photon-absorbing step.

2. **Electron transfer / radical-ion pair formation**\
   Electron transfer from the phenyl π system to O₂ gives a contact phenyl radical cation/superoxide pair. In the pool this is represented by reducing C5=C6 to a single bond: C5 carries +1, C6 is the neutral π-hole radical, O9 is anionic and O10 is the superoxide radical, with an O9–O10 single bond.

3. **Benzylic deprotonation coupled to ring re-aromatization**\
   Superoxide O9 removes the benzylic hydrogen H11 from C2. Concurrent electron redistribution restores the aromatic C5=C6 double bond, neutralizes C5 and pairs the C6 radical. This leaves a resonance-stabilized benzylic radical at C2 and converts the O₂ fragment into HOO•, with the transferred benzylic H now bonded to O9. Thus the hydroperoxide hydrogen is the original benzylic hydrogen, and both peroxide oxygens come from the same O₂ molecule.

4. **Radical recombination**\
   The benzylic radical C2 and the terminal hydroperoxyl radical O10 combine, forming the C2–O10 σ bond. The resulting group is C2–O10–O9–H11.

The final connectivity around the reactive carbon is therefore:

$$
\text{chain–CH}_2\!-\!\text{C(Ph)(OOH)–chain}
$$

The phenyl ring is intact and aromatic, and both polymer continuation sites remain present. The endpoint check matched the required chain motif through atoms 1, 2, 3, 9 and 10.

## Verification and limitations

- Confirmed path: `18fd537ac47c`.
- Accepted operations: **4 steps, 0 expansions, 0 supplements, 0 withdrawals, 1 absorbed photon**.
- Two proposed commit attempts were **rejected** for valence-electron bookkeeping and corrected; they were not accepted into the pathway.
- The engine verifies bond changes, charges, unpaired-electron accounting, photon bookkeeping and target linkage. It does **not** verify the sunlight absorption cross-section, excited-state lifetime, spin evolution, cage escape or kinetic barriers.
- In particular, direct phenyl–O₂ contact-CT absorption by sunlight is assumed to be weak but possible; in real polystyrene, trace carbonyl or end-group photoinitiation could dominate. This route does not rely on direct solar σ→σ* excitation of a hydrocarbon bond.

<details>
<summary>Starting pool, declared endpoint and event ledger</summary>

### Starting pool

Submitted SMILES · `[*:1]CC(c1ccccc1)[*:2].O=O`

Mapped structures in the initial material pool

`*[CH2:1][CH:2](*)[c:3]1[cH:4][cH:5][cH:6][cH:7][cH:8]1`

`[O:9]=[O:10]` · X3Sigma_g-

### Modelling assumptions

The polymer is regular head-to-tail polystyrene with unspecified tacticity and a C8H8 repeat unit; chain-end identities are unspecified.

Air is represented by excess ground-state triplet O2 (written O=O); water is not assumed to be present.

Sunlight supplies the photochemical energy; the question does not specify an initiator, wavelength, or trace chromophore, so initiation may be via trace photoactive impurities/end groups or direct weak absorption by the polymer.

The requested hydroperoxide is formed by replacement of the benzylic backbone C-H bond while the polymer backbone remains intact; no chain scission or crosslinking is required.

### Declared endpoint

- chain · `[C&X4&H0](-c)(-[C&X4&H2])-[O&X2&H0]-[O&X2&H1]`

### Event ledger

1. **hν · Absorption · CT** · ground → * · 6, 9
2. **Single-electron transfer** · Excitation from step 1 · C5–C6 2→1 · O9–O10 2→1 · C5 charge 0→1 · C6 unpaired e⁻ 0→1 · O9 charge 0→-1 · O10 unpaired e⁻ 0→1 · O9–O10 triplet→∅
3. **Closed-shell 3-centre relay** · C5–C6 1→2 · Form O9–H11 · C2 implicit H 1→0 · C2 unpaired e⁻ 0→1 · C5 charge 1→0 · C6 unpaired e⁻ 1→0 · O9 charge -1→0
4. **Homolysis ↔ recombination** · Form C2–O10 · C2 unpaired e⁻ 1→0 · O10 unpaired e⁻ 1→0

</details>
