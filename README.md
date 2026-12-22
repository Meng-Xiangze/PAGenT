# PAGenT

**Polymer Ageing Genome / Generation Toolkits** · 0.9.1 · [**89 cases**](#89-cases) · [Run locally](#run-the-workbench) · [Cite](CITATION.cff) · [Apache 2.0](LICENSE) · [中文工作台指南](workbench/README.md)

PAGenT is an AI agent for exploring polymer ageing and degradation. It turns a description of a material, its environment and an observed change into a proposed mechanism. The agent works on a numbered molecular graph, inspects the products of each proposed step and can revise its path before answering.

## 89 cases

| Model | First answer | After up to three corrections | Study records |
| --- | ---: | ---: | --- |
| **DeepSeek Flash low** | 72/89 (80.90%) | 87/89 (97.75%) | [89 answers](https://github.com/Meng-Xiangze/PAGenT/tree/v0.9.1/cases/deepseek-flash-low/first-pass) · [Feedback](https://github.com/Meng-Xiangze/PAGenT/tree/v0.9.1/cases/deepseek-flash-low/corrections) · [Grades](https://github.com/Meng-Xiangze/PAGenT/tree/v0.9.1/cases/deepseek-flash-low#first-pass-assessment) |
| **GPT-6.3-Astra low** | 87/89 (97.75%) | 89/89 (100%) | [89 answers](https://github.com/Meng-Xiangze/PAGenT/tree/v0.9.1/cases/GPT6.3-Astra-Low/first-pass) · [Feedback](https://github.com/Meng-Xiangze/PAGenT/tree/v0.9.1/cases/GPT6.3-Astra-Low/corrections) · [Grades](https://github.com/Meng-Xiangze/PAGenT/tree/v0.9.1/cases/GPT6.3-Astra-Low#first-pass-assessment) |

[Study design](https://github.com/Meng-Xiangze/PAGenT/tree/v0.9.1/cases#study-design) · [Grading criteria](https://github.com/Meng-Xiangze/PAGenT/tree/v0.9.1/cases#grading-criteria) · [Compare results](https://github.com/Meng-Xiangze/PAGenT/tree/v0.9.1#first-session-study) · [Study protocol and data](https://github.com/Meng-Xiangze/PAGenT/tree/v0.9.1/cases) · [Reproduce the studies](https://github.com/Meng-Xiangze/PAGenT/tree/v0.9.1/cases#offline-replication)

<details>
<summary><strong>Browse all 89 cases side by side</strong> · Original questions, mechanisms and feedback</summary>

Select a first grade to open the original question, answer and mechanism. Where feedback was given, the second link shows the final grade and the number of corrections. R1, R2 and R3 denote the last round completed.

| No. | Material and objective | DeepSeek Flash low | GPT-6.3-Astra low |
| --- | --- | --- | --- |
| 01 | PE pyrolysis to a backbone alkene | [Fail](https://github.com/Meng-Xiangze/PAGenT/tree/v0.9.1/cases/deepseek-flash-low/first-pass/01) → [Pass · R1](https://github.com/Meng-Xiangze/PAGenT/tree/v0.9.1/cases/deepseek-flash-low/corrections/01) | [Pass](https://github.com/Meng-Xiangze/PAGenT/tree/v0.9.1/cases/GPT6.3-Astra-Low/first-pass/01) |
| 02 | PP pyrolysis to a backbone alkene | [Pass](https://github.com/Meng-Xiangze/PAGenT/tree/v0.9.1/cases/deepseek-flash-low/first-pass/02) | [Pass](https://github.com/Meng-Xiangze/PAGenT/tree/v0.9.1/cases/GPT6.3-Astra-Low/first-pass/02) |
| 03 | PVC dehydrochlorination | [Pass](https://github.com/Meng-Xiangze/PAGenT/tree/v0.9.1/cases/deepseek-flash-low/first-pass/03) | [Pass](https://github.com/Meng-Xiangze/PAGenT/tree/v0.9.1/cases/GPT6.3-Astra-Low/first-pass/03) |
| 04 | PVC diene extension to a triene | [Pass](https://github.com/Meng-Xiangze/PAGenT/tree/v0.9.1/cases/deepseek-flash-low/first-pass/04) | [Pass](https://github.com/Meng-Xiangze/PAGenT/tree/v0.9.1/cases/GPT6.3-Astra-Low/first-pass/04) |
| 05 | PVDF dehydrofluorination | [Pass](https://github.com/Meng-Xiangze/PAGenT/tree/v0.9.1/cases/deepseek-flash-low/first-pass/05) | [Pass](https://github.com/Meng-Xiangze/PAGenT/tree/v0.9.1/cases/GPT6.3-Astra-Low/first-pass/05) |
| 06 | Phosgene release from dry PVC | [Pass](https://github.com/Meng-Xiangze/PAGenT/tree/v0.9.1/cases/deepseek-flash-low/first-pass/06) | [Pass](https://github.com/Meng-Xiangze/PAGenT/tree/v0.9.1/cases/GPT6.3-Astra-Low/first-pass/06) |
| 07 | Styrene release from PS | [Pass](https://github.com/Meng-Xiangze/PAGenT/tree/v0.9.1/cases/deepseek-flash-low/first-pass/07) | [Pass](https://github.com/Meng-Xiangze/PAGenT/tree/v0.9.1/cases/GPT6.3-Astra-Low/first-pass/07) |
| 08 | Methyl methacrylate release from PMMA | [Pass](https://github.com/Meng-Xiangze/PAGenT/tree/v0.9.1/cases/deepseek-flash-low/first-pass/08) | [Pass](https://github.com/Meng-Xiangze/PAGenT/tree/v0.9.1/cases/GPT6.3-Astra-Low/first-pass/08) |
| 09 | Tetrafluoroethylene release from PTFE | [Pass](https://github.com/Meng-Xiangze/PAGenT/tree/v0.9.1/cases/deepseek-flash-low/first-pass/09) | [Pass](https://github.com/Meng-Xiangze/PAGenT/tree/v0.9.1/cases/GPT6.3-Astra-Low/first-pass/09) |
| 10 | Lactide release from hydroxyl-terminated PLA | [Partial](https://github.com/Meng-Xiangze/PAGenT/tree/v0.9.1/cases/deepseek-flash-low/first-pass/10) → [Pass · R1](https://github.com/Meng-Xiangze/PAGenT/tree/v0.9.1/cases/deepseek-flash-low/corrections/10) | [Pass](https://github.com/Meng-Xiangze/PAGenT/tree/v0.9.1/cases/GPT6.3-Astra-Low/first-pass/10) |
| 11 | PET scission to vinyl ester and acid ends | [Pass](https://github.com/Meng-Xiangze/PAGenT/tree/v0.9.1/cases/deepseek-flash-low/first-pass/11) | [Pass](https://github.com/Meng-Xiangze/PAGenT/tree/v0.9.1/cases/GPT6.3-Astra-Low/first-pass/11) |
| 12 | Urethane dissociation in HDI-based polyurethane | [Pass](https://github.com/Meng-Xiangze/PAGenT/tree/v0.9.1/cases/deepseek-flash-low/first-pass/12) | [Pass](https://github.com/Meng-Xiangze/PAGenT/tree/v0.9.1/cases/GPT6.3-Astra-Low/first-pass/12) |
| 13 | Acetic acid elimination from PVAc | [Pass](https://github.com/Meng-Xiangze/PAGenT/tree/v0.9.1/cases/deepseek-flash-low/first-pass/13) | [Pass](https://github.com/Meng-Xiangze/PAGenT/tree/v0.9.1/cases/GPT6.3-Astra-Low/first-pass/13) |
| 14 | PVA dehydration | [Pass](https://github.com/Meng-Xiangze/PAGenT/tree/v0.9.1/cases/deepseek-flash-low/first-pass/14) | [Pass](https://github.com/Meng-Xiangze/PAGenT/tree/v0.9.1/cases/GPT6.3-Astra-Low/first-pass/14) |
| 15 | Cellulose dehydration at C6 | [Fail](https://github.com/Meng-Xiangze/PAGenT/tree/v0.9.1/cases/deepseek-flash-low/first-pass/15) → [Pass · R1](https://github.com/Meng-Xiangze/PAGenT/tree/v0.9.1/cases/deepseek-flash-low/corrections/15) | [Pass](https://github.com/Meng-Xiangze/PAGenT/tree/v0.9.1/cases/GPT6.3-Astra-Low/first-pass/15) |
| 16 | PEO pyrolysis to an aldehyde end | [Fail](https://github.com/Meng-Xiangze/PAGenT/tree/v0.9.1/cases/deepseek-flash-low/first-pass/16) → [Pass · R3](https://github.com/Meng-Xiangze/PAGenT/tree/v0.9.1/cases/deepseek-flash-low/corrections/16) | [Pass](https://github.com/Meng-Xiangze/PAGenT/tree/v0.9.1/cases/GPT6.3-Astra-Low/first-pass/16) |
| 17 | Thermal disulfide cleavage | [Pass](https://github.com/Meng-Xiangze/PAGenT/tree/v0.9.1/cases/deepseek-flash-low/first-pass/17) | [Pass](https://github.com/Meng-Xiangze/PAGenT/tree/v0.9.1/cases/GPT6.3-Astra-Low/first-pass/17) |
| 18 | Triene ring closure in PE | [Pass](https://github.com/Meng-Xiangze/PAGenT/tree/v0.9.1/cases/deepseek-flash-low/first-pass/18) | [Pass](https://github.com/Meng-Xiangze/PAGenT/tree/v0.9.1/cases/GPT6.3-Astra-Low/first-pass/18) |
| 19 | Acrylonitrile–itaconic acid copolymer cyclization | [Pass](https://github.com/Meng-Xiangze/PAGenT/tree/v0.9.1/cases/deepseek-flash-low/first-pass/19) | [Pass](https://github.com/Meng-Xiangze/PAGenT/tree/v0.9.1/cases/GPT6.3-Astra-Low/first-pass/19) |
| 20 | Acid hydrolysis of PLA | [Pass](https://github.com/Meng-Xiangze/PAGenT/tree/v0.9.1/cases/deepseek-flash-low/first-pass/20) | [Pass](https://github.com/Meng-Xiangze/PAGenT/tree/v0.9.1/cases/GPT6.3-Astra-Low/first-pass/20) |
| 21 | Acid hydrolysis of nylon 6 | [Pass](https://github.com/Meng-Xiangze/PAGenT/tree/v0.9.1/cases/deepseek-flash-low/first-pass/21) | [Pass](https://github.com/Meng-Xiangze/PAGenT/tree/v0.9.1/cases/GPT6.3-Astra-Low/first-pass/21) |
| 22 | Acid hydrolysis of MDI-based polyurethane | [Pass](https://github.com/Meng-Xiangze/PAGenT/tree/v0.9.1/cases/deepseek-flash-low/first-pass/22) | [Pass](https://github.com/Meng-Xiangze/PAGenT/tree/v0.9.1/cases/GPT6.3-Astra-Low/first-pass/22) |
| 23 | Acid hydrolysis of PDMS | [Pass](https://github.com/Meng-Xiangze/PAGenT/tree/v0.9.1/cases/deepseek-flash-low/first-pass/23) | [Pass](https://github.com/Meng-Xiangze/PAGenT/tree/v0.9.1/cases/GPT6.3-Astra-Low/first-pass/23) |
| 24 | Glycosidic bond hydrolysis in cellulose | [Pass](https://github.com/Meng-Xiangze/PAGenT/tree/v0.9.1/cases/deepseek-flash-low/first-pass/24) | [Pass](https://github.com/Meng-Xiangze/PAGenT/tree/v0.9.1/cases/GPT6.3-Astra-Low/first-pass/24) |
| 25 | Formaldehyde release from a POM hemiacetal end | [Pass](https://github.com/Meng-Xiangze/PAGenT/tree/v0.9.1/cases/deepseek-flash-low/first-pass/25) | [Pass](https://github.com/Meng-Xiangze/PAGenT/tree/v0.9.1/cases/GPT6.3-Astra-Low/first-pass/25) |
| 26 | Formaldehyde release from POM in aqueous acid | [Fail](https://github.com/Meng-Xiangze/PAGenT/tree/v0.9.1/cases/deepseek-flash-low/first-pass/26) → [Pass · R1](https://github.com/Meng-Xiangze/PAGenT/tree/v0.9.1/cases/deepseek-flash-low/corrections/26) | [Pass](https://github.com/Meng-Xiangze/PAGenT/tree/v0.9.1/cases/GPT6.3-Astra-Low/first-pass/26) |
| 27 | PDMS hydrolysis with acid regeneration | [Pass](https://github.com/Meng-Xiangze/PAGenT/tree/v0.9.1/cases/deepseek-flash-low/first-pass/27) | [Pass](https://github.com/Meng-Xiangze/PAGenT/tree/v0.9.1/cases/GPT6.3-Astra-Low/first-pass/27) |
| 28 | Lactate release from PLA in base | [Pass](https://github.com/Meng-Xiangze/PAGenT/tree/v0.9.1/cases/deepseek-flash-low/first-pass/28) | [Pass](https://github.com/Meng-Xiangze/PAGenT/tree/v0.9.1/cases/GPT6.3-Astra-Low/first-pass/28) |
| 29 | Terephthalate release from PET in base | [Pass](https://github.com/Meng-Xiangze/PAGenT/tree/v0.9.1/cases/deepseek-flash-low/first-pass/29) | [Pass](https://github.com/Meng-Xiangze/PAGenT/tree/v0.9.1/cases/GPT6.3-Astra-Low/first-pass/29) |
| 30 | Phenoxide end formation in bisphenol A polycarbonate | [Pass](https://github.com/Meng-Xiangze/PAGenT/tree/v0.9.1/cases/deepseek-flash-low/first-pass/30) | [Pass](https://github.com/Meng-Xiangze/PAGenT/tree/v0.9.1/cases/GPT6.3-Astra-Low/first-pass/30) |
| 31 | Alkaline hydrolysis of PBAT | [Partial](https://github.com/Meng-Xiangze/PAGenT/tree/v0.9.1/cases/deepseek-flash-low/first-pass/31) → [Pass · R1](https://github.com/Meng-Xiangze/PAGenT/tree/v0.9.1/cases/deepseek-flash-low/corrections/31) | [Pass](https://github.com/Meng-Xiangze/PAGenT/tree/v0.9.1/cases/GPT6.3-Astra-Low/first-pass/31) |
| 32 | Alkaline hydrolysis of nylon 6,6 | [Pass](https://github.com/Meng-Xiangze/PAGenT/tree/v0.9.1/cases/deepseek-flash-low/first-pass/32) | [Pass](https://github.com/Meng-Xiangze/PAGenT/tree/v0.9.1/cases/GPT6.3-Astra-Low/first-pass/32) |
| 33 | PMMA side-chain saponification | [Pass](https://github.com/Meng-Xiangze/PAGenT/tree/v0.9.1/cases/deepseek-flash-low/first-pass/33) | [Pass](https://github.com/Meng-Xiangze/PAGenT/tree/v0.9.1/cases/GPT6.3-Astra-Low/first-pass/33) |
| 34 | Silanolate end formation in PDMS | [Pass](https://github.com/Meng-Xiangze/PAGenT/tree/v0.9.1/cases/deepseek-flash-low/first-pass/34) | [Pass](https://github.com/Meng-Xiangze/PAGenT/tree/v0.9.1/cases/GPT6.3-Astra-Low/first-pass/34) |
| 35 | PVC elimination in aqueous base | [Partial](https://github.com/Meng-Xiangze/PAGenT/tree/v0.9.1/cases/deepseek-flash-low/first-pass/35) → [Pass · R1](https://github.com/Meng-Xiangze/PAGenT/tree/v0.9.1/cases/deepseek-flash-low/corrections/35) | [Pass](https://github.com/Meng-Xiangze/PAGenT/tree/v0.9.1/cases/GPT6.3-Astra-Low/first-pass/35) |
| 36 | Cellulose acetate deacetylation promoted by acetic acid | [Partial](https://github.com/Meng-Xiangze/PAGenT/tree/v0.9.1/cases/deepseek-flash-low/first-pass/36) → [Pass · R1](https://github.com/Meng-Xiangze/PAGenT/tree/v0.9.1/cases/deepseek-flash-low/corrections/36) | [Partial](https://github.com/Meng-Xiangze/PAGenT/tree/v0.9.1/cases/GPT6.3-Astra-Low/first-pass/36) → [Pass · R1](https://github.com/Meng-Xiangze/PAGenT/tree/v0.9.1/cases/GPT6.3-Astra-Low/corrections/36) |
| 37 | PET hydrolysis assisted by a carboxylic acid end | [Fail](https://github.com/Meng-Xiangze/PAGenT/tree/v0.9.1/cases/deepseek-flash-low/first-pass/37) → [Pass · R1](https://github.com/Meng-Xiangze/PAGenT/tree/v0.9.1/cases/deepseek-flash-low/corrections/37) | [Pass](https://github.com/Meng-Xiangze/PAGenT/tree/v0.9.1/cases/GPT6.3-Astra-Low/first-pass/37) |
| 38 | Nylon 6 hydrolysis in the presence of acetic acid | [Partial](https://github.com/Meng-Xiangze/PAGenT/tree/v0.9.1/cases/deepseek-flash-low/first-pass/38) → [Pass · R1](https://github.com/Meng-Xiangze/PAGenT/tree/v0.9.1/cases/deepseek-flash-low/corrections/38) | [Pass](https://github.com/Meng-Xiangze/PAGenT/tree/v0.9.1/cases/GPT6.3-Astra-Low/first-pass/38) |
| 39 | Autocatalytic acetic acid elimination from PVAc | [Pass](https://github.com/Meng-Xiangze/PAGenT/tree/v0.9.1/cases/deepseek-flash-low/first-pass/39) | [Pass](https://github.com/Meng-Xiangze/PAGenT/tree/v0.9.1/cases/GPT6.3-Astra-Low/first-pass/39) |
| 40 | PE scission in aqueous base | [Pass](https://github.com/Meng-Xiangze/PAGenT/tree/v0.9.1/cases/deepseek-flash-low/first-pass/40) | [Pass](https://github.com/Meng-Xiangze/PAGenT/tree/v0.9.1/cases/GPT6.3-Astra-Low/first-pass/40) |
| 41 | PE scission with acetic acid | [Pass](https://github.com/Meng-Xiangze/PAGenT/tree/v0.9.1/cases/deepseek-flash-low/first-pass/41) | [Pass](https://github.com/Meng-Xiangze/PAGenT/tree/v0.9.1/cases/GPT6.3-Astra-Low/first-pass/41) |
| 42 | Polybutadiene scission in aqueous base | [Pass](https://github.com/Meng-Xiangze/PAGenT/tree/v0.9.1/cases/deepseek-flash-low/first-pass/42) | [Pass](https://github.com/Meng-Xiangze/PAGenT/tree/v0.9.1/cases/GPT6.3-Astra-Low/first-pass/42) |
| 43 | Polybutadiene scission with acetic acid | [Pass](https://github.com/Meng-Xiangze/PAGenT/tree/v0.9.1/cases/deepseek-flash-low/first-pass/43) | [Pass](https://github.com/Meng-Xiangze/PAGenT/tree/v0.9.1/cases/GPT6.3-Astra-Low/first-pass/43) |
| 44 | PE thermal oxidation to a hydroperoxide | [Pass](https://github.com/Meng-Xiangze/PAGenT/tree/v0.9.1/cases/deepseek-flash-low/first-pass/44) | [Pass](https://github.com/Meng-Xiangze/PAGenT/tree/v0.9.1/cases/GPT6.3-Astra-Low/first-pass/44) |
| 45 | PE oxidation initiated by tert-butyl hydroperoxide | [Pass](https://github.com/Meng-Xiangze/PAGenT/tree/v0.9.1/cases/deepseek-flash-low/first-pass/45) | [Pass](https://github.com/Meng-Xiangze/PAGenT/tree/v0.9.1/cases/GPT6.3-Astra-Low/first-pass/45) |
| 46 | Tertiary hydroperoxide formation in isotactic PP | [Pass](https://github.com/Meng-Xiangze/PAGenT/tree/v0.9.1/cases/deepseek-flash-low/first-pass/46) | [Pass](https://github.com/Meng-Xiangze/PAGenT/tree/v0.9.1/cases/GPT6.3-Astra-Low/first-pass/46) |
| 47 | Allylic oxidation of natural rubber | [Pass](https://github.com/Meng-Xiangze/PAGenT/tree/v0.9.1/cases/deepseek-flash-low/first-pass/47) | [Pass](https://github.com/Meng-Xiangze/PAGenT/tree/v0.9.1/cases/GPT6.3-Astra-Low/first-pass/47) |
| 48 | Oxidation next to an ether oxygen in PEO | [Pass](https://github.com/Meng-Xiangze/PAGenT/tree/v0.9.1/cases/deepseek-flash-low/first-pass/48) | [Pass](https://github.com/Meng-Xiangze/PAGenT/tree/v0.9.1/cases/GPT6.3-Astra-Low/first-pass/48) |
| 49 | Methine oxidation in PLA | [Pass](https://github.com/Meng-Xiangze/PAGenT/tree/v0.9.1/cases/deepseek-flash-low/first-pass/49) | [Pass](https://github.com/Meng-Xiangze/PAGenT/tree/v0.9.1/cases/GPT6.3-Astra-Low/first-pass/49) |
| 50 | Thermal oxidation of PVC | [Pass](https://github.com/Meng-Xiangze/PAGenT/tree/v0.9.1/cases/deepseek-flash-low/first-pass/50) | [Pass](https://github.com/Meng-Xiangze/PAGenT/tree/v0.9.1/cases/GPT6.3-Astra-Low/first-pass/50) |
| 51 | Oxidation next to nitrogen in nylon 6 | [Pass](https://github.com/Meng-Xiangze/PAGenT/tree/v0.9.1/cases/deepseek-flash-low/first-pass/51) | [Pass](https://github.com/Meng-Xiangze/PAGenT/tree/v0.9.1/cases/GPT6.3-Astra-Low/first-pass/51) |
| 52 | Thermal oxidation of PMMA | [Pass](https://github.com/Meng-Xiangze/PAGenT/tree/v0.9.1/cases/deepseek-flash-low/first-pass/52) | [Pass](https://github.com/Meng-Xiangze/PAGenT/tree/v0.9.1/cases/GPT6.3-Astra-Low/first-pass/52) |
| 53 | Thermal oxidation of a cellulose ring carbon | [Pass](https://github.com/Meng-Xiangze/PAGenT/tree/v0.9.1/cases/deepseek-flash-low/first-pass/53) | [Pass](https://github.com/Meng-Xiangze/PAGenT/tree/v0.9.1/cases/GPT6.3-Astra-Low/first-pass/53) |
| 54 | Oxidative PP scission to a ketone end | [Pass](https://github.com/Meng-Xiangze/PAGenT/tree/v0.9.1/cases/deepseek-flash-low/first-pass/54) | [Pass](https://github.com/Meng-Xiangze/PAGenT/tree/v0.9.1/cases/GPT6.3-Astra-Low/first-pass/54) |
| 55 | Carboxylic acid formation from a PE hydroperoxide | [Pass](https://github.com/Meng-Xiangze/PAGenT/tree/v0.9.1/cases/deepseek-flash-low/first-pass/55) | [Pass](https://github.com/Meng-Xiangze/PAGenT/tree/v0.9.1/cases/GPT6.3-Astra-Low/first-pass/55) |
| 56 | Oxidative release of CO₂ from PE | [Pass](https://github.com/Meng-Xiangze/PAGenT/tree/v0.9.1/cases/deepseek-flash-low/first-pass/56) | [Pass](https://github.com/Meng-Xiangze/PAGenT/tree/v0.9.1/cases/GPT6.3-Astra-Low/first-pass/56) |
| 57 | Oxidative release of formaldehyde from PDMS | [Fail](https://github.com/Meng-Xiangze/PAGenT/tree/v0.9.1/cases/deepseek-flash-low/first-pass/57) → [Pass · R2](https://github.com/Meng-Xiangze/PAGenT/tree/v0.9.1/cases/deepseek-flash-low/corrections/57) | [Pass](https://github.com/Meng-Xiangze/PAGenT/tree/v0.9.1/cases/GPT6.3-Astra-Low/first-pass/57) |
| 58 | Methyl methacrylate release from irradiated PMMA | [Pass](https://github.com/Meng-Xiangze/PAGenT/tree/v0.9.1/cases/deepseek-flash-low/first-pass/58) | [Pass](https://github.com/Meng-Xiangze/PAGenT/tree/v0.9.1/cases/GPT6.3-Astra-Low/first-pass/58) |
| 59 | Photolysis of a PE ketone to vinyl and methyl ketone ends | [Partial](https://github.com/Meng-Xiangze/PAGenT/tree/v0.9.1/cases/deepseek-flash-low/first-pass/59) → [Pass · R1](https://github.com/Meng-Xiangze/PAGenT/tree/v0.9.1/cases/deepseek-flash-low/corrections/59) | [Pass](https://github.com/Meng-Xiangze/PAGenT/tree/v0.9.1/cases/GPT6.3-Astra-Low/first-pass/59) |
| 60 | Photolysis of a PE ketone to acyl and alkyl radicals | [Pass](https://github.com/Meng-Xiangze/PAGenT/tree/v0.9.1/cases/deepseek-flash-low/first-pass/60) | [Pass](https://github.com/Meng-Xiangze/PAGenT/tree/v0.9.1/cases/GPT6.3-Astra-Low/first-pass/60) |
| 61 | Photolysis of a backbone disulfide | [Pass](https://github.com/Meng-Xiangze/PAGenT/tree/v0.9.1/cases/deepseek-flash-low/first-pass/61) | [Pass](https://github.com/Meng-Xiangze/PAGenT/tree/v0.9.1/cases/GPT6.3-Astra-Low/first-pass/61) |
| 62 | UV-induced HCl elimination from PVC | [Pass](https://github.com/Meng-Xiangze/PAGenT/tree/v0.9.1/cases/deepseek-flash-low/first-pass/62) | [Pass](https://github.com/Meng-Xiangze/PAGenT/tree/v0.9.1/cases/GPT6.3-Astra-Low/first-pass/62) |
| 63 | Photochemical release of terephthalic acid from PET | [Pass](https://github.com/Meng-Xiangze/PAGenT/tree/v0.9.1/cases/deepseek-flash-low/first-pass/63) | [Pass](https://github.com/Meng-Xiangze/PAGenT/tree/v0.9.1/cases/GPT6.3-Astra-Low/first-pass/63) |
| 64 | Norrish type I cleavage of PET | [Partial](https://github.com/Meng-Xiangze/PAGenT/tree/v0.9.1/cases/deepseek-flash-low/first-pass/64) → [Partial · R3](https://github.com/Meng-Xiangze/PAGenT/tree/v0.9.1/cases/deepseek-flash-low/corrections/64) | [Pass](https://github.com/Meng-Xiangze/PAGenT/tree/v0.9.1/cases/GPT6.3-Astra-Low/first-pass/64) |
| 65 | Benzylic photooxidation of PS | [Pass](https://github.com/Meng-Xiangze/PAGenT/tree/v0.9.1/cases/deepseek-flash-low/first-pass/65) | [Pass](https://github.com/Meng-Xiangze/PAGenT/tree/v0.9.1/cases/GPT6.3-Astra-Low/first-pass/65) |
| 66 | Peroxide-initiated photooxidation of polyisoprene | [Pass](https://github.com/Meng-Xiangze/PAGenT/tree/v0.9.1/cases/deepseek-flash-low/first-pass/66) | [Pass](https://github.com/Meng-Xiangze/PAGenT/tree/v0.9.1/cases/GPT6.3-Astra-Low/first-pass/66) |
| 67 | Photooxidation of PEO with tert-butyl hydroperoxide | [Pass](https://github.com/Meng-Xiangze/PAGenT/tree/v0.9.1/cases/deepseek-flash-low/first-pass/67) | [Pass](https://github.com/Meng-Xiangze/PAGenT/tree/v0.9.1/cases/GPT6.3-Astra-Low/first-pass/67) |
| 68 | Photooxidation of cellulose with tert-butyl hydroperoxide | [Pass](https://github.com/Meng-Xiangze/PAGenT/tree/v0.9.1/cases/deepseek-flash-low/first-pass/68) | [Pass](https://github.com/Meng-Xiangze/PAGenT/tree/v0.9.1/cases/GPT6.3-Astra-Low/first-pass/68) |
| 69 | Photo-Fries rearrangement of polycarbonate in aqueous acetic acid | [Fail](https://github.com/Meng-Xiangze/PAGenT/tree/v0.9.1/cases/deepseek-flash-low/first-pass/69) → [Pass · R1](https://github.com/Meng-Xiangze/PAGenT/tree/v0.9.1/cases/deepseek-flash-low/corrections/69) | [Pass](https://github.com/Meng-Xiangze/PAGenT/tree/v0.9.1/cases/GPT6.3-Astra-Low/first-pass/69) |
| 70 | Photo-Fries rearrangement in dry polycarbonate | [Fail](https://github.com/Meng-Xiangze/PAGenT/tree/v0.9.1/cases/deepseek-flash-low/first-pass/70) → [Pass · R2](https://github.com/Meng-Xiangze/PAGenT/tree/v0.9.1/cases/deepseek-flash-low/corrections/70) | [Pass](https://github.com/Meng-Xiangze/PAGenT/tree/v0.9.1/cases/GPT6.3-Astra-Low/first-pass/70) |
| 71 | Singlet oxygen addition to polybutadiene | [Pass](https://github.com/Meng-Xiangze/PAGenT/tree/v0.9.1/cases/deepseek-flash-low/first-pass/71) | [Pass](https://github.com/Meng-Xiangze/PAGenT/tree/v0.9.1/cases/GPT6.3-Astra-Low/first-pass/71) |
| 72 | Endoperoxide formation at a diene in PE | [Pass](https://github.com/Meng-Xiangze/PAGenT/tree/v0.9.1/cases/deepseek-flash-low/first-pass/72) | [Pass](https://github.com/Meng-Xiangze/PAGenT/tree/v0.9.1/cases/GPT6.3-Astra-Low/first-pass/72) |
| 73 | Singlet oxygen oxidation of a thioether in PE | [Fail](https://github.com/Meng-Xiangze/PAGenT/tree/v0.9.1/cases/deepseek-flash-low/first-pass/73) → [Partial · R3](https://github.com/Meng-Xiangze/PAGenT/tree/v0.9.1/cases/deepseek-flash-low/corrections/73) | [Pass](https://github.com/Meng-Xiangze/PAGenT/tree/v0.9.1/cases/GPT6.3-Astra-Low/first-pass/73) |
| 74 | Ozonolysis of polybutadiene | [Pass](https://github.com/Meng-Xiangze/PAGenT/tree/v0.9.1/cases/deepseek-flash-low/first-pass/74) | [Pass](https://github.com/Meng-Xiangze/PAGenT/tree/v0.9.1/cases/GPT6.3-Astra-Low/first-pass/74) |
| 75 | Hydroxyl radical attack on PVC | [Pass](https://github.com/Meng-Xiangze/PAGenT/tree/v0.9.1/cases/deepseek-flash-low/first-pass/75) | [Pass](https://github.com/Meng-Xiangze/PAGenT/tree/v0.9.1/cases/GPT6.3-Astra-Low/first-pass/75) |
| 76 | Hydroxyl radical attack on PMMA | [Pass](https://github.com/Meng-Xiangze/PAGenT/tree/v0.9.1/cases/deepseek-flash-low/first-pass/76) | [Pass](https://github.com/Meng-Xiangze/PAGenT/tree/v0.9.1/cases/GPT6.3-Astra-Low/first-pass/76) |
| 77 | Hydroxyl radical attack on nylon 6 | [Pass](https://github.com/Meng-Xiangze/PAGenT/tree/v0.9.1/cases/deepseek-flash-low/first-pass/77) | [Pass](https://github.com/Meng-Xiangze/PAGenT/tree/v0.9.1/cases/GPT6.3-Astra-Low/first-pass/77) |
| 78 | Hydroxyl radical attack on PEO | [Pass](https://github.com/Meng-Xiangze/PAGenT/tree/v0.9.1/cases/deepseek-flash-low/first-pass/78) | [Pass](https://github.com/Meng-Xiangze/PAGenT/tree/v0.9.1/cases/GPT6.3-Astra-Low/first-pass/78) |
| 79 | Hydroxyl radical attack on cellulose | [Pass](https://github.com/Meng-Xiangze/PAGenT/tree/v0.9.1/cases/deepseek-flash-low/first-pass/79) | [Partial](https://github.com/Meng-Xiangze/PAGenT/tree/v0.9.1/cases/GPT6.3-Astra-Low/first-pass/79) → [Pass · R2](https://github.com/Meng-Xiangze/PAGenT/tree/v0.9.1/cases/GPT6.3-Astra-Low/corrections/79) |
| 80 | Hydroxyl radical scission of PP in oxygen-free water | [Pass](https://github.com/Meng-Xiangze/PAGenT/tree/v0.9.1/cases/deepseek-flash-low/first-pass/80) | [Pass](https://github.com/Meng-Xiangze/PAGenT/tree/v0.9.1/cases/GPT6.3-Astra-Low/first-pass/80) |
| 81 | Hydroxyl radical scission of PET in air | [Partial](https://github.com/Meng-Xiangze/PAGenT/tree/v0.9.1/cases/deepseek-flash-low/first-pass/81) → [Pass · R1](https://github.com/Meng-Xiangze/PAGenT/tree/v0.9.1/cases/deepseek-flash-low/corrections/81) | [Pass](https://github.com/Meng-Xiangze/PAGenT/tree/v0.9.1/cases/GPT6.3-Astra-Low/first-pass/81) |
| 82 | Photoinduced superoxide formation by a PE ketone | [Pass](https://github.com/Meng-Xiangze/PAGenT/tree/v0.9.1/cases/deepseek-flash-low/first-pass/82) | [Pass](https://github.com/Meng-Xiangze/PAGenT/tree/v0.9.1/cases/GPT6.3-Astra-Low/first-pass/82) |
| 83 | Superoxide protonation by PLA | [Pass](https://github.com/Meng-Xiangze/PAGenT/tree/v0.9.1/cases/deepseek-flash-low/first-pass/83) | [Pass](https://github.com/Meng-Xiangze/PAGenT/tree/v0.9.1/cases/GPT6.3-Astra-Low/first-pass/83) |
| 84 | PET ester cleavage by superoxide | [Pass](https://github.com/Meng-Xiangze/PAGenT/tree/v0.9.1/cases/deepseek-flash-low/first-pass/84) | [Pass](https://github.com/Meng-Xiangze/PAGenT/tree/v0.9.1/cases/GPT6.3-Astra-Low/first-pass/84) |
| 85 | Hydrogen donation from BHT to a PE peroxyl radical | [Pass](https://github.com/Meng-Xiangze/PAGenT/tree/v0.9.1/cases/deepseek-flash-low/first-pass/85) | [Pass](https://github.com/Meng-Xiangze/PAGenT/tree/v0.9.1/cases/GPT6.3-Astra-Low/first-pass/85) |
| 86 | Trapping of a PE alkyl radical by TEMPO | [Pass](https://github.com/Meng-Xiangze/PAGenT/tree/v0.9.1/cases/deepseek-flash-low/first-pass/86) | [Pass](https://github.com/Meng-Xiangze/PAGenT/tree/v0.9.1/cases/GPT6.3-Astra-Low/first-pass/86) |
| 87 | Hydroperoxide reduction by triphenyl phosphite | [Pass](https://github.com/Meng-Xiangze/PAGenT/tree/v0.9.1/cases/deepseek-flash-low/first-pass/87) | [Pass](https://github.com/Meng-Xiangze/PAGenT/tree/v0.9.1/cases/GPT6.3-Astra-Low/first-pass/87) |
| 88 | Hydroperoxide reduction by dilauryl thiodipropionate | [Pass](https://github.com/Meng-Xiangze/PAGenT/tree/v0.9.1/cases/deepseek-flash-low/first-pass/88) | [Pass](https://github.com/Meng-Xiangze/PAGenT/tree/v0.9.1/cases/GPT6.3-Astra-Low/first-pass/88) |
| 89 | Photoexcitation and recovery of 2-hydroxybenzophenone | [Pass](https://github.com/Meng-Xiangze/PAGenT/tree/v0.9.1/cases/deepseek-flash-low/first-pass/89) | [Pass](https://github.com/Meng-Xiangze/PAGenT/tree/v0.9.1/cases/GPT6.3-Astra-Low/first-pass/89) |

</details>

## Run the workbench

Use Python 3.14 and Node.js 24. [Download the source ZIP](https://github.com/Meng-Xiangze/PAGenT/archive/refs/heads/main.zip) and extract it, or clone the current source without the historical data.

```sh
git clone --depth 1 https://github.com/Meng-Xiangze/PAGenT.git
cd PAGenT
```

In the project directory, create a virtual environment with `python -m venv .venv`. Activate it with `.venv\Scripts\activate.bat` in Windows Command Prompt, `.\.venv\Scripts\Activate.ps1` in PowerShell or `source .venv/bin/activate` on macOS and Linux.

```sh
python -m pip install -r requirements.txt
npm --prefix workbench/frontend ci
npm --prefix workbench/frontend run build
python PAGenT.py
```

On subsequent launches, run **`python PAGenT.py`** in the same environment. The workbench opens in your browser. If its usual port is busy, it picks an available one. Starting it again opens the existing workspace.

1. In **Settings**, choose **ChatGPT** to sign in through your browser or **API key** for DeepSeek and compatible services. Select a model and reasoning level, then **Save and use**.
2. Describe your material, conditions and observation. You can attach a structure with the drawing tool. Sending a request uses the selected provider.
3. Open **Mechanism** to inspect the starting material and individual steps. Select a molecule for a 3D view. Export HTML to share a self-contained report.

Language, unsent drafts and research history stay in your local workspace. Use `--data PATH` for a separate workspace. Local quantum chemistry uses an optional [DFT environment](dft/README.md).

## How the agent works

| Question | Operation |
| --- | --- |
| What material is present? | The agent specifies molecules, electronic states, repeat units, continuation ports and available supplies. A sampled copolymer or network retains its neighbours after withdrawal. |
| What can change? | Ten topology primitives check chemical edits. Absorption, intersystem crossing and relaxation have their own electronic records. |
| What evidence would help? | The agent can inspect a conformation, compare reference data, preview a small model or request an independent PySCF calculation. |
| What accounts for the product? | The engine checks the declared endpoint against the final pool and traces contributing events through the path. |

## Source map

| Area | Responsibility |
| --- | --- |
| [Agent](mechanism_agent/README.md) | Conversation, tool selection, commitment and withdrawal |
| [Engine](mechanism/README.md) | Graph edits, electronic events, material identity and expansion |
| [Evidence](evidence/README.md) · [DFT](dft/README.md) | Calculation data, stationary points, paths, scans and uncertainty |
| [Workbench](workbench/README.md) | Model connections, drawing, interactive molecular views and reports |
| [Software tests](test/README.md) | Implementation checks |
