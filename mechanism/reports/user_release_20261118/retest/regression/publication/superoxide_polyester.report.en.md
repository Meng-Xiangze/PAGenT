# superoxide_polyester

Frozen case assessment: passed

# PAGenT · Reaction mechanism candidates

## Task conditions

- **Target product**：`[C]-[O]-[O]`

- **Target scope**：Polymer motif

- **Thermal reactions**：Allowed

- **Photon limit**：0

- **Ionic processes**：Restricted ionic channels

- **Explicit reagents**：`[O-][O] × 1`

- **Repeat structure**：`[*:1]CCCCC(=O)OCCCCOC(=O)C[*:2]`

- **Search depth**：6

- **State expansion limit**：2500

- **Time limit**：120 s

- **Intermediate requirement location**：On the target dependency chain

- **Unordered required structures**：None

- **Ordered required structures**：None

Stop reason：Requested path count reached

Replay verification：Passed

## Reaction mechanism candidates 1

### Step 1 · nucleophilic substitution

Average-bond-energy estimate：Pending；Photons：0

break C—O bond; form C—O bond.

$$
\begin{gathered}\cdots{ - }\allowbreak \mathrm{CH}_{2}{ - }\allowbreak \mathrm{O}{ - }\cdots \\ {}+ \mathrm{O}^{\bullet}{ - }\allowbreak \mathrm{O}^{-} \\ \downarrow \\ \cdots{ - }\allowbreak \mathrm{CH}_{2}{ - }\allowbreak \mathrm{O}{ - }\allowbreak \mathrm{O}^{\bullet} \\ {}+ \cdots{ - }\allowbreak \mathrm{O}^{-}\end{gathered}
$$

Ellipses abbreviate unchanged polymer segments; connectivity follows the structure diagram. Reaction centres, relevant side groups, radicals and charges remain explicit.

<details><summary>Technical record</summary>



```json

{
  "event": "7fd830e63610fea0c1934f6831e423f4b6821c0a02faf3cc25a5b7aa06534c53",
  "rule": "sp3_nucleophilic_substitution",
  "edits": [
    {
      "atoms": [
        2,
        3
      ],
      "before": 1.0,
      "after": 0,
      "maps": [
        3,
        4
      ]
    },
    {
      "atoms": [
        2,
        36
      ],
      "before": 0,
      "after": 1,
      "maps": [
        3,
        35
      ]
    }
  ],
  "evidence": {
    "grade": "model_experiment_and_quantum",
    "doi": [
      "10.1021/jp2073914"
    ],
    "scope": "O-alkyl SN2 in carboxylic esters/carbonates; DFT with Poisson-Boltzmann continuum. Explicit inventory model does not import solvent barriers."
  },
  "pending": [
    {
      "reason": "ionic thermochemistry not parameterized"
    },
    {
      "reason": "ionic thermochemistry not parameterized"
    }
  ],
  "inventory": {
    "C|0372ea7c93b19acae2c22be73becf7fbadfa9b8f5254ac9339ab8b3900fc65cd": 1,
    "C|067a0fd6dea22b3c7f8331257c6d0f82a89fa2be91ffd76144743ff8458cc36c": 1
  }
}

```

</details>