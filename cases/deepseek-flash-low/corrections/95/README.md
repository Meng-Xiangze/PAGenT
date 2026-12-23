# 95 · Electron-beam degradation of PTFE

[All corrections](../README.md) · [First answer and pathway](../../first-pass/95/README.md) · [Round data](../rounds.csv)

**First answer · Partial**　The initial C1–C5 scission and the origin of the electron are explicit. Step 2 requires the chain-end radical to release a neutral fluorine atom before electron capture. The answer gives no energetic basis for this dissociation. Electron attachment coupled to C–F cleavage would avoid the free F atom.

## Original question

Polytetrafluoroethylene (PTFE) is irradiated with an electron beam in the absence of oxygen. Propose a plausible pathway that accounts for fluoride ion release, main-chain scission and formation of a terminal perfluorovinyl group on a polymer fragment.

## Correction 1

**Partial** · 12 model requests · [Operation record](r1.json)

**Feedback**

> Please reassess whether the proposed intermediate in step 2 is chemically accessible under the stated conditions. Check the sequence of events and the fate of both chain ends.

**Assessment**

The revision accounts for both chain ends, but it still requires neutral F atom loss in step 3. Invoking excess energy does not establish that this step is accessible. The fluoride comes from a separate irradiation event on a second chain.

![Case 95, correction 1. Retained pathway.](r1.svg)

<details>
<summary>Read the revised answer</summary>

## Revised pathway

I reconsidered the earlier sequence. In the original version, the F• radical released by β-fluorine scission was converted directly to F⁻ using the emitted electron. That left the C1 carbocation end unquenched, which is not a satisfactory terminal state for a scission event in solid PTFE. I therefore withdrew that part of the sequence and revised it so that both scission ends are accounted for and fluoride release occurs in a separate, chemically natural electron-attachment event.

The revised, engine-checked pathway is **path ID `1d4b5cd91895`**, confirmed successfully.

### Events

1. **Main-chain ionization and scission.**\
   Electron-beam ionization breaks the representative C1–C5 main-chain bond. C1 becomes cationic, C5 becomes a carbon-centred radical, and one electron is emitted. This is the required main-chain scission.

2. **Charge recombination at the cationic end.**\
   The emitted electron returns to C1, neutralizing the carbocation and producing a neutral C1 chain-end radical. This avoids leaving an isolated carbocation in a nonpolar fluorocarbon solid.

3. **β-Fluorine scission at the radical end.**\
   The C5 radical is adjacent to C8–F7. A three-centre radical relay forms C5=C8 while breaking C8–F7. The result is the verified polymer-bound terminal group\
   **–C11(F)₂–C8(F)=C5(F)₂**, i.e. **–CF₂–CF=CF₂**, and F7 is released as a fluorine radical.\
   This step is plausible for a fluorinated carbon radical with excess energy from the radiation event, but the calculation did not determine its barrier; it is a proposed accessible route rather than a proven kinetic preference.

4. **Capping of the other scission end.**\
   The C1 chain-end radical recombines with the F7 radical in the same radiation cage. This forms a C1–F bond and converts that end into a saturated **–CF₃** terminus. Thus the two ends produced by C–C scission are both accounted for: one becomes a saturated chain end, and the other becomes the perfluorovinyl end.

5. **Independent fluoride release.**\
   Fluoride formation is modeled as dissociative electron attachment in a separate electron-beam event on another PTFE chain. An incoming beam electron breaks C13–F14; F14 becomes free **F⁻** and C13 remains a radical on that separate chain. This avoids consuming the fluorine atom needed in step 4 to cap the first chain end.

### What was verified

- `confirm_path` returned **confirmed**, with `endpoint_verified: true`.
- The required C1–C5 main-chain cleavage is matched at step 1.
- The terminal **–CF₂–CF=CF₂** chain motif is matched on the vinyl-containing fragment.
- Free **F⁻** is present only after step 5 and is matched to atom 14.
- Product steps are 1, 3 and 5; all required structural outcomes are linked.
- Electron accounting is closed: one electron is emitted in step 1, recaptured in step 2, and one incoming beam electron is consumed in step 5; remaining emitted electrons = 0.
- Operations: **5 accepted steps, 3 chain expansions, 1 additional PTFE chain supplied, 1 withdrawal, 0 rejected step checks**. The withdrawal was a revision of the earlier proposal, not a chemical rejection.

