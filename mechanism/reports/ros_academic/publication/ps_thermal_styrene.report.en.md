# ps_thermal_styrene

Frozen case assessment: passed

# PAGenT · Reaction mechanism candidates

## Task conditions

- **Target product**：C=Cc1ccccc1

- **Target scope**：Released molecule

- **Thermal reactions**：Allowed

- **Photon limit**：0

- **Ionic processes**：Disabled

- **Explicit reagents**：No additional reagents

- **Repeat structure**：[*:1]CC(c1ccccc1)[*:2]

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
  "event": "9d3a9e737c7c960e5a5a77a1be95efa447e8e503ef5533f375b469346e79f205",
  "rule": "polymer.materialize_real_continuation",
  "edits": [],
  "evidence": {
    "grade": "input_topology",
    "scope": "Expand real structure and/or activate known support to test a local rule; no reaction asserted."
  },
  "pending": [],
  "inventory": {
    "C|0b826f5ffd45299f82a5aede765dc3b43002265c3a38c1745987b5b0395badf1": 1
  }
}

```

</details>

### Step 1 · sigma homolysis

Average-bond-energy estimate：+348.0 kJ mol⁻¹；Photons：0

break C—C bond; generate two monoradical polymer fragments.

$$
\begin{gathered}\cdots{ - }\allowbreak \mathrm{CH}_{2}{ - }\allowbreak \mathrm{CH}\left(\mathrm{C}{}^{\langle 1\rangle}:\mathrm{CH}:\mathrm{CH}:\mathrm{CH}:\mathrm{CH}:\mathrm{CH}{}^{\langle 1\rangle}\right){ - }\cdots \\ \downarrow \\ \cdots{ - }\allowbreak \mathrm{CH}^{\bullet}\left(\mathrm{C}{}^{\langle 1\rangle}:\mathrm{CH}:\mathrm{CH}:\mathrm{CH}:\mathrm{CH}:\mathrm{CH}{}^{\langle 1\rangle}\right) \\ {}+ \cdots{ - }\allowbreak \mathrm{CH}_{2}^{\bullet}\end{gathered}
$$

Ellipses abbreviate unchanged polymer segments; connectivity follows the structure diagram. Reaction centres, relevant side groups, radicals and charges remain explicit.

<details><summary>Technical record</summary>



```json

{
  "event": "85b5856adbc21501483c07ebd26ecdde19a350dc15291cdd8109b348e78dbacb",
  "rule": "radical.sigma_homolysis",
  "edits": [
    {
      "atoms": [
        0,
        8
      ],
      "before": 1,
      "after": 0,
      "maps": [
        1,
        9
      ]
    }
  ],
  "evidence": {
    "grade": "structural_template",
    "scope": "No polymer-specific transition state or rate is asserted."
  },
  "pending": [],
  "inventory": {
    "C|0f248d88f0ff27c78104dac3a2b592f4e926360bc39ad5fa79abb5029aa6ee1d": 1,
    "C|16f8ee3724e323381734e5228eea9e530839f8ce2bc5c6bdd18a8012cc8c4451": 1
  }
}

```

</details>

### Representation change

Real-context representation change; not a chemical step or energy level.

<details><summary>Technical record</summary>



```json

{
  "event": "66e23310a65b1ed41d63d311a8704278ed4fed0bafca25c28621718ac482ade5",
  "rule": "polymer.materialize_real_continuation",
  "edits": [],
  "evidence": {
    "grade": "input_topology",
    "scope": "Expand real structure and/or activate known support to test a local rule; no reaction asserted."
  },
  "pending": [],
  "inventory": {
    "C|0f248d88f0ff27c78104dac3a2b592f4e926360bc39ad5fa79abb5029aa6ee1d": 1,
    "C|68b177f2a3f22f18a812a0d1602ae538d70eccc09000c0c1a50a82baebbba1f3": 1
  }
}

```

</details>

### Step 2 · beta scission

Average-bond-energy estimate：+82.0 kJ mol⁻¹；Photons：0

C—C bond order 1 → 2; break C—C bond.

$$
\begin{gathered}\cdots{ - }\allowbreak \mathrm{CH}_{2}{ - }\allowbreak \mathrm{CH}\left(\mathrm{C}{}^{\langle 1\rangle}:\mathrm{CH}:\mathrm{CH}:\mathrm{CH}:\mathrm{CH}:\mathrm{CH}{}^{\langle 1\rangle}\right){ - }\allowbreak \mathrm{CH}_{2}^{\bullet} \\ \downarrow \\ \cdots{ - }\allowbreak \mathrm{CH}_{2}^{\bullet} \\ {}+ \mathrm{CH}_{2}=\mathrm{CH}{ - }\allowbreak \mathrm{C}{}^{\langle 1\rangle}:\mathrm{CH}:\mathrm{CH}:\mathrm{CH}\left(:\mathrm{CH}:\mathrm{CH}{}^{\langle 1\rangle}\right)\end{gathered}
$$

Ellipses abbreviate unchanged polymer segments; connectivity follows the structure diagram. Reaction centres, relevant side groups, radicals and charges remain explicit.

<details><summary>Technical record</summary>



```json

{
  "event": "d7c33e16959ade08c94b0eec6fc2a54c188af23276c2d9a77cfc7b64f12e0d5c",
  "rule": "radical.beta_scission",
  "edits": [
    {
      "atoms": [
        0,
        11
      ],
      "before": 1,
      "after": 2,
      "maps": [
        1,
        25
      ]
    },
    {
      "atoms": [
        11,
        3
      ],
      "before": 1,
      "after": 0,
      "maps": [
        25,
        17
      ]
    }
  ],
  "evidence": {
    "grade": "structural_template",
    "scope": "No polymer-specific transition state or rate is asserted."
  },
  "pending": [],
  "inventory": {
    "C|0f248d88f0ff27c78104dac3a2b592f4e926360bc39ad5fa79abb5029aa6ee1d": 1,
    "C|0a00a1aae3ce42fc9c832c8665351f0f8424c6563a0a800eb146501d745e60df": 1,
    "G|[C:1]([H:2])([H:16])=[C:25]([H:19])[c:26]1[c:27]([H:20])[c:28]([H:21])[c:29]([H:22])[c:30]([H:23])[c:31]1[H:24]": 1
  }
}

```

</details>