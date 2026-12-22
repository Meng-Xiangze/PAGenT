# Software validation

These tests exercise the implementation with scripted choices and isolated data. They produce no agent performance measurements.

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
