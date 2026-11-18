# superoxide_amide_control

Frozen case assessment: passed

# PAGenT · Reaction mechanism candidates

## Task conditions

- **Target product**：`[C]-[O]-[O]`

- **Target scope**：Local motif in any component

- **Thermal reactions**：Allowed

- **Photon limit**：0

- **Ionic processes**：Restricted ionic channels

- **Explicit reagents**：`CC(=O)N(C)C × 1 ; [O-][O] × 1`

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

### Step 1 · nucleophilic carbonyl addition

Average-bond-energy estimate：Pending；Photons：0

C—O bond order 2 → 1; form C—O bond.

$$
\begin{gathered}\mathrm{CH}_{3}{ - }\allowbreak \mathrm{C}\left(=\mathrm{O}\right){ - }\allowbreak \mathrm{N}\left(\mathrm{CH}_{3}\right){ - }\allowbreak \mathrm{CH}_{3} \\ {}+ \mathrm{O}^{\bullet}{ - }\allowbreak \mathrm{O}^{-} \\ \downarrow \\ \mathrm{CH}_{3}{ - }\allowbreak \mathrm{N}\left(\mathrm{CH}_{3}\right){ - }\allowbreak \mathrm{C}\left(\mathrm{CH}_{3}\right)\left(\mathrm{O}^{-}\right){ - }\allowbreak \mathrm{O}{ - }\allowbreak \mathrm{O}^{\bullet}\end{gathered}
$$

Ellipses abbreviate unchanged polymer segments; connectivity follows the structure diagram. Reaction centres, relevant side groups, radicals and charges remain explicit.

<details><summary>Technical record</summary>



```json

{
  "event": "992b2417bc0efe2efa19bc5b51deed971ceec2290524cae2cd0b7e2d325f62a5",
  "rule": "carbonyl_nucleophilic_addition",
  "edits": [
    {
      "atoms": [
        4,
        5
      ],
      "atom_maps": [
        5,
        6
      ],
      "before": 2,
      "after": 1,
      "maps": [
        5,
        6
      ]
    },
    {
      "atoms": [
        4,
        16
      ],
      "atom_maps": [
        5,
        17
      ],
      "before": 0,
      "after": 1,
      "maps": [
        5,
        17
      ]
    }
  ],
  "evidence": {
    "grade": "pending",
    "scope": "Local graph candidate; proton transfer, ion separation, reaction geometry, transition state and environmental energetics require independent evidence."
  },
  "pending": [
    {
      "side": "reactant",
      "species": "[H:1][C:2]([H:3])([H:4])[C:5](=[O:6])[N:7]([C:8]([H:9])([H:10])[H:11])[C:12]([H:13])([H:14])[H:15]",
      "reason": "bond parameters outside the calibrated legacy CHOCl table"
    },
    {
      "side": "reactant",
      "species": "[O:16][O-:17]",
      "reason": "ionic thermochemistry not parameterized"
    },
    {
      "side": "product",
      "species": "[H:1][C:2]([H:3])([H:4])[C:5]([O-:6])([N:7]([C:8]([H:9])([H:10])[H:11])[C:12]([H:13])([H:14])[H:15])[O:17][O:16]",
      "reason": "bond parameters outside the calibrated legacy CHOCl table; ionic thermochemistry not parameterized"
    }
  ],
  "inventory": {
    "G|[H:1][C:2]([H:3])([H:4])[C:5]([O-:6])([N:7]([C:8]([H:9])([H:10])[H:11])[C:12]([H:13])([H:14])[H:15])[O:17][O:16]": 1
  }
}

```

</details>