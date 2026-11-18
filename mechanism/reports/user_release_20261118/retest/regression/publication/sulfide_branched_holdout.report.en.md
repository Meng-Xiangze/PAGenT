# sulfide_branched_holdout

Frozen case assessment: passed

# PAGenT · Reaction mechanism candidates

## Task conditions

- **Target product**：`[S](=O)`

- **Target scope**：Polymer motif

- **Thermal reactions**：Allowed

- **Photon limit**：0

- **Ionic processes**：Restricted ionic channels

- **Explicit reagents**：`O=O × 1 ; O × 1`

- **Repeat structure**：`[*:1]CC(CSCC)SCC[*:2]`

- **Search depth**：6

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
  "event": "90de662262bf9e506734e412ec4a85288625b39dcd6e7a4746c8fe79efe8abf9",
  "rule": "polymer.materialize_real_continuation",
  "edits": [],
  "evidence": {
    "grade": "input_topology",
    "scope": "Expand real structure and/or activate known support to test a local rule; no reaction asserted."
  },
  "pending": [],
  "inventory": {
    "G|[H:26][O:27][H:28]": 1,
    "O|[\"oxygen_electronic_state\",\"a1Delta_g\",\"[O:24]=[O:25]\"]": 1,
    "C|9c9624e5abb4ae636bf477dbd818dc71da40d39270e6332672cb5079f2db1192": 1
  }
}

```

</details>

### Representation change

Real-context representation change; not a chemical step or energy level.

<details><summary>Technical record</summary>



```json

{
  "event": "5fd74729b44406a6769852a19dbe70e11aa2e4f9d89511e295e0d124852d640a",
  "rule": "polymer.activate_materialized_region",
  "edits": [],
  "evidence": {
    "grade": "input_topology",
    "scope": "Expand real structure and/or activate known support to test a local rule; no reaction asserted."
  },
  "pending": [],
  "inventory": {
    "G|[H:26][O:27][H:28]": 1,
    "O|[\"oxygen_electronic_state\",\"a1Delta_g\",\"[O:24]=[O:25]\"]": 1,
    "C|6ccdfb38be4e7a7b0db59f7d46765f46afd07f4870b3062b1c2ca3fc4d8bc273": 1
  }
}

```

</details>

### Representation change

Real-context representation change; not a chemical step or energy level.

<details><summary>Technical record</summary>



```json

{
  "event": "e5c6a9f06e8741923216f09cdbb4674b7d330c99a4cb2c1e25aaadec6948e8b0",
  "rule": "polymer.materialize_real_continuation",
  "edits": [],
  "evidence": {
    "grade": "input_topology",
    "scope": "Expand real structure and/or activate known support to test a local rule; no reaction asserted."
  },
  "pending": [],
  "inventory": {
    "G|[H:26][O:27][H:28]": 1,
    "O|[\"oxygen_electronic_state\",\"a1Delta_g\",\"[O:24]=[O:25]\"]": 1,
    "C|6365e95f3d1308dc681a7f72951b2d5a27cf96159b58fb60e69909785d22251c": 1
  }
}

```

</details>

### Step 1 · singlet O2 sulfide persulfoxide addition

Average-bond-energy estimate：Pending；Photons：0

O—O bond order 2.0 → 1; form S—O bond.

$$
\begin{gathered}\cdots{ - }\allowbreak \mathrm{CH}\left(\mathrm{CH}_{2}{ - }\allowbreak \mathrm{S}{ - }\allowbreak \mathrm{CH}_{2}{ - }\allowbreak \mathrm{CH}_{3}\right){ - }\cdots \\ {}+ {}^{1}\mathrm{O}_{2} \\ \downarrow \\ \cdots{ - }\allowbreak \mathrm{CH}\left(\mathrm{CH}_{2}{ - }\allowbreak \mathrm{S}^{+}\left(\mathrm{O}{ - }\allowbreak \mathrm{O}^{-}\right){ - }\allowbreak \mathrm{CH}_{2}{ - }\allowbreak \mathrm{CH}_{3}\right){ - }\cdots\end{gathered}
$$

Ellipses abbreviate unchanged polymer segments; connectivity follows the structure diagram. Reaction centres, relevant side groups, radicals and charges remain explicit.

<details><summary>Technical record</summary>



```json