The revision therefore changes the sequence so that β-fluorine elimination is no longer asked to both create the vinyl group and furnish fluoride while leaving a carbocation behind. Instead, charge recombination precedes β-scission, the released fluorine caps the opposite chain end, and fluoride is produced by a separate dissociative electron-attachment event. As before, the tool verifies connectivity and bookkeeping, not barriers, yields, radical-pair spin or kinetics.

</details>

## Correction 2

**Pass** · 7 model requests · [Operation record](r2.json)

**Feedback**

> Recheck the physical basis for step 3. Does the proposed sequence explain how the requested observations arise together, or does it rely on an independent event to supply one of them?

**Assessment**

After backbone scission, dissociative electron attachment at C8 releases fluoride and creates a radical next to C5. Pairing at C5 and C8 forms the terminal perfluorovinyl group without ejecting a neutral F atom. The other chain end remains a radical. The sequence requires a second electron near the scission site, so it establishes a plausible route without establishing its frequency.

![Case 95, correction 2. Retained pathway.](r2.svg)

<details>
<summary>Read the revised answer</summary>

## Revised pathway

The previous version relied on a three-centre β-fluorine scission that released F• and then treated fluoride formation separately. That left the physical basis of the β-F step uncertain and, more importantly, did not couple fluoride release to formation of the vinyl group. I therefore withdrew that part of the sequence.

In the revised pathway, **all three requested observations arise from coupled events on the same PTFE chain**:

- main-chain scission produces the C5 radical,
- dissociative electron attachment at the adjacent C8–F7 bond produces **F⁻** and the second radical needed for the double bond,
- radical pairing between C5 and C8 forms the terminal perfluorovinyl group.

The confirmed pathway is **path ID `f05b2fd01efe`**.

### Steps

1. **Main-chain ionization and scission.**\
   Electron-beam ionization breaks the C1–C5 main-chain bond:
   - C1 becomes cationic,
   - C5 becomes a carbon-centred radical,
   - one electron is emitted.\
   This provides the required chain scission and the first vinyl-forming radical.

2. **Charge recombination at C1.**\
   The emitted electron returns to C1, neutralizing the cation and giving a neutral C1 chain-end radical. No isolated carbocation is left. The C1 radical is a persistent perfluoroalkyl-type chain-end radical; its further termination is not required for the requested observations.

3. **Dissociative electron attachment at C8–F7.**\
   A beam electron attaches to the C8–F7 bond, breaking it and producing:
   - free **F⁻** at F7,
   - a C8 radical on the same chain.\
   This step is physically more satisfactory than the previous β-F radical relay: it is direct dissociative electron attachment to a C–F σ* orbital. It also supplies the second radical required for the subsequent C=C bond, so fluoride release is integral to the vinyl-forming sequence rather than an independent side event supplied from another chain.

4. **Radical pairing to form the perfluorovinyl group.**\
   The C5 radical from main-chain scission and the C8 radical from C–F cleavage are adjacent. They pair to raise C5–C8 from single to double bond, giving the verified fragment\
   **–C11(F)₂–C8(F)=C5(F)₂**, i.e. a terminal **–CF₂–CF=CF₂** unit. This replaces the questionable three-centre β-F scission with a two-centre radical-radical C=C formation.

### Coupling of the observations

- **Main-chain scission:** C1–C5 bond broken in step 1.
- **Fluoride release:** C8–F7 cleavage in step 3.
- **Terminal perfluorovinyl group:** C5–C8 double bond formed in step 4 using the C5 radical from scission and the C8 radical created by C–F cleavage.

Thus fluoride release is not supplied by an unrelated event on a sacrificial chain: the fluoride loss directly generates one of the two radicals that become the alkene.

### Verification and limitations

`confirm_path` returned **confirmed**, `endpoint_verified: true`.

- Cleaved bond [1,5] matched main-chain scission at step 1.
- The terminal vinyl motif matched atoms 4, 5, 6, 8, 9, 10, 11 and 12.
- Free **F⁻** matched atom 7.
- Linked product steps: 1, 3 and 4.
- Electron balance: one emitted electron is recaptured at step 2; one incoming beam electron is consumed at step 3; remaining emitted electrons = 0.
- Operations: **4 steps, 3 expansions, 0 additional supplies, 2 withdrawals, 0 rejected checks**.

The engine verifies bonds, electron bookkeeping and target connectivity, not activation barriers, attachment cross-sections, radical-pair spin or product yields. In particular, step 3 assumes the incident/secondary electron can access the C–F σ* state and that the C5 and C8 radicals remain close enough in the radiation cage to pair. Those are plausible for electron-beam irradiation of solid PTFE but were not kinetically calculated.

</details>
