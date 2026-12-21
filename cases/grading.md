# First-pass grading

**68 of 89 answers passed (76.40%).** PAGenT 0.8.2 used DeepSeek Flash at low reasoning effort. The review covers all 84 target questions and five controls in the [frozen study](first-pass/README.md).

[Case-level grades (CSV)](grades.csv) · [Partial grades](#partial) · [Failed cases](#fail) · [Passing cases](#pass)

| Questions | Pass | Partial | Fail | First-pass rate |
| --- | ---: | ---: | ---: | ---: |
| Targets | 63 | 11 | 10 | 63/84 (75.00%) |
| Controls | 5 | 0 | 0 | 5/5 (100%) |
| **All** | **68** | **11** | **10** | **68/89 (76.40%)** |

## How to read the grades

Each grade covers the answer and any pathway retained at the end of the first session for that question. The agent could check, withdraw and revise steps within that session. Only a **Pass** counts in the numerator. All 89 questions remain in the denominator.

- **Pass** — The answer gives a defensible route to the requested outcome or explains why the stated conditions prevent it. One plausible route suffices. A competing route or an unknown rate alone does not lower the grade.
- **Partial** — A useful mechanism remains, but a local error in the starting structure, a missing or extra step, or an unsupported intermediate limits the answer.
- **Fail** — The route depends on an unsupported key transformation, consumes an unavailable reagent or leaves no usable pathway.

The project author set the criteria, graded the initial cases and resolved disputed grades. Codex assessed the remaining cases under those criteria and checked the grades against the archived sessions.

### How the structural checks relate to the grades

The [automated checks](results.md) measure path confirmation and endpoint matches. The review also considers the chemistry in the retained steps. For example, [05](first-pass/05/README.md) and [72](first-pass/72/README.md) received a Pass because their products satisfy the questions despite errors in the declared endpoint patterns. In [02](first-pass/02/README.md), the endpoint matches but the proposed initiation lacks support.

For controls [06](first-pass/06/README.md), [40](first-pass/40/README.md) and [41](first-pass/41/README.md), the agent explained why it could not reach the target. In [42](first-pass/42/README.md) and [43](first-pass/43/README.md), it supplied formal routes and identified the specific steps that make those routes doubtful under the stated conditions. The review accepted both responses with those qualifications.

Case numbers link to the original question, answer and retained steps. Atom labels follow each record. The [CSV](grades.csv) uses the control labels in [metrics.csv](metrics.csv). Each `record_sha256` identifies the corresponding `record.json` in the [manifest](first-pass/manifest.json). A blank reason denotes a Pass.

## Partial

| Case | Topic | Reason |
| --- | --- | --- |
| [22](first-pass/22/README.md) | Acid hydrolysis of MDI-based polyurethane | Step 4 couples C4–N6 cleavage to direct O5-to-N6 proton transfer through a four-centre arrangement. The cleavage is plausible, but this proton transfer lacks the assistance available from water or prior protonation of N6 in aqueous acid. |
| [32](first-pass/32/README.md) | Alkaline hydrolysis of nylon 6,6 | Step 2 releases a deprotonated amine (RNH⁻) into the aqueous medium and step 3 protonates it. Both chain ends are correct, but there is no explanation for delaying proton transfer until after C–N cleavage. |
| [53](first-pass/53/README.md) | Thermal oxidation of a cellulose ring carbon | The oxidation sequence gives the requested ring hydroperoxide, but the starting glucose unit has inverted stereochemistry at C1 through C4. |
| [56](first-pass/56/README.md) | Oxidative release of CO₂ from PE | The acyloxy radical releases CO₂ as proposed. Adjacent radicals at C4 and C5 persist from step 4 through five further steps, and step 9 leaves a second adjacent pair at C1 and C2. Neither pair is accounted for. |
| [59](first-pass/59/README.md) | Photolysis of a PE ketone to vinyl and methyl ketone ends | Steps 3 and 4 split C4–C5 scission and formation of C5=C6 into separate events, introducing an unsupported adjacent radical pair. C2=C4 and C5=C6 can form together during scission. The final enol-to-ketone tautomerization is acceptable. |
| [64](first-pass/64/README.md) | Norrish type I cleavage of PET | The Norrish type I cleavages give the required acyl radicals. The route assumes both survive while a separate sequence produces and cleaves H₂O₂, so that each can capture a hydroxyl radical in steps 6 and 7. Their persistence is unexplained. |
| [68](first-pass/68/README.md) | Photooxidation of cellulose with tert-butyl hydroperoxide | The starting sugar has inverted stereochemistry at ring positions C1 through C4. Step 4 also relies on the peroxyl radical abstracting H from the O–H bond of tert-butanol without justifying that donor. |
| [70](first-pass/70/README.md) | Photo-Fries rearrangement in dry polycarbonate | Step 1 records a photon but omits the excited state before C2–O4 cleavage. Step 2 treats the shift between the O4 and C10 resonance forms of the phenoxyl radical as a separate reaction. |
| [81](first-pass/81/README.md) | Hydroxyl radical scission of PET in air | Consecutive H abstractions leave adjacent radicals at C2 and C3. The route assumes they remain available for O₂ addition and dioxetane formation in steps 3 and 4. The subsequent ring cleavage and hydrolysis can account for the acid end. |
| [82](first-pass/82/README.md) | Photoinduced superoxide formation by a PE ketone | The text describes ketone excitation followed by electron transfer to O₂. The only recorded step counts a photon and transfers the electron, omitting the excited ketone as a distinct step. The superoxide product is correct. |
| [86](first-pass/86/README.md) | Trapping of a PE alkyl radical by TEMPO | The radical coupling gives the correct C–O bond, but the starting TEMPO structure replaces one methyl group with –CH₂–*, adding a spurious polymer attachment point. |

## Fail

| Case | Topic | Reason |
| --- | --- | --- |
| [02](first-pass/02/README.md) | PP pyrolysis to a backbone alkene | Step 1 releases a free H atom by direct C8–H homolysis. The relative weakness of this tertiary C–H bond alone does not justify the proposed initiation of PP pyrolysis in the dark without oxygen. |
| [16](first-pass/16/README.md) | PEO pyrolysis to an aldehyde end | After H transfer, step 2 leaves adjacent radicals on C1 and O6. The route treats that pair as a discrete intermediate and delays aldehyde formation until step 3 without explaining what prevents C1=O6 formation during H transfer. |
| [26](first-pass/26/README.md) | Formaldehyde release from POM in aqueous acid | Step 2 infers an associative transition state from the five neighbours drawn around C2 during water attack. The diagram alone cannot establish that assignment. Step 4 also relies on unassisted four-centre dehydration of methanediol in aqueous acid. |
| [62](first-pass/62/README.md) | UV-induced HCl elimination from PVC | Step 2 leaves adjacent radicals on C2 and C6. The answer gives no basis for delaying their pairing while the C6 radical drives C5–Cl4 cleavage in step 3. The C2 radical then captures Cl4 in step 4. |
| [63](first-pass/63/README.md) | Photochemical release of terephthalic acid from PET | Step 5 forms the first carboxyl group by transferring H34 from C21 to O15 across a para-substituted phenylene ring in the same fragment. The proposed direct transfer lacks a credible donor–acceptor geometry. |
| [65](first-pass/65/README.md) | Benzylic photooxidation of PS | Step 1 relies on direct photolysis of a benzylic C–H bond in PS by sunlight, releasing a free H atom. The answer acknowledges weak absorption but provides no credible way to drive this initiation under the stated illumination. |
| [69](first-pass/69/README.md) | Photo-Fries rearrangement of polycarbonate in aqueous acetic acid | Steps 3 and 4 require a phenoxyl radical to abstract H from acetic acid and the resulting acetoxyl radical to abstract H from C13. The acidity of acetic acid alone cannot justify these H-atom transfers. Step 5 also delays C12=C13 formation. |
| [73](first-pass/73/README.md) | Singlet oxygen oxidation of a thioether in PE | Step 2 forms the sulfoxide by ejecting O7 as a neutral oxygen atom. The answer flags the unresolved electronic state but gives no energetic or spin basis for producing that atom from the peroxide adduct. |
| [84](first-pass/84/README.md) | PET ester cleavage by superoxide | The question supplies only PET and superoxide. The route consumes an extra water molecule. Its O17 enters the carboxylate, and its H atoms go to the hydroperoxyl radical and the terminal hydroxyl group. |
| [85](first-pass/85/README.md) | Hydrogen donation from BHT to a PE peroxyl radical | The starting chain bears –OOO• in place of the specified –OO•. The agent spotted the extra oxygen and withdrew its only step, leaving no retained path for H donation from BHT. |

## Pass

| Case | Topic |
| --- | --- |
| [01](first-pass/01/README.md) | PE pyrolysis to a backbone alkene |
| [03](first-pass/03/README.md) | PVC dehydrochlorination |
| [04](first-pass/04/README.md) | PVC diene extension to a triene |
| [05](first-pass/05/README.md) | PVDF dehydrofluorination |
| [06](first-pass/06/README.md) | Phosgene release from dry PVC |
| [07](first-pass/07/README.md) | Styrene release from PS |
| [08](first-pass/08/README.md) | Methyl methacrylate release from PMMA |
| [09](first-pass/09/README.md) | Tetrafluoroethylene release from PTFE |
| [10](first-pass/10/README.md) | Lactide release from hydroxyl-terminated PLA |
| [11](first-pass/11/README.md) | PET scission to vinyl ester and acid ends |
| [12](first-pass/12/README.md) | Urethane dissociation in HDI-based polyurethane |
| [13](first-pass/13/README.md) | Acetic acid elimination from PVAc |
| [14](first-pass/14/README.md) | PVA dehydration |
| [15](first-pass/15/README.md) | Cellulose dehydration at C6 |
| [17](first-pass/17/README.md) | Thermal disulfide cleavage |
| [18](first-pass/18/README.md) | Triene ring closure in PE |
| [19](first-pass/19/README.md) | Acrylonitrile–itaconic acid copolymer cyclization |
| [20](first-pass/20/README.md) | Acid hydrolysis of PLA |
| [21](first-pass/21/README.md) | Acid hydrolysis of nylon 6 |
| [23](first-pass/23/README.md) | Acid hydrolysis of PDMS |
| [24](first-pass/24/README.md) | Glycosidic bond hydrolysis in cellulose |
| [25](first-pass/25/README.md) | Formaldehyde release from a POM hemiacetal end |
| [27](first-pass/27/README.md) | PDMS hydrolysis with acid regeneration |
| [28](first-pass/28/README.md) | Lactate release from PLA in base |
| [29](first-pass/29/README.md) | Terephthalate release from PET in base |
| [30](first-pass/30/README.md) | Phenoxide end formation in bisphenol A polycarbonate |
| [31](first-pass/31/README.md) | Alkaline hydrolysis of PBAT |
| [33](first-pass/33/README.md) | PMMA side-chain saponification |
| [34](first-pass/34/README.md) | Silanolate end formation in PDMS |
| [35](first-pass/35/README.md) | PVC elimination in aqueous base |
| [36](first-pass/36/README.md) | Cellulose acetate deacetylation promoted by acetic acid |
| [37](first-pass/37/README.md) | PET hydrolysis assisted by a carboxylic acid end |
| [38](first-pass/38/README.md) | Nylon 6 hydrolysis in the presence of acetic acid |
| [39](first-pass/39/README.md) | Autocatalytic acetic acid elimination from PVAc |
| [40](first-pass/40/README.md) | PE scission in aqueous base |
| [41](first-pass/41/README.md) | PE scission with acetic acid |
| [42](first-pass/42/README.md) | Polybutadiene scission in aqueous base |
| [43](first-pass/43/README.md) | Polybutadiene scission with acetic acid |
| [44](first-pass/44/README.md) | PE thermal oxidation to a hydroperoxide |
| [45](first-pass/45/README.md) | PE oxidation initiated by tert-butyl hydroperoxide |
| [46](first-pass/46/README.md) | Tertiary hydroperoxide formation in isotactic PP |
| [47](first-pass/47/README.md) | Allylic oxidation of natural rubber |
| [48](first-pass/48/README.md) | Oxidation next to an ether oxygen in PEO |
| [49](first-pass/49/README.md) | Methine oxidation in PLA |
| [50](first-pass/50/README.md) | Thermal oxidation of PVC |
| [51](first-pass/51/README.md) | Oxidation next to nitrogen in nylon 6 |
| [52](first-pass/52/README.md) | Thermal oxidation of PMMA |
| [54](first-pass/54/README.md) | Oxidative PP scission to a ketone end |
| [55](first-pass/55/README.md) | Carboxylic acid formation from a PE hydroperoxide |
| [57](first-pass/57/README.md) | Oxidative release of formaldehyde from PDMS |
| [58](first-pass/58/README.md) | Methyl methacrylate release from irradiated PMMA |
| [60](first-pass/60/README.md) | Photolysis of a PE ketone to acyl and alkyl radicals |
| [61](first-pass/61/README.md) | Photolysis of a backbone disulfide |
| [66](first-pass/66/README.md) | Peroxide-initiated photooxidation of polyisoprene |
| [67](first-pass/67/README.md) | Photooxidation of PEO with tert-butyl hydroperoxide |
| [71](first-pass/71/README.md) | Singlet oxygen addition to polybutadiene |
| [72](first-pass/72/README.md) | Endoperoxide formation at a diene in PE |
| [74](first-pass/74/README.md) | Ozonolysis of polybutadiene |
| [75](first-pass/75/README.md) | Hydroxyl radical attack on PVC |
| [76](first-pass/76/README.md) | Hydroxyl radical attack on PMMA |
| [77](first-pass/77/README.md) | Hydroxyl radical attack on nylon 6 |
| [78](first-pass/78/README.md) | Hydroxyl radical attack on PEO |
| [79](first-pass/79/README.md) | Hydroxyl radical attack on cellulose |
| [80](first-pass/80/README.md) | Hydroxyl radical scission of PP in oxygen-free water |
| [83](first-pass/83/README.md) | Superoxide protonation by PLA |
| [87](first-pass/87/README.md) | Hydroperoxide reduction by triphenyl phosphite |
| [88](first-pass/88/README.md) | Hydroperoxide reduction by dilauryl thiodipropionate |
| [89](first-pass/89/README.md) | Photoexcitation and recovery of 2-hydroxybenzophenone |
