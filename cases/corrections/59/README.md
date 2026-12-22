# 59 · Photolysis of a PE ketone to vinyl and methyl ketone ends

[All corrections](../README.md) · [First answer and pathway](../../first-pass/59/README.md) · [Round data](../rounds.csv)

**First answer · Partial**　The route identifies the correct cleavage and accounts for the methyl ketone by enol–ketone tautomerization. Steps 3 and 4 separate C4–C5 scission from C5=C6 formation, introducing an unsupported vicinal radical pair. Both π bonds could form during fragmentation.

## Original question

A polyethylene chain containing one ketone group, –CH2–C(=O)–CH2–, in its backbone is left in sunlight. Propose a plausible elementary pathway by which the chain breaks at that ketone, giving a methyl-ketone chain end on one fragment and a vinyl chain end on the other.

## Correction 1

**Pass** · 7 model requests · [Operation record](r1.json)

**Feedback**

> Please reconsider whether steps 3 and 4 represent two distinct elementary events.

**Assessment**

The revised path forms both π bonds during C4–C5 scission. Enol–ketone tautomerization then gives the methyl ketone without an extra vicinal radical intermediate.

![Case 59, correction 1. Retained pathway.](r1.svg)

<details>
<summary>Read the revised answer</summary>

Thank you for the feedback. You are right: in the revised route, the α–β scission and vinyl-end formation are treated as **one concerted elementary event**, not as two separate steps. I withdrew the earlier steps 3–5 and rebuilt the pathway; this was a deliberate withdrawal for revision, not a rejected step. The revised pathway has **four accepted elementary steps**, one chain expansion, one withdrawal, and no rejected checks.

#### Revised Norrish type II pathway

The backbone window is numbered as\
polymer–**C1H₂–C2(=O3)–C4H₂–C5H₂–C6H₂–C7H₂**–polymer, with C7 revealed by expanding the continuation at C6.

1. **Light absorption — n→π\* excitation**\
   Sunlight excites the C2=O3 carbonyl by an n→π\* transition. Sigma connectivity is unchanged; the engine records one absorbed photon and represents the excited state with radical character at C2 and O3.

2. **Intramolecular γ-hydrogen abstraction**\
   Excited O3 abstracts a γ-H, H9, from C6. O3–H9 forms and C6–H9 breaks. This gives the Norrish 1,4-biradical with radical centers at C2 and C6.

3. **Concerted α–β cleavage and vinyl-end formation**\
   The 1,4-biradical undergoes a single four-center event:
   - C2–C4 rises from single to double, forming the enol C2(OH)=C4;
   - C4–C5 breaks, splitting the chain;
   - C5–C6 rises from single to double, giving the vinyl end;
   - the unpaired electrons at both C2 and C6 are consumed.

   The verified changes are therefore\
   **C2–C4 1→2; C4–C5 1→0; C5–C6 1→2; C2 and C6 radical counts 1→0**, with one molecule becoming two. This directly produces the enol-containing fragment and the vinyl-containing fragment in one elementary step; there is no discrete C5-radical intermediate between separate scission and alkene-formation steps.

4. **Enol-to-keto tautomerization**\
   H9 transfers from O3 to C4 while C2–C4 falls from double to single and C2–O3 rises to double. This gives the neutral methyl ketone rather than an ionic structure.

#### Verified products

`confirm_path` confirmed the revised four-step path:

- **Chain cleavage:** loss of **C4–C5** in step 3.
- **Methyl-ketone chain end:** polymer–**C1H₂–C2(=O3)–C4H₃**, matching `[C&H3]-C(=O)-[C&H2]`, via atoms **[1,2,3,4]**.
- **Vinyl chain end:** **C5H₂=C6H–C7H₂–**polymer, matching `[C&H2]=[C&H1]-[C&H2]`, via atoms **[5,6,7]**.
- All four steps, including the light-absorption step, are linked to the products; there are no unlinked cleavages or photon steps.

#### Scope and uncertainty

This is a structurally and electron-bookkeeping-verified Norrish type II route, not a computed energy profile. The carbonyl n→π\* excitation is treated as singlet absorption; the spin coupling of the 1,4-biradical and any intersystem crossing were not assigned. Excited-state accessibility, solar spectral/intensity adequacy, surface crossings, and barriers remain unverified by this check. The four-center concerted cleavage is chemically plausible for a 1,4-biradical, but its barrier and any competition with stepwise cleavage would require separate energetic study.

</details>
