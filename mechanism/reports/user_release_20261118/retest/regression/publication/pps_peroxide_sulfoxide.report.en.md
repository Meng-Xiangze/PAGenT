# pps_peroxide_sulfoxide

Frozen case assessment: passed

# PAGenT · Reaction mechanism candidates

## Task conditions

- **Target product**：`[S;+0](=[O;+0;H0])`

- **Target scope**：Polymer motif

- **Thermal reactions**：Allowed

- **Photon limit**：0

- **Ionic processes**：Restricted ionic channels

- **Explicit reagents**：`OO × 1`

- **Repeat structure**：`[*:1]c1ccc(S[*:2])cc1`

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
  "event": "4418a46dfff649a629119a67b23f6e8d7cf1a00a2b5dc2f7d713ba4cba1235ef",
  "rule": "polymer.materialize_real_continuation",
  "edits": [],
  "evidence": {
    "grade": "input_topology",
    "scope": "Expand real structure and/or activate known support to test a local rule; no reaction asserted."
  },
  "pending": [],
  "inventory": {
    "G|[H:12][O:13][O:14][H:15]": 1,
    "C|f345524503f01b059d68fd4f6b87b15c965662e59616f9b262c3671ab7addcb9": 1
  }
}

```

</details>

### Step 1 · sulfide peroxide oxygen transfer

Average-bond-energy estimate：Pending；Photons：0

form S—O bond; break O—O bond; break O—? bond; form O—? bond.

$$
\begin{gathered}\cdots{ - }\allowbreak \mathrm{S}{ - }\cdots \\ {}+ \mathrm{OH}{ - }\allowbreak \mathrm{OH} \\ \downarrow \\ \cdots{ - }\allowbreak \mathrm{S}\left(=\mathrm{O}\right){ - }\cdots \\ {}+ \mathrm{OH}_{2}\end{gathered}
$$

Ellipses abbreviate unchanged polymer segments; connectivity follows the structure diagram. Reaction centres, relevant side groups, radicals and charges remain explicit.

<details><summary>Technical record</summary>



```json

{
  "event": "521aa91de7ded195f242b4c2a79e489816875ecc70fa92226be3471a909f0b7e",
  "rule": "sulfide_peroxide_oxygen_transfer",
  "edits": [
    {
      "atoms": [
        6,
        25
      ],
      "atom_maps": [
        7,
        13
      ],
      "before": 0,
      "after": 2,
      "maps": [
        7,
        13
      ]
    },
    {
      "atoms": [
        25,
        26
      ],
      "atom_maps": [
        13,
        14
      ],
      "before": 1,
      "after": 0,
      "maps": [
        13,
        14
      ]
    },
    {
      "atoms": [
        25,
        24
      ],
      "atom_maps": [
        13,
        12
      ],
      "before": 1,
      "after": 0,
      "maps": [
        13,
        12
      ]
    },
    {
      "atoms": [
        26,
        24
      ],
      "atom_maps": [
        14,
        12
      ],
      "before": 0,
      "after": 1,
      "maps": [
        14,
        12
      ]
    }
  ],
  "evidence": {
    "grade": "model_quantum_chemistry_partial",
    "url": [
      "https://pubs.acs.org/doi/10.1021/ja036762m"
    ],
    "scope": "Reference: dimethyl sulfide + H2O2 in aqueous solution. ROOH donors and polymer sites are structural extensions."
  },
  "pending": [
    {
      "reason": "uncancelled unknown real-bond terms: {'unparameterized:2:O,S': 1}"
    }
  ],
  "inventory": {
    "C|fe8bc9e8c3243795cbb27a5e4fad30b2a371a9c39d9798bb2012c5bbf4e040a7": 1,
    "G|[H:12][O:14][H:15]": 1
  }
}

```

</details>