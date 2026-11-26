# DeepSeek research cases

Across 107 cases, 32 met the requested target, 9 controls behaved as expected, 15 returned candidates requiring chemical review, and 51 explored reaction networks. Each case started with a natural-language request in a new session. DeepSeek selected the tools and the generator supplied the structures and events.

The [case records](deepseek-cases.jsonl.gz) contain one JSON object per case, including the original user language, model calls, actual feed, mapped bond edits, search settings and results. The series began at commit `b6ec90d`. Live tests used DeepSeek-V4.1-Flash-1017 (API model name `deepseek-flash`), reasoning effort `max`, thinking mode on. It used 154 sessions and 678 recorded model calls. In 69 cases the first request produced the reported outcome. The other cases include clarifications, retries and readings of saved results.

To try case 4 in a new session with a configured model:

```sh
polymer-mechanism-agent ask "Find one pathway from PMMA to free MMA by pyrolysis without light or oxygen." --language en --session ./pmma-example
```

## Target products and controls

| Case | Material and question | Recorded outcome |
| ---: | --- | --- |
| 1 | PE, thermal formation of a backbone double bond | Homolysis followed by radical disproportionation. An initial run included a cleavage–recombination loop. |
| 2 | PE, thermal oxidation to a chain hydroperoxide | Homolysis, ³O₂ capture and H abstraction formed ROOH. |
| 3 | PP, anoxic thermal formation of a backbone double bond | C–C homolysis and H transfer between radicals. |
| 4 | PMMA, anoxic thermal release of MMA | Backbone homolysis and β-scission released MMA. |
| 5 | PMMA, release of MMA after light absorption | One photon. The selected route included π addition to form a three-membered ring; this detour needs review. |
| 6 | PS, anoxic thermal release of styrene | Backbone homolysis and β-scission released styrene. |
| 7–10 | PET and PBAT AA, AT and TT, alkaline cleavage | Alkyl-side substitution formed carboxylate ends in PET, AA and TT. The AT candidate underwent elimination and produced an alkene end in place of the requested alcohol. |
| 11 | PLA, acidic hydrolysis | Protonation and substitution gave an acid end and a protonated alcohol end. |
| 12 | Bisphenol-A PC, alkaline cleavage | Hydroxide addition and tetrahedral elimination gave phenoxide. |
| 13 | PA6, acidic hydrolysis | Protonation, water addition, proton transfer and C–N cleavage gave carboxylic acid and ammonium ends. |
| 14 | PU, acidic cleavage to a hydroxyl end | A four-membered oxonium intermediate and transfer of the carbonyl oxygen into the alcohol make this route questionable. |
| 15–17 | PVC elimination, PTFE depolymerization and brominated side-chain substitution | PVC released HCl; PTFE released tetrafluoroethylene; methoxide displaced bromide on the side chain. |
| 18–19 | PDMS cleavage and poly(phenylene sulfide) oxidation | Acid-assisted Si–O substitution gave a silanol end. H₂O₂ transferred oxygen to a sulfide to give a sulfoxide. |
| 20 | Thermal cleavage of a chain disulfide | The S–S bond did break. The model also introduced an unrequested thioformaldehyde target. |
| 21–22 | PBT under alkaline conditions and PA66 under acidic conditions | PBT eliminated to an alkene end. The PA66 cleavage product retained an extra proton on the carbonyl oxygen. |
| 23–24 | Mixed siloxane and a ring with a shared exterior segment | Siloxane cleavage regenerated H₃O⁺. Opening the six-carbon ring and β-scission released ethylene. |
| 25–27 | Singlet versus triplet oxygen with polybutadiene; tetrafluoroethylene control | ¹O₂ gave an allylic hydroperoxide. The ³O₂ route used homolysis, capture and H abstraction. The substrate without allylic H gave no C–OOH hit. |
| 28–29 | Conjugated and nonconjugated dienes with ¹O₂ | Addition and closure formed a cyclic endoperoxide on the conjugated chain. The one-step nonconjugated control showed an ene reaction. |
| 30–31 | Polythioether oxidation with water or methanol | Both routes passed through a persulfoxide and transferred oxygen to a second sulfur. The added water and methanol remained spectators in the selected routes. |
| 32–33 | O₂·⁻ with ester and carbonate chains | Carbonyl addition gave a tetrahedral radical anion in each case. Neither selected event cleaved the chain by alkyl-side substitution. |
| 34–37 | Small-molecule ROS controls | H₃O⁺ protonated O₂·⁻ to HOO·; ether gave no C–O–O hit. The amide admitted carbonyl addition. HOO· added to ethyl acetate through radical addition. |
| 38–40 | Substituted alkene, sulfide and carbonate chains | The alkene formed an allylic hydroperoxide. Sulfide oxidation left water unused. The carbonate gave a carbonyl adduct without alkyl-side cleavage. |
| 41–43 | PBAT methanolysis, AA / AT / TT | AA reached a protonated methyl ester. In AT, only the methyl carbon came from methanol. In TT, both methoxy atoms came from the polymer and methanol remained unused. |
| 44–45 | Matched branched chains with one ¹O₂ or ³O₂ | Both formed –OOH. Singlet oxygen reacted at an allylic site; triplet oxygen entered a chain end after homolysis. |
| 46–47 | Acidic polyester cleavage with H₂¹⁶O or H₂¹⁸O | The alcohol-end oxygen originated in the initial hydronium in both cases. Case 46 included an addition–elimination loop; case 47 relied on hydroxide formation under acidic conditions. |
| 48–49 | Cycloheptane and heptane with four active carbon atoms | Both released ethylene. The ring had one shared exterior block; the linear chain had two independent blocks. |
| 50–53 | CO to formaldehyde with intermediate constraints | Ordered and unordered runs passed through CH₃OOC·=O and CH₃O·. Reversing the order or requiring N₂ gave no hit within three steps. |
| 54–55 | Dimethyl disulfide to CH₃S· with two oxygen-containing intermediates | Requiring both intermediates on the product dependency chain gave no hit. Requiring their appearance anywhere in the mixture allowed an independent S–S cleavage. |

