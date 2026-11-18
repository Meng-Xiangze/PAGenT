# constraints_unordered

Frozen case assessment: passed

# PAGenT · Reaction mechanism candidates

## Task conditions

- **Target product**：`C=O`

- **Target scope**：Released molecule

- **Thermal reactions**：Allowed

- **Photon limit**：0

- **Ionic processes**：Restricted ionic channels

- **Explicit reagents**：`[C-]#[O+] × 1 ; CO[O] × 1 ; O=O × 1`

- **Repeat structure**：Real continuation context; see structure data

- **Search depth**：3

- **State expansion limit**：2500

- **Time limit**：120 s

- **Intermediate requirement location**：On the target dependency chain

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
    "O|[\"oxygen_electronic_state\",\"X3Sigma_g-\",\"[O:9]=[O:10]\"]": 1,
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
    "O|[\"oxygen_electronic_state\",\"X3Sigma_g-\",\"[O:9]=[O:10]\"]": 1,
    "G|[C:1](=[O:2])=[O:8]": 1,
    "G|[H:3][C:4]([H:5])([H:6])[O:7]": 1
  }
}

```

</details>

### Step 3 · disproportionation / open-shell pi H acceptor

Average-bond-energy estimate：-180.0 kJ mol⁻¹；Photons：0

break ?—C bond; form ?—O bond; C—O bond order 1 → 2; O—O bond order 2 → 1.

$$
\begin{gathered}\mathrm{CH}_{3}{ - }\allowbreak \mathrm{O}^{\bullet} \\ {}+ {}^{3}\mathrm{O}_{2} \\ \downarrow \\ \mathrm{CH}_{2}=\mathrm{O} \\ {}+ \mathrm{OH}{ - }\allowbreak \mathrm{O}^{\bullet}\end{gathered}
$$

Ellipses abbreviate unchanged polymer segments; connectivity follows the structure diagram. Reaction centres, relevant side groups, radicals and charges remain explicit.

<details><summary>Technical record</summary>



```json

{
  "event": "90e2a536befced62ddb626df14b5fafa13b91d71d90021697ee79e6e6223da03",
  "rule": "legacy.disproportionation_/_open-shell_pi_H_acceptor",
  "edits": [
    {
      "atoms": [
        0,
        1
      ],
      "before": 1,
      "after": 0,
      "maps": [
        3,
        4
      ]
    },
    {
      "atoms": [
        0,
        6
      ],
      "before": 0,
      "after": 1,
      "maps": [
        3,
        10
      ]
    },
    {
      "atoms": [
        1,
        4
      ],
      "before": 1,
      "after": 2,
      "maps": [
        4,
        7
      ]
    },
    {
      "atoms": [
        5,
        6
      ],
      "before": 2,
      "after": 1,
      "maps": [
        9,
        10
      ]
    }
  ],
  "evidence": {
    "grade": "legacy_structural_template",
    "scope": "See recorded rule and its specific evidence limits."
  },
  "pending": [],
  "inventory": {
    "G|[C:1](=[O:2])=[O:8]": 1,
    "G|[C:4]([H:5])([H:6])=[O:7]": 1,
    "G|[H:3][O:10][O:9]": 1
  }
}

```

</details>