|---|---|---|---|---|---|









```text
*CC*
→ *CCCCCC*
```




```text
*CCCCCC*
→ *CC[CH2] + *CC[CH2]
```




```text
*CC[CH2]
→ *CCCC[CH2]
```




```text
*CCCC[CH2] + *CC[CH2]
→ *CCCC=C + *CCC
```


```json
{
  "requested_level": "local",
  "product_states_complete": true,
  "product_skeletons_complete": true,
  "cycle_complete": false,
  "complete": true,
  "product_states": [],
  "forbidden_product_states": [],
  "catalysts": [],
  "scope": "explicit mapped product predicates and catalyst species balance; not PES validation"
}
```






```text
*CC*
→ *CCCCCC*
```




```text
*CCCCCC*
→ *CC[CH2] + *CC[CH2]
```




```text
*CC[CH2] + O=O [X3Sigma_g-]
→ *CCCO[O]
```




```text
*CCCO[O]
→ *CC[CH]OO
```


```json
{
  "requested_level": "local",
  "product_states_complete": true,
  "product_skeletons_complete": true,
  "cycle_complete": false,
  "complete": true,
  "product_states": [],
  "forbidden_product_states": [],
  "catalysts": [],
  "scope": "explicit mapped product predicates and catalyst species balance; not PES validation"
}
```






```text
*CC(*)C
→ *CC(C)CC(C)CC(*)C
```




```text
*CC(C)CC(C)CC(*)C
→ *CC(C)CC(C)CC(*)C
```




```text
*CC(C)CC(C)CC(*)C
→ *CC(C)C[CH]CC(*)C + [CH3]
```




```text
*CC(C)C[CH]CC(*)C
→ *CC(C)C[CH]CC(C)CC(*)C
```




```text
*CC(C)C[CH]CC(C)CC(*)C
→ *CC(C)CC=C + *C(C)C[CH]C
```


```json
{
  "requested_level": "local",
  "product_states_complete": true,
  "product_skeletons_complete": true,
  "cycle_complete": false,
  "complete": true,
  "product_states": [],
  "forbidden_product_states": [],
  "catalysts": [],
  "scope": "explicit mapped product predicates and catalyst species balance; not PES validation"
}
```







```text
*CC(C)(CC(C)(CC(*)(C)C(=O)OC)C(=O)OC)C(=O)OC
→ *C(C)(C[C](C)C(=O)OC)C(=O)OC + *CC([CH2])(C)C(=O)OC
```




```text
*C(C)(C[C](C)C(=O)OC)C(=O)OC + *CC([CH2])(C)C(=O)OC
→ *CC(C)(C)C(=O)OC + *C(C)(CC(=C)C(=O)OC)C(=O)OC
```




```text
*C(C)(CC(=C)C(=O)OC)C(=O)OC
→ *C(C)(CC(C)(CC(=C)C(=O)OC)C(=O)OC)C(=O)OC
```




```text
*C(C)(CC(C)(CC(=C)C(=O)OC)C(=O)OC)C(=O)OC
→ *C(C)(C[C](C)C(=O)OC)C(=O)OC + [CH2]C(=C)C(=O)OC
```




```text
*C(C)(C[C](C)C(=O)OC)C(=O)OC
→ *C(C)(CC(C)(C[C](C)C(=O)OC)C(=O)OC)C(=O)OC
```




```text
*C(C)(CC(C)(C[C](C)C(=O)OC)C(=O)OC)C(=O)OC
→ *C(C)(C[C](C)C(=O)OC)C(=O)OC + C=C(C)C(=O)OC
```


```json
{
  "requested_level": "local",
  "product_states_complete": true,
  "product_skeletons_complete": true,
  "cycle_complete": false,
  "complete": true,
  "product_states": [],
  "forbidden_product_states": [],
  "catalysts": [],
  "scope": "explicit mapped product predicates and catalyst species balance; not PES validation"
}
```






```text
*CC(C)(CC(C)(CC(*)(C)C(=O)OC)C(=O)OC)C(=O)OC
→ *CC(C)(CC(C)(CC(*)(C)C(=O)OC)[C]([O])OC)C(=O)OC [Sn_unresolved]
```




