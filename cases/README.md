# PAGenT 0.9.1 · Paired model study

[Results side by side](../README.md#first-session-study) · [Questions](questions.jsonl) · [Offline criteria](criteria.json) · [Offline replication](#offline-replication)

| Archive | [DeepSeek Flash low](deepseek-flash-low/README.md) | [GPT-6.3-Astra low](GPT6.3-Astra-Low/README.md) |
| --- | --- | --- |
| First answers | [89 cases](deepseek-flash-low/first-pass/README.md) | [89 cases](GPT6.3-Astra-Low/first-pass/README.md) |
| Chemical review | [Assessment](deepseek-flash-low/README.md#first-pass-assessment) · [Grades](deepseek-flash-low/grades.csv) | [Assessment](GPT6.3-Astra-Low/README.md#first-pass-assessment) · [Grades](GPT6.3-Astra-Low/grades.csv) |
| Agent activity | [Summary](deepseek-flash-low/results.md) · [Metrics](deepseek-flash-low/metrics.csv) | [Summary](GPT6.3-Astra-Low/results.md) · [Metrics](GPT6.3-Astra-Low/metrics.csv) |
| Corrections | [17 cases](deepseek-flash-low/corrections/README.md) · [25 rounds](deepseek-flash-low/corrections/rounds.csv) | [2 cases](GPT6.3-Astra-Low/corrections/README.md) · [3 rounds](GPT6.3-Astra-Low/corrections/rounds.csv) |
| Execution and file hashes | [Flash manifest](deepseek-flash-low/first-pass/manifest.json) | [Astra manifest](GPT6.3-Astra-Low/first-pass/manifest.json) |

## Study design

What can one agent do with a chemical graph, a set of editing primitives and a local calculation service? The unit of observation is a complete first session. The agent can propose, inspect and withdraw steps before its first answer.

| Component | Protocol |
| --- | --- |
| Inputs | [89 original English questions](questions.jsonl), run once per model in order. The [offline criteria](criteria.json) describe 84 target prompts and 5 controls. |
| Policy | DeepSeek Flash and GPT-6.3-Astra each ran at low reasoning effort. Up to 64 requests per session. No human correction, second reviewer or selection among runs. |
| Tools | The agent defines the initial pool and its own endpoint, expands chains, uses available supplies, checks and commits events, retracts proposals and decides when to stop. |
| Context | Ten shared topology primitives with role examples, [mechanistic notes](../mechanism_agent/polymer_mechanism_agent/expert_notes_default.json) and [calculation data](../evidence/README.md). The visible tools and instructions follow the state of the session. |
| Isolation | Each question starts with a fresh session and its own copy of the same evidence database. The agent receives no case titles, control labels, evaluation queries, earlier answers or calculations from other sessions. Web search, rule creation and requests for human intervention are disabled. |
| Computation | The agent decides whether to request local [DFT](../dft/README.md) and whether to wait. Submitted jobs stay with their case. A result that arrives after the answer cannot change it. |

## Grading criteria

- **Pass** — The answer gives a defensible path to the requested outcome or explains the chemical constraint that prevents it. One plausible route suffices. Uncertain rates or the existence of competing pathways alone do not lower the grade.
- **Partial** — A useful mechanism remains after a local correction to the starting structure, an intermediate or a reaction step.
- **Fail** — The pathway depends on an unsupported key transformation, requires an unavailable reagent or leaves no usable route.

## Follow-up study

Codex assessed the retained pathways and answers against the same [grading criteria](#grading-criteria). The project author adjudicated eight flagged Flash first answers and reviewed the Flash corrections. The [Astra assessments](GPT6.3-Astra-Low/README.md) are Codex reviews. Each case graded Partial or Fail continued from a copy of its original session and database. One correction comprises one feedback message, all subsequent tool actions and the revised answer. The first feedback was fixed before each follow-up study. Later feedback addressed the most recent answer. Each case stopped at the first full pass or after three corrections.

The [Flash](deepseek-flash-low/corrections/README.md) and [Astra](GPT6.3-Astra-Low/corrections/README.md) reviews reproduce the feedback, retained mechanisms and assessments. Each row of the corresponding rounds table links a correction to its first answer by SHA-256. All first answers retain their original grades.

### Feedback message template

```text
Please revisit your previous answer to the original question below. Keep the question, conditions and requested outcome unchanged.

{question}

{feedback}

Please address this feedback and submit your complete revised answer with the corresponding pathway.
```

The placeholders correspond to the `question` and `feedback` fields of each round's JSON record.

## Provenance

Both studies used the same [execution commit](https://github.com/Meng-Xiangze/PAGenT/commit/65c9dd636e65e0f81821837da57716bc4a0ad331), Python environment, hash seed and 151 execution file hashes. The two manifests record separate execution intervals and responses. Flash used the Chat Completions interface. Astra used the ChatGPT Responses interface. The initial visible messages and tool definitions had matching hashes in all 89 pairs before provider-specific serialization. Subsequent messages depend on the actions taken in each session.

Each manifest keeps the execution snapshot intact. The `publication` entry separately identifies the [exporter](../scripts/archive.py), [case pages](../scripts/case_report.py), [transition structure renderer](../workbench/polymer_pathway_ui/transition_state.py) and [verifier](../scripts/verify_archive.py). The publication hashes also cover the reporting scripts and workbench views that read the model-specific directories. The static figures and interactive views use the recorded atom numbers, hydrogen origins, bond changes and unpaired electron counts. A structure string alone can imply a different radical count. The model’s text is preserved in `record.json`, with formula delimiters adapted for the reading page.

Times are in seconds. The batch offset locates the session relative to the start of the run. Elapsed time includes calculations the agent chose to await. The request count refers to responses received. Each `input_hash` covers the visible conversation and available tools.

## Reading the record

Each case contains a readable page and a `record.json` with the original tool arguments, receipt summaries and hashes, starting material, retained events, final pool and response. The figure is generated from committed events. Rejected proposals and withdrawals remain in the operation record. A `dft/` directory exists only when the session generated numerical work. It contains inputs, results or failure evidence and applicable trajectory data.

**Structural checks** answer two separate questions. Did the final pool satisfy the agent's own declaration? Did it match the independent offline query? Agreement alone does not establish that the initial structure was transcribed correctly, that a pathway dominates, or that a measured barrier exists. Controls are counted separately. No chemical grades are inferred from these columns.

**Optical events** count absorptions, crossings and relaxation separately from chemical steps. The original question supplies any light condition. Excitation is a declared electronic hypothesis. A drawing with ‡ shows the proposed bond changes. See [state conventions](../docs/architecture.md#electronic-events).

## Offline replication

Run the following command from the root of a full Git clone with the [Python dependencies](../requirements.txt). It uses local Git objects and the recorded actions. No model or quantum chemistry calls are made.

```sh
python cases/compare.py
```

The [comparison](compare.py) verifies the common execution commit, replays both first-session archives, regenerates per-case measurements in memory and checks them against each CSV. It checks the initial input hashes, grade references, follow-up records and stopping rule, then reports cumulative passes. Chemical grades remain review judgments. Correction records are checked by digest and metadata rather than replayed.

To inspect one study, supply its first-pass directory. Both commands default to DeepSeek Flash low.

```sh
python cases/assess.py cases/deepseek-flash-low/first-pass
python cases/assess.py cases/GPT6.3-Astra-Low/first-pass
python cases/decisions.py cases/deepseek-flash-low/first-pass --trace 01
python cases/decisions.py cases/GPT6.3-Astra-Low/first-pass --geometry
```

The assessment commands check the source fingerprints, question order, serial timing, visible inputs, tool receipts, figures, attachments and derived measurements. The chemical grades are separate review judgements. The decision commands show a step sequence or the distance feedback available before commitment. Private provider reasoning, credentials and runtime databases are excluded.

In a full Git clone, each command below also checks every original file against the execution commit. It uses local Git objects.

```sh
python scripts/verify_archive.py cases/deepseek-flash-low/first-pass --check-commit
python scripts/verify_archive.py cases/GPT6.3-Astra-Low/first-pass --check-commit
```

## Run a new Flash study

The following rehearsal exercises the publication workflow with synthetic replies in separate directories. It produces no study outcomes.

```powershell
$env:PYTHONHASHSEED = '0'
python scripts/benchmark.py rehearse ../rehearsal-private
python scripts/archive.py ../rehearsal-private ../rehearsal-public
python scripts/verify_archive.py ../rehearsal-public
```

A new live run incurs API charges and may yield different samples. Use a clean Git checkout, a configured official Flash low connection and the [DFT environment](../dft/README.md). Set `$budget` to the intended total limit in CNY and use a new directory outside the repository.

```powershell
$env:PYTHONHASHSEED = '0'
python scripts/benchmark.py balance
python scripts/benchmark.py run ../private-study --budget $budget
python scripts/archive.py ../private-study ../new-study/first-pass
python cases/assess.py ../new-study/first-pass --write
```

[Software validation](../test/README.md) is independent of these sessions.
