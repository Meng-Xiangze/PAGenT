# PAGenT — mechanism agent

**PAGenT — Polymer Ageing Genome / Generation Toolkits.** The name connects the polymer ageing genome with reaction pathway generation: “Gen” links *Genome* and *Generation*, and “T” stands for *Toolkits*. Spoken aloud, PAGenT echoes **Polymer Agent**, the agent-assisted path from a research question to a traceable mechanism.

A single DeepSeek agent selects tools to build, run, inspect and review tasks on the polymer mechanism kernel. This package handles candidate generation only.

Requests and replies are either Chinese or English. The reply follows the language of the question. `--language zh` / `--language en`, and the `language` argument, apply when the question does not show a clear language, and they do not override a language already chosen from the question on a later review turn. The workbench language button changes only the interface.

Install the mechanism kernel dependencies, then `pip install -e ./mechanism_agent` from the repository root.

```sh
polymer-mechanism-agent setup
polymer-mechanism-agent ask "Find one thermal pathway from repeat [*:1]CC[*:2] to C=C without light or oxygen." --language en --session work/demo
polymer-mechanism-agent resume --session work/demo
```

Python API: `from polymer_mechanism_agent import ask`, then `ask(text, session_directory, language="en")`.

Configure the model API with `setup` or `ConfigureModel.pyw`. Saved-key encryption is Windows-only (DPAPI); the key is shown masked and is never written into session files. On Linux and macOS the key must be provided as `DEEPSEEK_API_KEY`. Private settings and session logs are not repository content. Session intent no longer stores a leftover `oxygen_molecules` count; supplied oxygen is only the explicit reactant inventory.

## Research protocol

In a fresh research session the model first calls `define_structure` with the starting molecules and a structural `endpoint` read directly from the question. An open question uses `null`. The initial system prompt omits the reaction cards, expert notes and calculations. The same model sees them after setup. No benchmark goals or repeat library enter the application.

Use `chain` for a new motif retained on a polymer, `formed` for an unrestricted location, `free` for net release and `present` for a complete molecule required in the final pool regardless of net gain. A motif can be a connected SMARTS or a ring constraint such as `{"ring_size":5,"path":"N-O","from_groups":["C=N","[OH]"]}`. Each input group contributes at least one real atom to the same match. Use an empty list when the origin is unspecified. The engine closes the path to the given `ring_size` with unconstrained bonds and real atoms. A branch or a bond joining separate rings cannot satisfy a ring path. Check the model's interpretation in the mechanism panel. Passing proves only the declared structural properties.

A continuation port marks unshown chain context. Use `expand_chain` to reveal it and `supplement_pool` for additional material allowed by the question.

For a regular linear polymer, transcribe the shortest complete period once in `mapped_smiles`. Preserve sequence and stereochemistry, including alternating units. Give its `component` and `junction` without duplicating the structure in `repeat_units.smiles`. Even if the reaction breaks an inter-unit bond, start with the two open ports and use `expand_chain` to materialize the bond. Use the returned atom numbers. The model sees only site and molecule fields when the pool has no unspecified continuations. Minimality depends on the stated material. The engine does not infer a shorter period by discarding stereo or substituents.

Declare `repeat_units` at setup and when adding an open chain. Use `null` for finite species or a statistical sample. A polymer window retains its continuation ports even when short. Use `[]` for an open window without a known period. Each entry identifies a one-based `component`. For linear periodic material, also give the intended single bond at the cut of the bulk repeat as `junction` (two element symbols joined by a hyphen, either order). The port owners of that repeat must form this bond. Adjacent copies never share or merge atoms. For a different cut or local modification, supply the two-port `smiles` of the unmodified bulk repeat. The input must contain the parent backbone and its original branches with a unique continuation at each port. Added substituents and local electronic changes stay in the input window. Only the bulk repeat supplies neighbours. For a terminal window keep the true end group and a single open port. Specify the two-port parent and show at least one complete period inward from the open cut. Its orientation must be unique. A periodic network needs a full cell and explicit `connections` with port labels and cell offsets. For random sequences and irregular networks, supply the known local connectivity and leave unknown neighbours open. Endpoint checks can read declared neighbours without adding reactants. Unresolved boundaries block confirmation.

For a known linear repeat or a declared network, call `expand_chain` with `at` and, when needed, `mol_id`. The stored template supplies the neighbouring cell. The pool allocates its atoms once per network and coordinate, joins all ports facing existing neighbours, and preserves the other open ports. This can reconnect fragments through a new path while leaving chemically cleaved bonds broken. The receipt lists `added.cell`, `added.atoms`, and `added.joins`. Only unknown continuations require `segment_smiles`.

For unknown local connections in random copolymers or networks, `define_structure.statistical` describes one hypothetical material. Give incorporated mole ratios separately from the number of residues to sample. Record the physical assumptions. Use `mapped_smiles` only for separate supplies.

