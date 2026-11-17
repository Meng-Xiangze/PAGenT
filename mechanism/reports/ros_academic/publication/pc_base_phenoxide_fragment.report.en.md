# pc_base_phenoxide_fragment

Frozen case assessment: passed

# PAGenT · Reaction mechanism candidates

## Task conditions

- **Target product**：[O+0H1X2,O-1X1]-[c]

- **Target scope**：Polymer motif

- **Thermal reactions**：Disabled

- **Photon limit**：0

- **Ionic processes**：Restricted ionic channels

- **Explicit reagents**：[OH-] × 1 ; O × 1

- **Repeat structure**：[*:1]Oc1ccc(C(C)(C)c2ccc(OC(=O)[*:2])cc2)cc1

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
  "event": "d42cd337b35adaee2685b1b96072f28d07fbe32777c93e26062462e5bc013628",
  "rule": "polymer.materialize_real_continuation",
  "edits": [],
  "evidence": {
    "grade": "input_topology",
    "scope": "Expand real structure and/or activate known support to test a local rule; no reaction asserted."
  },
  "pending": [],
  "inventory": {
    "G|[H:34][O-:35]": 1,
    "G|[H:36][O:37][H:38]": 1,
    "C|ae155d2007a70577062494adfdd16b59b26e6c0765b2f9d90856507d57a77ab7": 1
  }
}

```

</details>

### Step 1 · nucleophilic carbonyl addition

Average-bond-energy estimate：Pending；Photons：0

C—O bond order 2.0 → 1; form C—O bond.

$$
\begin{gathered}\cdots{ - }\allowbreak \mathrm{C}\left(=\mathrm{O}\right){ - }\cdots \\ {}+ \mathrm{OH}^{-} \\ \downarrow \\ \cdots{ - }\allowbreak \mathrm{C}\left(\mathrm{O}^{-}\right)\left(\mathrm{OH}\right){ - }\cdots\end{gathered}
$$

Ellipses abbreviate unchanged polymer segments; connectivity follows the structure diagram. Reaction centres, relevant side groups, radicals and charges remain explicit.

<details><summary>Technical record</summary>



```json

{
  "event": "fab8f05b7818b0a9458c790c3a8711270603698e79cfd327e5bb3bb882e6e2aa",
  "rule": "carbonyl_nucleophilic_addition",
  "edits": [
    {
      "atoms": [
        5,
        6
      ],
      "before": 2.0,
      "after": 1,
      "maps": [
        6,
        7
      ]
    },
    {
      "atoms": [
        5,
        69
      ],
      "before": 0,
      "after": 1,
      "maps": [
        6,
        35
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
    "G|[H:36][O:37][H:38]": 1,
    "C|f6f55f1a9e925e753f5ea2b894d01b9d1a7366e9edd41ff5bb92bc8e6d3f299f": 1
  }
}

```

</details>

### Step 2 · tetrahedral carbonyl elimination

Average-bond-energy estimate：Pending；Photons：0

C—O bond order 1.0 → 2; break C—O bond.

$$
\begin{gathered}\cdots{ - }\allowbreak \mathrm{O}{ - }\allowbreak \mathrm{C}\left(\mathrm{O}^{-}\right)\left(\mathrm{OH}\right){ - }\cdots \\ \downarrow \\ \cdots{ - }\allowbreak \mathrm{O}^{-} \\ {}+ \cdots{ - }\allowbreak \mathrm{C}\left(\mathrm{OH}\right)=\mathrm{O}\end{gathered}
$$

Ellipses abbreviate unchanged polymer segments; connectivity follows the structure diagram. Reaction centres, relevant side groups, radicals and charges remain explicit.

<details><summary>Technical record</summary>



```json

{
  "event": "e15cb7b2434bdc504ab33bbbc1ec1cf926aa5753423e3a078f86d6af30bdbe70",
  "rule": "tetrahedral_carbonyl_elimination",
  "edits": [
    {
      "atoms": [
        5,
        6
      ],
      "before": 1.0,
      "after": 2,
      "maps": [
        6,
        7
      ]
    },
    {
      "atoms": [
        5,
        4
      ],
      "before": 1.0,
      "after": 0,
      "maps": [
        6,
        5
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
    "G|[H:36][O:37][H:38]": 1,
    "C|50f3651e3e7296f1ba0e69754f2609e08268f939a15d78b89803000324f87a91": 1,
    "C|d6983f307ced6a73d19b2940f165a82cf5eac71c33f9779cbd17cbb908b3de21": 1
  }
}

```

</details>

### Step 3 · proton transfer

Average-bond-energy estimate：Pending；Photons：0

break O—? bond; form O—? bond.

$$
\begin{gathered}\cdots{ - }\allowbreak \mathrm{O}^{-} \\ {}+ \cdots{ - }\allowbreak \mathrm{OH} \\ \downarrow \\ \cdots{ - }\allowbreak \mathrm{OH} \\ {}+ \cdots{ - }\allowbreak \mathrm{O}^{-}\end{gathered}
$$

Ellipses abbreviate unchanged polymer segments; connectivity follows the structure diagram. Reaction centres, relevant side groups, radicals and charges remain explicit.

<details><summary>Technical record</summary>



```json

{
  "event": "0a3ef28c5e16222aa7726b5154d592d34fc473d29b0ad7df80a3c3b641a76cfa",
  "rule": "proton_transfer_hetero",
  "edits": [
    {
      "atoms": [
        35,
        34
      ],
      "before": 1.0,
      "after": 0,
      "maps": [
        35,
        34
      ]
    },
    {
      "atoms": [
        4,
        34
      ],
      "before": 0,
      "after": 1,
      "maps": [
        5,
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
    }
  ],
  "inventory": {
    "G|[H:36][O:37][H:38]": 1,
    "C|1d90e0c5b0e94da4e4421f4aa302d61a44ca09531954cecd82c33de3645b1642": 1,
    "C|fc5a56c88b924c3aea4bc99beab80f2bf88c07ff66cee5ce08cf5cb8e582a4a7": 1
  }
}

```

</details>