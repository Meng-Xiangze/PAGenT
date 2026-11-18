# holdout_shared_crosslink_cycle

Frozen case assessment: passed

# PAGenT · Reaction mechanism candidates

## Task conditions

- **Target product**：`C=C`

- **Target scope**：Released molecule

- **Thermal reactions**：Allowed

- **Photon limit**：0

- **Ionic processes**：Disabled

- **Explicit reagents**：No additional reagents

- **Repeat structure**：Real continuation context; see structure data

- **Search depth**：6

- **State expansion limit**：100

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
  "event": "95482f91bf2a68b3ee40c3cd6eb8decbf89fec7eeeabb6ca895312927c5040d8",
  "rule": "polymer.materialize_real_continuation",
  "edits": [],
  "evidence": {
    "grade": "input_topology",
    "scope": "Expand real structure and/or activate known support to test a local rule; no reaction asserted."
  },
  "pending": [],
  "inventory": {
    "C|bc1a822adf56128cd5d4c2fcdf323429710b8936c8ed2c4d1e78498686b0db4c": 1
  }
}

```

</details>

### Step 1 · sigma homolysis

Average-bond-energy estimate：+348.0 kJ mol⁻¹；Photons：0

break C—C bond.

$$
\begin{gathered}\mathrm{CH}_{2}{}^{\langle 1\rangle}{ - }\allowbreak \mathrm{CH}_{2}{ - }\allowbreak \mathrm{CH}_{2}{ - }\allowbreak \mathrm{CH}_{2}\left(\mathrm{CH}_{2}{ - }\allowbreak \mathrm{CH}_{2}{}^{\langle 1\rangle}\right) \\ \downarrow \\ \mathrm{CH}_{2}^{\bullet}{ - }\allowbreak \mathrm{CH}_{2}{ - }\allowbreak \mathrm{CH}_{2}{ - }\allowbreak \mathrm{CH}_{2}{ - }\allowbreak \mathrm{CH}_{2}{ - }\allowbreak \mathrm{CH}_{2}^{\bullet}\end{gathered}
$$

Ellipses abbreviate unchanged polymer segments; connectivity follows the structure diagram. Reaction centres, relevant side groups, radicals and charges remain explicit.

<details><summary>Technical record</summary>



```json

{
  "event": "ec5cde1cb1d4aaf3dac117fac056b1ebf663b6c53e8b6c56dc64280b8bdae1b5",
  "rule": "radical.sigma_homolysis",
  "edits": [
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
    }
  ],
  "evidence": {
    "grade": "structural_template",
    "scope": "No polymer-specific transition state or rate is asserted."
  },
  "pending": [],
  "inventory": {
    "G|[C:1]([C:2]([H:9])[H:10])([H:7])([H:8])[C:20]([H:17])([H:18])[C:19]([C:4]([C:3]([H:11])[H:12])([H:13])[H:14])([H:15])[H:16]": 1
  }
}

```

</details>

### Step 2 · beta scission

Average-bond-energy estimate：+82.0 kJ mol⁻¹；Photons：0

C—C bond order 1 → 2; break C—C bond.

$$
\begin{gathered}\mathrm{CH}_{2}^{\bullet}{ - }\allowbreak \mathrm{CH}_{2}{ - }\allowbreak \mathrm{CH}_{2}{ - }\allowbreak \mathrm{CH}_{2}{ - }\allowbreak \mathrm{CH}_{2}{ - }\allowbreak \mathrm{CH}_{2}^{\bullet} \\ \downarrow \\ \mathrm{CH}_{2}=\mathrm{CH}_{2} \\ {}+ \mathrm{CH}_{2}^{\bullet}{ - }\allowbreak \mathrm{CH}_{2}{ - }\allowbreak \mathrm{CH}_{2}{ - }\allowbreak \mathrm{CH}_{2}^{\bullet}\end{gathered}
$$

Ellipses abbreviate unchanged polymer segments; connectivity follows the structure diagram. Reaction centres, relevant side groups, radicals and charges remain explicit.

<details><summary>Technical record</summary>



```json

{
  "event": "0a6ff090c1294ed7f550e333a9798298096dc564afea66550b5dd9844dc25620",
  "rule": "legacy.beta_scission",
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
        6
      ],
      "before": 1,
      "after": 0,
      "maps": [
        1,
        20
      ]
    }
  ],
  "evidence": {
    "grade": "legacy_structural_template",
    "scope": "See recorded rule and its specific evidence limits."
  },
  "pending": [],
  "inventory": {
    "G|[C:1](=[C:2]([H:9])[H:10])([H:7])[H:8]": 1,
    "G|[C:3]([C:4]([H:13])([H:14])[C:19]([H:15])([H:16])[C:20]([H:17])[H:18])([H:11])[H:12]": 1
  }
}

```

</details>