# 63 · Photochemical release of terephthalic acid from PET

[All cases](../README.md)  ·  [Operation record](record.json)  ·  [← 62](../62/README.md)  ·  [64 →](../64/README.md)

**Answered** · declared target matched · 26 requests

## Original question

Consider poly(ethylene terephthalate) (PET) exposed to light in air. Propose a plausible reaction pathway that releases terephthalic acid.

## Retained pathway

![Retained events in sequence](path.svg)

Brackets with ‡ show proposed bond changes. Electronic labels describe the proposed states.

## First answer

## Proposed photo-hydrolysis pathway to terephthalic acid

I explored this on one terephthalate–ethylene-terephthalate segment of PET, expanded once to expose the second ester junction, with triplet O₂ and three explicit water molecules representing air plus trace atmospheric moisture.

### Accepted elementary sequence

1. **Light absorption at the first ester carbonyl.**\
   A photon excites C5=O6 by an $`n\to\pi^*`$ transition, represented as the singlet diradical C5•–O6• with C5–O6 reduced from double to single.

2. **Hydrogen abstraction from water by excited O6•.**\
   O6• removes H19 from water O17, giving O6–H19, an acyl carbon radical at C5, and a hydroxyl radical at O17.

3. **Radical recombination at C5.**\
   C5• and O17• combine to form C5–O17. This gives a neutral tetrahedral ester hydrate bearing C5–O4, C5–O6H, C5–O17H, and the aryl substituent.

4. **Six-centre water-mediated elimination of the first ester bond.**\
   Water O18 shuttles a proton: O6–H is transferred through O18 to the departing alkoxy oxygen O4. Concurrently, C5–O6 becomes a carbonyl double bond and C5–O4 breaks.\
   Products: a terephthalate carboxylic acid group at C5, an alcohol at O4, and regenerated water O18.

5. **Second absorption.**\
   The remaining ester carbonyl C13=O14 undergoes the same $`n\to\pi^*`$ excitation.

6. **Second hydrogen abstraction.**\
   Excited O14• abstracts H38 from water O37, generating C13• and O37•.

7. **Second radical recombination.**\
   C13• and O37• form C13–O37, giving the second neutral tetrahedral ester hydrate.

8. **Second six-centre elimination.**\
   Regenerated water O18 relays H from O14 to the departing alkoxy oxygen O28. C13–O14 becomes the second carboxyl C=O and C13–O28 breaks.

The central terephthalate unit therefore becomes free **terephthalic acid**, `OC(=O)c1ccc(cc1)C(=O)O`. The final ring and both carboxyl carbons are retained; the original ester bonds C(acyl)–O(alkoxy) at both sides are disconnected. Triplet O₂ was present but did not enter this route.

### What the engine verified

- **8 accepted elementary steps:** two photon absorptions, two radical H abstractions, two radical recombinations, and two six-centre proton-relay eliminations.
- **1 chain expansion** at the second ester port and **1 supplemental water** as additional trace moisture.
- `confirm_path` succeeded: the cleaved-bond target matched at step 4, free terephthalic acid was present, and there were **no unlinked photon steps or unlinked cleavages**.
- No step in the confirmed path was withdrawn or rejected by the checker. An earlier uncommitted draft was reset once before any committed chemistry; that was a draft withdrawal, not a rejected elementary step.

### Qualifications

- The engine verifies connectivity, electron bookkeeping, and the declared endpoint. It does **not** verify UV absorption spectra, excited-state lifetimes, spin evolution, or barriers. The $`n\to\pi^*`$ ester absorption and singlet assignment are assumptions; ambient sunlight may be much less effective than a defined UV source.
- In real air, O₂ could compete by quenching the excited carbonyl or trapping carbon radicals as peroxy species. Those alternatives were not tested here, and this route does not establish that they are excluded.
- The two eliminations use neutral water relays to avoid separated ions in the gas-phase model. The analogy to documented aqueous ester hydrolysis supported using a water relay, but the present medium, photo-generated tetrahedral intermediate, and neutral pathway differ; no barrier was calculated.
- Trace moisture is essential. In rigorously dry PET/air this particular route would not operate as written. Water diffusion and chain mobility in solid PET remain unverified.

<details>
<summary>Starting pool, declared endpoint and event ledger</summary>

### Starting pool

Submitted SMILES · `[*:1]OCCOC(=O)c1ccc(cc1)C(=O)[*:2].O=O.O.O`

Mapped structures in the initial material pool

`*[O:1][CH2:2][CH2:3][O:4][C:5](=[O:6])[c:7]1[cH:8][cH:9][c:10]([C:13](*)=[O:14])[cH:11][cH:12]1`

`[O:15]=[O:16]` · X3Sigma_g-

`[O:17]([H:19])[H:20]`

`[O:18]([H:21])[H:22]`

### Modelling assumptions

Air is represented as molecular oxygen together with trace atmospheric moisture as the water source.

Illumination and aerobic exposure are the stated conditions; ambient heat is not added as a separate requirement.

The written PET segment is one regular repeat of the polymer with open continuations at the ester junction.

### Declared endpoint

- free · `OC(=O)c1ccc(cc1)C(=O)O`
- cleaved · `[O:1][C:2](=O)c1ccc(cc1)[C:3](=O)[O:4]`

### Event ledger

1. **hν · Absorption · n→π*** · ground → S* · 5, 6
2. **Radical 3-centre relay** · Excitation from step 1 · Form O6–H19 · Break O17–H19 · O6 unpaired e⁻ 1→0 · O17 unpaired e⁻ 0→1
3. **Homolysis ↔ recombination** · Form C5–O17 · C5 unpaired e⁻ 1→0 · O17 unpaired e⁻ 1→0
4. **6-centre cyclic concerted** · Break O4–C5 · Form O4–H21 · C5–O6 1→2 · Break O6–H19 · Form O18–H19 · Break O18–H21
5. **hν · Absorption · n→π*** · ground → S* · 13, 14
6. **Radical 3-centre relay** · Excitation from step 5 · Form O14–H38 · Break O37–H38 · O14 unpaired e⁻ 1→0 · O37 unpaired e⁻ 0→1
7. **Homolysis ↔ recombination** · Form C13–O37 · C13 unpaired e⁻ 1→0 · O37 unpaired e⁻ 1→0
8. **6-centre cyclic concerted** · C13–O14 1→2 · Break C13–O28 · Break O14–H38 · Break O18–H19 · Form O18–H38 · Form H19–O28

</details>
