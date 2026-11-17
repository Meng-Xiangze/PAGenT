# pu_acid_carbamic_fragment

Frozen case assessment: passed

# PAGenT · Reaction mechanism candidates

## Task conditions

- **Target product**：[O;+0;H1]-[CX4;H2]

- **Target scope**：Polymer motif

- **Thermal reactions**：Disabled

- **Photon limit**：0

- **Ionic processes**：Restricted ionic channels

- **Explicit reagents**：[OH3+] × 1 ; O × 2

- **Repeat structure**：[*:1]OCCCCOC(=O)NCCNC(=O)[*:2]

- **Search depth**：14

- **State expansion limit**：3500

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
\begin{gathered}\cdots{ - }\allowbreak \mathrm{C}\left(=\mathrm{O}\right){ - }\cdots \\ {}+ \mathrm{OH}_{3}^{+} \\ \downarrow \\ \cdots{ - }\allowbreak \mathrm{C}\left(=\mathrm{OH}^{+}\right){ - }\cdots \\ {}+ \mathrm{OH}_{2}\end{gathered}
$$

Ellipses abbreviate unchanged polymer segments; connectivity follows the structure diagram. Reaction centres, relevant side groups, radicals and charges remain explicit.

<details><summary>Technical record</summary>



```json

{
  "event": "7c66a1264ddcb5e00eec7f77666e1d7616f32bd2484ff925fdfa8b6f01c1b21b",
  "rule": "proton_transfer_hetero",
  "edits": [
    {
      "atoms": [
        31,
        33
      ],
      "before": 1.0,
      "after": 0,
      "maps": [
        30,
        32
      ]
    },
    {
      "atoms": [
        26,
        33
      ],
      "before": 0,
      "after": 1,
      "maps": [
        27,
        32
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
    },
    {
      "reason": "uncancelled unknown real-bond terms: {'unparameterized:1:C,N': -4, 'unparameterized:1:H,N': -2}"
    }
  ],
  "inventory": {
    "G|[H:33][O:34][H:35]": 1,
    "G|[H:36][O:37][H:38]": 1,
    "C|6198209c05faea56c4e47abdc05c26410adca027a62cedb4285e9a498bb1da75": 1,
    "G|[H:29][O:30][H:31]": 1
  }
}

```

</details>

### Step 2 · nucleophilic carbonyl addition

Average-bond-energy estimate：Pending；Photons：0

C—O bond order 2.0 → 1; form C—O bond.

$$
\begin{gathered}\cdots{ - }\allowbreak \mathrm{C}\left(=\mathrm{OH}^{+}\right){ - }\cdots \\ {}+ \mathrm{OH}_{2} \\ \downarrow \\ \cdots{ - }\allowbreak \mathrm{C}\left(\mathrm{OH}\right)\left(\mathrm{OH}_{2}^{+}\right){ - }\cdots\end{gathered}
$$

Ellipses abbreviate unchanged polymer segments; connectivity follows the structure diagram. Reaction centres, relevant side groups, radicals and charges remain explicit.

<details><summary>Technical record</summary>



```json

{
  "event": "bc54b05a66f2d0240ec2bc2fb83f2c2b5197393ba605aae2b730429825355239",
  "rule": "carbonyl_nucleophilic_addition",
  "edits": [
    {
      "atoms": [
        25,
        26
      ],
      "before": 2.0,
      "after": 1,
      "maps": [
        26,
        27
      ]
    },
    {
      "atoms": [
        25,
        32
      ],
      "before": 0,
      "after": 1,
      "maps": [
        26,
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
    "G|[H:33][O:34][H:35]": 1,
    "G|[H:36][O:37][H:38]": 1,
    "C|30d00dba186510415709a86209a73ce02b31ef8e299250c3bebaad765b6c24df": 1
  }
}

```

</details>

### Step 3 · proton transfer

Average-bond-energy estimate：Pending；Photons：0

break O—? bond; form O—? bond.

$$
\begin{gathered}\cdots{ - }\allowbreak \mathrm{O}{ - }\allowbreak \mathrm{C}\left(\mathrm{OH}\right)\left(\mathrm{OH}_{2}^{+}\right){ - }\cdots \\ \downarrow \\ \cdots{ - }\allowbreak \mathrm{OH}^{+}{ - }\allowbreak \mathrm{C}\left(\mathrm{OH}\right)\left(\mathrm{OH}\right){ - }\cdots\end{gathered}
$$

Ellipses abbreviate unchanged polymer segments; connectivity follows the structure diagram. Reaction centres, relevant side groups, radicals and charges remain explicit.

<details><summary>Technical record</summary>



