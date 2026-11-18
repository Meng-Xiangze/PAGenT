# superoxide_polycarbonate

Frozen case assessment: passed

# PAGenT · Reaction mechanism candidates

## Task conditions

- **Target product**：`[C]-[O]-[O]`

- **Target scope**：Polymer motif

- **Thermal reactions**：Allowed

- **Photon limit**：0

- **Ionic processes**：Restricted ionic channels

- **Explicit reagents**：`[O-][O] × 1`

- **Repeat structure**：`[*:1]CCOC(=O)OCC[*:2]`

- **Search depth**：6

- **State expansion limit**：2500

- **Time limit**：120 s

- **Intermediate requirement location**：On the target dependency chain

- **Unordered required structures**：None

- **Ordered required structures**：None

Stop reason：Requested path count reached

Replay verification：Passed

## Reaction mechanism candidates 1

### Representation change

Real-context representation change; not a chemical step or energy level.

<details><summary>Technical record</summary>



```json

{
  "event": "acb4d811472f94de70b8c6a33773e937da3d71325e763707c9ce23282772ddef",
  "rule": "polymer.materialize_real_continuation",
  "edits": [],
  "evidence": {
    "grade": "input_topology",
    "scope": "Expand real structure and/or activate known support to test a local rule; no reaction asserted."
  },
  "pending": [],
  "inventory": {
    "G|[O:17][O-:18]": 1,
    "C|b27db7feffbaa54b76d281010d5ae3cc9e0685d7c5ffa5a4c6623b7e87273440": 1
  }
}

```

</details>

### Step 1 · nucleophilic substitution

Average-bond-energy estimate：Pending；Photons：0

break C—O bond; form C—O bond.

$$
\begin{gathered}\cdots{ - }\allowbreak \mathrm{O}{ - }\allowbreak \mathrm{CH}_{2}{ - }\cdots \\ {}+ \mathrm{O}^{\bullet}{ - }\allowbreak \mathrm{O}^{-} \\ \downarrow \\ \cdots{ - }\allowbreak \mathrm{CH}_{2}{ - }\allowbreak \mathrm{O}{ - }\allowbreak \mathrm{O}^{\bullet} \\ {}+ \cdots{ - }\allowbreak \mathrm{O}^{-}\end{gathered}
$$

Ellipses abbreviate unchanged polymer segments; connectivity follows the structure diagram. Reaction centres, relevant side groups, radicals and charges remain explicit.

<details><summary>Technical record</summary>



```json

{
  "event": "a3084d1980dcc617f4566ac7b0e16c52d4beb624d805caf004f40c2e82535da7",
  "rule": "sp3_nucleophilic_substitution",
  "edits": [
    {
      "atoms": [
        13,
        12
      ],
      "before": 1.0,
      "after": 0,
      "maps": [
        14,
        13
      ]
    },
    {
      "atoms": [
        13,
        35
      ],
      "before": 0,
      "after": 1,
      "maps": [
        14,
        18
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
    "C|4f81259b8d3fa96ff9521d95a6cbff02e14e700c1e702f8fe5786f25972cd358": 1,
    "C|948235938d408c9c2d43a6a8dc7da1bd3682effddaf2eacdd2c205bc44a722c6": 1
  }
}

```

</details>