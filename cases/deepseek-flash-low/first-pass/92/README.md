# 92 · Photosensitized crosslinking of poly(vinyl cinnamate)

[All cases](../README.md)  ·  [Operation record](record.json)  ·  [← 91](../91/README.md)  ·  [93 →](../93/README.md)

**Answered** · declared target matched · 13 requests

## Original question

Consider poly(vinyl cinnamate) containing Michler’s ketone as a photosensitizer under irradiation at wavelengths selectively absorbed by the sensitizer. Propose a plausible reaction pathway leading to crosslinking between two cinnamate side groups on different polymer chains.

## Retained pathway

![Retained events in sequence](path.svg)

Brackets with ‡ show proposed bond changes. Electronic labels describe the proposed states.

## First answer

A plausible sensitized pathway is a stepwise, triplet-mediated [2+2] cycloaddition between two cinnamate C=C bonds on different polymer chains. The confirmed path contains **5 accepted steps, 0 expansions, 0 added supplies, 0 withdrawals, and 0 rejected step checks**.

1. **Sensitizer excitation.** Michler’s ketone absorbs one photon at its carbonyl group, C34=O35, as an n→π* transition. The engine recorded one absorbed photon; sigma connectivity was unchanged.
2. **Intersystem crossing.** The singlet n→π* state is converted to the triplet state at the same C34/O35 pair. This is the usual long-lived sensitizing state, though the engine does not verify its lifetime or ISC efficiency.
3. **Triplet energy transfer.** Triplet Michler’s ketone transfers excitation to a cinnamate C19=C20 bond on one chain. The ketone is restored to its C34=O35 double bond, while C19=C20 becomes a C19–C20 single bond with one unpaired electron on each carbon: a triplet cinnamate diradical.
4. **Intermolecular radical addition.** C19 adds to the C6=C7 bond of a cinnamate on the second polymer chain. The engine verified formation of C19–C6 and reduction of C6=C7 to a single bond, moving the second radical to C7. This gives a 1,4-diradical and the first interchain connection.
5. **Ring closure.** Radical recombination between C7 and C20 forms C7–C20 and consumes both unpaired electrons. This creates the four-membered cyclobutane ring [C6,C7,C19,C20], i.e. the interchain crosslink.

The endpoint check matched the required cyclobutane motif `[CH]1[CH][CH][CH]1` on atoms 6, 7, 19, and 20, and matched intact Michler’s ketone remaining in the pool. The crosslink therefore joins two cinnamate side groups belonging to two distinct polymer chains while retaining both chains.

Important limits: this is a structurally verified pathway, not a kinetic or spectroscopic proof. No barrier was computed, and the engine reports that absorption and electronic evolution are not independently verified; spin coupling during the diradical steps is left unassigned in the checks. A deoxygenated film or inert atmosphere is assumed to suppress triplet quenching by O₂. Alternative concerted or other sensitized routes were not excluded by the engine.

<details>
<summary>Starting pool, declared endpoint and event ledger</summary>

### Starting pool

Submitted SMILES · `[*:1]CC([*:2])OC(=O)/C=C/c1ccccc1.[*:1]CC([*:2])OC(=O)/C=C/c1ccccc1.CN(C)c1ccc(C(=O)c2ccc(N(C)C)cc2)cc1`

Mapped structures in the initial material pool

`*[CH2:1][CH:2](*)[O:3][C:4](=[O:5])/[CH:6]=[CH:7]/[c:8]1[cH:9][cH:10][cH:11][cH:12][cH:13]1`

`*[CH2:14][CH:15](*)[O:16][C:17](=[O:18])/[CH:19]=[CH:20]/[c:21]1[cH:22][cH:23][cH:24][cH:25][cH:26]1`

`[CH3:27][N:28]([CH3:29])[c:30]1[cH:31][cH:32][c:33]([C:34](=[O:35])[c:36]2[cH:37][cH:38][c:39]([N:40]([CH3:41])[CH3:42])[cH:43][cH:44]2)[cH:45][cH:46]1`

### Modelling assumptions

Poly(vinyl cinnamate) is represented by its trans-cinnamate ester repeat, -CH2-CH(OCOCH=CHPh)-, with unspecified tacticity and chain length.

Two distinct polymer chains are represented by two separate open-ended repeat components; chain lengths and end groups are unspecified.

Michler's ketone is 4,4'-bis(dimethylamino)benzophenone and serves as a triplet photosensitizer; irradiation selectively excites it rather than cinnamate directly.

No water, oxygen, solvent, or exact wavelength is specified; a deoxygenated polymer film or inert atmosphere is assumed to avoid triplet quenching.

The crosslink is assumed to arise by sensitized [2+2] cycloaddition of two cinnamate C=C bonds, with regio- and stereochemistry left open.

### Declared endpoint

- chain · `[CH]1[CH][CH][CH]1`
- present · `CN(C)c1ccc(C(=O)c2ccc(N(C)C)cc2)cc1`

### Event ledger

1. **hν · Absorption · n→π*** · ground → S* · 34, 35
2. **Intersystem crossing · n→π*** · S* → T* · 34, 35
3. **Energy transfer (spin flip)** · Excitation from step 1 · C19–C20 2→1 · C34–O35 1→2 · C19 unpaired e⁻ 0→1 · C20 unpaired e⁻ 0→1 · C34 unpaired e⁻ 1→0 · O35 unpaired e⁻ 1→0
4. **Radical 3-centre relay** · Excitation from step 1 · C6–C7 2→1 · Form C6–C19 · C7 unpaired e⁻ 0→1 · C19 unpaired e⁻ 1→0
5. **Homolysis ↔ recombination** · Form C7–C20 · C7 unpaired e⁻ 1→0 · C20 unpaired e⁻ 1→0

</details>
