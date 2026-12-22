# 01 · Alkene formation during PE pyrolysis

[All corrections](../README.md) · [First answer and pathway](../../first-pass/01/README.md) · [Round data](../rounds.csv)

**First answer · Fail**　Step 1 invokes direct homolysis of a backbone C–H bond without explaining how this initiates degradation under the stated conditions. After H₂ forms in step 2, the route also treats C1• and C2• as a discrete vicinal radical pair without accounting for the delay in C=C formation.

## Original question

Consider polyethylene (PE) undergoing thermal degradation in the dark without oxygen. Propose a plausible sequence of elementary reactions that forms a carbon–carbon double bond on the polymer backbone.

## Correction 1

**Pass** · 10 model requests · [Operation record](r1.json)

**Feedback**

> Please reassess the physical basis for initiation in step 1 and the intermediate you show after step 2 under these conditions.

**Assessment**

Backbone C–C homolysis initiates the reaction. Subsequent H abstraction and disproportionation form the chain alkene without a free H atom or discrete vicinal diradical.

![Case 01, correction 1. Retained pathway.](r1.svg)

<details>
<summary>Read the revised answer</summary>

The revised pathway (`ba85cdbbd66d`) is confirmed and replaces the earlier route. The previous steps were **withdrawn**, not rejected; they are no longer part of the accepted pathway.

#### Revised elementary sequence

1. **Initiation by C–C homolysis, not C–H homolysis.**\
   A backbone C–C bond in a second PE model segment, C9–C10, cleaves thermally. This gives two carbon-centered radicals, C9• and C10•.\
   **Physical basis:** in saturated polyethylene, C–C homolysis is generally more accessible than direct C–H homolysis because the C–C bond is weaker. It also avoids invoking a free H• atom as the initiating species under dark, oxygen-free conditions. The step uses no photon.

2. **Intermolecular hydrogen abstraction to form a secondary backbone radical.**\
   The primary radical C9• abstracts H13 from methylene carbon C1 of the target backbone. C9 becomes saturated C9–H13, while C1 becomes a secondary backbone radical.\
   **Reassessed intermediate after step 2:** the model now contains one secondary radical on the PE backbone at C1, a saturated alkane fragment from the radical donor, and a separate primary radical at C10 on the other scission fragment. It does **not** contain free H•, H₂, or a vicinal backbone diradical. The remaining radical at C10 is retained for the next step.

3. **Concerted bimolecular disproportionation to form the backbone double bond.**\
   The primary radical C10• abstracts the β-hydrogen H14 from C2 while the existing C1–C2 σ bond is promoted to a π bond. This simultaneously:
   - forms C10–H14,
   - breaks C2–H14,
   - increases C1–C2 bond order from 1 to 2,
   - pairs the unpaired electrons at C1 and C10.

   Treating this as a concerted disproportionation avoids showing a discrete, high-energy vicinal diradical C1•–C2•. The product contains an internal backbone unit `C1(H)=C2(H)` and a saturated alkane fragment from the second segment.

#### Verification and qualifications

`confirm_path` succeeded, matching `[C&H1]=[C&H1]` at atoms C1 and C2. The recorded operations are 3 accepted steps, 2 chain expansions, 1 supplied second PE segment, 1 withdrawal, and 0 rejected step checks. No oxygen or photon step is involved, and the modified main polymer segment retains its open continuation sites.

The engine verifies connectivity, atom balance, electron bookkeeping, and the requested motif; it does not establish a calculated barrier or rule out other routes. Thermal C–C homolysis should be understood as initiation at higher-energy or weak-link backbone bonds rather than a claim that every PE C–C bond cleaves equally readily. Radical-pair spin and cage effects remain unresolved, and no computed energetics are claimed.

</details>
