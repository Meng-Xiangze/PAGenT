# Molecular graph and material pool

[Architecture](../docs/architecture.md) · [Ten chemical primitives](pagent_engine/rule_library.json) · [Material pool](pagent_engine/material_pool.py)

The agent names atoms and proposes an event. The [rule interpreter](pagent_engine/rule_object.py) and [graph editor](pagent_engine/graph_edits.py) check the local changes to connectivity, valence, formal charge and unpaired electrons. A legal graph edit makes no prediction about the dominant pathway or the barrier.

## Event direction

For a reversible primitive, the atom roles stay fixed. `direction="forward"` applies the listed changes and `direction="reverse"` inverts them. When only one direction matches, the agent can omit the direction. If both match, `check_steps` returns `ambiguous_direction` and leaves no pending proposal. The agent chooses a direction and `commit_step` uses that choice.

[Electronic events](pagent_engine/photophysics.py) share the proposal, commit and withdrawal operations with chemical events. The study counts absorption, intersystem crossing and relaxation separately. Under [ionizing radiation](pagent_engine/radiation.py), the agent can specify excitation, ionization or electron capture. It can address a carbon-bound hydrogen as `H@n` without rewriting the starting material. The [electronic state conventions](../docs/architecture.md#electronic-events) specify how a subsequent chemical event uses the excitation.

## Representing the material

| Material | What fixes the next neighbour |
| --- | --- |
| Finite molecule | Explicit atoms and bonds. Without a declared port, the structure ends. |
| Regular linear polymer | One complete repeat, two ports and an inter-unit bond. A local modification or a true chain end can have a separate parent repeat. |
| Periodic network | Each port has a partner and a cell displacement. Expansion updates all adjacent ports and reuses atoms in cells already present. |
| Statistical copolymer or crosslinked network | A seeded finite sample. Composition and sample size are separate inputs. Backbone links and crosslinks are constructed separately. Exposing ports in a different order reveals the same graph. |

A `*` marks a continuation on an actual atom. Port and atom numbers have separate namespaces. The pool records reagent addition, chain expansion and reaction as different operations. Withdrawal preserves the [sampled graph](../mechanism_agent/polymer_mechanism_agent/sample_graph.py), including loops and finite components. A single sample from a composition and crosslink density cannot resolve the material's connectivity distribution.

## Local modification and stereochemistry

The parent repeat and the reacting neighbourhood have distinct identities. A local bond-order difference inside a noncyclic backbone window is allowed only with an explicit parent. If both sides of an irregular segment can each be aligned to a complete parent repeat, the chain can grow from both ends while retaining a single copy of the irregular segment.

Expansion, fragmentation, renumbering and withdrawal preserve unaffected tetrahedral configurations and double-bond relationships. Replacing two ports at once updates the neighbours on both sides by atom identity. The drawing editor uses the same convention. A reaction that invalidates a local stereochemical constraint removes that constraint. Unspecified new stereochemistry remains unknown.

Rendering and [matching across repeats](../mechanism_agent/polymer_mechanism_agent/continuations.py) use the same molecular graph. Ambiguous boundaries, atom origins or stereochemistry leave the corresponding requirement unresolved.
