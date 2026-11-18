# Mechanism checks

These tests import the current `mechanism_api` and `disk_backend` and search in memory. They do not write reports or copy source.

From the repository root:

```sh
python -m pytest mechanism/tests
python mechanism/tests/check_kernel.py
```

The first command runs the polymer-condition cases and a few recorded pathways. Depth, beam and budget are small and fixed. The second command checks continuation, conditions and oxygen channels. It should print `PASS kernel`.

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
