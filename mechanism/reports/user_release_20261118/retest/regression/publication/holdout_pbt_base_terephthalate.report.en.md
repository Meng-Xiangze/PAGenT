# holdout_pbt_base_terephthalate

Frozen case assessment: passed

# PAGenT · Reaction mechanism candidates

## Task conditions

- **Target product**：`[CX3](=[OX1])[O-]`

- **Target scope**：Polymer motif

- **Thermal reactions**：Disabled

- **Photon limit**：0

- **Ionic processes**：Restricted ionic channels

- **Explicit reagents**：`[OH-] × 2 ; O × 2`

- **Repeat structure**：`[*:1]OCCCCOC(=O)c1ccc(C(=O)[*:2])cc1`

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
  "event": "117bef0596d4496f844cdfa7da834113700c10685b7064a621a69eaf85d7f41b",
  "rule": "sp3_nucleophilic_substitution",
  "edits": [
    {
      "atoms": [
        23,
        24
      ],
      "before": 1.0,
      "after": 0,
      "maps": [
        24,
        25
      ]
    },
    {
      "atoms": [
        23,
        31
      ],
      "before": 0,
      "after": 1,
      "maps": [
        24,
        30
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
    "G|[H:31][O-:32]": 1,
    "G|[H:33][O:34][H:35]": 1,
    "G|[H:36][O:37][H:38]": 1,
    "C|3af23875c740c1db265a1f191488a719e03d415a1acf05a554070aeb493feea9": 1,
    "C|c2bdcd06baf53e88b3d2998ff53d70ff1d919dd189a3d22fe8c64a35874909b7": 1
  }
}

```

</details>