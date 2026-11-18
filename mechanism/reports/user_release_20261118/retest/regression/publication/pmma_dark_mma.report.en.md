# pmma_dark_mma

Frozen case assessment: passed

# PAGenT · Reaction mechanism candidates

## Task conditions

- **Target product**：`C=C(C)C(=O)OC`

- **Target scope**：Released molecule

- **Thermal reactions**：Allowed

- **Photon limit**：0

- **Ionic processes**：Disabled

- **Explicit reagents**：No additional reagents

- **Repeat structure**：`[*:1]CC(C)(C(=O)OC)[*:2]`

- **Search depth**：12

- **State expansion limit**：2500

- **Time limit**：120 s

- **Intermediate requirement location**：On the target dependency chain

- **Unordered required structures**：None

- **Ordered required structures**：None

Stop reason：Requested path count reached

Replay verification：Passed

## Reaction mechanism candidates 1

### Step 1 · sigma homolysis

Average-bond-energy estimate：+348.0 kJ mol⁻¹；Photons：0

break C—C bond; generate two monoradical polymer fragments.

$$
\begin{gathered}\cdots{ - }\allowbreak \mathrm{C}\left(\mathrm{CH}_{3}\right)\left(\mathrm{C}\left(=\mathrm{O}\right){ - }\allowbreak \mathrm{O}{ - }\allowbreak \mathrm{CH}_{3}\right){ - }\allowbreak \mathrm{CH}_{2}{ - }\cdots \\ \downarrow \\ \cdots{ - }\allowbreak \mathrm{C}^{\bullet}\left(\mathrm{CH}_{3}\right)\left(\mathrm{C}\left(=\mathrm{O}\right){ - }\allowbreak \mathrm{O}{ - }\allowbreak \mathrm{CH}_{3}\right) \\ {}+ \cdots{ - }\allowbreak \mathrm{CH}_{2}^{\bullet}\end{gathered}
$$

Ellipses abbreviate unchanged polymer segments; connectivity follows the structure diagram. Reaction centres, relevant side groups, radicals and charges remain explicit.

<details><summary>Technical record</summary>



```json

{
  "event": "32f554b2ccfcdb4fbd1619609e59bf7668fa32b8356e46c972a6034abf31df5a",
  "rule": "radical.sigma_homolysis",
  "edits": [
    {
      "atoms": [
        15,
        22
      ],
      "before": 1,
      "after": 0,
      "maps": [
        16,
        23
      ]
    }
  ],
  "evidence": {
    "grade": "structural_template",
    "scope": "No polymer-specific transition state or rate is asserted."
  },
  "pending": [],
  "inventory": {
    "C|a6d01f9b3658f96d6cb25eed82d919567cc2a6a74b71d5fc462c14896c4363fe": 1,
    "C|b64faece3f83fcf8e1e20de65281f5644716394c4d4e1380d7f870384dbf4f20": 1
  }
}

```

</details>

### Representation change

Real-context representation change; not a chemical step or energy level.

<details><summary>Technical record</summary>



```json

{
  "event": "7f60a6f93fee788b2134e0e400252f28fd3814b224cd50e13e338634962fcd75",
  "rule": "polymer.materialize_real_continuation",
  "edits": [],
  "evidence": {
    "grade": "input_topology",
    "scope": "Expand real structure and/or activate known support to test a local rule; no reaction asserted."
  },
  "pending": [],
  "inventory": {
    "C|a6d01f9b3658f96d6cb25eed82d919567cc2a6a74b71d5fc462c14896c4363fe": 1,
    "C|fd6eb4115edc24219fe3c6157f8abd1a6206f84b49e9cd3f17c4b8d732ea4969": 1
  }
}

```

</details>

### Step 2 · beta scission

Average-bond-energy estimate：+82.0 kJ mol⁻¹；Photons：0

C—C bond order 1 → 2; break C—C bond.

$$
\begin{gathered}\cdots{ - }\allowbreak \mathrm{CH}_{2}{ - }\allowbreak \mathrm{C}\left(\mathrm{CH}_{3}\right)\left(\mathrm{C}\left(=\mathrm{O}\right){ - }\allowbreak \mathrm{O}{ - }\allowbreak \mathrm{CH}_{3}\right){ - }\allowbreak \mathrm{CH}_{2}^{\bullet} \\ \downarrow \\ \cdots{ - }\allowbreak \mathrm{CH}_{2}^{\bullet} \\ {}+ \mathrm{CH}_{2}=\mathrm{C}\left(\mathrm{CH}_{3}\right){ - }\allowbreak \mathrm{C}\left(=\mathrm{O}\right){ - }\allowbreak \mathrm{O}{ - }\allowbreak \mathrm{CH}_{3}\end{gathered}
$$

Ellipses abbreviate unchanged polymer segments; connectivity follows the structure diagram. Reaction centres, relevant side groups, radicals and charges remain explicit.

<details><summary>Technical record</summary>



```json

{
  "event": "5fe9cd603e85a3ae5e306f7e4ae5980c775d80f981ed0f6be34d3a50832bf70b",
  "rule": "radical.beta_scission",
  "edits": [
    {
      "atoms": [
        0,
        10
      ],
      "before": 1,
      "after": 2,
      "maps": [
        16,
        38
      ]
    },
    {
      "atoms": [
        10,
        3
      ],
      "before": 1,
      "after": 0,
      "maps": [
        38,
        31
      ]
    }
  ],
  "evidence": {
    "grade": "structural_template",
    "scope": "No polymer-specific transition state or rate is asserted."
  },
  "pending": [],
  "inventory": {
    "C|a6d01f9b3658f96d6cb25eed82d919567cc2a6a74b71d5fc462c14896c4363fe": 1,
    "C|826796a667b815e583843f701608e2851927767cb1caf6170659373a99b35f84": 1,
    "G|[C:16]([H:29])([H:30])=[C:38]([C:39]([H:32])([H:33])[H:34])[C:40](=[O:41])[O:42][C:43]([H:35])([H:36])[H:37]": 1
  }
}

```

</details>