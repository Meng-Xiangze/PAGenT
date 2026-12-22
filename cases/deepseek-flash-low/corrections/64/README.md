# 64 · Norrish type I cleavage of PET

[All corrections](../README.md) · [First answer and pathway](../../first-pass/64/README.md) · [Round data](../rounds.csv)

**First answer · Partial**　The two photoinduced cleavages give the expected acyl radicals. The remaining sequence requires both radicals to survive while a separate branch forms and cleaves H₂O₂. The answer does not explain how both acyl radicals remain available to capture HO• in steps 8 and 9.

## Original question

Consider poly(ethylene terephthalate) (PET) exposed to light in air. Propose a plausible sequence of elementary reactions that releases free terephthalic acid. The pathway must include a Norrish type I cleavage.

## Correction 1

**Partial** · 31 model requests · [Operation record](r1.json)

**Feedback**

> What allows the reactive species generated in steps 2 and 4 to persist through the intervening chemistry until steps 8 and 9?

**Assessment**

Prompt trapping resolves the lifetime problem. Steps 9 and 12 still depict the net peracid oxidation of an aldehyde as direct four-centre exchange at the formyl C–H bond without supporting that elementary mechanism.

![Case 64, correction 1. Retained pathway.](r1.svg)

<details>
<summary>Read the revised answer</summary>

#### Revised answer

The persistence objection is correct: the original route should not ask a Norrish-generated acyl radical to survive through several unrelated O₂/peroxide steps. **Nothing makes such an acyl radical persist in air.** Acyl radicals react rapidly with O₂ and with H donors, so the pathway must consume each one immediately after it is formed.

What is reasonably short-lived is only the **geminate Norrish radical pair in the polymer cage**: the acyl radical and alkoxy radical remain close in the glassy polymer or fiber surface long enough for one immediate H-transfer/radical-pairing event. The persistent intermediate carried forward is then the closed-shell **aldehyde**, not the radical. In the revised route, the species from Norrish steps 2 and 5 are both trapped in the immediately following step, 3 and 6.

#### Revised elementary sequence

1. **First $`n\to\pi^*`$ excitation** of the first terephthalate ester carbonyl, C5=O6.\
2. **Norrish type I ester α-cleavage.** C5–O4 breaks while C5=O6 reforms, giving C5 acyl radical and O4 alkoxy radical.\
3. **Immediate geminate trapping to aldehyde.** C5• abstracts H31 from C3 of the adjacent glycol fragment; the resulting C3• pairs with the neighboring O4• to form C3=O4. Products: a closed-shell aryl aldehyde at C5 and a carbonyl-terminated polymer fragment. Both Norrish radicals are quenched in this step.\
4. **Second $`n\to\pi^*`$ excitation** at the para ester carbonyl C11=O12.\
5. **Second Norrish type I ester α-cleavage.** C11–O22 breaks while C11=O12 reforms, giving C11 acyl radical and O22 alkoxy radical.\
6. **Immediate geminate trapping to the second aldehyde.** C11• abstracts H32 from C21; C21• pairs with O22• to form C21=O22. The detached terephthalate fragment is now the stable dialdehyde, with no acyl or alkoxy radicals left.\
7. **Air oxidation of a sacrificial polymer-bound aldehyde.** One triplet O₂ molecule abstracts aldehydic H35 from the C3 aldehyde, giving a transient C3 acyl radical plus HO₂•.\
8. **Peracid formation.** C3• combines immediately with the geminate HO₂• to give the polymer-bound peroxyacid C3(=O4)–O16–O15–H35.\
9. **Intermolecular peracid–aldehyde oxidation.** This peracid oxidizes the first terephthalaldehyde carbonyl at C5 through a monocyclic four-centre peracid–aldehyde exchange, forming the first Ar–C(=O)OH group and the corresponding polymer carboxylic acid.\
10. **Second sacrificial aldehyde oxidation.** A second O₂ molecule abstracts aldehydic H36 from the C21 aldehyde, giving C21 acyl radical plus HO₂•.\
11. **Second peracid formation.** C21• recombines with the HO₂• radical to give the second polymer-bound peracid.\
12. **Intermolecular oxidation of the remaining aldehyde.** The second peracid oxidizes the C11 aldehyde to the second Ar–C(=O)OH group. The final detached product is free terephthalic acid, `OC(=O)c1ccc(C(=O)O)cc1`.