```json
{
  "units": [
    {"name":"A","ratio":3,"smiles":"*OCC*","ports":["L","R"]},
    {"name":"B","ratio":2,"smiles":"*CC*","ports":["L","R"],
     "junction":{"smiles":"[*:1]C([*:3])C[*:2]","ports":["L","R","X"]}}
  ],
  "sample_size":100,
  "pairs":[["L","R"],["X","X"]],
  "backbone":{"ports":["L","R"],"lengths":[40,60]},
  "junction_fraction":0.1,
  "focus":{"junction":true}
}
```

This makes 60 A, 30 ordinary B and 10 three-port B residues on two open backbones. X ports form five contacts. The fraction refers to residues with at least three ports. A measured crosslink density needs a separate interpretation. A single pair defaults to one open chain. For multiple pairs declare the backbone explicitly. Use `cyclic:true` inside the backbone for rings or `backbone:null` when there are no preformed chains. The graph may contain disconnected components.

A [fixed graph](polymer_mechanism_agent/sample_graph.py) holds every neighbour before the start site is selected. The same recipe and seed reproduce it. Supply only the open site and optional molecule ID to `expand_chain`. All links to visible residues close together. Restart and rollback, including `withdraw_steps(k=0)`, keep the graph. A `sample_id` on a confirmation limits it to the sampled environment. The [local DFT module](../dft/README.md) is optional for the entire exploration.

The first committed reaction freezes the initial pool for this exploration. Correct transcription errors before that point. After commitment, withdrawing to zero restores the original input, including conditions and continuation assignments. A new user task can establish a new input.

The numbered pool and the verifier use the same electron and bond representation. For instance, triplet oxygen appears as •O–O• during rule selection. The original notation O=O and electronic term remain in storage. Rule cards show the forward bond deltas from the executable rule. Reverse application negates them.

Each `check_steps` proposal receives a provisional product. A separate `decide_rearrangement` call references that proposal by `check_id`. Only the accepted product advances the step number. Withdrawing a committed step also removes the steps that depended on it.

The final snapshot contains the current `path_id` and graph-derived step captions. `confirm_path` checks the declared endpoint against that version of the path. At setup, each `free` or `present` entry pairs a `quote` from the original requirement with one `smiles`. Use `{quote, pattern}` for each `chain`, `formed` or `cleaved` entry. For `same` give the quoted text directly. The mechanism panel separates the locked requirements from `assumptions`, which have no effect on confirmation. An unmet target blocks the report. After an unmet check on that path, `refinement` accepts one edit or a list of edits to unmet `chain` or `formed` SMARTS. Each adds an H count or charge, or recompiles a quoted chain as described below. Use the original pattern and the 1-based `index` within that field to distinguish repeated patterns. A single motif or species may cite several exact phrases as a list in `quote`. The complete batch must pass before any edit is saved. Atom positions start at one within the query. Ordinary bound H atoms in a query are folded into hydrogen counts. A mapped or isotopic H keeps its identity.

For a mistranscribed neutral chain, `refinement.property = quoted_chain` recompiles one complete dash-bounded condensed fragment from the exact clause saved for that motif. The caller supplies the old pattern and its original quote. Ambiguous fragments, unspecified valence and complex query constraints are outside this correction. The engine requires a quote from the original question, preserves all other conditions and records the change under a new path ID only if the full check succeeds. Quote matching checks provenance only. Confirmation includes a witness for each matched predicate, such as a broken atom pair, pool atom IDs, or before and after species counts. Virtual neighbours are excluded from the atom IDs. `same` compares molecular graphs and counts only.

An absorption can be declared once via `check_steps.absorbed_photons`. The retained step log supplies the count and withdrawal reverses it. The light cap limits the recorded dose. Absorption, relaxation and electronic accessibility remain hypotheses. Operation counts distinguish retained reactions, supplies and expansions from withdrawals and rejected reaction checks. An open question can have a confirmed path with `endpoint_verified=null`. The model remains responsible for translating the question and explaining the chemistry. See the [architecture](../docs/architecture.md).

## PAGenT and the polymer aging genome

**PAGenT — Polymer Ageing Genome / Generation Toolkits** is an agent-assisted reaction pathway generator for polymers. The workbench develops the mechanism-generation part of that direction and keeps real chain continuation, rule provenance and replayable reaction records. Existing package names and CLI commands stay for compatibility.

### Conceptual reference

Meng, X.; Yang, R. **Polymer aging genome: from lifetime prediction to lifetime control.** *Chinese Science Bulletin* (2025). DOI: [10.1360/CSB-2025-5626](https://doi.org/10.1360/CSB-2025-5626).

That article motivates the research direction. Evidence for each chemical rule is recorded with that rule.
