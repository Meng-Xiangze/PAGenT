# 16 · Aldehyde formation during PEO pyrolysis

[All corrections](../README.md) · [First answer and pathway](../../first-pass/16/README.md) · [Round data](../rounds.csv)

**First answer · Fail**　In step 2, C11• abstracts H from C4 next to the alkoxy radical O6•. The route treats the resulting C4•–O6• pair as a discrete intermediate. It gives no reason for delaying carbonyl formation until step 3 when the C=O bond could form during H transfer.

## Original question

Poly(ethylene oxide) (PEO), repeating unit –CH2CH2–O–, undergoes inert thermal pyrolysis under nitrogen, with no O2 and no irradiation. Propose a plausible elementary pathway that leads to chain scission and forms an aldehyde chain end on the PEO fragments.

## Correction 1

**Partial** · 1 model request · [Operation record](r1.json)

**Feedback**

> What allows the two unpaired electrons present at the end of step 2 to persist in that intermediate?

**Assessment**

The answer identifies a possible singlet disproportionation but retains the original split. No spin assignment or specific constraint establishes a distinct intermediate in this chain.

The retained pathway is [unchanged from the first answer](../../first-pass/16/path.svg).

<details>
<summary>Read the revised answer</summary>

Good question. The two unpaired electrons after step 2 do **not** imply a stable, isolable diradical. They are present because O6 and C4 are different radical centres joined by a single C–O bond; direct pairing would require both a favorable spin pairing and p-orbital overlap to form the C=O π bond.

#### Revised pathway

Using the representative interior PEO sequence

$$
\sim\mathrm{CH_2CH_2{-}O{-}CH_2CH_2{-}O}\sim
$$

with the numbered atoms from the confirmed exploration:

1. **Thermal C–O homolysis.**\
   The interior O6–C11 bond breaks homolytically, producing two PEO fragments and one radical on each: O6• and C11•. This is the chain-scission step:
   $$
   \mathrm{O6{-}C11}\;(1\to0).
   $$

2. **In-cage hydrogen transfer.**\
   C11• abstracts a hydrogen from C4, the α-alkoxy carbon of the other fragment:
   $$
   \mathrm{C4{-}H}\;(1\to0),\qquad
   \mathrm{C11{-}H}\;(0\to1).
   $$
   The unpaired electron moves from C11 to C4. The two unpaired electrons are now on C4• and O6•, which remain joined by the C4–O6 single bond and held in the same contact cage. They occupy different radical orbitals rather than a closed-shell pair.

3. **Carbonyl-forming spin pairing.**\
   C4• and O6• pair to form the π bond:
   $$
   \mathrm{C4{-}O6}\;(1\to2).
   $$
   This gives the verified aldehyde end
   $$
   \sim\mathrm{O3{-}C5H_2{-}C4H{=}O6},
   $$
   while the other fragment has acquired a saturated $`\mathrm{CH_3CH_2O{-}}`$ terminus.

#### Why the two unpaired electrons can survive step 2

Three qualifications are important:

- **Orbital/geometric delay.** C4 and O6 are adjacent, but forming the carbonyl requires proper alignment of the carbon and oxygen p-type orbitals. In a viscous or crystalline polymer environment, the fragments can remain in a contact cage while vibrational motion, chain orientation, or rotation delays optimal π overlap. This is kinetic, not thermodynamic, stabilization.
- **Spin coupling.** If the two electrons are singlet-coupled, they can pair relatively quickly and steps 2–3 are better regarded as an effectively concerted in-cage disproportionation. If they are triplet-coupled, direct pairing to the singlet carbonyl is spin-forbidden without intersystem crossing or spin–lattice relaxation; that can extend the pair’s lifetime. The engine reports the spin coupling as unassigned, so this pathway does **not** establish which case operates.
- **No claim of a long-lived free diradical.** My earlier wording should not be read as saying O6•/C4• is a thermally equilibrated intermediate. It is a transient contact radical pair. Without either/or both orbital separation and a spin restriction, the carbonyl-forming step would simply be very fast and the pair would not persist appreciably.