#### Why two sacrificial polymer aldehydes are used

The peracid oxidation is performed intermolecularly, using carbonyl-terminated polymer fragments produced in steps 3 and 6. This avoids a highly strained intramolecular four-centre attack across the para-substituted terephthalate ring; geometry preview for that discarded alternative gave a C11···O15 separation of about 7.8 Å. The accepted steps 9 and 12 are instead intermolecular peracid–aldehyde encounters.

#### Verification and limitations

The revised path was confirmed: **12 accepted steps**, 1 chain expansion, 1 supplemental O₂ molecule from the air supply, 3 withdrawals, and 1 rejected preliminary check. The rejection was the initial simple-homolysis attempt that did not use the active excitation; the accepted Norrish I steps are the three-centre excited-state cleavages. Withdrawals were discarded proposals, including the earlier persistence-dependent route and the strained intramolecular peracid route; they are not engine rejections. The engine verified the free terephthalic acid product and the required ester acyl–O cleavage.

Two $`n\to\pi^*`$ absorptions are recorded, but wavelength/intensity and excited-state lifetimes are unverified. Spin coupling within radical pairs, polymer-cage escape rates, peracid/aldehyde barriers, and H₂O₂-free oxidation kinetics were not computed. The pathway is therefore structurally and electron-bookkeeping consistent, not a kinetic proof.

</details>

## Correction 2

**Partial** · 15 model requests · [Operation record](r2.json)

**Feedback**

> The fate of the initial radical pairs is clearer. Please scrutinize the actual bond changes in steps 9 and 12. What supports treating each of those oxidations as the single elementary event drawn?

**Assessment**

The addition step now appears explicitly. The charge-separated adduct and transfer of the formyl hydrogen to the departing oxygen remain insufficiently justified. A short distance alone does not establish this migration.

![Case 64, correction 2. Retained pathway.](r2.svg)

<details>
<summary>Read the revised answer</summary>

#### Response to the feedback

The earlier steps 9 and 12 were each drawn as one `cyclic_4center` event that simultaneously formed C–O, broke O–O, broke C–H, and formed O–H. That compressed two chemically distinct stages of peracid–aldehyde oxidation into one “elementary” step, and the engine’s bond bookkeeping alone did not justify that compression. I have therefore withdrawn that representation.

The revised pathway splits each oxidation into two steps:

1. **Nucleophilic peroxy-O addition to the aldehyde carbonyl**, giving a tetrahedral Criegee-type/peroxyhemiacetal adduct.
2. **Collapse of that adduct** by O–O cleavage, C–H migration to the departing peroxy oxygen, and reformation of C=O.

For the first oxidation, the engine verifies the actual changes as:

- **Step 9 — addition:** C5–O15 forms; C5–O6 changes from double to single; O15 becomes $`+1`$, O6 becomes $`-1`$.\
- **Step 10 — collapse:** O15–O16 breaks; C5–H31 breaks; O16–H31 forms; C5–O6 goes from single to double; O15 and O6 both return to neutral. The checked C5···O16 distance is 2.39 Å.

The second oxidation is similarly split:

- **Step 13 — addition:** C11–O33 forms; C11–O12 goes double to single; O33 becomes $`+1`$, O12 becomes $`-1`$.\
- **Step 14 — collapse:** C11–O12 returns to double; C11–H32 breaks; O34–H32 forms; O33–O34 breaks; O33 and O12 return to neutral. The checked C11···O34 distance is also 2.39 Å.

Thus, what supports each *collapse* as one elementary event is that all of its changes lie on a contiguous O–C–H–O–C path, it neutralizes the zwitterionic adduct, and the geometry is consistent with a five-centre rearrangement. This remains a structural/bookkeeping argument, not a calculated barrier or proof that no stepwise hydride/proton-transfer alternative operates.

#### Complete revised pathway

