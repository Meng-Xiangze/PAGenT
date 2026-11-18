# superoxide_ether_control

Frozen case assessment: passed

# PAGenT · Reaction mechanism candidates

## Task conditions

- **Target product**：`[C]-[O]-[O]`

- **Target scope**：Local motif in any component

- **Thermal reactions**：Allowed

- **Photon limit**：0

- **Ionic processes**：Restricted ionic channels

- **Explicit reagents**：`CCOCC × 1 ; [O-][O] × 1`

- **Repeat structure**：Real continuation context; see structure data

- **Search depth**：6

- **State expansion limit**：2500

- **Time limit**：120 s

- **Intermediate requirement location**：On the target dependency chain

- **Unordered required structures**：None

- **Ordered required structures**：None

Stop reason：Requested path count reached

Replay verification：Passed

## Reaction mechanism candidates 1

### Step 1 · sigma homolysis

Average-bond-energy estimate：+348.0 kJ mol⁻¹；Photons：0

break C—C bond; generate two monoradical components.

$$
\begin{gathered}\mathrm{CH}_{3}{ - }\allowbreak \mathrm{CH}_{2}{ - }\allowbreak \mathrm{O}{ - }\allowbreak \mathrm{CH}_{2}{ - }\allowbreak \mathrm{CH}_{3} \\ \downarrow \\ \mathrm{CH}_{3}^{\bullet} \\ {}+ \mathrm{CH}_{3}{ - }\allowbreak \mathrm{CH}_{2}{ - }\allowbreak \mathrm{O}{ - }\allowbreak \mathrm{CH}_{2}^{\bullet}\end{gathered}
$$

Ellipses abbreviate unchanged polymer segments; connectivity follows the structure diagram. Reaction centres, relevant side groups, radicals and charges remain explicit.

<details><summary>Technical record</summary>



```json

{
  "event": "9f648679464346f9259be4529ad9dc494fbd3f4e29e6e6ef8db1da112ea982d4",
  "rule": "legacy.sigma_homolysis",
  "edits": [
    {
      "atoms": [
        8,
        11
      ],
      "before": 1,
      "after": 0,
      "maps": [
        9,
        12
      ]
    }
  ],
  "evidence": {
    "grade": "legacy_structural_template",
    "scope": "See recorded rule and its specific evidence limits."
  },
  "pending": [],
  "inventory": {
    "G|[O:16][O-:17]": 1,
    "G|[C:12]([H:13])([H:14])[H:15]": 1,
    "G|[H:1][C:2]([H:3])([H:4])[C:5]([H:6])([H:7])[O:8][C:9]([H:10])[H:11]": 1
  }
}

```

</details>

### Step 2 · radical recombination

Average-bond-energy estimate：Pending；Photons：0

form C—O bond.

$$
\begin{gathered}\mathrm{CH}_{3}^{\bullet} \\ {}+ \mathrm{O}^{\bullet}{ - }\allowbreak \mathrm{O}^{-} \\ \downarrow \\ \mathrm{CH}_{3}{ - }\allowbreak \mathrm{O}{ - }\allowbreak \mathrm{O}^{-}\end{gathered}
$$

Ellipses abbreviate unchanged polymer segments; connectivity follows the structure diagram. Reaction centres, relevant side groups, radicals and charges remain explicit.

<details><summary>Technical record</summary>



```json

{
  "event": "4d5cb0da94e4370b0d110c2533300a2d735d3bee5647625e4cff48f1928f1688",
  "rule": "radical.radical_recombination",
  "edits": [
    {
      "atoms": [
        0,
        4
      ],
      "before": 0,
      "after": 1,
      "maps": [
        12,
        16
      ]
    }
  ],
  "evidence": {
    "grade": "structural_template",
    "scope": "Parameterized radical topology; no substrate-specific TS or rate is asserted."
  },
  "pending": [
    {
      "side": "reactant",
      "species": "[O:16][O-:17]",
      "reason": "ionic thermochemistry not parameterized"
    },
    {
      "side": "product",
      "species": "[C:12]([H:13])([H:14])([H:15])[O:16][O-:17]",
      "reason": "ionic thermochemistry not parameterized"
    }
  ],
  "inventory": {
    "G|[H:1][C:2]([H:3])([H:4])[C:5]([H:6])([H:7])[O:8][C:9]([H:10])[H:11]": 1,
    "G|[C:12]([H:13])([H:14])([H:15])[O:16][O-:17]": 1
  }
}

```

</details>