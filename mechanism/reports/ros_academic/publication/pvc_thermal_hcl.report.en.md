# pvc_thermal_hcl

Frozen case assessment: passed

# PAGenT · Reaction mechanism candidates

## Task conditions

- **Target product**：Cl

- **Target scope**：Released molecule

- **Thermal reactions**：Allowed

- **Photon limit**：0

- **Ionic processes**：Disabled

- **Explicit reagents**：No additional reagents

- **Repeat structure**：[*:1]CC(Cl)[*:2]

- **Search depth**：12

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
  "event": "5a12843d0efc09a09316119d2e9cbd9e49c8abcaa8f142478c490a3e3ebf45ce",
  "rule": "polymer.materialize_real_continuation",
  "edits": [],
  "evidence": {
    "grade": "input_topology",
    "scope": "Expand real structure and/or activate known support to test a local rule; no reaction asserted."
  },
  "pending": [],
  "inventory": {
    "C|90deccada41496013ce623a85efd3987079ccd22eef3fe8ca5300e2d579c4a42": 1
  }
}

```

</details>

### Step 1 · neutral beta-HCl elimination

Average-bond-energy estimate：+55.0 kJ mol⁻¹；Photons：0

C—C bond order 1 → 2; break C—? bond; break C—Cl bond; form Cl—? bond.

$$
\begin{gathered}\cdots{ - }\allowbreak \mathrm{CH}_{2}{ - }\allowbreak \mathrm{CH}\left(\mathrm{Cl}\right){ - }\cdots \\ \downarrow \\ \cdots{ - }\allowbreak \mathrm{CH}=\mathrm{CH}{ - }\cdots \\ {}+ \mathrm{ClH}\end{gathered}
$$

Ellipses abbreviate unchanged polymer segments; connectivity follows the structure diagram. Reaction centres, relevant side groups, radicals and charges remain explicit.

<details><summary>Technical record</summary>



```json

{
  "event": "87a176ce8824a10ff64fcde9d9de9c8c31c08b574453d8829c905573a9759ea6",
  "rule": "concerted.neutral_beta-HCl_elimination",
  "edits": [
    {
      "atoms": [
        0,
        1
      ],
      "before": 1,
      "after": 2,
      "maps": [
        1,
        2
      ]
    },
    {
      "atoms": [
        0,
        3
      ],
      "before": 1,
      "after": 0,
      "maps": [
        1,
        4
      ]
    },
    {
      "atoms": [
        1,
        2
      ],
      "before": 1,
      "after": 0,
      "maps": [
        2,
        3
      ]
    },
    {
      "atoms": [
        2,
        3
      ],
      "before": 0,
      "after": 1,
      "maps": [
        3,
        4
      ]
    }
  ],
  "evidence": {
    "grade": "pending",
    "scope": "Graph template only; same formal net change may proceed via other surfaces or a stepwise mechanism."
  },
  "pending": [],
  "inventory": {
    "C|a25cdb842f055c41edab45832bad54fff39342d3f2027ac6d910cbc1c0609db1": 1,
    "G|[Cl:3][H:4]": 1
  }
}

```

</details>