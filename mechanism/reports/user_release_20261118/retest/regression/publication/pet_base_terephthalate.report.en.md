# pet_base_terephthalate

Frozen case assessment: passed

# PAGenT · Reaction mechanism candidates

## Task conditions

- **Target product**：`[CX3](=[OX1])[O-]`

- **Target scope**：Polymer motif

- **Thermal reactions**：Disabled

- **Photon limit**：0

- **Ionic processes**：Restricted ionic channels

- **Explicit reagents**：`[OH-] × 2 ; O × 2`

- **Repeat structure**：`[*:1]OCCOC(=O)c1ccc(C(=O)[*:2])cc1`

- **Search depth**：16

- **State expansion limit**：4000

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
\begin{gathered}\cdots{ - }\allowbreak \mathrm{CH}_{2}{ - }\allowbreak \mathrm{O}{ - }\cdots \\ {}+ \mathrm{OH}^{-} \\ \downarrow \\ \cdots{ - }\allowbreak \mathrm{O}^{-} \\ {}+ \cdots{ - }\allowbreak \mathrm{CH}_{2}{ - }\allowbreak \mathrm{OH}\end{gathered}
$$

Ellipses abbreviate unchanged polymer segments; connectivity follows the structure diagram. Reaction centres, relevant side groups, radicals and charges remain explicit.

<details><summary>Technical record</summary>



```json

{
  "event": "da83124bb1884b54f160878a2c9364b09c034b4af37d1f9380d1db20e5298707",
  "rule": "sp3_nucleophilic_substitution",
  "edits": [
    {
      "atoms": [
        15,
        16
      ],
      "before": 1.0,
      "after": 0,
      "maps": [
        16,
        17
      ]
    },
    {
      "atoms": [
        15,
        25
      ],
      "before": 0,
      "after": 1,
      "maps": [
        16,
        24
      ]
    }
  ],
  "evidence": {
    "grade": "pending",
    "scope": "Geometry, surface, barrier and nonbonded environment are not established."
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
    "G|[H:25][O-:26]": 1,
    "G|[H:27][O:28][H:29]": 1,
    "G|[H:30][O:31][H:32]": 1,
    "C|c405d963ccb75aa7c627ac323e2ecfc15ae640b96715c51f152e46df7d7a4254": 1,
    "C|fb7b36ca319e72a6aac0b457f86916bd1597a4020d0140211eb05da451213ef2": 1
  }
}

```

</details>