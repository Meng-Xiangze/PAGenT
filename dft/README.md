# Local calculations

[Agent interface](../mechanism_agent/README.md#evidence-and-autonomy) · [Numerical protocols](protocol.py) · [Evidence catalogue](../evidence/README.md) · [Session archive](../cases/README.md)

Each calculation addresses a specific uncertainty. The agent decides what result would change its interpretation and how small the molecular model can be while preserving that distinction. It can decline a calculation or stop after an inconclusive attempt.

## Reaction models and conformers

| Action | Effect |
| --- | --- |
| `evidence(action="preview")` | Build a proposed model for the pending check. An explicit `check_id` identifies a proposal. A retained `step` selects a committed event. No job starts. |
| `evidence(action="compute", id=…, question=…)` | Rebuild the model, check its identity and submit the numerical request. The agent can set `wait=true` or continue research. |
| `evidence(action="read", id=…)` | Retrieve a record and its verification status. |
| `inspect(what="geometry", pair=[i,j])` | Measure a distance in conformers of one reactant. The material pool stays unchanged. |

A pending preview contains the edits already specified. A subsequent electron rearrangement requires a new check of the committed step. Committing, replacing or withdrawing a proposal invalidates its pending preview. A stand-alone `model` can also specify a mapped reaction, a single species or a supplied saddle guess.

The [model builder](../mechanism_agent/polymer_mechanism_agent/reaction_model.py) retains finite reactants intact. For a linear chain with a specified direction, it copies one layer of neighbours on both sides of the reaction. Preview-only neighbours consume no pool atom numbers. A network requires known port pairings.

For open chains, the [fragment selector](../mechanism_agent/polymer_mechanism_agent/fragments.py) includes reaction roles, changing bonds, charges, radical sites, connecting paths and immediate neighbours. It completes rings, multiple bonds and conjugated regions. Hydrogen caps replace outer aliphatic chain segments or continuation ports at nonreacting saturated methylene sites. Transferring and capping hydrogens retain consistent identities across the two sides. The agent may add heavy atoms with `keep`. An unresolved reaction site or a lost stereochemical relationship prevents the preview.

The preview identifies the two mapped structures, atom order, caps, medium, charge and multiplicity. The agent should preserve any substituent, stereochemical constraint, ring, relay or solvent molecule essential to its question. A smaller analogue is recorded under the actual reaction calculated. The `question` field is required. Its chemical justification remains the agent's responsibility. There is no fixed upper atom count. Paths, saddles and closed-shell minima require at least three atoms. Open-shell minima require at least two.

### Distance observations

An open or oversized structure uses a separate capped fragment spanning the pair, charges and radicals, with two surrounding layers and completed rings and conjugated groups. The agent may add context with `keep`. A `step` selects the reactant of that retained event. Intramolecular bond proposals use the same conformer sample for pairs on one reactant. Hydrogen transfers use donor–acceptor distances. Different pair minima may come from different conformers.

For one fragment of at most 128 atoms including hydrogen, RDKit attempts 32 ETKDGv3 embeddings with seed 1234. Parameter coverage for the whole fragment determines one treatment.

| Coverage | Coordinates used |
| --- | --- |
| Complete MMFF94s | Converged MMFF94s conformers with finite energies |
| Incomplete MMFF94s and complete UFF | Converged UFF conformers with finite energies. Interpret radical geometries cautiously. |
| Both incomplete | Raw ETKDGv3 embeddings. Force field and optimization convergence are unspecified. |

Each force field has a 500-iteration limit. The record separates embedded, converged and usable counts. All coordinates must be finite and retain the specified stereochemistry. If optimization starts and yields no usable conformer, the measurement reports that limitation.

The step check shows the minimum and median in Å. A direct query also returns the maximum and the closest sampled coordinates. This sample cannot establish a conformer population, transition state, barrier, rate or accessible electronic state. Separate molecules have no fixed relative position. The observations inform the agent without vetoing a proposal, launching DFT or entering the barrier database.

## Electronic structure and thermochemistry

| Calculation | Supported model |
| --- | --- |
| [Mapped reaction](reaction.py) | Closed-shell singlet with charge 0 or ±1, or neutral doublet. B3LYP-D3(BJ)/def2-SVP, grid 2. Either endpoint may contain multiple molecules. |
| [Single-species minimum](stationary.py) | Closed-shell RKS B3LYP/def2-SVP or high-spin doublet or triplet UKS B3LYP-D3(BJ)/def2-SVP, grid 3. |
| Supplied near-saddle geometry | Closed-shell stationary point and descents along the mode. A verified reaction barrier additionally requires atom mapping and a bidirectional intrinsic reaction coordinate (IRC). |
| [Relaxed distance scan](scan.py) | Two fragments on one side, one connected structure on the other and a unique bond between fragments. One orientation and a finite distance interval per request. |

Aqueous calculations use C-PCM water throughout (dielectric constant 78.3553, Lebedev order 29). A water molecule participating in a relay must be explicit. Each separated species uses the same medium and its own charge and spin. One solvent Hessian uses 6N displaced gradients for N atoms, including caps and explicit water. This count excludes optimization, additional stationary points, fragments and tighter convergence passes.

[Thermochemistry](thermochemistry.py) uses 298.15 K and 100,000 Pa. The rigid-rotor harmonic-oscillator treatment includes all real modes and excludes imaginary modes. The gas reference is 1 bar. The aqueous Gibbs energy uses a per-species correction of RT ln(c°RT/p°) for 1 mol/L. U, H and G include zero-point energy. Low modes, conformer choice, solvent treatment and standard state can all affect comparisons.

## Interpreting a calculation

1. **Wavefunction.** Check electron count, geometry, SCF convergence and internal stability at stationary points. RKS also tests instability toward UKS. A stand-alone minimum permits one energy-lowering internal restart. The tolerance for open-shell ⟨S²⟩ is 0.10 from the target. The IRC stops if the smallest overlap between successive occupied subspaces falls below 0.5. These checks test the chosen electronic solution. They leave global state ordering, excited states and crossings unresolved.
2. **Saddle.** Require one imaginary frequency at or below −50 cm⁻¹ and a mode consistent with the proposed bond changes. Extra soft imaginary modes permit at most one tighter optimization. Retain the negative frequencies and reject higher-order saddles. Aqueous Hessians use C-PCM gradient differences at ±0.003 bohr with a symmetry check.
3. **Connectivity.** Optimize both IRC endpoints and test atom identity, stereochemistry, connectivity and electronic state. If an endpoint has one unstable mode, follow both signs and check the resulting minima. Retain both outcomes and the selection basis. Calculate the separated species individually.
4. **Reference energies.** For verified paths, compare forward and reverse ΔE‡, ΔE₀‡, ΔU‡, ΔH‡ and ΔG‡ and the corresponding reaction quantities. The complex reference uses optimized endpoints. The separated reference sums the species on each side. In each convention, forward minus reverse activation quantities must recover the reaction quantities. Missing separated-species data leave the affected values blank.
5. **Finite scan.** Starting at the relaxed connected structure, take eight outward steps of 0.30 Å. Record nine geometries, electronic energies and endpoint connectivity. A supported conclusion can be “no peak above both endpoints was observed for this orientation and grid.” An interior maximum still needs stationary-point testing. A failed search, a mismatched endpoint or an unstable wavefunction leaves the barrier undetermined. A literature value reported as zero retains its original scope.

## Execution and records

The calculation key includes the protocol, method and normalized input. A change of medium, electronic state or stereochemistry changes the identity. The current database can reuse identical requests. Each attempt preserves its result or failure, versions, threads, peak memory, time and status. Compressed JSONL files record the available trajectory, stationary points, scan points and relevant diagnostics. SPE, U, H, G, ZPE and corrected totals use Eh. The ZPE scale is dimensionless. Differences use kJ/mol. See [numerical checks](audit.py) and the [archive protocol](../cases/README.md).

The workbench, scripts and study share one calculation slot per local account. Memory availability and idle physical cores determine resource limits. The command line accepts `--seconds`, `--threads` and `--memory`. The default has no time limit. A separate process runs PySCF without model credentials.

```powershell
python -m venv .dft
.dft\Scripts\python.exe -m pip install -r dft/requirements.txt
$env:PAGENT_DFT_PYTHON = (Resolve-Path .dft\Scripts\python.exe).Path
& $env:PAGENT_DFT_PYTHON -I -B dft/stationary.py --probe
python PAGenT.py
```

Use `python scripts/local_evidence.py --help` for local job management. The `postprocess` command can add missing thermal corrections to saved numerical records with adequate raw data. Back up personal records before writing. Unreported literature values remain blank.
