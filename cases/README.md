# PAGenT · First-session study

[Questions](questions.jsonl) · [Offline queries](criteria.json) · [Architecture](../docs/architecture.md)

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

The first command checks the source fingerprints, question order, serial timing, visible inputs, tool receipts, figures, attachments and derived tables. The remaining commands show action counts, one decision sequence and the distance feedback available before commitment. Private provider reasoning, credentials and runtime databases are excluded.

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
