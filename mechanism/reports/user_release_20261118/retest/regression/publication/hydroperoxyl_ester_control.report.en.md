# hydroperoxyl_ester_control

Frozen case assessment: passed

# PAGenT · Reaction mechanism candidates

## Task conditions

- **Target product**：`[C]-[O]-[O]`

- **Target scope**：Local motif in any component

- **Thermal reactions**：Allowed

- **Photon limit**：0

- **Ionic processes**：Restricted ionic channels

- **Explicit reagents**：`CC(=O)OCC × 1 ; [O]O × 1`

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

### Step 1 · radical addition to pi bond

Average-bond-energy estimate：+124.0 kJ mol⁻¹；Photons：0

form O—C bond; C—O bond order 2 → 1.

$$
\begin{gathered}\mathrm{OH}{ - }\allowbreak \mathrm{O}^{\bullet} \\ {}+ \mathrm{CH}_{3}{ - }\allowbreak \mathrm{C}\left(=\mathrm{O}\right){ - }\allowbreak \mathrm{O}{ - }\allowbreak \mathrm{CH}_{2}{ - }\allowbreak \mathrm{CH}_{3} \\ \downarrow \\ \mathrm{CH}_{3}{ - }\allowbreak \mathrm{CH}_{2}{ - }\allowbreak \mathrm{O}{ - }\allowbreak \mathrm{C}\left(\mathrm{CH}_{3}\right)\left(\mathrm{O}^{\bullet}\right){ - }\allowbreak \mathrm{O}{ - }\allowbreak \mathrm{OH}\end{gathered}
$$

Ellipses abbreviate unchanged polymer segments; connectivity follows the structure diagram. Reaction centres, relevant side groups, radicals and charges remain explicit.

<details><summary>Technical record</summary>



```json

{
  "event": "ded31020bf4a2a55d8daa3ffc95200b6b99abcc6668178e18f6a9c6e0c9d1834",
  "rule": "legacy.radical_addition_to_pi_bond",
  "edits": [
    {
      "atoms": [
        2,
        7
      ],
      "before": 0,
      "after": 1,
      "maps": [
        17,
        5
      ]
    },
    {
      "atoms": [
        7,
        8
      ],
      "before": 2,
      "after": 1,
      "maps": [
        5,
        6
      ]
    }
  ],
  "evidence": {
    "grade": "legacy_structural_template",
    "scope": "See recorded rule and its specific evidence limits."
  },
  "pending": [],
  "inventory": {
    "G|[H:1][C:2]([H:3])([H:4])[C:5]([O:6])([O:7][C:8]([H:9])([H:10])[C:11]([H:12])([H:13])[H:14])[O:17][O:16][H:15]": 1
  }
}

```

</details>