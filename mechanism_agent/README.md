# Agent and session

[Session state](polymer_mechanism_agent/session.py) · [Tool interface](polymer_mechanism_agent/facade.py) · [Endpoint evaluation](polymer_mechanism_agent/endpoints.py) · [Architecture](../docs/architecture.md)

The interactive workbench, the serial study and offline replay use the same session operations. The agent chooses the pathway. The engine supplies the structures and facts resulting from each operation.

## One decision at a time

1. **Define.** `define_structure` separates materials, conditions and endpoint requirements from modelling assumptions. A declared aqueous medium carries through to subsequent calculations.
2. **Inspect.** The agent reads the actual numbered pool. `check_steps` tests a single chemical primitive or electronic event and displays the provisional product and site observations.
3. **Commit or withdraw.** `commit_step(check_id, reason)` records a decision and its limitations. An optional `electron_rearrangement` belongs to this same operation. A successful commit updates the pool once. `withdraw_steps` can discard a pending proposal or restore an earlier retained state. The first chemical or electronic commit locks the original input.
4. **Finish.** `confirm_path` binds the path identifier, actual pool and declared structural requirements. The engine can check only the intentions represented in the declaration. The agent can also use `report_infeasible` to explain why it could not complete the task.

The engine reads the original question for illumination. The setup receipt distinguishes unspecified exposure, explicit darkness, open illumination and a photon limit. A model cannot create a light source by filling in an optional setup field.

Under illumination, `photo.absorb` names the absorbing sites and transition. The agent commits crossing, relaxation and primary chemistry separately. Direct hydrocarbon σ→σ* excitation requires explicit vacuum UV in the [supported model](../docs/architecture.md#electronic-events).

## From a question to a graph

- **Input.** Components are separated by dots with optional surrounding whitespace. The parser consumes the entire structure, with no trailing molecule names. A repeat can include an independently known `expected_counts` such as `{"C": 6}`. Counts exclude ports, local substitutions and external supplies. They can reveal a transcription error before chemistry begins. They do not determine position or configuration.
- **Original bonds.** Each `cleaved` pattern refers to input material. A read-only view can include neighbouring units and hydrogen atoms. A proven absence returns `input_bond_missing` with the field. The agent can correct the input or that requirement while retaining the other requirements and quotations. Undeclared continuations, unseen sampled neighbours and checks beyond the available window can remain unresolved. Expansion, supply and withdrawal preserve the original reference. Repeated cleavages require distinct broken bonds.
- **Requirements.** Before commitment the agent may supply omitted conditions and bind an open draft to quoted text from the question. Existing requirements survive withdrawal. A failed endpoint permits only [limited refinements](polymer_mechanism_agent/endpoints.py) tied to its original text. The engine checks simple conjunctions for contradictory neighbour, hydrogen and bond counts. Identical repeated items in one field require separate instances. Distinct properties may be established at one site.
- **Branching and rings.** A `chain`, `formed` or `cleaved` pattern can use SMARTS or a graph of single-atom queries. In `{"atoms":["C","O","N","C"],"bonds":["1=2","1-3","1-4"]}` the indices start at one and refer to list positions, independently of pool numbers. Cleavage endpoints still need atom maps. Use full SMARTS for recursive or stereochemical queries. `inspect(what="motif", pattern=...)` shows the compiled order.
- **Hydrogen identity.** Ordinary functional queries count attached hydrogens. Mapped hydrogens retain their numbers through transfer. A counted hydrogen leaving carbon acquires an identity and a record of its original host. Reconstructing the starting graph for a query leaves the pool unchanged.

## Evidence and autonomy

`inspect(what="geometry", pair=[i,j])` measures atoms on one molecule. With `step`, it uses the reactant of a retained step. Open chains and large structures use [capped fragments](../dft/README.md#reaction-models-and-conformers). An intramolecular bond proposal also receives sampled distance observations before commitment.

`evidence(action="preview")` builds a small model for a pending or retained event. The agent can preserve more context with `keep`. It decides whether to submit a calculation, what result could change the decision and whether to wait. [Jobs](polymer_mechanism_agent/jobs.py) run in a separate process. A late result cannot reopen a completed answer.

The [primitive cards](polymer_mechanism_agent/rule_cards.py) describe atom roles, bond order, charge, single electrons and reversibility. Shared examples illustrate hydrogen transfer and the two directions of a four-centre reaction. Application figures and material-specific explanations belong to the reader documentation. The session snapshots the mechanistic notes and [evidence cards](../evidence/README.md) at the start. The study disables web search, custom rules and human intervention. Interactive drawing assistance can ask for guidance.

## Command line

Prepare the [Python environment](../README.md#run-the-workbench). In PowerShell, from the repository root, run

```powershell
$env:PYTHONPATH = "$(Resolve-Path .);$(Resolve-Path mechanism);$(Resolve-Path mechanism_agent)"
python -m polymer_mechanism_agent --help
```

Use `setup` to configure a connection, `ask` for a new question and `resume` with an existing `--session`. Live requests may incur charges. Keep personal sessions outside the repository.
