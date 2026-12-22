# PAGenT 0.9.1 · Paired model study

[Results side by side](../README.md#first-session-study) · [Questions](questions.jsonl) · [Offline criteria](criteria.json) · [Offline replication](#offline-replication)

| Archive | DeepSeek Flash low | GPT-6.3-Astra low |
| --- | --- | --- |
| First answers | [89 cases](first-pass/README.md) | [89 cases](astra/first-pass/README.md) |
| Chemical review | [Assessment](grading.md) · [Grades](grades.csv) | [Assessment](astra/README.md#first-pass-assessment) · [Grades](astra/grades.csv) |
| Agent activity | [Summary](results.md) · [Metrics](metrics.csv) | [Summary](astra/README.md#agent-activity) · [Metrics](astra/metrics.csv) |
| Corrections | [17 cases](corrections/README.md) · [25 rounds](corrections/rounds.csv) | [2 cases](astra/corrections/README.md) · [3 rounds](astra/corrections/rounds.csv) |
| Execution and file hashes | [Flash manifest](first-pass/manifest.json) | [Astra manifest](astra/first-pass/manifest.json) |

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

## Follow-up study

Codex assessed the retained pathways and answers against the same [grading criteria](grading.md#grading-criteria). The project author adjudicated eight flagged Flash first answers and reviewed the Flash corrections. The [Astra assessments](astra/README.md) are Codex reviews. Each case graded Partial or Fail continued from a copy of its original session and database. One correction comprises one feedback message, all subsequent tool actions and the revised answer. The first feedback was fixed before each follow-up study. Later feedback addressed the most recent answer. Each case stopped at the first full pass or after three corrections.

The [Flash](corrections/README.md) and [Astra](astra/corrections/README.md) reviews reproduce the feedback, retained mechanisms and assessments. Each row of the corresponding rounds table links a correction to its first answer by SHA-256. All first answers retain their original grades.

## Provenance

Both studies used the same [execution commit](https://github.com/Meng-Xiangze/PAGenT/commit/65c9dd636e65e0f81821837da57716bc4a0ad331), Python environment, hash seed and 151 execution file hashes. The two manifests record separate execution intervals and responses. Flash used the Chat Completions interface. Astra used the ChatGPT Responses interface. The initial visible messages and tool definitions had matching hashes in all 89 pairs before provider-specific serialization. Subsequent messages depend on the actions taken in each session.

Each manifest keeps the execution snapshot intact. The `publication` entry separately identifies the [exporter](../scripts/archive.py), [case pages](../scripts/case_report.py), [transition structure renderer](../workbench/polymer_pathway_ui/transition_state.py) and [verifier](../scripts/verify_archive.py). The publication hashes also cover the interfaces that display structures in the workbench. The static figures and interactive views use the recorded atom numbers, hydrogen origins, bond changes and unpaired electron counts. A structure string alone can imply a different radical count. The model’s text is preserved in `record.json`, with formula delimiters adapted for the reading page.

Times are in seconds. The batch offset locates the session relative to the start of the run. Elapsed time includes calculations the agent chose to await. The request count refers to responses received. Each `input_hash` covers the visible conversation and available tools.

## Flash case notes

**PAGenT 0.9.1 with Flash passed 72 of 89 questions (80.90%)**, including 67 of 84 target reactions and all five negative controls. Eight answers received a partial grade and nine failed. The [assessment](grading.md) explains each deduction. The [grade table](grades.csv) and [session metrics](metrics.csv) share the same `record_sha256` for each archived answer.

The 15 questions that specify irradiation yielded 18 absorption events. [Case 65](first-pass/65/README.md) proposes absorption by a phenyl–oxygen contact complex and then electron transfer. [Case 89](first-pass/89/README.md) records absorption followed by relaxation to the original material pool. None of the other 74 sessions recorded a photon.

[Case 03](first-pass/03/README.md) and [case 62](first-pass/62/README.md) ask for HCl elimination from PVC in the dark under heat and under UV light, respectively. Both answers propose a four-centre elimination. Only the UV session records a C–Cl excitation beforehand. The record establishes which step used that excitation. Whether the illumination would populate the proposed state remains open.

A session can end with a structural match and an unconfirmed path. In [case 05](first-pass/05/README.md), the final pool contains HF and the requested backbone double bond. The agent's declared query puts carbon and fluorine constraints on the same atom. The offline query matches the pool, while the agent reports that it cannot verify its own endpoint. In [case 18](first-pass/18/README.md), the agent recognises that its declaration requires three ring double bonds and stops at the product with two.

[Case 31](first-pass/31/README.md) illustrates the converse. Both structural checks succeed, yet the model drew three methylene groups between the adipate carbonyls instead of four. The hydrolysis sequence earned partial credit. The agent also declared the same endpoint twice. Its answer identifies steps 1–3 as the requested hydrolysis and steps 4–6 as a repeat. The diagram retains all six committed steps.

[Case 69](first-pass/69/README.md) and [case 70](first-pass/70/README.md) both ask for a phenyl salicylate unit. In the aqueous session the agent forms that motif at step 4, yet its declaration also requires breaking the aryl–oxygen bond. The proposed route continues to step 9 and replaces the phenolic oxygen. In the dry session it specifies the acyl–oxygen bond and finishes at step 4. This illustrates how an endpoint declaration can affect the search even when the final structural queries agree.

In [case 42](first-pass/42/README.md#computation), the agent retained an explicit water molecule in a proton relay and requested a saddle search. The three fragments fall outside the [two-partner starting geometry procedure](../dft/reaction.py#L27-L48). The [record](first-pass/42/dft/01.json) documents the failed setup. The agent left the barrier unresolved in its first answer.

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

To inspect the original Flash study separately, use the following commands.

```sh
python cases/assess.py
python cases/decisions.py
python cases/decisions.py --trace 01
python cases/decisions.py --geometry
```

The first command checks the source fingerprints, question order, serial timing, visible inputs, tool receipts, figures, attachments and derived measurements. The chemical grades are separate review judgements. The remaining commands show action counts, one decision sequence and the distance feedback available before commitment. Private provider reasoning, credentials and runtime databases are excluded.

In a full Git clone, each command below also checks every original file against the execution commit. It uses local Git objects.

```sh
python scripts/verify_archive.py cases/first-pass --check-commit
python scripts/verify_archive.py cases/astra/first-pass --check-commit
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
