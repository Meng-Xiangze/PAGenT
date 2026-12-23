# Architecture

[Agent](../mechanism_agent/README.md) · [Molecular graph](../mechanism/README.md) · [Evidence](../evidence/README.md) · [Calculations](../dft/README.md)

## One agent, one retained path

The agent chooses a reaction hypothesis and the engine executes the specified graph edits. The engine has no list of preferred answers. Its decisions concern the supplied material pool, the current proposal and the endpoint declared by the agent.

```mermaid
flowchart TD
    Q["Question and optional drawing"] --> A["Agent"]
    A --> I["Define materials, conditions and endpoint"]
    I --> P["Numbered pool and retained path"]
    P --> A
    A --> C["Check a chemical or electronic event"]
    C -->|Rejected| A
    C -->|Provisional| D{"Agent decision"}
    D -->|Withdraw| P
    D -->|Commit| R["Recheck edits and advance the pool once"]
    R --> P
    A --> M["Expand a chain, add an allowed supply or undo"]
    M --> P
    A <--> E["Inspect structure, evidence or calculations"]
    A --> V{"Confirm the retained path"}
    V -->|Mismatch| A
    V -->|Confirmed| F["First answer and record"]
    A -->|Cannot complete| F
```

[The session](../mechanism_agent/polymer_mechanism_agent/session.py) owns the operation log. [The tool interface](../mechanism_agent/polymer_mechanism_agent/facade.py) exposes only the actions available at each stage. Drawing assistance can pause for human guidance. A research session can build its own starting structure.

1. `define_structure` parses every component. Explicit requirements retain quotes from the question. Assumptions are separate. A required original bond must exist in the input or its declared continuation. Limited context remains unresolved.
2. [`check_steps`](../mechanism_agent/polymer_mechanism_agent/pool_step.py) uses named atoms and a direction. The ten [chemical primitives](../mechanism/pagent_engine/rule_library.json) act on graph topology. If both directions match, the model chooses one. Site geometry and coordination facts accompany the provisional product.
3. `commit_step` rechecks the proposal with any permitted electron rearrangement. The first commit locks the original input. Withdrawing a pending check leaves the pool untouched. Withdrawing committed steps restores the corresponding prefix.
4. [`confirm_path`](../mechanism_agent/polymer_mechanism_agent/pathway.py) binds the sequence, conditions, pool and [declared endpoint](../mechanism_agent/polymer_mechanism_agent/endpoints.py). A failed declaration can be refined only under its original requirements. Open questions have no product match to certify.

## Electronic events

### Optical excitation and relaxation