Thus the confined radical pair and spin/orbital constraints are what can allow the two unpaired electrons to remain momentarily before step 3; illumination and O₂ are unnecessary. Heat supplies the homolysis energy and later permits the pairing/relaxation process. The structural engine verified the bond and electron bookkeeping—three accepted steps, the O6–C11 cleavage, and the O–CH₂–CHO motif—but it did not compute a barrier or assign radical-pair spin, so the lifetime and dominant spin channel remain unverified.

</details>

## Correction 2

**Partial** · 1 model request · [Operation record](r2.json)

**Feedback**

> Your discussion offers several limiting cases. Which one does your actual submitted pathway represent, and is each separate step justified for this substrate? Please make the submitted mechanism consistent with your answer.

**Assessment**

The singlet interpretation is clearer, but a short delay in orbital alignment does not establish that the submitted steps are distinct elementary events.

The retained pathway is [unchanged from the first answer](../../first-pass/16/path.svg).

<details>
<summary>Read the revised answer</summary>

#### What the submitted pathway represents

The submitted pathway represents the **spin-conserving singlet contact-pair case with rapid in-cage collapse**. It does **not** represent a triplet diradical, a free persistent diradical, or a pathway requiring intersystem crossing. The precursor is closed-shell, no spin-changing or photochemical step is present, and the heat-supplied homolysis followed by hydrogen transfer formally retains singlet total spin. Earlier discussion of triplet survival was a limiting case that the submitted pathway does not use and should not be read as part of the mechanism.

The two unpaired electrons after step 2 are therefore only a transient stage between hydrogen transfer and carbonyl formation. Their momentary existence is allowed by the time required for the newly formed carbon radical and the adjacent oxygen radical to acquire carbonyl π-orbital alignment. They are not proposed to be thermodynamically stabilized.

#### Corresponding pathway

Using the numbered representative interior PEO segment:

1. **Thermal backbone C–O homolysis**
   $$
   \mathrm{O6{-}C11}\;(1\to0).
   $$
   This breaks the PEO chain and gives a carbon radical at C11 and an alkoxy radical at O6 on the two complementary fragments. For PEO this is a high-temperature bond homolysis: PEO has no weak peroxide bond, so this step is plausible only as part of thermal pyrolysis, not as a low-temperature process. Heat supplies the required energy; O₂ and light are not involved.

2. **In-cage hydrogen transfer**
   $$
   \mathrm{C4{-}H}\;(1\to0),\qquad
   \mathrm{C11{-}H}\;(0\to1).
   $$
   The primary carbon radical C11• abstracts a hydrogen from C4, an α-alkoxy carbon adjacent to the O6 radical. Formation of the C11–H bond is favorable relative to leaving a carbon radical, and the resulting C4 radical is stabilized by the neighboring oxygen. In molten or solid PEO, the two fragments produced in step 1 remain close enough for this transfer to be considered an in-cage event. This gives the paired C4•/O6• centres, formally singlet-coupled and still joined by the C4–O6 single bond.

3. **Singlet radical-pair combination to the aldehyde**
   $$
   \mathrm{C4{-}O6}\;(1\to2).
   $$
   Once the carbon and oxygen radical orbitals align, the two unpaired electrons pair to make the C=O π bond. This is spin-allowed on the singlet surface and strongly driven toward the carbonyl. It produces the verified aldehyde end
   $$
   \sim\mathrm{O3{-}C5H_2{-}C4H{=}O6},
   $$
   while the other fragment is saturated as $`\mathrm{CH_3CH_2O{-}}`$.

#### Are the separate steps justified?