{
  "event": "630503b806e6ea5cc7c489d27b8dfffde4f276d49c01e8bd89f99fda1e35a587",
  "rule": "ros.singlet_O2_sulfide_persulfoxide_addition",
  "edits": [
    {
      "atoms": [
        71,
        72
      ],
      "before": 2.0,
      "after": 1,
      "maps": [
        24,
        25
      ]
    },
    {
      "atoms": [
        17,
        71
      ],
      "before": 0,
      "after": 1,
      "maps": [
        18,
        24
      ]
    }
  ],
  "evidence": {
    "grade": "model_quantum_chemistry",
    "doi": [
      "10.1021/ja973782d"
    ],
    "scope": "Dimethyl sulfide + singlet O2: weakly bound dipolar persulfoxide; named charge-separated local exception."
  },
  "pending": [
    {
      "reason": "no parameterizable covalent resonance drawing"
    },
    {
      "reason": "uncancelled unknown real-bond terms: {'unparameterized:1:C,S': -12}"
    }
  ],
  "inventory": {
    "G|[H:26][O:27][H:28]": 1,
    "C|f67ca44401f9c170ac90d32399c27a229b3010717c881265f9fabe4dc9a98721": 1
  }
}

```

</details>

### Step 2 · persulfoxide outer oxygen transfer

Average-bond-energy estimate：Pending；Photons：0

break O—O bond; S—O bond order 1.0 → 2; form S—O bond.

$$
\begin{gathered}\cdots{ - }\allowbreak \mathrm{CH}\left(\mathrm{CH}_{2}{ - }\allowbreak \mathrm{S}^{+}\left(\mathrm{O}{ - }\allowbreak \mathrm{O}^{-}\right){ - }\allowbreak \mathrm{CH}_{2}{ - }\allowbreak \mathrm{CH}_{3}\right){ - }\allowbreak \mathrm{S}{ - }\cdots \\ \downarrow \\ \cdots{ - }\allowbreak \mathrm{CH}\left(\mathrm{CH}_{2}{ - }\allowbreak \mathrm{S}\left(=\mathrm{O}\right){ - }\allowbreak \mathrm{CH}_{2}{ - }\allowbreak \mathrm{CH}_{3}\right){ - }\allowbreak \mathrm{S}\left(=\mathrm{O}\right){ - }\cdots\end{gathered}
$$

Ellipses abbreviate unchanged polymer segments; connectivity follows the structure diagram. Reaction centres, relevant side groups, radicals and charges remain explicit.

<details><summary>Technical record</summary>



```json

{
  "event": "89b91330961d3c7556ada205ae562f387213e2115922356573b5afa3614bb49c",
  "rule": "ros.persulfoxide_outer_oxygen_transfer",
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
        17,
        23
      ],
      "before": 1.0,
      "after": 2,
      "maps": [
        18,
        24
      ]
    },
    {
      "atoms": [
        20,
        24
      ],
      "before": 0,
      "after": 2,
      "maps": [
        21,
        25
      ]
    }
  ],
  "evidence": {
    "grade": "model_quantum_chemistry",
    "doi": [
      "10.1021/ja973782d"
    ],
    "scope": "Computed TS1/TS2 transfers outer oxygen to dimethyl sulfide/sulfoxide; intrachain geometry not computed."
  },
  "pending": [
    {
      "reason": "no parameterizable covalent resonance drawing"
    },
    {
      "reason": "uncancelled unknown real-bond terms: {'unparameterized:1:C,S': 12, 'unparameterized:2:O,S': 2}"
    }
  ],
  "inventory": {
    "G|[H:26][O:27][H:28]": 1,
    "C|b1921c8e5bbfc6dd8c9bfb1918ffa66d19b537947132a60d6ade64cb6439075a": 1
  }
}

```

</details>