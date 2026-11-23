# Tests

The examples run the in-memory reaction generator on supplied molecular structures and real polymer continuations. No API key or DFT engine is required.

With Python 3.14, run from the repository root:

```sh
python -m pip install -r mechanism/requirements.txt -e ./mechanism_agent -e ./workbench pytest
pytest test/
python test/check_kernel.py
```

Pytest runs the chemistry, agent and workbench tests. The separate kernel check exercises context, condition and checkpoint scripts. Each run uses the working source.

## Scenario runner

`test/scenarios.json` is the fixed question list (S1–S26). `test/scenarios.md` is the same list as a table. `python test/run_scenarios.py` runs that list through the agent. The default result directory is `scenario-scratch/results` in the per-user PAGenT data directory, outside this repository. `--out DIR` selects another directory. The runner does not grade the chemistry, does not add a time limit, and does not write a result archive into the repository. It reads `DEEPSEEK_API_KEY` from the environment and does not store the key. Search checkpoints stay in the same per-user directory.

```sh
python test/run_scenarios.py --only S3 --effort max
python test/run_scenarios.py --skip-done --effort max
```

## Live cases

`test/live-cases/` is the archive of end-to-end agent runs kept in this repository: the prompt, the written report, and a replayable result. Those folders are records of particular runs. They are not the scenario question list, and they are not the earlier catalog in `test/deepseek-cases.md`.

To compare local queue ordering with DeepSeek branch selection on PET, PMMA and
PLA, configure the model in the workbench, then run
`python test/compare_goal_search.py`. Each search starts from its own feed and
gets 120 node expansions. The first-hit time includes model calls. Use
`--case PMMA` to run one pair and `--out results.json` to retain its paths and
branch selections. Live tests used DeepSeek-V4.1-Flash-1017 (API model name `deepseek-flash`), reasoning effort `max`, thinking mode on.

| Question | Expected observation |
| --- | --- |
| Which bonds can cleave directly? | Ethane and a PE backbone give single-bond homolysis. Ethane's estimated reaction enthalpy is +348 kJ/mol; the numerical barrier is unknown. Ethene, ethyne and aromatic ring bonds have no ordinary direct cleavage. |
| Where do the atoms of an excited ester go? | One photon excites the carbonyl of doubly oxygen-labelled methyl acetate. Three alternative cuts give two monoradicals each. When the alkyl–oxygen bond breaks, the former alkoxy oxygen forms the carbonyl. |
| Which molecules absorb? | Neutral closed-shell carbonyls and peroxides qualify. A radical elsewhere on the same molecule excludes it; a separate radical leaves a closed-shell absorber eligible. |
| How are hydrogen and oxygen tracked? | A transferred atom keeps its isotope. Proton transfer moves charge, radical abstraction moves the unpaired site. Triplet dioxygen, singlet dioxygen and superoxide produce distinct events. |
| What is a released product? | In the dark, an internal PMMA segment gives free MMA through homolysis and β scission. A chain-bound match alone does not satisfy this target. |

Condition checks require that a search finishes, that a chemical event appears, that the atom inventory is unchanged, and that the event families fit the condition. They do not require one exact product.

| Polymer | Pyrolysis | Thermo-oxidation | Photo-oxidation | Acid hydrolysis | Base hydrolysis |
| --- | --- | --- | --- | --- | --- |
| PE | yes | yes | yes | — | — |
| PP | yes | yes | yes | — | — |
| PMMA | yes | yes | yes | — | — |
| PS | yes | yes | yes | — | — |
| PET | yes | yes | yes | yes | yes |
| PBAT | yes | yes | yes | yes | yes |
| PLA | yes | yes | yes | yes | yes |
| PC | yes | yes | yes | yes | yes |
| PA | yes | yes | yes | yes | yes |
| PU | yes | yes | yes | yes | yes |
| PVC | yes | yes | yes | — | — |
| PTFE | yes | yes | yes | — | — |
| PDMS | yes | yes | yes | — | — |

Pyrolysis, thermo-oxidation and photo-oxidation cover every polymer above. Hydrolysis covers the six with an ester, amide, carbonate or carbamate. PE, PP, PS, PVC, PTFE, PDMS and side-chain-ester PMMA are not in the hydrolysis table.