A photon prepares a proposed state of a molecule or complex. The [electronic event layer](../mechanism/pagent_engine/photophysics.py) separates a vertical transition at fixed nuclear geometry from subsequent chemistry. See the IUPAC definitions of the [Franck–Condon principle](https://goldbook.iupac.org/terms/view/F02510), [charge-transfer transitions](https://goldbook.iupac.org/terms/view/C01008) and [intersystem crossing](https://goldbook.iupac.org/terms/view/I03123).

```mermaid
flowchart LR
    G["Ground configuration"] -->|"photo.absorb · one photon"| E["Addressed excitation"]
    E -->|"photo.isc"| S["Changed spin"]
    S -->|"photo.isc"| E
    E -->|"photo.relax"| G
    S -->|"photo.relax"| G
    E --> P["Primary chemical event"]
    S --> P
    P --> R["Products or sensitized acceptor"]
```

| Event | Recorded change |
| --- | --- |
| `photo.absorb` | One photon and two sites. Local transitions use `n_pi`, `pi_pi`, `n_sigma` or `sigma_sigma`. A `ct` complex names donor then acceptor. |
| `photo.isc` | Change the proposed singlet or triplet assignment on the same ordered sites. An unassigned open-shell complex has no such assignment. |
| `photo.relax` | Return to the unexcited representation without a chemical step. |
| Primary chemistry | A primitive uses the excited electron pair, cleaves the selected σ bond, transfers the electron from the CT donor to its acceptor, or transfers energy. The proposed channel for [triplet oxygen sensitization](https://pmc.ncbi.nlm.nih.gov/articles/PMC8124681/) uses a triplet donor. |

A local π excitation lowers the displayed bond order by one and places one unpaired electron at each site. This localized Lewis representation is a way to express follow-up edits. The stored spin is separate. A σ or CT excitation leaves connectivity and formal charges unchanged. The engine carries one addressed excitation at a time. The electronic term of molecular oxygen belongs to the molecule. Supply, chain expansion and withdrawal preserve the identity of the addressed sites.

At setup the engine reads [illumination](../mechanism_agent/polymer_mechanism_agent/structure_definition.py) from the user's question. It recognises explicit English and Chinese light sources, dark conditions and photon counts. The source is fixed for that problem. Ambiguous or mixed wording may require interpretation. If exposure is unspecified, there is no photon supply and no absorption requirement. A transfer can change the occupation of a multiple bond or pair two singly occupied sites while preserving the acceptor's σ connectivity.

The supported light-driven protocol requires a separate absorption before isolated initiating homolysis. Direct hydrocarbon σ→σ* excitation requires explicit [vacuum UV](https://goldbook.iupac.org/terms/view/UT07492) in the source question. This conservative domain choice does not define a universal wavelength threshold. Intensity alone does not specify photon energy. The engine cannot establish spectral overlap, quantum yield, lifetimes or state ordering. Ground-state DFT cannot verify the excited-state path.

### Ionizing radiation

An explicit ionizing source enables three events in the same proposal and commitment loop. An irradiation verb alone does not establish that a source is ionizing. For a specified beam, the beam does not also count as UV illumination. A separate optical source can be stated.

```mermaid
flowchart LR
    A["Energy deposition"] -->|"radiation.excite"| E["Addressed excitation"]
    A -->|"radiation.ionize"| I["Ionized molecule or fragments"]
    I -->|"electron out"| L["Available electrons"]
    B["Incident electron beam"] --> L
    L -->|"radiation.capture"| C["Reduced molecule or fragments"]
    E --> P["Chemical steps"]
    I --> P
    C --> P
    C --> S["Separate electron sink"]
```

| Event | Local representation | Electron balance |
| --- | --- | --- |
| `radiation.excite` | Prepare an addressed orbital state. Its first chemical use must involve those sites. | No emitted electron or optical photon. |
| `radiation.ionize` | Raise the charge of site a by one. | One electron leaves the molecular graph. |
| `radiation.capture` | Lower the charge of site a by one. | Consume a recorded electron. Only an explicit electron beam can supply a net incident electron. |

For electron exchange, one numbered site changes its occupancy. If a second bonded site b is specified, a–b loses one bond order and b carries the remaining unpaired electron. A single bond describes a dissociative channel without postulating a bound intermediate. Local valence constraints still apply. A polar relay can neutralize a departing radical ion while retaining its unpaired electron.

A bonded exchange accepts a numbered hydrogen or `H@n` in either role. When the bond breaks, the pool numbers the departing hydrogen and retains its original host for endpoint checks.

The [electron ledger](../mechanism/pagent_engine/radiation.py) is reconstructed from retained steps. Emissions are debited in order for accounting. The order does not identify physical trajectories. Ionic charge minus the number of outstanding electrons changes by minus one per incoming beam electron. Withdrawal restores the corresponding balance. Product tracing follows the molecular edits and debited electrons. A capture that only accounts for an electron released along the product path is listed under `electron_sink_steps`. Independent electron exchanges still require a link to the declared outcome. A residual electron can remain in the irradiation environment. Hydration, trapping, local orbital assignments and excitation energies are hypotheses. The model does not simulate tracks, transport, dose, yields or competing channel rates. Fixed-electron DFT path jobs exclude these exchanges.

## Material identity and causality

```mermaid
flowchart LR
    P["Periodic cell and paired ports"] --> G["Identified units and atoms"]
    N["Composition, sample size, crosslinks and seed"] --> S["Sampled backbone and crosslink map"]
    S --> G
    G --> X["Reveal a neighbour and reuse existing atoms"]
    X --> G
    G --> R["Commit local edits"]
    G --> V["Read-only context across boundaries"]
    R --> T["Endpoint and atom trace"]
    V --> T
```

For periodic materials, unit coordinates identify the same neighbour from different ports. For disordered materials, [the fixed sample](../mechanism_agent/polymer_mechanism_agent/sample_graph.py) retains loops and finite components. Local modification leaves the parent continuation intact. Stereochemical frames follow atom renumbering and port replacement. The read-only neighbourhood used for matching adds no material.

The trace starts from actual product atoms or requested broken bonds. It walks backwards through changes in bonds, hydrogen counts, charge, unpaired electrons and oxygen terms. The originating absorption follows its productive primary event. Mere membership in the same chain is insufficient. An excitation followed by simple relaxation can describe a return to the original material, but it cannot account for a separate product. This trace checks structural linkage, leaving kinetic interpretation to the researcher.

## Evidence and computation

```mermaid
flowchart LR
    A["Agent"] <--> L["Reference data and local records"]
    A --> P["Preview a capped reaction core"]
    P --> A
    A -->|"Submit if useful"| Q["Per-session queue"]
    Q --> W["Independent PySCF process"]
    W --> V["Validate and retain calculation evidence"]
    V --> L
    A --> B["First answer"]
    B --> X["Read-only case archive"]
    V --> X
```

The preview preserves the reaction centre on both sides and identifies added caps. The agent chooses whether to compute, to wait and to use a result. The worker sees a numerical request without the conversation, model credentials or evaluation queries. A completed job, a retrieved result and a change of route are distinct observations. [Archive export](../scripts/archive.py) and [offline replay](../scripts/verify_archive.py) keep these distinctions visible.