## Two-step network searches

Cases 56–106 requested up to two steps and six expanded mixture states. The entries give representative events on separate branches. Oxidation cases started with triplet oxygen unless specified otherwise.

| Cases | Material | Representative events in the series |
| --- | --- | --- |
| 56–60 | PA6 | Amide protonation or hydroxide addition; carbonyl excitation; N–CH₂ homolysis; abstraction of amide H by O₂. |
| 61–65 | PBAT AA | Acidic alkyl-side substitution; water/hydroxide proton exchange; carbonyl excitation; alkyl–oxygen homolysis; H abstraction by O₂. |
| 66–70 | PC | Carbonate protonation or phenoxide release; carbonyl excitation; aryl–bridge cleavage; abstraction of aromatic H by O₂. The barrier for the last step warrants review. |
| 71–73 | PDMS | O₂ abstraction from a methyl group and Si–CH₃ homolysis. The selected oxidation branches did not absorb light. |
| 74–78 | PET | Water or hydroxide attacked on the glycol side; carbonyl excitation; alkyl–oxygen cleavage to an acyloxy radical; aromatic H abstraction by O₂. These runs explored local events. |
| 79–81 | PE | H abstraction by O₂; thermal C–C homolysis. |
| 82–86 | PLA | Acidic substitution; alkaline substitution; carbonyl excitation; acyl–oxygen homolysis; O₂ abstraction from the chain. |
| 87–89 | PMMA | Carbonyl excitation; O–CH₃ cleavage to an acyloxy radical and CH₃·; H abstraction by O₂. |
| 90–92 | PP | H abstraction at the chain and C–C homolysis giving primary and secondary radical ends. |
| 93–95 | PS | Benzylic radical formation by homolysis. The oxidation example uses O₂ abstraction from aromatic C–H, with the barrier unresolved. |
| 96–98 | PTFE | Backbone C–C homolysis formed –CF₂· ends. Chain radicals captured O₂ to give –CF₂OO·. |
| 99–103 | PU | Water or hydroxide substituted on the butylene side, giving a carbamic acid or carbamate end; carbonyl excitation; C–C scission between amino groups; H abstraction by O₂. |
| 104–106 | PVC | Backbone C–C homolysis formed carbon-centered radicals. H abstraction by O₂ formed HOO·. |

**Case 107** tracked both ester oxygens in methyl acetate. After carbonyl excitation the network admitted three cleavage branches. Alkyl–oxygen cleavage gave CH₃C(=¹⁷O)–¹⁸O· + ·CH₃. The original model answer confused a change in the localized bonding representation with a change of isotope identity.

### Reading an individual reaction center

- **PBAT AA, case 63.** In the six-center elimination, O1–C7 broke, C28–O1 became a double bond, O29 accepted H2 from C8 and C7=C8 formed.
- **PC, case 70.** HOO· addition at either end of C6=O7 gave O34–C6 or O34–O7, leaving the unpaired electron on O7 or C6, respectively. A follow-up query on the second event recovered O7 and O35 as the product neighbors of O34.
- **PC and PU, cases 70 and 103.** Each feed contained one ³O₂. In each network four recorded transitions regenerated free O₂ from an HOO· branch, two by abstraction and two by disproportionation. All four product states were unassigned.