1. $`n\to\pi^*`$ excitation of the first ester carbonyl, C5=O6.\
2. Norrish type I ester α-cleavage: C5–O4 breaks while C5=O6 reforms, giving C5• and O4•.\
3. Immediate geminate trapping: C5• abstracts H31 from C3; C3• pairs with O4• to form C3=O4. This gives the closed-shell C5 aldehyde and quenches both Norrish radicals.\
4. $`n\to\pi^*`$ excitation of the para ester carbonyl C11=O12.\
5. Second Norrish type I cleavage: C11–O22 breaks while C11=O12 reforms, giving C11• and O22•.\
6. Immediate geminate trapping: C11• abstracts H32 from C21; C21• pairs with O22• to form C21=O22. The detached terephthalate fragment is now the stable dialdehyde.\
7. Air O₂ (O15–O16) abstracts H35 from the first sacrificial polymer aldehyde at C3.\
8. Recombination of C3• with HO₂• gives the first polymer-bound peracid.\
9. Peracid addition to the C5 aldehyde: C5–O15 forms and C5–O6 becomes single, giving the zwitterionic tetrahedral adduct.\
10. Collapse of that adduct: O15–O16 and C5–H31 break; O16–H31 forms; C5=O6 reforms. The C5 aldehyde becomes a carboxylic acid.\
11. The second air O₂ (O33–O34) abstracts H36 from the second sacrificial polymer aldehyde at C21.\
12. Recombination of C21• with HO₂• gives the second polymer-bound peracid.\
13. Peracid addition to the remaining C11 aldehyde: C11–O33 forms and C11–O12 becomes single.\
14. Collapse: O33–O34 and C11–H32 break; O34–H32 forms; C11=O12 reforms, producing the second carboxylic acid.

The final detached molecule is free terephthalic acid, `OC(=O)c1ccc(C(=O)O)cc1`, with C5–O15–H35 and C11–O33–H36 as the two acid groups.

#### Verification status

Confirmed path: **14 accepted steps**, 1 chain expansion, 1 supplemental O₂ molecule, 4 withdrawals, and 1 rejected preliminary check. The withdrawals discarded the earlier compressed oxidation representations; they are not engine rejections. The rejected check was the initial simple homolysis that did not consume the active excitation. The engine confirmed the free terephthalic acid endpoint and the Norrish-associated ester acyl–O cleavage.

**Remaining uncertainties:** the addition intermediates are represented as charge-separated zwitterions; real charge distribution or protonation may differ in the polymer medium. Two excitations are recorded, but wavelength, intensity and excited-state dynamics are unverified. No DFT barriers were computed for either addition or collapse, so the pathway is structurally and electron-bookkeeping supported rather than kinetically proven.

</details>

## Correction 3

**Partial** · 19 model requests · [Operation record](r3.json)

**Feedback**

> Please check the charge distribution of the intermediates after steps 9 and 13 and trace which atom receives the formyl hydrogen during each collapse. Is the electron flow chemically justified beyond the distance check?

**Assessment**

The formyl H atoms now migrate to O15 and O33, and the neutral adducts fragment coherently. Steps 9 and 14 still assign separate zwitterionic intermediates without explaining their stabilization before proton transfer. This is the same limitation identified in the first answer to case 10.

![Case 64, correction 3. Retained pathway.](r3.svg)

<details>
<summary>Read the revised answer</summary>

#### Response to the feedback

The charge distribution and hydrogen tracking needed correction. In the previous version, steps 9 and 13 formed zwitterionic adducts, but the collapse then moved the formyl hydrogen to the proximal peracid oxygen rather than neutralizing the charges first. That electron flow was not chemically satisfactory.

In the revised pathway, each peracid oxidation is now three distinct steps:

1. **Peroxy-O addition** to the aldehyde, giving an explicit zwitterionic tetrahedral adduct.
2. **Proton transfer** from the positively charged attacking oxygen to the negatively charged carbonyl oxygen, neutralizing the adduct before collapse.
3. **Criegee-type collapse** of the neutral peroxyhemiacetal, in which:
   - the **formyl hydrogen** migrates to the attacking peroxy oxygen already bonded to the formyl carbon;
   - the **original peracid proton** migrates to the proximal peracid oxygen;
   - the O–O bond breaks and the aldehyde C=O reforms.

