# pp_thermal_alkene

Frozen case assessment: passed

# PAGenT · Reaction mechanism candidates

## Task conditions

- **Target product**：[#6]=[#6]

- **Target scope**：Polymer motif

- **Thermal reactions**：Allowed

- **Photon limit**：0

- **Ionic processes**：Disabled

- **Explicit reagents**：No additional reagents

- **Repeat structure**：[*:1]CC(C)[*:2]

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
  "event": "65f51fc96f9240151dec2a4f176bd0d34d55f9e6d50582cf5fae4a09f98270f5",
  "rule": "polymer.materialize_real_continuation",
  "edits": [],
  "evidence": {
    "grade": "input_topology",
    "scope": "Expand real structure and/or activate known support to test a local rule; no reaction asserted."
  },
  "pending": [],
  "inventory": {
    "C|2186a0d3406e7280f596155253eccd05fbfd1c02a7bcb49ef650118cd783e388": 1
  }
}

```

</details>

### Representation change

Real-context representation change; not a chemical step or energy level.

<details><summary>Technical record</summary>



```json

{
  "event": "674434103998a9a2942ca7a12fc57382c90f63cd6c7afe54e2e81800c17d05bc",
  "rule": "polymer.activate_materialized_region",
  "edits": [],
  "evidence": {
    "grade": "input_topology",
    "scope": "Expand real structure and/or activate known support to test a local rule; no reaction asserted."
  },
  "pending": [],
  "inventory": {
    "C|3573b85e7a7c21c975252c2b64434cd9a75f338133ad73c6b2a7053723e56abd": 1
  }
}

```

</details>

### Step 1 · sigma homolysis

Average-bond-energy estimate：+348.0 kJ mol⁻¹；Photons：0

break C—C bond; generate two monoradical components.

$$
\begin{gathered}\cdots{ - }\allowbreak \mathrm{CH}\left(\mathrm{CH}_{3}\right){ - }\cdots \\ \downarrow \\ \cdots{ - }\allowbreak \mathrm{CH}^{\bullet}{ - }\cdots \\ {}+ \mathrm{CH}_{3}^{\bullet}\end{gathered}
$$

Ellipses abbreviate unchanged polymer segments; connectivity follows the structure diagram. Reaction centres, relevant side groups, radicals and charges remain explicit.

<details><summary>Technical record</summary>



```json

{
  "event": "07cd0c0c2226b47b3f2e6b7d2aa97409ce1b85f6aea21333e07f9c6d4cf38f91",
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
    "C|932a5e7fd71ca6b5b508b464fa3c73c9c8c403285a0a0d7cc35bc4b3e115f59e": 1,
    "G|[C:3]([H:7])([H:8])[H:9]": 1
  }
}

```

</details>

### Representation change

Real-context representation change; not a chemical step or energy level.

<details><summary>Technical record</summary>



```json

{
  "event": "921561fa0786d66c5bffb040a6bcd64721d109ae7f6b8d79464b3743eb5bfcaf",
  "rule": "polymer.materialize_real_continuation",
  "edits": [],
  "evidence": {
    "grade": "input_topology",
    "scope": "Expand real structure and/or activate known support to test a local rule; no reaction asserted."
  },
  "pending": [],
  "inventory": {
    "G|[C:3]([H:7])([H:8])[H:9]": 1,
    "C|dbe5a09590c286e7868ddd17e2ed26a06292057df77de256b3ea6e66964121f4": 1
  }
}

```

</details>

### Step 2 · beta scission

Average-bond-energy estimate：+82.0 kJ mol⁻¹；Photons：0

C—C bond order 1 → 2; break C—C bond.

$$
\begin{gathered}\cdots{ - }\allowbreak \mathrm{CH}^{\bullet}{ - }\allowbreak \mathrm{CH}_{2}{ - }\allowbreak \mathrm{CH}\left(\mathrm{CH}_{3}\right){ - }\cdots \\ \downarrow \\ \cdots{ - }\allowbreak \mathrm{CH}^{\bullet}\left(\mathrm{CH}_{3}\right) \\ {}+ \cdots{ - }\allowbreak \mathrm{CH}=\mathrm{CH}_{2}\end{gathered}
$$

Ellipses abbreviate unchanged polymer segments; connectivity follows the structure diagram. Reaction centres, relevant side groups, radicals and charges remain explicit.

<details><summary>Technical record</summary>



```json

{
  "event": "4cd74bd1b94f5c716cb339040c93460772021115451da52b01059528fed24260",
  "rule": "radical.beta_scission",
  "edits": [
    {
      "atoms": [
        1,
        0
      ],
      "before": 1,
      "after": 2,
      "maps": [
        2,
        1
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
        11
      ]
    }
  ],
  "evidence": {
    "grade": "structural_template",
    "scope": "No polymer-specific transition state or rate is asserted."
  },
  "pending": [],
  "inventory": {
    "G|[C:3]([H:7])([H:8])[H:9]": 1,
    "C|716a8add7ca8bc0bf724d6cd6f76ba1650ac4ba5f52a54e8ee232ac831f68f52": 1,
    "C|cf447650475060232e8c163cd6b81f55336d2aa0e45ece1da1c437552cdcea1f": 1
  }
}

```

</details>