# PAGenT · First-session study

[89 cases](first-pass/README.md) · [First-pass assessment](grading.md) · [Multi-round assessment](corrections/README.md) · [Grades (CSV)](grades.csv) · [Session metrics](results.md) · [Measurements (CSV)](metrics.csv) · [Manifest](first-pass/manifest.json)

## Study design

What can one agent do with a chemical graph, a set of editing primitives and a local calculation service? The unit of observation is a complete first session. The agent can propose, inspect and withdraw steps before its first answer.

| Component | Protocol |
| --- | --- |
| Inputs | [89 original English questions](questions.jsonl), run once in order. The [offline criteria](criteria.json) describe 84 target prompts and 5 controls. |
| Policy | DeepSeek Flash with thinking enabled and low reasoning effort. Up to 64 requests per session. No human correction, second reviewer or selection among runs. |
| Tools | The agent defines the initial pool and its own endpoint, expands chains, uses available supplies, checks and commits events, retracts proposals and decides when to stop. |
| Context | Ten shared topology primitives with role examples, [mechanistic notes](../mechanism_agent/polymer_mechanism_agent/expert_notes_default.json) and [calculation data](../evidence/README.md). The visible tools and instructions follow the state of the session. |
| Isolation | Each question starts with a fresh session and its own copy of the same evidence database. The agent receives no case titles, control labels, evaluation queries, earlier answers or calculations from other sessions. Web search, rule creation and requests for human intervention are disabled. |
| Computation | The agent decides whether to request local [DFT](../dft/README.md) and whether to wait. Submitted jobs stay with their case. A result that arrives after the answer cannot change it. |

## Follow-up study

The [multi-round assessment](corrections/README.md) continued the 17 sessions graded Partial or Fail. Each correction consisted of simulated researcher feedback followed by one revised answer. Each case stopped at the first full pass or after three corrections. The [25 round records](corrections/rounds.csv) link to the original sessions by SHA-256. They are separate from the first-session measurements and manifest.

Fifteen cases reached a full pass, bringing the cumulative result to **87/89 (97.75%)**. The [case reviews](corrections/README.md#case-reviews) include the feedback, English assessments, retained pathway diagrams and revised answers.

## Provenance

One [execution commit](https://github.com/Meng-Xiangze/PAGenT/commit/65c9dd636e65e0f81821837da57716bc4a0ad331) fixes the agent, engine, DFT worker, evidence, questions and evaluation criteria for all 89 sessions. The [manifest](first-pass/manifest.json) records the execution interval, environment, 151 original file hashes and the hashes of all case artifacts. The run contains 1,014 model responses.

The manifest keeps the execution snapshot intact. The `publication` entry separately identifies the [exporter](../scripts/archive.py), [case pages](../scripts/case_report.py), [transition structure renderer](../workbench/polymer_pathway_ui/transition_state.py) and [verifier](../scripts/verify_archive.py). The publication hashes also cover the interfaces that display structures in the workbench. The static figures and interactive views use the recorded atom numbers, hydrogen origins, bond changes and unpaired electron counts. A structure string alone can imply a different radical count. The model’s text is preserved in `record.json`, with formula delimiters adapted for the reading page.

Times are in seconds. The batch offset locates the session relative to the start of the run. Elapsed time includes calculations the agent chose to await. The request count refers to responses received. Each `input_hash` covers the visible conversation and available tools.

## Interpretation

**PAGenT 0.9.1 passed 72 of 89 questions (80.90%)**, including 67 of 84 target reactions and all five negative controls. Eight answers received a partial grade and nine failed. The [assessment](grading.md) explains each deduction. The [grade table](grades.csv) and [session metrics](metrics.csv) share the same `record_sha256` for each archived answer.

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

Run these commands from the repository root with the [Python dependencies](../requirements.txt). Replay uses the stored tool choices. It makes no provider or quantum chemistry calls.

```sh
python cases/assess.py
python cases/decisions.py
python cases/decisions.py --trace 01
python cases/decisions.py --geometry
```

The first command checks the source fingerprints, question order, serial timing, visible inputs, tool receipts, figures, attachments and derived measurements. The chemical grades are separate review judgements. The remaining commands show action counts, one decision sequence and the distance feedback available before commitment. Private provider reasoning, credentials and runtime databases are excluded.

In a full Git clone, the following command also checks every original file against the execution commit. It uses local Git objects.

```sh
python scripts/verify_archive.py cases/first-pass --check-commit
```

## Run a new study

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
