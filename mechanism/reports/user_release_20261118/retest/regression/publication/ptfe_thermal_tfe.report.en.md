# ptfe_thermal_tfe

Frozen case assessment: passed

# PAGenT · Reaction mechanism candidates

## Task conditions

- **Target product**：`C(=C(F)F)(F)F`

- **Target scope**：Released molecule

- **Thermal reactions**：Allowed

- **Photon limit**：0

- **Ionic processes**：Disabled

- **Explicit reagents**：No additional reagents

- **Repeat structure**：`[*:1]C(F)(F)C(F)(F)[*:2]`

- **Search depth**：12

- **State expansion limit**：3500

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
  "event": "d84f691d6c7ab229548d0f1d57012ecbe2df27ebedda422321a3299569d376f3",
  "rule": "polymer.materialize_real_continuation",
  "edits": [],
  "evidence": {
    "grade": "input_topology",
    "scope": "Expand real structure and/or activate known support to test a local rule; no reaction asserted."
  },
  "pending": [],
  "inventory": {
    "C|71c201cc49adf1ebe616c8fc35319868be6c8fcfdcb7f7cb86c6ef52dcd879d1": 1
  }
}

```

</details>

### Step 1 · sigma homolysis

Average-bond-energy estimate：+348.0 kJ mol⁻¹；Photons：0

break C—C bond; generate two monoradical polymer fragments.

$$
\begin{gathered}\cdots{ - }\allowbreak \mathrm{C}\left(\mathrm{F}\right)\left(\mathrm{F}\right){ - }\allowbreak \mathrm{C}\left(\mathrm{F}\right)\left(\mathrm{F}\right){ - }\cdots \\ \downarrow \\ \cdots{ - }\allowbreak \mathrm{C}^{\bullet}\left(\mathrm{F}\right)\left(\mathrm{F}\right) \\ {}+ \cdots{ - }\allowbreak \mathrm{C}^{\bullet}\left(\mathrm{F}\right)\left(\mathrm{F}\right)\end{gathered}
$$

Ellipses abbreviate unchanged polymer segments; connectivity follows the structure diagram. Reaction centres, relevant side groups, radicals and charges remain explicit.

<details><summary>Technical record</summary>



```json

{
  "event": "216491e2436022ca1e49ad29aa47712421297346bd71751bf5b27d8c26a67939",
  "rule": "radical.sigma_homolysis",
  "edits": [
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
    }
  ],
  "evidence": {
    "grade": "structural_template",
    "scope": "No polymer-specific transition state or rate is asserted."
  },
  "pending": [],
  "inventory": {
    "C|6e4631e3af129beb9b28b956bba6bb93c9edccc60b404ed1806c7a30e0a09070": 1,
    "C|7e1b3ffd4e2a108839e43e69a39862dd550cd8ffa4b223b6f35e3f0bbf864397": 1
  }
}

```

</details>

### Representation change

Real-context representation change; not a chemical step or energy level.

<details><summary>Technical record</summary>



```json

{
  "event": "87759ab11e1e2b26c6cf139982d3b56e0383bb8c29267a57d08b4b5c6cbefd19",
  "rule": "polymer.materialize_real_continuation",
  "edits": [],
  "evidence": {
    "grade": "input_topology",
    "scope": "Expand real structure and/or activate known support to test a local rule; no reaction asserted."
  },
  "pending": [],
  "inventory": {
    "C|6e4631e3af129beb9b28b956bba6bb93c9edccc60b404ed1806c7a30e0a09070": 1,
    "C|77ba53dd8673ca2927d40575d473a13f2635117429bd809d3e780396c2e562aa": 1
  }
}

```

</details>

### Step 2 · beta scission

Average-bond-energy estimate：+82.0 kJ mol⁻¹；Photons：0

C—C bond order 1 → 2; break C—C bond.

$$
\begin{gathered}\cdots{ - }\allowbreak \mathrm{C}\left(\mathrm{F}\right)\left(\mathrm{F}\right){ - }\allowbreak \mathrm{C}\left(\mathrm{F}\right)\left(\mathrm{F}\right){ - }\allowbreak \mathrm{C}^{\bullet}\left(\mathrm{F}\right)\left(\mathrm{F}\right) \\ \downarrow \\ \cdots{ - }\allowbreak \mathrm{C}^{\bullet}\left(\mathrm{F}\right)\left(\mathrm{F}\right) \\ {}+ \mathrm{F}{ - }\allowbreak \mathrm{C}\left(\mathrm{F}\right)=\mathrm{C}\left(\mathrm{F}\right){ - }\allowbreak \mathrm{F}\end{gathered}
$$

Ellipses abbreviate unchanged polymer segments; connectivity follows the structure diagram. Reaction centres, relevant side groups, radicals and charges remain explicit.

<details><summary>Technical record</summary>



```json

{
  "event": "6b4104a8b4d3198dfd1c60ef244e8453bd17ce2ab0d8c043b3f2c0fd2ea26424",
  "rule": "radical.beta_scission",
  "edits": [
    {
      "atoms": [
        0,
        6
      ],
      "before": 1,
      "after": 2,
      "maps": [
        1,
        10
      ]
    },
    {
      "atoms": [
        6,
        3
      ],
      "before": 1,
      "after": 0,
      "maps": [
        10,
        7
      ]
    }
  ],
  "evidence": {
    "grade": "structural_template",
    "scope": "No polymer-specific transition state or rate is asserted."
  },
  "pending": [],
  "inventory": {
    "C|6e4631e3af129beb9b28b956bba6bb93c9edccc60b404ed1806c7a30e0a09070": 1,
    "C|45f79d09f6966e347515d9c3501184fb78da8b6a98c7d194754911e2cd734b10": 1,
    "G|[C:1]([F:2])([F:3])=[C:10]([F:11])[F:12]": 1
  }
}

```

</details>