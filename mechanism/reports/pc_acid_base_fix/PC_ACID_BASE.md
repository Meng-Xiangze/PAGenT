```text
*Oc1ccc(C(C)(C)c2ccc(OC(*)=O)cc2)cc1
→ *Oc1ccc(C(C)(C)c2ccc(OC(=O)Oc3ccc(C(C)(C)c4ccc(OC(*)=O)cc4)cc3)cc2)cc1
```



```text
*Oc1ccc(C(C)(C)c2ccc(OC(=O)Oc3ccc(C(C)(C)c4ccc(OC(*)=O)cc4)cc3)cc2)cc1 + O
→ *Oc1ccc(C(C)(C)c2ccc(OC([O-])([OH2+])Oc3ccc(C(C)(C)c4ccc(OC(*)=O)cc4)cc3)cc2)cc1
```



```text
*Oc1ccc(C(C)(C)c2ccc(OC([O-])([OH2+])Oc3ccc(C(C)(C)c4ccc(OC(*)=O)cc4)cc3)cc2)cc1
→ *Oc1ccc(C(C)(C)c2ccc(OC([O-])(O)[OH+]c3ccc(C(C)(C)c4ccc(OC(*)=O)cc4)cc3)cc2)cc1
```




```text
*Oc1ccc(C(C)(C)c2ccc(OC([O-])(O)[OH+]c3ccc(C(C)(C)c4ccc(OC(*)=O)cc4)cc3)cc2)cc1
→ *C(=O)Oc1ccc(C(C)(C)c2ccc(O)cc2)cc1 + *Oc1ccc(C(C)(C)c2ccc(OC(=O)O)cc2)cc1
```



```text
*Oc1ccc(C(C)(C)c2ccc(OC(=O)O)cc2)cc1 + [OH-]
→ *Oc1ccc(C(C)(C)c2ccc(OC(=O)[O-])cc2)cc1 + O
```





```text
1 × *[C:44]([O:43][c:42]1[c:41]([H:60])[c:40]([H:59])[c:71]([C:68]([c:67]2[c:48]([H:64])[c:49]([H:65])[c:50]([O:39][H:36])[c:61]([H:51])[c:66]2[H:52])([C:69]([H:53])([H:54])[H:55])[C:70]([H:56])([H:57])[H:58])[c:47]([H:63])[c:46]1[H:62])=[O:45]
1 × *[O:1][c:12]1[c:11]([H:27])[c:10]([H:26])[c:29]([C:30]([C:31]([H:15])([H:16])[H:17])([C:32]([H:18])([H:19])[H:20])[c:33]2[c:2]([H:21])[c:3]([H:22])[c:4]([O:5][C:6](=[O:7])[O-:37])[c:8]([H:24])[c:9]2[H:25])[c:28]([H:14])[c:23]1[H:13]
1 × [H:34][O:35][H:38]
```


```json
{
  "requested_level": "products",
  "product_states_complete": true,
  "product_skeletons_complete": true,
  "acid_base_reference": "aqueous_qualitative",
  "acid_base_relaxation_pending": [],
  "cycle_complete": false,
  "complete": true,
  "product_states": [
    {
      "selector": {
        "smarts": "[O+0H1X2,O-1X1]-[c]",
        "scope": "polymer_fragment"
      },
      "count": 1,
      "required": 1
    },
    {
      "selector": {
        "smarts": "[CX3](=[O;+0])-[$([O;+0;H1]),$([O;-1])]",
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
        "smarts": "[O;-1]-[CX4]",
        "scope": "polymer_fragment"
      },
      "count": 0
    }
  ],
  "catalysts": [],
  "scope": "explicit mapped product predicates and catalyst species balance; not PES validation"
}
```
