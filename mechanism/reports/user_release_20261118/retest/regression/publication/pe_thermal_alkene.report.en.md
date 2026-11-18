# pe_thermal_alkene

Frozen case assessment: passed

# PAGenT · Reaction mechanism candidates

## Task conditions

- **Target product**：`[#6]=[#6]`

- **Target scope**：Polymer motif

- **Thermal reactions**：Allowed

- **Photon limit**：0

- **Ionic processes**：Disabled

- **Explicit reagents**：No additional reagents

- **Repeat structure**：`[*:1]CC[*:2]`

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
  "event": "14383687678986759de2424f12cba292297f6789c0028e9c30729ad48bf6d6e0",
  "rule": "polymer.materialize_real_continuation",
  "edits": [],
  "evidence": {
    "grade": "input_topology",
    "scope": "Expand real structure and/or activate known support to test a local rule; no reaction asserted."
  },
  "pending": [],
  "inventory": {
    "C|7b3cd6e184126f81de8c4f0c74d059a94f9f451b1771fc4b45c9a389ae0a43c3": 1
  }
}

```

</details>

### Step 1 · sigma homolysis

Average-bond-energy estimate：+348.0 kJ mol⁻¹；Photons：0

break C—C bond; generate two monoradical polymer fragments.

$$
\begin{gathered}\cdots{ - }\allowbreak \mathrm{CH}_{2}{ - }\allowbreak \mathrm{CH}_{2}{ - }\cdots \\ \downarrow \\ \cdots{ - }\allowbreak \mathrm{CH}_{2}^{\bullet} \\ {}+ \cdots{ - }\allowbreak \mathrm{CH}_{2}^{\bullet}\end{gathered}
$$

Ellipses abbreviate unchanged polymer segments; connectivity follows the structure diagram. Reaction centres, relevant side groups, radicals and charges remain explicit.

<details><summary>Technical record</summary>



```json

{
  "event": "877388e4b5f5adba8db9c9f44ae890aaa1719d0ad9bf96d88a586e82bd03008c",
  "rule": "radical.sigma_homolysis",
  "edits": [
    {
      "atoms": [
        0,
        1
      ],
      "before": 1,
      "after": 0,
      "maps": [
        1,
        2
      ]
    }
  ],
  "evidence": {
    "grade": "structural_template",
    "scope": "No polymer-specific transition state or rate is asserted."
  },
  "pending": [],
  "inventory": {
    "C|aedc06cdefa6a5f5dc6113bbce173ad6e7a3ee936746f87a31a8eac6d7f8887d": 1,
    "C|c6f361447bcc2d39d6781142bef18d57e2f7882eedbc55fa6564f3a87202acc0": 1
  }
}

```

</details>

### Representation change

Real-context representation change; not a chemical step or energy level.

<details><summary>Technical record</summary>



```json

{
  "event": "c9486bb85b49fb600d57866ac1a0f28631c03f61cf95f0b24602d17793133608",
  "rule": "polymer.materialize_real_continuation",
  "edits": [],
  "evidence": {
    "grade": "input_topology",
    "scope": "Expand real structure and/or activate known support to test a local rule; no reaction asserted."
  },
  "pending": [],
  "inventory": {
    "C|c6f361447bcc2d39d6781142bef18d57e2f7882eedbc55fa6564f3a87202acc0": 1,
    "C|6216954d0bfd39cabe769a9dbbbaa2525ee71fe4f8869045032d4fb181ba392a": 1
  }
}

```

</details>

### Step 2 · radical disproportionation

Average-bond-energy estimate：-266.0 kJ mol⁻¹；Photons：0

break C—? bond; C—C bond order 1 → 2; form C—? bond.

$$
\begin{gathered}\cdots{ - }\allowbreak \mathrm{CH}_{2}{ - }\allowbreak \mathrm{CH}_{2}^{\bullet} \\ {}+ \cdots{ - }\allowbreak \mathrm{CH}_{2}^{\bullet} \\ \downarrow \\ \cdots{ - }\allowbreak \mathrm{CH}=\mathrm{CH}_{2} \\ {}+ \cdots{ - }\allowbreak \mathrm{CH}_{3}\end{gathered}
$$

Ellipses abbreviate unchanged polymer segments; connectivity follows the structure diagram. Reaction centres, relevant side groups, radicals and charges remain explicit.

<details><summary>Technical record</summary>



```json

{
  "event": "624d48ad79558ac520f0df12196d4b0146e3fe7883eb9285398c835a479c4139",
  "rule": "radical.radical_disproportionation",
  "edits": [
    {
      "atoms": [
        4,
        7
      ],
      "before": 1,
      "after": 0,
      "maps": [
        8,
        11
      ]
    },
    {
      "atoms": [
        0,
        4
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
        16,
        7
      ],
      "before": 0,
      "after": 1,
      "maps": [
        2,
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
    "C|1dd1452f8a8b46f330323dab13b9210505c2846cf25754ed896c7ebf0222bf25": 1,
    "C|5176bfc328925fc28253bdc3d2964b804538cce54facb0bdaca2840f4d70c683": 1
  }
}

```

</details>