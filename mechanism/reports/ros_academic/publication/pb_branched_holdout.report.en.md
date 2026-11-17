# pb_branched_holdout

Frozen case assessment: passed

# PAGenT · Reaction mechanism candidates

## Task conditions

- **Target product**：[C]-[O]-[O;H1]

- **Target scope**：Polymer motif

- **Thermal reactions**：Allowed

- **Photon limit**：0

- **Ionic processes**：Restricted ionic channels

- **Explicit reagents**：O=O × 1

- **Repeat structure**：[*:1]CC(C)=CCC[*:2]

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
  "event": "06011256f613c079c4d3369e56b8151f88d099d755d81c5ebfb3e9d89da618ef",
  "rule": "polymer.materialize_real_continuation",
  "edits": [],
  "evidence": {
    "grade": "input_topology",
    "scope": "Expand real structure and/or activate known support to test a local rule; no reaction asserted."
  },
  "pending": [],
  "inventory": {
    "O|[\"oxygen_electronic_state\",\"a1Delta_g\",\"[O:17]=[O:18]\"]": 1,
    "C|9fca2035cce3f8dca87ce80e143bf437197814ce688ac4cc50cf14b11f252e63": 1
  }
}

```

</details>

### Representation change

Real-context representation change; not a chemical step or energy level.

<details><summary>Technical record</summary>



```json

{
  "event": "510bfaf6915699f8aa0a55a99c523bc2356eb9340d7b4b93bbb362743693f7ec",
  "rule": "polymer.activate_materialized_region",
  "edits": [],
  "evidence": {
    "grade": "input_topology",
    "scope": "Expand real structure and/or activate known support to test a local rule; no reaction asserted."
  },
  "pending": [],
  "inventory": {
    "O|[\"oxygen_electronic_state\",\"a1Delta_g\",\"[O:17]=[O:18]\"]": 1,
    "C|ad414c26215130b44e325b52b0102d2de0f1ca04a937d5b00815d8b9827e6eb3": 1
  }
}

```

</details>

### Step 1 · singlet O2 ene hydroperoxide candidate

Average-bond-energy estimate：-150.7 kJ mol⁻¹；Photons：0

C—C bond order 2 → 1; C—C bond order 1 → 2; break C—? bond; form C—O bond; O—O bond order 2 → 1; form O—? bond.

$$
\begin{gathered}\cdots{ - }\allowbreak \mathrm{CH}_{2}{ - }\allowbreak \mathrm{C}\left(\mathrm{CH}_{3}\right)=\mathrm{CH}{ - }\cdots \\ {}+ {}^{1}\mathrm{O}_{2} \\ \downarrow \\ \cdots{ - }\allowbreak \mathrm{CH}=\mathrm{C}\left(\mathrm{CH}_{3}\right){ - }\allowbreak \mathrm{CH}\left(\mathrm{O}{ - }\allowbreak \mathrm{OH}\right){ - }\cdots\end{gathered}
$$

Ellipses abbreviate unchanged polymer segments; connectivity follows the structure diagram. Reaction centres, relevant side groups, radicals and charges remain explicit.

<details><summary>Technical record</summary>



```json

{
  "event": "fbeda20304b08b257be9d99af066b36a39788cae2aa5eb629f4c1b02a6c0ce62",
  "rule": "singlet_oxygen.singlet_O2_ene_hydroperoxide_candidate",
  "edits": [
    {
      "atoms": [
        26,
        24
      ],
      "before": 2,
      "after": 1,
      "maps": [
        45,
        43
      ]
    },
    {
      "atoms": [
        24,
        16
      ],
      "before": 1,
      "after": 2,
      "maps": [
        43,
        35
      ]
    },
    {
      "atoms": [
        16,
        29
      ],
      "before": 1,
      "after": 0,
      "maps": [
        35,
        48
      ]
    },
    {
      "atoms": [
        26,
        34
      ],
      "before": 0,
      "after": 1,
      "maps": [
        45,
        17
      ]
    },
    {
      "atoms": [
        34,
        35
      ],
      "before": 2,
      "after": 1,
      "maps": [
        17,
        18
      ]
    },
    {
      "atoms": [
        35,
        29
      ],
      "before": 0,
      "after": 1,
      "maps": [
        18,
        48
      ]
    }
  ],
  "evidence": {
    "grade": "model_experiment_and_quantum",
    "doi": [
      "10.1021/ja027225p"
    ],
    "scope": "Simple-alkene isotope experiments/computation; substrate-specific TS count and geometry pending."
  },
  "pending": [],
  "inventory": {
    "C|cfae74c2b574684ca67c313b25be566c2c7d2f93e3ec8b893e4d66f087d00da0": 1
  }
}

```

</details>