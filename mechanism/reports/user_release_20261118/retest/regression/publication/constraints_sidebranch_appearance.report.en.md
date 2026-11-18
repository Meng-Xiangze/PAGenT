# constraints_sidebranch_appearance

Frozen case assessment: passed

# PAGenT · Reaction mechanism candidates

## Task conditions

- **Target product**：`C[S]`

- **Target scope**：Released molecule

- **Thermal reactions**：Allowed

- **Photon limit**：0

- **Ionic processes**：Restricted ionic channels

- **Explicit reagents**：`[C-]#[O+] × 1 ; CO[O] × 1 ; CSSC × 1`

- **Repeat structure**：Real continuation context; see structure data

- **Search depth**：3

- **State expansion limit**：2500

- **Time limit**：120 s

- **Intermediate requirement location**：Appeared anywhere in the system

- **Unordered required structures**：`COO[C]=O · Separate molecule ; C[O] · Separate molecule`

- **Ordered required structures**：None

Stop reason：Requested path count reached

Replay verification：Passed

## Reaction mechanism candidates 1

### Step 1 · peroxy radical addition to CO

Average-bond-energy estimate：+66.0 kJ mol⁻¹；Photons：0

C—O bond order 3 → 2; form C—O bond.

$$
\begin{gathered}\mathrm{C}^{-}\equiv \mathrm{O}^{+} \\ {}+ \mathrm{CH}_{3}{ - }\allowbreak \mathrm{O}{ - }\allowbreak \mathrm{O}^{\bullet} \\ \downarrow \\ \mathrm{O}=\mathrm{C}^{\bullet}{ - }\allowbreak \mathrm{O}{ - }\allowbreak \mathrm{O}{ - }\allowbreak \mathrm{CH}_{3}\end{gathered}
$$

Ellipses abbreviate unchanged polymer segments; connectivity follows the structure diagram. Reaction centres, relevant side groups, radicals and charges remain explicit.

<details><summary>Technical record</summary>



```json

{
  "event": "0c7290237410bdf3f1bdd23d146c346fb966f8977227c0a8f542d9975a8bd769",
  "rule": "radical.CO_peroxy_addition",
  "edits": [
    {
      "atoms": [
        0,
        1
      ],
      "before": 3,
      "after": 2,
      "maps": [
        1,
        2
      ]
    },
    {
      "atoms": [
        0,
        7
      ],
      "before": 0,
      "after": 1,
      "maps": [
        1,
        8
      ]
    }
  ],
  "evidence": {
    "grade": "model_quantum_chemistry",
    "doi": [
      "10.1134/S0023158408010011",
      "10.1021/jp067597a"
    ],
    "scope": "ROO radical addition to CO; O-O bond retained in RO-O-C(radical)=O."
  },
  "pending": [],
  "inventory": {
    "G|[H:9][C:10]([H:11])([H:12])[S:13][S:14][C:15]([H:16])([H:17])[H:18]": 1,
    "G|[C:1](=[O:2])[O:8][O:7][C:4]([H:3])([H:5])[H:6]": 1
  }
}

```

</details>

### Step 2 · beta scission

Average-bond-energy estimate：-349.0 kJ mol⁻¹；Photons：0

C—O bond order 1 → 2; break O—O bond.

$$
\begin{gathered}\mathrm{O}=\mathrm{C}^{\bullet}{ - }\allowbreak \mathrm{O}{ - }\allowbreak \mathrm{O}{ - }\allowbreak \mathrm{CH}_{3} \\ \downarrow \\ \mathrm{O}=\mathrm{C}=\mathrm{O} \\ {}+ \mathrm{CH}_{3}{ - }\allowbreak \mathrm{O}^{\bullet}\end{gathered}
$$

Ellipses abbreviate unchanged polymer segments; connectivity follows the structure diagram. Reaction centres, relevant side groups, radicals and charges remain explicit.

<details><summary>Technical record</summary>



```json

{
  "event": "f2d591362ec4b686394f01dc1eb8840ef9bdab85d76097b7cd2f203f23ea3642",
  "rule": "legacy.beta_scission",
  "edits": [
    {
      "atoms": [
        0,
        2
      ],
      "before": 1,
      "after": 2,
      "maps": [
        1,
        8
      ]
    },
    {
      "atoms": [
        2,
        3
      ],
      "before": 1,
      "after": 0,
      "maps": [
        8,
        7
      ]
    }
  ],
  "evidence": {
    "grade": "legacy_structural_template",
    "scope": "See recorded rule and its specific evidence limits."
  },
  "pending": [],
  "inventory": {
    "G|[H:9][C:10]([H:11])([H:12])[S:13][S:14][C:15]([H:16])([H:17])[H:18]": 1,
    "G|[C:1](=[O:2])=[O:8]": 1,
    "G|[H:3][C:4]([H:5])([H:6])[O:7]": 1
  }
}

```

</details>

### Step 3 · sigma homolysis

Average-bond-energy estimate：Pending；Photons：0

break S—S bond; generate two monoradical components.

$$
\begin{gathered}\mathrm{CH}_{3}{ - }\allowbreak \mathrm{S}{ - }\allowbreak \mathrm{S}{ - }\allowbreak \mathrm{CH}_{3} \\ \downarrow \\ \mathrm{CH}_{3}{ - }\allowbreak \mathrm{S}^{\bullet} \\ {}+ \mathrm{S}^{\bullet}{ - }\allowbreak \mathrm{CH}_{3}\end{gathered}
$$

Ellipses abbreviate unchanged polymer segments; connectivity follows the structure diagram. Reaction centres, relevant side groups, radicals and charges remain explicit.

<details><summary>Technical record</summary>



```json

{
  "event": "4fd87349ba0b531b9fa8df8912c43042009e654ae9197032f098e7a0068af48f",
  "rule": "radical.sigma_homolysis",
  "edits": [
    {
      "atoms": [
        4,
        5
      ],
      "before": 1,
      "after": 0,
      "maps": [
        13,
        14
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
      "species": "[H:9][C:10]([H:11])([H:12])[S:13][S:14][C:15]([H:16])([H:17])[H:18]",
      "reason": "bond parameters outside the calibrated legacy CHOCl table"
    },
    {
      "side": "product",
      "species": "[H:9][C:10]([H:11])([H:12])[S:13]",
      "reason": "bond parameters outside the calibrated legacy CHOCl table"
    },
    {
      "side": "product",
      "species": "[S:14][C:15]([H:16])([H:17])[H:18]",
      "reason": "bond parameters outside the calibrated legacy CHOCl table"
    }
  ],
  "inventory": {
    "G|[C:1](=[O:2])=[O:8]": 1,
    "G|[H:3][C:4]([H:5])([H:6])[O:7]": 1,
    "G|[H:9][C:10]([H:11])([H:12])[S:13]": 1,
    "G|[S:14][C:15]([H:16])([H:17])[H:18]": 1
  }
}

```

</details>