```text
*CC(C)(CC(C)(CC(*)(C)C(=O)OC)[C]([O])OC)C(=O)OC [Sn_unresolved]
→ *C(C)(CC(C)=C([O])OC)C(=O)OC.*CC([CH2])(C)C(=O)OC [product_surface_pending]
```




```text
*C(C)(CC(C)=C([O])OC)C(=O)OC.*CC([CH2])(C)C(=O)OC [product_surface_pending]
→ *C(C)(CC(C)=C([O])OC)C(=O)OC [product_surface_pending] + *CC([CH2])(C)C(=O)OC [product_surface_pending]
```




```text
*CC([CH2])(C)C(=O)OC [product_surface_pending]
→ *CC([CH2])(C)C(=O)OC
```




```text
*CC([CH2])(C)C(=O)OC
→ *CC(C)(CC([CH2])(C)C(=O)OC)C(=O)OC
```




```text
*CC(C)(CC([CH2])(C)C(=O)OC)C(=O)OC
→ *CC([CH2])(C)C(=O)OC + C=C(C)C(=O)OC
```


```json
{
  "requested_level": "local",
  "product_states_complete": true,
  "product_skeletons_complete": true,
  "cycle_complete": false,
  "complete": true,
  "product_states": [],
  "forbidden_product_states": [],
  "catalysts": [],
  "scope": "explicit mapped product predicates and catalyst species balance; not PES validation"
}
```







```text
*CC(*)c1ccccc1
→ *CC(CC(CC(*)c1ccccc1)c1ccccc1)c1ccccc1
```




```text
*CC(CC(CC(*)c1ccccc1)c1ccccc1)c1ccccc1
→ *C(C[CH]c1ccccc1)c1ccccc1 + *CC([CH2])c1ccccc1
```




```text
*CC([CH2])c1ccccc1
→ *CC(CC([CH2])c1ccccc1)c1ccccc1
```




```text
*CC(CC([CH2])c1ccccc1)c1ccccc1
→ *CC([CH2])c1ccccc1 + C=Cc1ccccc1
```


```json
{
  "requested_level": "local",
  "product_states_complete": true,
  "product_skeletons_complete": true,
  "cycle_complete": false,
  "complete": true,
  "product_states": [],
  "forbidden_product_states": [],
  "catalysts": [],
  "scope": "explicit mapped product predicates and catalyst species balance; not PES validation"
}
```






```text
*OCCOC(=O)c1ccc(C(*)=O)cc1
→ *OCCOC(=O)c1ccc(C(=O)OCCOC(=O)c2ccc(C(*)=O)cc2)cc1
```




```text
*OCCOC(=O)c1ccc(C(=O)OCCOC(=O)c2ccc(C(*)=O)cc2)cc1 + [OH-]
→ *OCCOC(=O)c1ccc(C([O-])(O)OCCOC(=O)c2ccc(C(*)=O)cc2)cc1
```




```text
*OCCOC(=O)c1ccc(C([O-])(O)OCCOC(=O)c2ccc(C(*)=O)cc2)cc1
→ *C(=O)c1ccc(C(=O)OCC[O-])cc1 + *OCCOC(=O)c1ccc(C(=O)O)cc1
```




```text
*C(=O)c1ccc(C(=O)OCC[O-])cc1 + *OCCOC(=O)c1ccc(C(=O)O)cc1
→ *C(=O)c1ccc(C(=O)OCCO)cc1 + *OCCOC(=O)c1ccc(C(=O)[O-])cc1
```