Thus the formyl hydrogens go to **O15** and **O33**, respectively—not to O16 or O34.

#### Charge and hydrogen bookkeeping

**First oxidation**

- **Step 9:** O15 adds to C5; C5=O6 becomes single. Formal charges are O15 $`+1`$, O6 $`-1`$. O15 is a three-coordinate oxonium-like peroxide oxygen; O6 is an alkoxide-like carbonyl oxygen. This zwitterion may be short-lived in a low-polarity PET environment.
- **Step 10:** H35 moves from O15$`^{+}`$ to O6$`^{-}`$, neutralizing both centers. Checked O6···O15 distance: 2.06 Å.
- **Step 11:** Collapse of the neutral adduct: formyl H31 moves C5→O15; peracid proton H35 moves O6→O16; O15–O16 breaks; C5–O6 reforms as a double bond. No formal charges remain.

**Second oxidation**

- **Step 14:** O33 adds to C11; C11=O12 becomes single. Formal charges are O33 $`+1`$, O12 $`-1`$.
- **Step 15:** H36 moves O33$`^{+}`$→O12$`^{-}`$, neutralizing the pair. Checked O12···O33 distance: 2.08 Å.
- **Step 16:** Formyl H32 moves C11→O33; peracid proton H36 moves O12→O34; O33–O34 breaks; C11–O12 reforms as a double bond.

The final acid O–H hydrogens in terephthalic acid are therefore the original **formyl hydrogens H31 and H32**, on O15 and O33. The original peracid protons H35 and H36 end up on the sacrificed polymer-fragment acids.

#### Complete revised sequence

1. $`n\to\pi^*`$ excitation of C5=O6.\
2. Norrish type I cleavage: C5–O4 breaks, C5=O6 reforms; C5• and O4• formed.\
3. Immediate geminate trapping: C5• abstracts H31 from C3; C3• pairs with O4• to form C3=O4.\
4. $`n\to\pi^*`$ excitation of C11=O12.\
5. Second Norrish type I cleavage: C11–O22 breaks, C11=O12 reforms; C11• and O22• formed.\
6. Immediate geminate trapping: C11• abstracts H32 from C21; C21• pairs with O22• to form C21=O22.\
7. O₂ abstracts H35 from the first sacrificial C3 aldehyde; C3• plus HO₂• formed.\
8. C3• recombines with HO₂• to give the first peracid C3(=O4)–O16–O15–H35.\
9. O15 adds to aldehyde C5, giving O15(+) / O6(−).\
10. H35 transfers O15→O6, neutralizing the adduct.\
11. Six-centre collapse: H31→O15, H35→O16, O15–O16 breaks, C5=O6 reforms.\
12. Second O₂ abstracts H36 from the second sacrificial C21 aldehyde.\
13. C21• recombines with HO₂• to give the second peracid C21(=O22)–O34–O33–H36.\
14. O33 adds to aldehyde C11, giving O33(+) / O12(−).\
15. H36 transfers O33→O12, neutralizing the adduct.\
16. Six-centre collapse: H32→O33, H36→O34, O33–O34 breaks, C11=O12 reforms.

The detached final product is free terephthalic acid, `OC(=O)c1ccc(C(=O)O)cc1`.

#### What the engine established and what remains uncertain

The revised path is confirmed with **16 accepted steps**, 1 chain expansion, 1 supplemental O₂, 5 withdrawals and 1 rejected preliminary check. The endpoint and required Norrish-associated acyl–O cleavage are verified.

The collapse steps have a bridged three-atom C–O–H substructure because the formyl hydrogen migrates to the oxygen already bonded to the formyl carbon. That is the expected 1,2 Criegee migration topology, but the geometric/valence check does not establish its barrier or prove that the two proton transfers and O–O cleavage are synchronous. The O6···O16 and O12···O34 separations are 2.63–3.24 Å and 2.63–3.04 Å, respectively. No DFT barrier was computed, and the zwitterionic addition adducts may instead be bypassed by proton-coupled addition in the real polymer medium. The electron flow is therefore chemically coherent and charge-balanced, but not kinetically proven.

</details>