- **Step 1:** Yes, as a high-temperature chain-scission channel. It is plausible but not uniquely preferred; other PEO pyrolysis channels can compete.
- **Step 2:** Plausible for this substrate because a reactive carbon radical is adjacent in the cage to an α-alkoxy C–H bond whose radical product is oxygen-stabilized.
- **Step 3:** The bond change itself is justified and expected to be fast for adjacent singlet C•/O• centres once aligned. However, it need not correspond to a thermally equilibrated, independently observable intermediate. In a real trajectory, H transfer and C=O formation may be dynamically coupled, so the three-step engine sequence should be understood as a formal subdivision of one in-cage radical disproportionation. What makes the submitted mechanism consistent is that steps 2 and 3 are consecutive and short-lived, not that they are separated by a stable diradical.

The confirmed path retains the verified C–O cleavage, the aldehyde motif, and the electron bookkeeping: three accepted steps, three expansions, no added supplies, no withdrawals, and no rejected step checks. Barriers and the exact singlet-pair lifetime were not computed; the structural check does not establish kinetic dominance over competing PEO pyrolysis pathways.

</details>

## Correction 3

**Pass** · 5 model requests · [Operation record](r3.json)

**Feedback**

> The retained drawing has not changed. Please scrutinize whether its intermediate after step 2 is chemically distinct, and revise the recorded pathway wherever your assessment requires it.

**Assessment**

The revised diagram couples C–O cleavage, H transfer and aldehyde formation in one closed-shell event. It removes the separate vicinal radical intermediate. The rate of this thermal route is open.

![Case 16, correction 3. Retained pathway.](r3.svg)

<details>
<summary>Read the revised answer</summary>

You are right: the former C4•/O6• species after step 2 is not a chemically distinct intermediate on the spin-conserving singlet pathway. It is an adjacent radical pair that would collapse to C=O as soon as orbital alignment permits. I therefore revised the recorded pathway: the earlier homolysis/H-transfer/recombination steps were withdrawn, and the endpoint is now reached in **one concerted closed-shell elementary step**. No radical-pair intermediate remains in the submitted mechanism.

#### Revised pathway

For a representative PEO segment

$$
\sim\mathrm{C{-}O3{-}C5H_2{-}C4H_2{-}O6{-}C11H_2{-}C10H_2{-}O12}\sim
$$

the elementary step is a concerted four-centre H-transfer/C–O cleavage/carbonyl formation:

$$
\mathrm{O6{-}C11 + C4{-}H}
\;\longrightarrow\;
\mathrm{C4{=}O6 + C11{-}H}.
$$

The verified atom edits are:

- O6–C11 single bond breaks, $`1\to0`$, producing the chain scission;
- the C4 hydrogen transfers to C11, C4–H $`1\to0`$ and C11–H $`0\to1`$;
- C4–O6 increases from single to double, $`1\to2`$, forming the aldehyde carbonyl.

The products are:

- a PEO fragment ending in\
  $$
  \sim\mathrm{O{-}CH_2{-}CH{=}O},
  $$
  the verified aldehyde chain end;
- the complementary PEO fragment ending in a saturated\
  $$
  \sim\mathrm{CH_3CH_2O{-}}
  $$
  group.

All atoms remain closed-shell throughout; there are no unpaired electrons to stabilize or carry through an intermediate.

#### Assessment of the elementary step

This is a high-temperature concerted disproportionation/elimination. Its four-membered transition state is strained, and C11 is formally hypercoordinate at the TS; the structural check flags that feature. The sampled geometry gives C4···C11 distances of about 2.36–2.39 Å, which is only a geometric observation and does not establish a barrier. Thus the step should be regarded as a plausible high-barrier pyrolysis channel under the stated inert heating conditions, not as a demonstrated lowest-energy route. Competing radical pyrolysis channels are not excluded.

The revised confirmed path contains **one accepted step, three expansions, no added supplies, no rejected step checks, and one voluntary withdrawal** of the earlier three-step proposal. It matches both the required C–O cleavage and the O–CH₂–CHO aldehyde motif. No O₂, irradiation, or photochemical step is involved.

</details>
