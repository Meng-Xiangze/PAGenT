# superoxide_protonation

Frozen case assessment: passed

# PAGenT · Reaction mechanism candidates

## Task conditions

- **Target product**：`[O]-[O;H1]`

- **Target scope**：Released molecule

- **Thermal reactions**：Allowed

- **Photon limit**：0

- **Ionic processes**：Restricted ionic channels

- **Explicit reagents**：`[O-][O] × 1 ; [OH3+] × 1`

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

### Step 1 · proton transfer

Average-bond-energy estimate：Pending；Photons：0

break O—? bond; form O—? bond.

$$
\begin{gathered}\mathrm{OH}_{3}^{+} \\ {}+ \mathrm{O}^{\bullet}{ - }\allowbreak \mathrm{O}^{-} \\ \downarrow \\ \mathrm{O}^{\bullet}{ - }\allowbreak \mathrm{OH} \\ {}+ \mathrm{OH}_{2}\end{gathered}
$$

Ellipses abbreviate unchanged polymer segments; connectivity follows the structure diagram. Reaction centres, relevant side groups, radicals and charges remain explicit.

<details><summary>Technical record</summary>



```json

{
  "event": "299762dbb0ae8bbe2d0204cf488d776e651564f01900b7a1df8a93058325c7f8",
  "rule": "proton_transfer_hetero",
  "edits": [
    {
      "atoms": [
        1,
        0
      ],
      "atom_maps": [
        4,
        3
      ],
      "before": 1,
      "after": 0,
      "maps": [
        4,
        3
      ]
    },
    {
      "atoms": [
        5,
        0
      ],
      "atom_maps": [
        2,
        3
      ],
      "before": 0,
      "after": 1,
      "maps": [
        2,
        3
      ]
    }
  ],
  "evidence": {
    "grade": "model_quantum_chemistry",
    "doi": [
      "10.1002/cphc.202000318"
    ],
    "scope": "Explicit protonation of superoxide gives hydroperoxyl; subsequent disproportionation and O2 spin require separate channels."
  },
  "pending": [
    {
      "side": "reactant",
      "species": "[H:3][O+:4]([H:5])[H:6]",
      "reason": "ionic thermochemistry not parameterized"
    },
    {
      "side": "reactant",
      "species": "[O:1][O-:2]",
      "reason": "ionic thermochemistry not parameterized"
    }
  ],
  "inventory": {
    "G|[O:1][O:2][H:3]": 1,
    "G|[O:4]([H:5])[H:6]": 1
  }
}

```

</details>