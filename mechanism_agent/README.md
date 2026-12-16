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

The model calls `define_structure` with the initial molecules and a structural `endpoint`. An open question uses `null`. A continuation port marks unshown chain context. Use `expand_chain` to reveal it and `supplement_pool` for additional material allowed by the question.

For a known repeat, pass `repeat_units` at pool setup or when adding another chain. Each entry identifies a one-based `component`. A full linear repeat needs only that field. For a different cut, supply its two-port `smiles`. A periodic network needs a full cell and explicit `connections` with port labels and cell offsets. For random sequences and irregular networks, supply the known local connectivity and leave unknown neighbours open. Endpoint checks can read declared neighbours without adding reactants. Unresolved boundaries block confirmation.

For a declared network, call `expand_chain` with `at` and, when needed, `mol_id`. The stored template supplies the neighbouring cell. The pool allocates its atoms once per network and coordinate, joins all ports facing existing neighbours, and preserves the other open ports. This can reconnect fragments through a new path while leaving chemically cleaved bonds broken. The receipt lists `added.cell`, `added.atoms`, and `added.joins`. Other kinds of chain expansion still require `segment_smiles`.

For random copolymers or crosslinked materials with unknown neighbours, `define_structure.statistical` accepts a finite inventory of incorporated residues and compatible port classes. In this mode `mapped_smiles` holds only separate supplies. For example, a local material declaration can use the following fields.

```json
{
  "units": [
    {"name":"A","count":60,"smiles":"*OCC*","ports":["L","R"]},
    {"name":"B","count":40,"smiles":"*CC*","ports":["L","R"],
     "junction":{"smiles":"[*:1]C([*:3])C[*:2]","ports":["L","R","X"]}}
  ],
  "pairs":[["L","R"],["X","X"]],
  "junction_fraction":0.1,
  "focus":{"junction":true}
}
```

This reserves 60 A, 30 ordinary B and 10 three-port B residues. The fraction counts residues with three or more ports. A measured crosslink density requires a separate physical interpretation. The sampler assumes equal reactivity among eligible ports. Both setup and `expand_chain` reserve one shell using the same draw. Supply only the open site and optional molecule ID to expand. The session keeps assigned neighbours across restart and rollback, including `withdraw_steps(k=0)`. New, unassigned regions depend on traversal order. A `sample_id` on a confirmation limits it to the sampled environment.

Each `check_steps` proposal receives a provisional product. A separate `decide_rearrangement` call references that proposal by `check_id`. Only the accepted product advances the step number. Withdrawing a committed step also removes the steps that depended on it.

The final snapshot contains the current `path_id` and graph-derived step captions. `confirm_path` checks the declared endpoint against that version of the path. An unmet target blocks the report. An open question can have a confirmed path with `endpoint_verified=null`. The model remains responsible for translating the question and explaining the chemistry. See the [architecture](../docs/architecture.md).

## PAGenT and the polymer aging genome

**PAGenT — Polymer Ageing Genome / Generation Toolkits** is an agent-assisted reaction pathway generator for polymers. The workbench develops the mechanism-generation part of that direction and keeps real chain continuation, rule provenance and replayable reaction records. Existing package names and CLI commands stay for compatibility.

### Conceptual reference

Meng, X.; Yang, R. **Polymer aging genome: from lifetime prediction to lifetime control.** *Chinese Science Bulletin* (2025). DOI: [10.1360/CSB-2025-5626](https://doi.org/10.1360/CSB-2025-5626).

That article motivates the research direction. Evidence for each chemical rule is recorded with that rule.
