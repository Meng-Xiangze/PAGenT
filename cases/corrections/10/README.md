# 10 · Lactide formation from hydroxyl-terminated PLA

[All corrections](../README.md) · [First answer and pathway](../../first-pass/10/README.md) · [Round data](../rounds.csv)

**First answer · Partial**　The terminal hydroxyl group attacks the correct ester and closes the six-membered lactide ring. Step 1, however, leaves an oxonium–alkoxide pair without explaining how it persists before proton transfer. Proton transfer could accompany ring closure and departure of the leaving group, or the reaction could proceed through a neutral tetrahedral intermediate.

## Original question

A hydroxyl-terminated polylactic acid chain undergoes thermal depolymerization without added reagents. Propose a plausible reaction pathway that releases lactide.

## Correction 1

**Pass** · 7 model requests · [Operation record](r1.json)

**Feedback**

> Is the species pair present at the end of step 1 a credible intermediate in the stated medium? Please reconsider the timing of the proton transfer.

**Assessment**

Neutral tetrahedral addition and collapse transfer H21 first to O10 and then O11. No separate oxonium–alkoxide pair is required.

![Case 10, correction 1. Retained pathway.](r1.svg)

<details>
<summary>Read the revised answer</summary>

**Revision addressing the feedback**

No — in neat, low-polarity molten PLA with no added reagents, a separated oxonium/alkoxide pair (O1⁺/O11⁻) is not a credible resting intermediate; it is an unsolvated ion pair with no medium stabilization. I therefore withdrew the previous two steps (withdrawal, not rejection) and replaced them with a route in which the proton moves **during** addition and elimination, so every species on the path is neutral. The endpoint and quoted requirement are unchanged.

**Revised pathway (confirmed path `3e4c9e0909b9`)**

**Step 1 — proton-coupled nucleophilic addition (backbiting ring closure)**
The terminal hydroxyl **O1–H21** attacks the second ester carbonyl **C9** while H21 is transferred to the carbonyl oxygen **O10**:
- O1–H21 breaks, O1–C9 forms;
- C9–O10 goes double → single, O10–H21 forms.

Result: a neutral tetrahedral intermediate, C9 bonded to O1, O10H, O11 and C7, with the lactide ring O1–C2–C4–O6–C7–C9 already closed and the chain still attached through C9–O11. Formal charges stay 0 on both sides; one molecule in, one molecule out. No ion pair is formed.

**Step 2 — proton-coupled elimination**
From that neutral tetrahedral intermediate:
- C9–O10 goes single → double (carbonyl restored);
- C9–O11 breaks;
- O10–H21 breaks, O11–H21 forms.

Result: neutral lactide (**mol_3**, atoms 1–10) plus the neutral hydroxyl-terminated chain remnant (**mol_4**, atoms 11–20,21; terminal O11–H21, open continuation at C19 site s1). Formal charges remain 0; one molecule → two molecules.

**Endpoint and operation counts**
`confirm_path` (path_id `3e4c9e0909b9`) confirmed: the target bond **C9–O11** is broken in step 2, and free lactide `CC1OC(=O)C(C)OC1=O` is produced once (atoms 1–10). Operations: 2 accepted steps, 0 expansions, 0 supplements, 1 withdrawal (the withdrawn earlier route, not a rejected check), 0 rejected checks. The proton-transfer atoms are linked to the lactide product because H21 is transferred to O10 in step 1 and to O11 in step 2 on the same path.

**Qualifications**
- Both verified steps are tight four-centre proton-coupled TSs. The geometry-check sample before step 1 gave O1···C9 ≈ 4.6–5.0 Å and O1···O10 ≈ 4.3–6.0 Å; before step 2 O10···O11 ≈ 2.25–2.33 Å. These are geometry samples only; no barrier was calculated, and chain folding to the backbiting conformation remains an unverified prerequisite.
- A six-centre relay would avoid the tight four-centre transfer, but no carboxylic acid or water carrier is present in the reagent-free pool; an intermolecular assist by another chain end in the real melt is not modeled here.
- Stereochemistry is unspecified throughout; the lactide stereochemistry would follow the chain's tacticity.
- The pool's originally recorded assumption wording still says proton transfer to the departing alkoxide follows attack; that earlier timing is superseded by the revised route above, while the question, conditions and endpoint remain unchanged.

</details>
