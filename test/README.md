# Software validation

These tests exercise the implementation with scripted choices and isolated data. They produce no agent performance measurements. The [first-session study](../cases/README.md) uses separate prompts, archived replies and offline analysis.

## Test the engine and workbench

Use the [project dependencies](../requirements.txt) and build the workbench before the browser tests. The commands below run from the repository root. No API access is required.

```sh
python -m pip install scipy==1.18.0
python -m unittest discover -s test -v
cd workbench/frontend
npm ci
npm run build
npx --no-install playwright-core install chromium
npm test
```

The backend tests cover graph edits, electronic events, stereochemistry, chain expansion, sampled networks, endpoint checks, calculation records, recovery and replay. The frontend tests exercise the compiled application with local fixtures. Set `PAGENT_DFT_PYTHON` to the Python executable in the [calculation environment](../dft/README.md) to include the thermochemistry cross-check.

## Numerical checks

[validate_dft.py](validate_dft.py) exercises researcher-specified inputs independently of any model. Running `python test/validate_dft.py ../local-probes minimum` starts an actual local calculation. Use a directory outside the repository. To validate an existing export, use `python test/validate_dft.py ../local-export --verify`. See the command's `--help` for other protocols.

[contact_distance.py](contact_distance.py) measures distances for a specified atom pair on a bounded reactant. The [study replay](../cases/README.md#offline-replication) reconstructs the conformational feedback provided to the agent on polymer fragments.