```json
{
  "requested_level": "products",
  "product_states_complete": true,
  "product_skeletons_complete": true,
  "cycle_complete": false,
  "complete": true,
  "product_states": [
    {
      "selector": {
        "smarts": "[CX3](=[OX1])[O-]",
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

## PBAT AA





## PBAT AT





## PBAT TT










```text
*OC(C)C(=O)OC(C)C(=O)OC(C)C(*)=O + O
→ *OC(C)C([O-])([OH2+])OC(C)C(=O)OC(C)C(*)=O
```




```text
*OC(C)C([O-])([OH2+])OC(C)C(=O)OC(C)C(*)=O + [OH3+]
→ *OC(C)C([O-])([OH2+])[OH+]C(C)C(=O)OC(C)C(*)=O + O
```




```text
*OC(C)C([O-])([OH2+])[OH+]C(C)C(=O)OC(C)C(*)=O
→ *C(=O)C(C)OC(=O)C(C)O + *OC(C)C(=O)[OH2+]
```




```text
*OC(C)C(=O)[OH2+] + O
→ *OC(C)C(=O)O + [OH3+]
```


```json
{
  "requested_level": "cycle",
  "product_states_complete": true,
  "product_skeletons_complete": true,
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
        "smarts": "[O;-1]-[CX4]",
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
*Oc1ccc(C(C)(C)c2ccc(OC([O-])(O)[OH+]c3ccc(C(C)(C)c4ccc(OC(*)=O)cc4)cc3)cc2)cc1 + [OH-]
→ *Oc1ccc(C(C)(C)c2ccc(OC([O-])([O-])[OH+]c3ccc(C(C)(C)c4ccc(OC(*)=O)cc4)cc3)cc2)cc1 + O
```




```text
*Oc1ccc(C(C)(C)c2ccc(OC([O-])([O-])[OH+]c3ccc(C(C)(C)c4ccc(OC(*)=O)cc4)cc3)cc2)cc1
→ *Oc1ccc(C(C)(C)c2ccc(OC(=O)[O-])cc2)cc1 + *C(=O)Oc1ccc(C(C)(C)c2ccc(O)cc2)cc1
```




```text
*Oc1ccc(C(C)(C)c2ccc(OC(=O)[O-])cc2)cc1 + *C(=O)Oc1ccc(C(C)(C)c2ccc(O)cc2)cc1
→ *C(=O)Oc1ccc(C(C)(C)c2ccc([O-])cc2)cc1 + *Oc1ccc(C(C)(C)c2ccc(OC(=O)O)cc2)cc1
```


```json
{
  "requested_level": "products",
  "product_states_complete": true,
  "product_skeletons_complete": true,
  "cycle_complete": false,
  "complete": true,
  "product_states": [
    {
      "selector": {
        "smarts": "[O-][c]",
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






```text
*NCCCCCC(=O)NCCCCCC(=O)NCCCCCC(*)=O + [OH3+]
→ *NCCCCCC(=O)NCCCCCC(=[OH+])NCCCCCC(*)=O + O
```




```text
*NCCCCCC(=O)NCCCCCC(=[OH+])NCCCCCC(*)=O + O
→ *NCCCCCC(=O)NCCCCCC(O)([OH2+])NCCCCCC(*)=O
```




```text
*NCCCCCC(=O)NCCCCCC(O)([OH2+])NCCCCCC(*)=O
→ *NCCCCCC(=O)NCCCCCC(O)(O)[NH2+]CCCCCC(*)=O
```




```text
*NCCCCCC(=O)NCCCCCC(O)(O)[NH2+]CCCCCC(*)=O
→ *NCCCCCC(=O)NCCCCCC(O)=[OH+] + *C(=O)CCCCCN
```




```text
*NCCCCCC(=O)NCCCCCC(O)=[OH+] + *C(=O)CCCCCN
→ *C(=O)CCCCC[NH3+] + *NCCCCCC(=O)NCCCCCC(=O)O
```


```json
{
  "requested_level": "products",
  "product_states_complete": true,
  "product_skeletons_complete": true,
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
        "smarts": "[$([N;+0;X3;H2]),$([N;+1;X4;H3])]-[CX4]",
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
  "catalysts": [
    {
      "selector": {
        "smiles": "[OH3+]",
        "scope": "molecule"
      },
      "participated": true,
      "on_target_dependency": true,
      "present_count": 0,
      "required_count": 1,
      "supplied_count": 1,
      "status": "not_regenerated"
    }
  ],
  "scope": "explicit mapped product predicates and catalyst species balance; not PES validation"
}
```






```text
*OCCCCOC(=O)NCCNC(*)=O + [OH3+]
→ *OCCCCOC(=[OH+])NCCNC(*)=O + O
```




```text
*OCCCCOC(=[OH+])NCCNC(*)=O + O
→ *OCCCCOC(O)([OH2+])NCCNC(*)=O
```




```text
*OCCCCOC(O)([OH2+])NCCNC(*)=O
→ *OCCCC[OH+]C(O)(O)NCCNC(*)=O
```




```text
*OCCCC[OH+]C(O)(O)NCCNC(*)=O
→ *C(=O)NCCNC(O)=[OH+] + *OCCCCO
```




```text
*C(=O)NCCNC(O)=[OH+] + O
→ *C(=O)NCCNC(=O)O + [OH3+]
```


```json
{
  "requested_level": "cycle",
  "product_states_complete": true,
  "product_skeletons_complete": true,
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
        "smarts": "[O;-1]-[CX4]",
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

## PVC／HCl






```text
*CC(*)Cl
→ *CC(Cl)CC(Cl)CC(*)Cl
```




```text
*CC(Cl)CC(Cl)CC(*)Cl
→ *CC(Cl)C=CCC(*)Cl + Cl
```


```json
{
  "requested_level": "products",
  "product_states_complete": true,
  "product_skeletons_complete": false,
  "cycle_complete": false,
  "complete": true,
  "product_states": [
    {
      "selector": {
        "smiles": "Cl",
        "scope": "molecule"
      },
      "count": 1,
      "required": 1
    },
    {
      "selector": {
        "smarts": "[#6]=[#6]",
        "scope": "polymer_fragment"
      },
      "count": 1,
      "required": 1
    }
  ],
  "forbidden_product_states": [],
  "catalysts": [],
  "scope": "explicit mapped product predicates and catalyst species balance; not PES validation"
}
```

## PTFE／TFE





```text
*C(F)(F)C(*)(F)F
→ *C(F)(F)C(F)(F)C(F)(F)C(F)(F)C(F)(F)C(*)(F)F
```




```text
*C(F)(F)C(F)(F)C(F)(F)C(F)(F)C(F)(F)C(*)(F)F
→ *C(F)(F)C(F)(F)[C](F)F + *C(F)(F)C(F)(F)[C](F)F
```




```text
*C(F)(F)C(F)(F)[C](F)F
→ *C(F)(F)C(F)(F)C(F)(F)C(F)(F)[C](F)F
```




```text
*C(F)(F)C(F)(F)C(F)(F)C(F)(F)[C](F)F
→ *C(F)(F)C(F)(F)[C](F)F + FC(F)=C(F)F
```


```json
{
  "requested_level": "local",
  "product_states_complete": true,
  "product_skeletons_complete": true,
  "cycle_complete": false,
  "complete": true,
  "product_states": [],
  "forbidden_product_states": [],
  "catalysts": [],
  "scope": "explicit mapped product predicates and catalyst species balance; not PES validation"
}
```







```text
*CC(*)CBr
→ *CC(CBr)CC(CBr)CC(*)CBr
```




```text
*CC(CBr)CC(CBr)CC(*)CBr + C[O-]
→ *CC(CBr)CC(COC)CC(*)CBr + [Br-]
```


```json
{
  "requested_level": "products",
  "product_states_complete": true,
  "product_skeletons_complete": false,
  "cycle_complete": false,
  "complete": true,
  "product_states": [
    {
      "selector": {
        "smarts": "[#6]-[OX2]-[#6]",
        "scope": "polymer_fragment"
      },
      "count": 1,
      "required": 1
    },
    {
      "selector": {
        "smiles": "[Br-]",
        "scope": "molecule"
      },
      "count": 1,
      "required": 1
    }
  ],
  "forbidden_product_states": [],
  "catalysts": [],
  "scope": "explicit mapped product predicates and catalyst species balance; not PES validation"
}
```






```text
*O[Si](*)(C)C
→ *O[Si](C)(C)O[Si](C)(C)O[Si](*)(C)C
```




```text
*O[Si](C)(C)O[Si](C)(C)O[Si](*)(C)C + [OH3+] + O
→ *[Si](C)(C)O[Si](C)(C)[OH2+] + *O[Si](C)(C)O + O
```




```text
*[Si](C)(C)O[Si](C)(C)[OH2+] + O
→ *[Si](C)(C)O[Si](C)(C)O + [OH3+]
```


```json
{
  "requested_level": "cycle",
  "product_states_complete": true,
  "product_skeletons_complete": true,
  "cycle_complete": true,
  "complete": true,
  "product_states": [
    {
      "selector": {
        "smarts": "[Si]-[O;+0;H1]",
        "scope": "polymer_fragment",
        "count": 2
      },
      "count": 2,
      "required": 2
    }
  ],
  "forbidden_product_states": [
    {
      "selector": {
        "smarts": "[O;+1]",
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







```text
*CSSC*
→ *CSSCCSSC*
```




```text
*CSSCCSSC*
→ *CSSCCSSC*
```




```text
*CSSCCSSC*
→ *CSSCCSSCCSSC*
```




```text
*CSSCCSSCCSSC*
→ *CSSCC[S] + *CSSCC[S]
```


```json
{
  "requested_level": "local",
  "product_states_complete": true,
  "product_skeletons_complete": true,
  "cycle_complete": false,
  "complete": true,
  "product_states": [],
  "forbidden_product_states": [],
  "catalysts": [],
  "scope": "explicit mapped product predicates and catalyst species balance; not PES validation"
}
```







```text
*Sc1ccc(*)cc1
→ *Sc1ccc(Sc2ccc(*)cc2)cc1
```




```text
*Sc1ccc(Sc2ccc(*)cc2)cc1 + OO
→ *Sc1ccc(S(=O)c2ccc(*)cc2)cc1 + O
```


```json
{
  "requested_level": "products",
  "product_states_complete": true,
  "product_skeletons_complete": true,
  "cycle_complete": false,
  "complete": true,
  "product_states": [
    {
      "selector": {
        "smarts": "[S;+0](=[O;+0;H0])",
        "scope": "polymer_fragment"
      },
      "count": 1,
      "required": 1
    },
    {
      "selector": {
        "smiles": "O",
        "scope": "molecule"
      },
      "count": 1,
      "required": 1
    }
  ],
  "forbidden_product_states": [],
  "catalysts": [],
  "scope": "explicit mapped product predicates and catalyst species balance; not PES validation"
}
```







```text
*OCCCCOC(=O)c1ccc(C(*)=O)cc1
→ *OCCCCOC(=O)c1ccc(C(=O)OCCCCOC(=O)c2ccc(C(*)=O)cc2)cc1
```




```text
*OCCCCOC(=O)c1ccc(C(=O)OCCCCOC(=O)c2ccc(C(*)=O)cc2)cc1 + [OH-]
→ *OCCCCOC([O-])(O)c1ccc(C(=O)OCCCCOC(=O)c2ccc(C(*)=O)cc2)cc1
```




```text
*OCCCCOC([O-])(O)c1ccc(C(=O)OCCCCOC(=O)c2ccc(C(*)=O)cc2)cc1
→ *OCCCC[O-] + *C(=O)c1ccc(C(=O)OCCCCOC(=O)c2ccc(C(=O)O)cc2)cc1
```




```text
*OCCCC[O-] + *C(=O)c1ccc(C(=O)OCCCCOC(=O)c2ccc(C(=O)O)cc2)cc1
→ *C(=O)c1ccc(C(=O)OCCCCOC(=O)c2ccc(C(=O)[O-])cc2)cc1 + *OCCCCO
```


```json
{
  "requested_level": "products",
  "product_states_complete": true,
  "product_skeletons_complete": true,
  "cycle_complete": false,
  "complete": true,
  "product_states": [
    {
      "selector": {
        "smarts": "[CX3](=[OX1])[O-]",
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






```text
*NCCCCCCNC(=O)CCCCC(*)=O + [OH3+]
→ *NCCCCCCNC(=[OH+])CCCCC(*)=O + O
```




```text
*NCCCCCCNC(=[OH+])CCCCC(*)=O + O
→ *NCCCCCCNC(O)([OH2+])CCCCC(*)=O
```




```text
*NCCCCCCNC(O)([OH2+])CCCCC(*)=O
→ *NCCCCCC[NH2+]C(O)(O)CCCCC(*)=O
```




```text
*NCCCCCC[NH2+]C(O)(O)CCCCC(*)=O
→ *NCCCCCCN + *C(=O)CCCCC(O)=[OH+]
```




```text
*NCCCCCCN + *C(=O)CCCCC(O)=[OH+]
→ *C(=O)CCCCC(=O)O + *NCCCCCC[NH3+]
```


```json
{
  "requested_level": "products",
  "product_states_complete": true,
  "product_skeletons_complete": true,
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
        "smarts": "[$([N;+0;X3;H2]),$([N;+1;X4;H3])]-[CX4]",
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
  "catalysts": [
    {
      "selector": {
        "smiles": "[OH3+]",
        "scope": "molecule"
      },
      "participated": true,
      "on_target_dependency": true,
      "present_count": 0,
      "required_count": 1,
      "supplied_count": 1,
      "status": "not_regenerated"
    }
  ],
  "scope": "explicit mapped product predicates and catalyst species balance; not PES validation"
}
```






```text
*O[Si](*)(C)C
→ *O[Si](C)(O[Si](C)(C)O[Si](*)(C)c1ccccc1)c1ccccc1
```




```text
*O[Si](C)(O[Si](C)(C)O[Si](*)(C)c1ccccc1)c1ccccc1 + [OH3+] + O
→ *O[Si](C)(O)c1ccccc1 + *[Si](C)(O[Si](C)(C)[OH2+])c1ccccc1 + O
```




```text
*[Si](C)(O[Si](C)(C)[OH2+])c1ccccc1 + O
→ *[Si](C)(O[Si](C)(C)O)c1ccccc1 + [OH3+]
```


```json
{
  "requested_level": "cycle",
  "product_states_complete": true,
  "product_skeletons_complete": true,
  "cycle_complete": true,
  "complete": true,
  "product_states": [
    {
      "selector": {
        "smarts": "[Si]-[O;+0;H1]",
        "scope": "polymer_fragment",
        "count": 2
      },
      "count": 2,
      "required": 2
    }
  ],
  "forbidden_product_states": [
    {
      "selector": {
        "smarts": "[O;+1]",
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







```text
*CCCC*
→ C1CCCCC1
```




```text
C1CCCCC1
→ [CH2]CCCC[CH2]
```




```text
[CH2]CCCC[CH2]
→ C=C + [CH2]CC[CH2]
```


```json
{
  "requested_level": "local",
  "product_states_complete": true,
  "product_skeletons_complete": true,
  "cycle_complete": false,
  "complete": true,
  "product_states": [],
  "forbidden_product_states": [],
  "catalysts": [],
  "scope": "explicit mapped product predicates and catalyst species balance; not PES validation"
}
```





### PBAT AA

```text
*C(=O)CCCCC(=O)OCCCCOC(=O)CCCCC(*)=O + [OH-]
→ *C(=O)CCCCC(=O)[O-] + *C(=O)CCCCC(=O)OCCCCO
```

### PBAT AT

```text
*C(=O)CCCCC(=O)OCCCCOC(=O)c1ccc(C(*)=O)cc1 + [OH-]
→ *C(=O)CCCCC(=O)[O-] + *C(=O)c1ccc(C(=O)OCCCCO)cc1
```

### PBAT TT

```text
*C(=O)c1ccc(C(=O)OCCCCOC(=O)c2ccc(C(*)=O)cc2)cc1 + [OH-]
→ *C(=O)c1ccc(C(=O)OCCCCO)cc1 + *C(=O)c1ccc(C(=O)[O-])cc1
```
