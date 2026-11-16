# Polymer DFT agent — prototype, not validated

A single DeepSeek agent connects the existing ranked polymer mechanism generator to PySCF. This delivery contains code and workflow definitions only. **No DeepSeek call, new DFT calculation, live backend test or chemical benchmark was performed for this framework.** Existing PE pilot jobs are separate.

## Scope

- Use the generator's first N paths in its existing order (default two). Do not invent intermediate seeds or rerank the candidate set.
- Two deployment profiles only: **this notebook** and **bkyun c-16-1**. No general cluster discovery, UI, billing platform, multi-agent architecture or product deployment work.
- One persistent Python process monitors jobs; the API is called on a change or decision, not on every polling interval. It runs independently of this Codex conversation.
- Ground-state endpoints and direct TS searches. Photons/crossings remain pending. No default scans, no automatic scan fallback.
- Result completeness is a research requirement, not a product feature. See [DELIVERY_STANDARD.zh.md](DELIVERY_STANDARD.zh.md).

## Files and installation

`polymer_dft_agent` contains the public API, ranked-result adapter, common-window/conformer tools, DeepSeek tool loop, PySCF worker, two execution paths, export and completeness checks. The checked-wavefunction surface is adapted from the PE pilot; the PE files themselves are not imported or modified by this package.

From this directory, install into a Python 3.11+ controller environment:

```text
python -m pip install -e .
```

The **compute** environment needs the package dependencies and pinned extras:

```text
python -m pip install -e ".[compute]"
```

The generator's existing dependencies must also be installed. `kernel_path` points to the existing mechanism kernel. Examples use repository-relative sibling mechanism/ paths and one existing PLA representative (only one route may be available). Paths resolve from the current working directory; run commands from this directory. In the local outputs layout, adjust kernel_path and source to mechanism_kernel/.

### This notebook

Observed hardware: Intel Core 5 220H, 12 physical cores / 16 logical processors, approximately 32 GiB RAM. The prototype default is 8 threads, 8 GB PySCF memory, one job at a time, one-hour attempt limit. It is deliberately not a hardware optimizer.

**Native Windows PySCF execution is not supported by this runner.** Run the notebook profile inside WSL/Linux with the compute environment installed. Inspection found no ready WSL distribution on this machine; installing it is deferred, not performed by this delivery. This is the one outstanding notebook environment prerequisite, not a third backend. The Windows controller may use the bkyun profile.

### bkyun

`example.bkyun.json` uses the known cloudam account, host, existing PySCF environment and c-16-1 partition: 16 CPUs / 16 GB physical node, 8 GB PySCF target, two independent jobs maximum. The new agent's job directory is separate from the PE pilot. Reusing the installed environment does not reuse or overwrite pilot jobs/results.

The bkyun Slurm memory placeholder is handled by `request_memory=false`; the profile fixes the known node type rather than supporting arbitrary Slurm installations. SSH uses Paramiko with normal known_hosts validation, a password entered once in an interactive foreground run, or an SSH key. Nothing writes the password to the project. Hidden background launch requires authentication already available through SSH keys or the process environment (`BKYUN_PASSWORD`); it cannot open a password prompt. No SSH connection is made by prepare/status/export.

## API and CLI

```text
python -m polymer_dft_agent prepare example.bkyun.json work/demo
python -m polymer_dft_agent status work/demo
```

Preparation requires no API key. It imports the ranked result, preserves source events and full inventories, tries a structural-only common-window/three-conformer preparation, and records specific pending reasons if preparation cannot finish. It does not perform DFT. A bare unordered QM request list is insufficient; provide the ranked generator result.

After permission and environment setup (not executed in this delivery):

```text
python -m polymer_dft_agent run work/demo
python -m polymer_dft_agent resume work/demo
python -m polymer_dft_agent run work/demo --background
python -m polymer_dft_agent export work/demo
```