```json

{
  "event": "2a8c4198a232608ff9e58a751a525a64bcc20be8aae81a4990c628d0b7e56521",
  "rule": "proton_transfer_hetero",
  "edits": [
    {
      "atoms": [
        29,
        30
      ],
      "before": 1.0,
      "after": 0,
      "maps": [
        30,
        31
      ]
    },
    {
      "atoms": [
        24,
        30
      ],
      "before": 0,
      "after": 1,
      "maps": [
        25,
        31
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
    "G|[H:33][O:34][H:35]": 1,
    "G|[H:36][O:37][H:38]": 1,
    "C|4a9c0e644d268f6e1bd9effbc0b2a25f32e5293f2607dc42de19fc7cc4f72e8f": 1
  }
}

```

</details>

### Step 4 · tetrahedral carbonyl elimination

Average-bond-energy estimate：Pending；Photons：0

C—O bond order 1.0 → 2; break C—O bond.

$$
\begin{gathered}\cdots{ - }\allowbreak \mathrm{OH}^{+}{ - }\allowbreak \mathrm{C}\left(\mathrm{OH}\right)\left(\mathrm{OH}\right){ - }\cdots \\ \downarrow \\ \cdots{ - }\allowbreak \mathrm{C}\left(=\mathrm{OH}^{+}\right){ - }\allowbreak \mathrm{OH} \\ {}+ \cdots{ - }\allowbreak \mathrm{OH}\end{gathered}
$$

Ellipses abbreviate unchanged polymer segments; connectivity follows the structure diagram. Reaction centres, relevant side groups, radicals and charges remain explicit.

<details><summary>Technical record</summary>



```json

{
  "event": "9d514518e5eb477dceba24d300458ac655da8e914db907e069914c8659167f10",
  "rule": "tetrahedral_carbonyl_elimination",
  "edits": [
    {
      "atoms": [
        25,
        29
      ],
      "before": 1.0,
      "after": 2,
      "maps": [
        26,
        30
      ]
    },
    {
      "atoms": [
        25,
        24
      ],
      "before": 1.0,
      "after": 0,
      "maps": [
        26,
        25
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
    "G|[H:33][O:34][H:35]": 1,
    "G|[H:36][O:37][H:38]": 1,
    "C|3313204b1a8c6dcd79ed31065c0e47f5263f375358af9d54d589f79e8cc07f99": 1,
    "C|6fd8700e3c5276985bdb35519d406df53fb8309b14f61da855565d838d6feb5e": 1
  }
}

```

</details>

### Step 5 · proton transfer

Average-bond-energy estimate：Pending；Photons：0

C—O bond order 1.0 → 2.0; C—O bond order 2.0 → 1.0; break O—? bond; form ?—O bond.

$$
\begin{gathered}\cdots{ - }\allowbreak \mathrm{C}\left(=\mathrm{OH}^{+}\right){ - }\allowbreak \mathrm{OH} \\ {}+ \mathrm{OH}_{2} \\ \downarrow \\ \cdots{ - }\allowbreak \mathrm{C}\left(\mathrm{OH}\right)=\mathrm{O} \\ {}+ \mathrm{OH}_{3}^{+}\end{gathered}
$$

Ellipses abbreviate unchanged polymer segments; connectivity follows the structure diagram. Reaction centres, relevant side groups, radicals and charges remain explicit.

<details><summary>Technical record</summary>



```json

{
  "event": "0121f4024727adac846bcc48e162a8bf7b915fdc42a50d2abbfe41a759eb6d6e",
  "rule": "proton_transfer_hetero",
  "edits": [
    {
      "atoms": [
        11,
        12
      ],
      "before": 1.0,
      "after": 2.0,
      "maps": [
        26,
        27
      ]
    },
    {
      "atoms": [
        11,
        15
      ],
      "before": 2.0,
      "after": 1.0,
      "maps": [
        26,
        30
      ]
    },
    {
      "atoms": [
        12,
        16
      ],
      "before": 1.0,
      "after": 0,
      "maps": [
        27,
        32
      ]
    },
    {
      "atoms": [
        16,
        19
      ],
      "before": 0,
      "after": 1.0,
      "maps": [
        32,
        34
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
    },
    {
      "reason": "uncancelled unknown real-bond terms: {'unparameterized:1:C,N': 4, 'unparameterized:1:H,N': 2}"
    }
  ],
  "inventory": {
    "G|[H:36][O:37][H:38]": 1,
    "C|6fd8700e3c5276985bdb35519d406df53fb8309b14f61da855565d838d6feb5e": 1,
    "C|21d7a0a1f0ceee89d8ae1de638e02f21452fc3f42222f09d382d541d970731ca": 1,
    "G|[H:32][O+:34]([H:33])[H:35]": 1
  }
}

```

</details>