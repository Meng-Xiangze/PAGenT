# disulfide_thermal_scission

Frozen case assessment: passed

# PAGenT · Reaction mechanism candidates

## Task conditions

- **Target product**：[S;D1;H0]

- **Target scope**：Polymer motif

- **Thermal reactions**：Allowed

- **Photon limit**：0

- **Ionic processes**：Disabled

- **Explicit reagents**：No additional reagents

- **Repeat structure**：[*:1]CSSC[*:2]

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
  "event": "b2f1d4091d38951a67cbeaede99f7652e07409339db9f22935240812c202273b",
  "rule": "polymer.materialize_real_continuation",
  "edits": [],
  "evidence": {
    "grade": "input_topology",
    "scope": "Expand real structure and/or activate known support to test a local rule; no reaction asserted."
  },
  "pending": [],
  "inventory": {
    "C|e988057c51faa6066de0b583399224af285de439b8adeb1d7c38bfab96aa346d": 1
  }
}

```

</details>

### Representation change

Real-context representation change; not a chemical step or energy level.

<details><summary>Technical record</summary>



```json

{
  "event": "823bc79315b8b9fbc382d64a5ca845f4d43a304b0f17f4a6d5f081c713cf6176",
  "rule": "polymer.activate_materialized_region",
  "edits": [],
  "evidence": {
    "grade": "input_topology",
    "scope": "Expand real structure and/or activate known support to test a local rule; no reaction asserted."
  },
  "pending": [],
  "inventory": {
    "C|509aed6b3ce3f228be4f67255d8323df2d8f3c29ab5088b0ba862bb52d518a24": 1
  }
}

```

</details>

### Representation change

Real-context representation change; not a chemical step or energy level.

<details><summary>Technical record</summary>



```json

{
  "event": "e4a47189e2e22aed3bb0db25a49ee16f11749bae8ab09ce8c0b0f203afba2349",
  "rule": "polymer.materialize_real_continuation",
  "edits": [],
  "evidence": {
    "grade": "input_topology",
    "scope": "Expand real structure and/or activate known support to test a local rule; no reaction asserted."
  },
  "pending": [],
  "inventory": {
    "C|fc7dae118d039b1e3f693ea23bdd697335522f971544a5e211d9151b4a1d0142": 1
  }
}

```

</details>

### Step 1 · sigma homolysis

Average-bond-energy estimate：Pending；Photons：0

break S—S bond; generate two monoradical polymer fragments.

$$
\begin{gathered}\cdots{ - }\allowbreak \mathrm{S}{ - }\allowbreak \mathrm{S}{ - }\cdots \\ \downarrow \\ \cdots{ - }\allowbreak \mathrm{S}^{\bullet} \\ {}+ \cdots{ - }\allowbreak \mathrm{S}^{\bullet}\end{gathered}
$$

Ellipses abbreviate unchanged polymer segments; connectivity follows the structure diagram. Reaction centres, relevant side groups, radicals and charges remain explicit.

<details><summary>Technical record</summary>



```json

{
  "event": "bcc7a97ba0e32af57de12d746c7d41d798bfaf56a42c6ec5fc4fbc536d8a1d9b",
  "rule": "radical.sigma_homolysis",
  "edits": [
    {
      "atoms": [
        9,
        10
      ],
      "before": 1,
      "after": 0,
      "maps": [
        10,
        11
      ]
    }
  ],
  "evidence": {
    "grade": "structural_template",
    "scope": "No polymer-specific transition state or rate is asserted."
  },
  "pending": [
    {
      "reason": "uncancelled unknown real-bond terms: {'unparameterized:1:S,S': -1}"
    }
  ],
  "inventory": {
    "C|6f6e49ec2f7fe557aaf949cf621aaa8d9c2864b2018df3f80b975ddbd37ef019": 1,
    "C|735dd71facca7e7cd5959edf8f42a9644c5fdf6a7cf1433135f6c4b8e98b1af8": 1
  }
}

```

</details>