`run` and `resume` require `DEEPSEEK_API_KEY`. `--once` processes one bounded decision cycle. `--background` hides the process on Windows. API, Python and public functions are `prepare`, `run`, `resume`, `status`, `export`. `status` displays the latest saved monitor state; the running agent reconciles actual processes/Slurm jobs.

```python
from polymer_dft_agent import prepare, run, resume, status, export
prepare("example.bkyun.json", "work/demo")
```

## Tool/data boundary

DeepSeek uses the official endpoint https://api.deepseek.com and configured `deepseek-v4-pro`, thinking enabled, high effort. Chat Completions preserves assistant `reasoning_content` across tool turns, as required by [DeepSeek's documentation](https://api-docs.deepseek.com/guides/thinking_mode/). All tool arguments are validated locally using JSON Schema; no provider strict-mode guarantee is assumed. API context and the user-facing conclusion are saved separately. No unrestricted shell/code-edit tool is exposed.

Tools inspect records, materialize genuine context, build common models, assign spin with reasoning, assemble mapped TS guesses, displace the imaginary mode toward explicit endpoint hypotheses, submit/cancel allowed operations and record evidence-linked assessments. Further context materialization uses the generator's provider, preserving edits; unresolved namespaces/shared topology stop preparation rather than inventing atoms. Changing the common window after calculations begin requires a new project.

Use common real atoms and caps for every plateau/path. Hydrogen caps replace single open ports only, with provenance; non-single boundaries, unresolved stereochemical embeddings or unsupported conformer parameters become pending. Mapped stereochemistry is not silently discarded. General ionic/open-shell fragment initial guesses remain limited: the automatic opposing-fragment seed currently handles two neutral doublets coupled to Ms=0; other combinations require extension or explicit review.

## Calculation workflow

- Optimize → frequency → final singlepoint for each model; share valid completed records. Analytic electronic Hessian plus PySCF dispersion contribution. Explicit isotope masses enter harmonic analysis.
- PBE0-D3(BJ)/def2-SVPD, grid level 4, SCF tolerance 1e-9; def2-TZVPD singlepoints. ZPE multiplier 0.9848; source DOI 10.1021/jp508422u Table 5 for PBE0/def2-SVPD, transferred approximately to D3(BJ).
- Ordinary geometry stability checks: initial, final or recorded anomaly. Paired-electron TS surfaces: each geometry. Internally stable real collinear UKS is not a pure-spin/global-stability guarantee.
- At most three attempts per target, including geometry variants and resumes. Limits and fixed protocol are Python policy. No fee gate; resources and observed usage are saved. Current PE pilot budget is unchanged.
- Direct TS search, relevant single imaginary mode, positive/negative displaced-mode endpoint optimizations. This prototype implements the displacement route, **not IRC**; endpoint connection evidence must be described accordingly.
- Representation changes produce no extra plotted plateau. No scan tool is exposed. Physical TS exemptions require explicit configured rule IDs and documented local scope; no blanket keyword-based proton-transfer exemption.
- The local supervisor enforces time limits without API calls. Slurm uses sbatch, fixed job names and scheduler reconciliation. Unknown submission state is not silently retried.

## Results and current limits

Project files preserve source, QM requests, common window, model/conformer/charge/spin records, tasks, raw calculation artifacts, decisions and separate API context. Exports contain `results.json`, `delivery_review.json`, electronic and electronic-plus-scaled-ZPE PNG/SVG figures, and a concise report. Both plots use full conserved inventories and a common zero. Verified TS points include spectators. Unknown values remain null and unverified peaks are not plotted.

This is a **proto demo framework awaiting execution**, not a verified autonomous chemistry system. Static Python/JSON/TOML syntax checks are the only checks performed in this implementation pass. Model judgment, provider integration, geometry preparation, actual DeepSeek tool turns, local/remote recovery, TS correctness and energy-profile chemistry all await subsequent real testing. No broad polymer coverage, accuracy, reliability or speed claim is made.
