## pla_acid_lactic_acid_cycle


```json
{
  "requested_level": "cycle",
  "product_states_complete": true,
  "cycle_complete": true,
  "complete": true,
  "product_states": [
    {
      "selector": {
        "smarts": "[CX3](=[O;+0])[O;+0;H1]",
        "scope": "polymer_fragment"
      },
      "count": 1,
      "required": 1
    },
    {
      "selector": {
        "smarts": "[O;+0;H1]-[CX4]",
        "scope": "polymer_fragment"
      },
      "count": 1,
      "required": 1
    }
  ],
  "forbidden_product_states": [
    {
      "selector": {
        "smarts": "[O;+1]",
        "scope": "polymer_fragment"
      },
      "count": 0
    },
    {
      "selector": {
        "smarts": "[O;-1]",
        "scope": "polymer_fragment"
      },
      "count": 0
    }
  ],
  "catalysts": [
    {
      "selector": {
        "smiles": "[OH3+]",
        "scope": "molecule"
      },
      "participated": true,
      "on_target_dependency": true,
      "present_count": 1,
      "required_count": 1,
      "supplied_count": 1,
      "status": "regenerated"
    }
  ],
  "scope": "explicit mapped product predicates and catalyst species balance; not PES validation"
}
```

### 1. proton transfer

```text
*OC(C)C(=O)OC(C)C(=O)OC(C)C(*)=O + [OH3+]
→ *OC(C)C(=[OH+])OC(C)C(=O)OC(C)C(*)=O + O
```


### 2. nucleophilic carbonyl addition

```text
*OC(C)C(=[OH+])OC(C)C(=O)OC(C)C(*)=O + O
→ *OC(C)C(O)([OH2+])OC(C)C(=O)OC(C)C(*)=O
```


### 3. proton transfer

```text
*OC(C)C(O)([OH2+])OC(C)C(=O)OC(C)C(*)=O
→ *OC(C)C(O)(O)[OH+]C(C)C(=O)OC(C)C(*)=O
```


### 4. tetrahedral carbonyl elimination

```text
*OC(C)C(O)(O)[OH+]C(C)C(=O)OC(C)C(*)=O
→ *OC(C)C(O)=[OH+] + *C(=O)C(C)OC(=O)C(C)O
```


### 5. proton transfer

```text
*OC(C)C(O)=[OH+] + O
→ *OC(C)C(=O)O + [OH3+]
```


```text
1 × [H:35][O:36][H:37]
1 × [H:38][O:39][H:40]
1 × *[C:4]([C:2]([O:1][C:13]([C:11]([O:10][H:30])([C:12]([H:16])([H:17])[H:18])[H:15])=[O:14])([C:3]([H:7])([H:8])[H:9])[H:6])=[O:5]
1 × *[O:19][C:20]([C:21]([H:25])([H:26])[H:27])([C:22]([O:23][H:28])=[O:29])[H:24]
1 × [H:31][O+:33]([H:32])[H:34]
```

## pu_acid_carbamic_fragment_products


```json
{
  "requested_level": "products",
  "product_states_complete": true,
  "cycle_complete": false,
  "complete": true,
  "product_states": [
    {
      "selector": {
        "smarts": "[CX3](=[O;+0])[O;+0;H1]",
        "scope": "polymer_fragment"
      },
      "count": 1,
      "required": 1
    },
    {
      "selector": {
        "smarts": "[O;+0;H1]-[CX4]",
        "scope": "polymer_fragment"
      },
      "count": 1,
      "required": 1
    }
  ],
  "forbidden_product_states": [
    {
      "selector": {
        "smarts": "[O;+1]",
        "scope": "polymer_fragment"
      },
      "count": 0
    },
    {
      "selector": {
        "smarts": "[O;-1]",
        "scope": "polymer_fragment"
      },
      "count": 0
    }
  ],
  "catalysts": [
    {
      "selector": {
        "smiles": "[OH3+]",
        "scope": "molecule"
      },
      "participated": false,
      "on_target_dependency": false,
      "present_count": 1,
      "required_count": 1,
      "supplied_count": 1,
      "status": "spectator"
    }
  ],
  "scope": "explicit mapped product predicates and catalyst species balance; not PES validation"
}
```

### 1. nucleophilic carbonyl addition

```text
*OCCCCOC(=O)NCCNC(*)=O + O
→ *OCCCCOC([O-])([OH2+])NCCNC(*)=O
```


### 2. tetrahedral carbonyl elimination

```text
*OCCCCOC([O-])([OH2+])NCCNC(*)=O
→ *OCCCC[O-] + *C(=O)NCCNC(=O)[OH2+]
```


### 3. proton transfer

```text
*OCCCC[O-] + *C(=O)NCCNC(=O)[OH2+]
→ *OCCCCO + *C(=O)NCCNC(=O)O
```


```text
1 × [H:29][O+:30]([H:31])[H:32]
1 × [H:36][O:37][H:38]
1 × *[O:1][C:12]([H:7])([H:8])[C:22]([H:9])([H:10])[C:23]([H:11])([H:13])[C:24]([H:14])([H:15])[O:25][H:33]
1 × *[C:5]([N:4]([C:3]([C:2]([H:17])([H:18])[N:28]([H:16])[C:26](=[O:27])[O:34][H:35])([H:19])[H:20])[H:21])=[O:6]
```
