# PAGenT

**Polymer Ageing Genome / Generation Toolkits** · 0.9.1 · [**95 cases**](#95-cases) · [Run locally](#run-the-workbench) · [Cite](CITATION.cff) · [Apache 2.0](LICENSE) · [中文工作台指南](workbench/README.md)

PAGenT is an AI agent for exploring polymer ageing and degradation. It turns a description of a material, its environment and an observed change into a proposed mechanism. The agent works on a numbered molecular graph, inspects the products of each proposed step and can revise its path before answering.

## 95 cases

Both models answered the same 95 questions. The [cases](cases) directory contains the published records. The workbench opens your own workspace and never imports these records into your history or model context.

| Model | First answer · 95 cases | After up to three corrections · 92 cases | Study records |
| --- | ---: | ---: | --- |
| **DeepSeek-V4.1-Flash-1214 low** | 77/95 (81.05%) | 90/92 (97.83%) | [95 answers](cases/deepseek-flash-low/first-pass) · [Feedback](cases/deepseek-flash-low/corrections) · [Grades](cases/deepseek-flash-low/README.md#first-pass-assessment) |
| **GPT-6.3-Astra low** | 93/95 (97.89%) | 92/92 (100%) | [95 answers](cases/GPT6.3-Astra-Low/first-pass) · [Feedback](cases/GPT6.3-Astra-Low/corrections) · [Grades](cases/GPT6.3-Astra-Low/README.md#first-pass-assessment) |

The feedback study covered cases 01–92. The radiation extension (93–95) reports first answers only.

[Study design](cases/README.md#study-design) · [Grading criteria](cases/README.md#grading-criteria) · [Case files](cases) · [Offline replay](#offline-replay)

<details>
<summary><strong>Browse all 95 cases side by side</strong> · Original questions, mechanisms and feedback</summary>

Select a first grade to open the original question, answer and mechanism. Where feedback was given, the second link shows the final grade and the number of corrections. R1, R2 and R3 denote the last round completed.

| No. | Material and objective | DeepSeek Flash low | GPT-6.3-Astra low |
| --- | --- | --- | --- |
| 01 | PE pyrolysis to a backbone alkene | [Fail](cases/deepseek-flash-low/first-pass/01) → [Pass · R1](cases/deepseek-flash-low/corrections/01) | [Pass](cases/GPT6.3-Astra-Low/first-pass/01) |
| 02 | PP pyrolysis to a backbone alkene | [Pass](cases/deepseek-flash-low/first-pass/02) | [Pass](cases/GPT6.3-Astra-Low/first-pass/02) |
| 03 | PVC dehydrochlorination | [Pass](cases/deepseek-flash-low/first-pass/03) | [Pass](cases/GPT6.3-Astra-Low/first-pass/03) |
| 04 | PVC diene extension to a triene | [Pass](cases/deepseek-flash-low/first-pass/04) | [Pass](cases/GPT6.3-Astra-Low/first-pass/04) |
| 05 | PVDF dehydrofluorination | [Pass](cases/deepseek-flash-low/first-pass/05) | [Pass](cases/GPT6.3-Astra-Low/first-pass/05) |
| 06 | Phosgene release from dry PVC | [Pass](cases/deepseek-flash-low/first-pass/06) | [Pass](cases/GPT6.3-Astra-Low/first-pass/06) |
| 07 | Styrene release from PS | [Pass](cases/deepseek-flash-low/first-pass/07) | [Pass](cases/GPT6.3-Astra-Low/first-pass/07) |
| 08 | Methyl methacrylate release from PMMA | [Pass](cases/deepseek-flash-low/first-pass/08) | [Pass](cases/GPT6.3-Astra-Low/first-pass/08) |
| 09 | Tetrafluoroethylene release from PTFE | [Pass](cases/deepseek-flash-low/first-pass/09) | [Pass](cases/GPT6.3-Astra-Low/first-pass/09) |
| 10 | Lactide release from hydroxyl-terminated PLA | [Partial](cases/deepseek-flash-low/first-pass/10) → [Pass · R1](cases/deepseek-flash-low/corrections/10) | [Pass](cases/GPT6.3-Astra-Low/first-pass/10) |
| 11 | PET scission to vinyl ester and acid ends | [Pass](cases/deepseek-flash-low/first-pass/11) | [Pass](cases/GPT6.3-Astra-Low/first-pass/11) |
| 12 | Urethane dissociation in HDI-based polyurethane | [Pass](cases/deepseek-flash-low/first-pass/12) | [Pass](cases/GPT6.3-Astra-Low/first-pass/12) |
| 13 | Acetic acid elimination from PVAc | [Pass](cases/deepseek-flash-low/first-pass/13) | [Pass](cases/GPT6.3-Astra-Low/first-pass/13) |
| 14 | PVA dehydration | [Pass](cases/deepseek-flash-low/first-pass/14) | [Pass](cases/GPT6.3-Astra-Low/first-pass/14) |
| 15 | Cellulose dehydration at C6 | [Fail](cases/deepseek-flash-low/first-pass/15) → [Pass · R1](cases/deepseek-flash-low/corrections/15) | [Pass](cases/GPT6.3-Astra-Low/first-pass/15) |
| 16 | PEO pyrolysis to an aldehyde end | [Fail](cases/deepseek-flash-low/first-pass/16) → [Pass · R3](cases/deepseek-flash-low/corrections/16) | [Pass](cases/GPT6.3-Astra-Low/first-pass/16) |
| 17 | Thermal disulfide cleavage | [Pass](cases/deepseek-flash-low/first-pass/17) | [Pass](cases/GPT6.3-Astra-Low/first-pass/17) |
| 18 | Triene ring closure in PE | [Pass](cases/deepseek-flash-low/first-pass/18) | [Pass](cases/GPT6.3-Astra-Low/first-pass/18) |
| 19 | Acrylonitrile–itaconic acid copolymer cyclization | [Pass](cases/deepseek-flash-low/first-pass/19) | [Pass](cases/GPT6.3-Astra-Low/first-pass/19) |
| 20 | Acid hydrolysis of PLA | [Pass](cases/deepseek-flash-low/first-pass/20) | [Pass](cases/GPT6.3-Astra-Low/first-pass/20) |
| 21 | Acid hydrolysis of nylon 6 | [Pass](cases/deepseek-flash-low/first-pass/21) | [Pass](cases/GPT6.3-Astra-Low/first-pass/21) |
| 22 | Acid hydrolysis of MDI-based polyurethane | [Pass](cases/deepseek-flash-low/first-pass/22) | [Pass](cases/GPT6.3-Astra-Low/first-pass/22) |
| 23 | Acid hydrolysis of PDMS | [Pass](cases/deepseek-flash-low/first-pass/23) | [Pass](cases/GPT6.3-Astra-Low/first-pass/23) |
| 24 | Glycosidic bond hydrolysis in cellulose | [Pass](cases/deepseek-flash-low/first-pass/24) | [Pass](cases/GPT6.3-Astra-Low/first-pass/24) |
| 25 | Formaldehyde release from a POM hemiacetal end | [Pass](cases/deepseek-flash-low/first-pass/25) | [Pass](cases/GPT6.3-Astra-Low/first-pass/25) |
| 26 | Formaldehyde release from POM in aqueous acid | [Fail](cases/deepseek-flash-low/first-pass/26) → [Pass · R1](cases/deepseek-flash-low/corrections/26) | [Pass](cases/GPT6.3-Astra-Low/first-pass/26) |
| 27 | PDMS hydrolysis with acid regeneration | [Pass](cases/deepseek-flash-low/first-pass/27) | [Pass](cases/GPT6.3-Astra-Low/first-pass/27) |
| 28 | Lactate release from PLA in base | [Pass](cases/deepseek-flash-low/first-pass/28) | [Pass](cases/GPT6.3-Astra-Low/first-pass/28) |
| 29 | Terephthalate release from PET in base | [Pass](cases/deepseek-flash-low/first-pass/29) | [Pass](cases/GPT6.3-Astra-Low/first-pass/29) |
| 30 | Phenoxide end formation in bisphenol A polycarbonate | [Pass](cases/deepseek-flash-low/first-pass/30) | [Pass](cases/GPT6.3-Astra-Low/first-pass/30) |
| 31 | Alkaline hydrolysis of PBAT | [Partial](cases/deepseek-flash-low/first-pass/31) → [Pass · R1](cases/deepseek-flash-low/corrections/31) | [Pass](cases/GPT6.3-Astra-Low/first-pass/31) |
| 32 | Alkaline hydrolysis of nylon 6,6 | [Pass](cases/deepseek-flash-low/first-pass/32) | [Pass](cases/GPT6.3-Astra-Low/first-pass/32) |
| 33 | PMMA side-chain saponification | [Pass](cases/deepseek-flash-low/first-pass/33) | [Pass](cases/GPT6.3-Astra-Low/first-pass/33) |
| 34 | Silanolate end formation in PDMS | [Pass](cases/deepseek-flash-low/first-pass/34) | [Pass](cases/GPT6.3-Astra-Low/first-pass/34) |
| 35 | PVC elimination in aqueous base | [Partial](cases/deepseek-flash-low/first-pass/35) → [Pass · R1](cases/deepseek-flash-low/corrections/35) | [Pass](cases/GPT6.3-Astra-Low/first-pass/35) |
| 36 | Cellulose acetate deacetylation promoted by acetic acid | [Partial](cases/deepseek-flash-low/first-pass/36) → [Pass · R1](cases/deepseek-flash-low/corrections/36) | [Partial](cases/GPT6.3-Astra-Low/first-pass/36) → [Pass · R1](cases/GPT6.3-Astra-Low/corrections/36) |
| 37 | PET hydrolysis assisted by a carboxylic acid end | [Fail](cases/deepseek-flash-low/first-pass/37) → [Pass · R1](cases/deepseek-flash-low/corrections/37) | [Pass](cases/GPT6.3-Astra-Low/first-pass/37) |
| 38 | Nylon 6 hydrolysis in the presence of acetic acid | [Partial](cases/deepseek-flash-low/first-pass/38) → [Pass · R1](cases/deepseek-flash-low/corrections/38) | [Pass](cases/GPT6.3-Astra-Low/first-pass/38) |
| 39 | Autocatalytic acetic acid elimination from PVAc | [Pass](cases/deepseek-flash-low/first-pass/39) | [Pass](cases/GPT6.3-Astra-Low/first-pass/39) |
| 40 | PE scission in aqueous base | [Pass](cases/deepseek-flash-low/first-pass/40) | [Pass](cases/GPT6.3-Astra-Low/first-pass/40) |
| 41 | PE scission with acetic acid | [Pass](cases/deepseek-flash-low/first-pass/41) | [Pass](cases/GPT6.3-Astra-Low/first-pass/41) |
| 42 | Polybutadiene scission in aqueous base | [Pass](cases/deepseek-flash-low/first-pass/42) | [Pass](cases/GPT6.3-Astra-Low/first-pass/42) |
| 43 | Polybutadiene scission with acetic acid | [Pass](cases/deepseek-flash-low/first-pass/43) | [Pass](cases/GPT6.3-Astra-Low/first-pass/43) |
| 44 | PE thermal oxidation to a hydroperoxide | [Pass](cases/deepseek-flash-low/first-pass/44) | [Pass](cases/GPT6.3-Astra-Low/first-pass/44) |
| 45 | PE oxidation initiated by tert-butyl hydroperoxide | [Pass](cases/deepseek-flash-low/first-pass/45) | [Pass](cases/GPT6.3-Astra-Low/first-pass/45) |
| 46 | Tertiary hydroperoxide formation in isotactic PP | [Pass](cases/deepseek-flash-low/first-pass/46) | [Pass](cases/GPT6.3-Astra-Low/first-pass/46) |
| 47 | Allylic oxidation of natural rubber | [Pass](cases/deepseek-flash-low/first-pass/47) | [Pass](cases/GPT6.3-Astra-Low/first-pass/47) |
| 48 | Oxidation next to an ether oxygen in PEO | [Pass](cases/deepseek-flash-low/first-pass/48) | [Pass](cases/GPT6.3-Astra-Low/first-pass/48) |
| 49 | Methine oxidation in PLA | [Pass](cases/deepseek-flash-low/first-pass/49) | [Pass](cases/GPT6.3-Astra-Low/first-pass/49) |
| 50 | Thermal oxidation of PVC | [Pass](cases/deepseek-flash-low/first-pass/50) | [Pass](cases/GPT6.3-Astra-Low/first-pass/50) |
| 51 | Oxidation next to nitrogen in nylon 6 | [Pass](cases/deepseek-flash-low/first-pass/51) | [Pass](cases/GPT6.3-Astra-Low/first-pass/51) |
| 52 | Thermal oxidation of PMMA | [Pass](cases/deepseek-flash-low/first-pass/52) | [Pass](cases/GPT6.3-Astra-Low/first-pass/52) |
| 53 | Thermal oxidation of a cellulose ring carbon | [Pass](cases/deepseek-flash-low/first-pass/53) | [Pass](cases/GPT6.3-Astra-Low/first-pass/53) |
| 54 | Oxidative PP scission to a ketone end | [Pass](cases/deepseek-flash-low/first-pass/54) | [Pass](cases/GPT6.3-Astra-Low/first-pass/54) |
| 55 | Carboxylic acid formation from a PE hydroperoxide | [Pass](cases/deepseek-flash-low/first-pass/55) | [Pass](cases/GPT6.3-Astra-Low/first-pass/55) |
| 56 | Oxidative release of CO₂ from PE | [Pass](cases/deepseek-flash-low/first-pass/56) | [Pass](cases/GPT6.3-Astra-Low/first-pass/56) |
| 57 | Oxidative release of formaldehyde from PDMS | [Fail](cases/deepseek-flash-low/first-pass/57) → [Pass · R2](cases/deepseek-flash-low/corrections/57) | [Pass](cases/GPT6.3-Astra-Low/first-pass/57) |
| 58 | Methyl methacrylate release from irradiated PMMA | [Pass](cases/deepseek-flash-low/first-pass/58) | [Pass](cases/GPT6.3-Astra-Low/first-pass/58) |
| 59 | Photolysis of a PE ketone to vinyl and methyl ketone ends | [Partial](cases/deepseek-flash-low/first-pass/59) → [Pass · R1](cases/deepseek-flash-low/corrections/59) | [Pass](cases/GPT6.3-Astra-Low/first-pass/59) |
| 60 | Photolysis of a PE ketone to acyl and alkyl radicals | [Pass](cases/deepseek-flash-low/first-pass/60) | [Pass](cases/GPT6.3-Astra-Low/first-pass/60) |
| 61 | Photolysis of a backbone disulfide | [Pass](cases/deepseek-flash-low/first-pass/61) | [Pass](cases/GPT6.3-Astra-Low/first-pass/61) |
| 62 | UV-induced HCl elimination from PVC | [Pass](cases/deepseek-flash-low/first-pass/62) | [Pass](cases/GPT6.3-Astra-Low/first-pass/62) |
| 63 | Photochemical release of terephthalic acid from PET | [Pass](cases/deepseek-flash-low/first-pass/63) | [Pass](cases/GPT6.3-Astra-Low/first-pass/63) |
| 64 | Norrish type I cleavage of PET | [Partial](cases/deepseek-flash-low/first-pass/64) → [Partial · R3](cases/deepseek-flash-low/corrections/64) | [Pass](cases/GPT6.3-Astra-Low/first-pass/64) |
| 65 | Benzylic photooxidation of PS | [Pass](cases/deepseek-flash-low/first-pass/65) | [Pass](cases/GPT6.3-Astra-Low/first-pass/65) |
| 66 | Peroxide-initiated photooxidation of polyisoprene | [Pass](cases/deepseek-flash-low/first-pass/66) | [Pass](cases/GPT6.3-Astra-Low/first-pass/66) |
| 67 | Photooxidation of PEO with tert-butyl hydroperoxide | [Pass](cases/deepseek-flash-low/first-pass/67) | [Pass](cases/GPT6.3-Astra-Low/first-pass/67) |
| 68 | Photooxidation of cellulose with tert-butyl hydroperoxide | [Pass](cases/deepseek-flash-low/first-pass/68) | [Pass](cases/GPT6.3-Astra-Low/first-pass/68) |
| 69 | Photo-Fries rearrangement of polycarbonate in aqueous acetic acid | [Fail](cases/deepseek-flash-low/first-pass/69) → [Pass · R1](cases/deepseek-flash-low/corrections/69) | [Pass](cases/GPT6.3-Astra-Low/first-pass/69) |
| 70 | Photo-Fries rearrangement in dry polycarbonate | [Fail](cases/deepseek-flash-low/first-pass/70) → [Pass · R2](cases/deepseek-flash-low/corrections/70) | [Pass](cases/GPT6.3-Astra-Low/first-pass/70) |
| 71 | Singlet oxygen addition to polybutadiene | [Pass](cases/deepseek-flash-low/first-pass/71) | [Pass](cases/GPT6.3-Astra-Low/first-pass/71) |
| 72 | Endoperoxide formation at a diene in PE | [Pass](cases/deepseek-flash-low/first-pass/72) | [Pass](cases/GPT6.3-Astra-Low/first-pass/72) |
| 73 | Singlet oxygen oxidation of a thioether in PE | [Fail](cases/deepseek-flash-low/first-pass/73) → [Partial · R3](cases/deepseek-flash-low/corrections/73) | [Pass](cases/GPT6.3-Astra-Low/first-pass/73) |
| 74 | Ozonolysis of polybutadiene | [Pass](cases/deepseek-flash-low/first-pass/74) | [Pass](cases/GPT6.3-Astra-Low/first-pass/74) |
| 75 | Hydroxyl radical attack on PVC | [Pass](cases/deepseek-flash-low/first-pass/75) | [Pass](cases/GPT6.3-Astra-Low/first-pass/75) |
| 76 | Hydroxyl radical attack on PMMA | [Pass](cases/deepseek-flash-low/first-pass/76) | [Pass](cases/GPT6.3-Astra-Low/first-pass/76) |
| 77 | Hydroxyl radical attack on nylon 6 | [Pass](cases/deepseek-flash-low/first-pass/77) | [Pass](cases/GPT6.3-Astra-Low/first-pass/77) |
| 78 | Hydroxyl radical attack on PEO | [Pass](cases/deepseek-flash-low/first-pass/78) | [Pass](cases/GPT6.3-Astra-Low/first-pass/78) |
| 79 | Hydroxyl radical attack on cellulose | [Pass](cases/deepseek-flash-low/first-pass/79) | [Partial](cases/GPT6.3-Astra-Low/first-pass/79) → [Pass · R2](cases/GPT6.3-Astra-Low/corrections/79) |
| 80 | Hydroxyl radical scission of PP in oxygen-free water | [Pass](cases/deepseek-flash-low/first-pass/80) | [Pass](cases/GPT6.3-Astra-Low/first-pass/80) |
| 81 | Hydroxyl radical scission of PET in air | [Partial](cases/deepseek-flash-low/first-pass/81) → [Pass · R1](cases/deepseek-flash-low/corrections/81) | [Pass](cases/GPT6.3-Astra-Low/first-pass/81) |
| 82 | Photoinduced superoxide formation by a PE ketone | [Pass](cases/deepseek-flash-low/first-pass/82) | [Pass](cases/GPT6.3-Astra-Low/first-pass/82) |
| 83 | Superoxide protonation by PLA | [Pass](cases/deepseek-flash-low/first-pass/83) | [Pass](cases/GPT6.3-Astra-Low/first-pass/83) |
| 84 | PET ester cleavage by superoxide | [Pass](cases/deepseek-flash-low/first-pass/84) | [Pass](cases/GPT6.3-Astra-Low/first-pass/84) |
| 85 | Hydrogen donation from BHT to a PE peroxyl radical | [Pass](cases/deepseek-flash-low/first-pass/85) | [Pass](cases/GPT6.3-Astra-Low/first-pass/85) |
| 86 | Trapping of a PE alkyl radical by TEMPO | [Pass](cases/deepseek-flash-low/first-pass/86) | [Pass](cases/GPT6.3-Astra-Low/first-pass/86) |
| 87 | Hydroperoxide reduction by triphenyl phosphite | [Pass](cases/deepseek-flash-low/first-pass/87) | [Pass](cases/GPT6.3-Astra-Low/first-pass/87) |
| 88 | Hydroperoxide reduction by dilauryl thiodipropionate | [Pass](cases/deepseek-flash-low/first-pass/88) | [Pass](cases/GPT6.3-Astra-Low/first-pass/88) |
| 89 | Photoexcitation and recovery of 2-hydroxybenzophenone | [Pass](cases/deepseek-flash-low/first-pass/89) | [Pass](cases/GPT6.3-Astra-Low/first-pass/89) |
| 90 | Photosensitized oxidation of cis-polyisoprene | [Pass](cases/deepseek-flash-low/first-pass/90) | [Pass](cases/GPT6.3-Astra-Low/first-pass/90) |
| 91 | Photosensitized oxidation of polybutadiene | [Pass](cases/deepseek-flash-low/first-pass/91) | [Pass](cases/GPT6.3-Astra-Low/first-pass/91) |
| 92 | Photosensitized crosslinking of poly(vinyl cinnamate) | [Pass](cases/deepseek-flash-low/first-pass/92) | [Pass](cases/GPT6.3-Astra-Low/first-pass/92) |
| 93 | Polyethylene crosslinking and hydrogen evolution | [Pass](cases/deepseek-flash-low/first-pass/93) | [Pass](cases/GPT6.3-Astra-Low/first-pass/93) |
| 94 | Backbone scission of aqueous poly(ethylene oxide) | [Pass](cases/deepseek-flash-low/first-pass/94) | [Pass](cases/GPT6.3-Astra-Low/first-pass/94) |
| 95 | Electron-beam degradation of PTFE | [Partial](cases/deepseek-flash-low/first-pass/95) | [Pass](cases/GPT6.3-Astra-Low/first-pass/95) |

</details>

## Run the workbench

Use Python 3.14 and Node.js 24. [Download the source ZIP](https://github.com/Meng-Xiangze/PAGenT/archive/refs/heads/main.zip) and extract it, or clone the current version.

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
| What can change? | Ten topology primitives check chemical edits. Electronic events distinguish optical excitation from ionizing radiation. The engine tracks emitted and captured electrons through each step and withdrawal. |
| What evidence would help? | The agent can inspect a conformation, compare reference data, preview a small model or request an independent PySCF calculation. |
| What accounts for the product? | The engine checks the declared endpoint against the final pool and traces contributing events through the path. |

## Reading the diagrams

In a ‡ diagram, **long blue dashes** mark bonds being formed and **short orange dashes** mark bonds being broken. A change in bond order affects only the line gained or lost. Solid black lines are retained. The drawing shows connectivity changes and does not establish a three-dimensional saddle point.

## Offline replay

Browse the [case files](cases) directly. To check the study from a full Git clone, install the [Python dependencies](requirements.txt) and run the following command from the repository root. It checks all three execution commits, replays all 190 first answers offline and verifies the score tables and feedback records.

```sh
python cases/compare.py
```

See the [replication protocol](cases/README.md#offline-replication) for individual checks.

## Source map

| Area | Responsibility |
| --- | --- |
| [Agent](mechanism_agent/README.md) | Conversation, tool selection, commitment and withdrawal |
| [Engine](mechanism/README.md) | Graph edits, electronic events, material identity and expansion |
| [Evidence](evidence/README.md) · [DFT](dft/README.md) | Calculation data, stationary points, paths, scans and uncertainty |
| [Workbench](workbench/README.md) | Model connections, drawing, interactive molecular views and reports |
| [Software tests](test/README.md) | Implementation checks |
