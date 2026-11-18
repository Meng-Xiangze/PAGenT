## pe_thermal_alkene


### 1. real polymer continuation expansion [context_expansion]

```text
*CC*
→ *CCCCCC*
```

### 2. sigma homolysis [chemical_reaction]

```text
*CCCCCC*
→ *CC[CH2] + *CC[CH2]
```

### 3. real polymer continuation expansion [context_expansion]

```text
*CC[CH2]
→ *CCCC[CH2]
```

### 4. radical disproportionation [chemical_reaction]

```text
*CC[CH2] + *CCCC[CH2]
→ *CCC + *CCCC=C
```

```text
*CCC + *CCCC=C
```


## pe_oxygen_hydroperoxide


### 1. real polymer continuation expansion [context_expansion]

```text
*CC*
→ *CCCCCC*
```

### 2. sigma homolysis [chemical_reaction]

```text
*CCCCCC*
→ *CC[CH2] + *CC[CH2]
```

### 3. triplet O2 radical capture [chemical_reaction]

```text
*CC[CH2] + O=O
→ *CCCO[O]
```

### 4. H atom abstraction [chemical_reaction]

```text
*CCCO[O]
→ *CC[CH]OO
```

```text
*CC[CH2] + *CC[CH]OO + O=O
```


## pp_thermal_alkene


### 1. real polymer continuation expansion [context_expansion]

```text
*CC(*)C
→ *CC(C)CC(C)CC(*)C
```

### 2. polymer reaction window activation [context_expansion]

```text
*CC(C)CC(C)CC(*)C
→ *CC(C)CC(C)CC(*)C
```

### 3. sigma homolysis [chemical_reaction]

```text
*CC(C)CC(C)CC(*)C
→ *CC(C)C[CH]CC(*)C + [CH3]
```

### 4. real polymer continuation expansion [context_expansion]

```text
*CC(C)C[CH]CC(*)C
→ *CC(C)CC(C)C[CH]CC(*)C
```

### 5. beta scission [chemical_reaction]

```text
*CC(C)CC(C)C[CH]CC(*)C
→ *CC(C)C[CH]C + *C(C)CC=C
```

```text
*CC(C)C[CH]C + *C(C)CC=C + [CH3]
```


## pmma_dark_mma


### 1. sigma homolysis [chemical_reaction]

```text
*CC(C)(CC(C)(CC(*)(C)C(=O)OC)C(=O)OC)C(=O)OC
→ *C(C)(C[C](C)C(=O)OC)C(=O)OC + *CC([CH2])(C)C(=O)OC
```

### 2. real polymer continuation expansion [context_expansion]

```text
*CC([CH2])(C)C(=O)OC
→ *CC(C)(CC([CH2])(C)C(=O)OC)C(=O)OC
```

### 3. beta scission [chemical_reaction]

```text
*CC(C)(CC([CH2])(C)C(=O)OC)C(=O)OC
→ *CC([CH2])(C)C(=O)OC + C=C(C)C(=O)OC
```

```text
*CC([CH2])(C)C(=O)OC + *C(C)(C[C](C)C(=O)OC)C(=O)OC + C=C(C)C(=O)OC
```


## pmma_light_mma


### 1. carbonyl electronic excitation [photon_absorption]

```text
*CC(C)(CC(C)(CC(*)(C)C(=O)OC)C(=O)OC)C(=O)OC
→ *CC(C)(CC(C)(CC(*)(C)C(=O)OC)[C]([O])OC)C(=O)OC
```

### 2. excited carbonyl alpha cleavage [bond_reaction]

```text
*CC(C)(CC(C)(CC(*)(C)C(=O)OC)[C]([O])OC)C(=O)OC
→ *CC(C)(CC(C)([C]=O)CC(*)(C)C(=O)OC)C(=O)OC + C[O]
```

### 3. beta scission [chemical_reaction]

```text
*CC(C)(CC(C)([C]=O)CC(*)(C)C(=O)OC)C(=O)OC
→ *C(C)(CC(C)=C=O)C(=O)OC + *CC([CH2])(C)C(=O)OC
```

### 4. real polymer continuation expansion [context_expansion]

```text
*CC([CH2])(C)C(=O)OC
→ *CC(C)(CC([CH2])(C)C(=O)OC)C(=O)OC
```

### 5. beta scission [chemical_reaction]

```text
*CC(C)(CC([CH2])(C)C(=O)OC)C(=O)OC
→ *CC([CH2])(C)C(=O)OC + C=C(C)C(=O)OC
```

```text
*C(C)(CC(C)=C=O)C(=O)OC + *CC([CH2])(C)C(=O)OC + C=C(C)C(=O)OC + C[O]
```


## ps_thermal_styrene


### 1. real polymer continuation expansion [context_expansion]

```text
*CC(*)c1ccccc1
→ *CC(CC(CC(*)c1ccccc1)c1ccccc1)c1ccccc1
```

### 2. sigma homolysis [chemical_reaction]

```text
*CC(CC(CC(*)c1ccccc1)c1ccccc1)c1ccccc1
→ *C(C[CH]c1ccccc1)c1ccccc1 + *CC([CH2])c1ccccc1
```

### 3. real polymer continuation expansion [context_expansion]

```text
*CC([CH2])c1ccccc1
→ *CC(CC([CH2])c1ccccc1)c1ccccc1
```

### 4. beta scission [chemical_reaction]

```text
*CC(CC([CH2])c1ccccc1)c1ccccc1
→ *CC([CH2])c1ccccc1 + C=Cc1ccccc1
```

```text
*CC([CH2])c1ccccc1 + *C(C[CH]c1ccccc1)c1ccccc1 + C=Cc1ccccc1
```


## pet_base_terephthalate


### 1. nucleophilic substitution [chemical_reaction]

```text
*OCCOC(=O)c1ccc(C(*)=O)cc1 + [OH-]
→ *C(=O)c1ccc(C(=O)[O-])cc1 + *OCCO
```

```text
*C(=O)c1ccc(C(=O)[O-])cc1 + *OCCO + [OH-] + O + O
```


## pbat_base_chain_carboxylate_AA


### 1. nucleophilic substitution [chemical_reaction]

```text
*C(=O)CCCCC(=O)OCCCCOC(=O)CCCCC(*)=O + [OH-]
→ *C(=O)CCCCC(=O)[O-] + *C(=O)CCCCC(=O)OCCCCO
```

```text
*C(=O)CCCCC(=O)[O-] + *C(=O)CCCCC(=O)OCCCCO + O + O
```


## pbat_base_chain_carboxylate_AT


### 1. nucleophilic substitution [chemical_reaction]

```text
*C(=O)CCCCC(=O)OCCCCOC(=O)c1ccc(C(*)=O)cc1 + [OH-]
→ *C(=O)CCCCC(=O)[O-] + *C(=O)c1ccc(C(=O)OCCCCO)cc1
```

```text
*C(=O)CCCCC(=O)[O-] + *C(=O)c1ccc(C(=O)OCCCCO)cc1 + O + O
```


## pbat_base_chain_carboxylate_TT


### 1. nucleophilic substitution [chemical_reaction]

```text
*C(=O)c1ccc(C(=O)OCCCCOC(=O)c2ccc(C(*)=O)cc2)cc1 + [OH-]
→ *C(=O)c1ccc(C(=O)OCCCCO)cc1 + *C(=O)c1ccc(C(=O)[O-])cc1
```

```text
*C(=O)c1ccc(C(=O)OCCCCO)cc1 + *C(=O)c1ccc(C(=O)[O-])cc1 + O + O
```


## pla_acid_lactic_acid


### 1. nucleophilic substitution [chemical_reaction]

```text
*OC(C)C(=O)OC(C)C(=O)OC(C)C(*)=O + O
→ *OC(C)C(=O)[O-] + *C(=O)C(C)OC(=O)C(C)[OH2+]
```

### 2. proton transfer [chemical_reaction]

```text
*OC(C)C(=O)[O-] + [OH3+]
→ *OC(C)C(=O)O + O
```

### 3. proton transfer [chemical_reaction]

```text
*C(=O)C(C)OC(=O)C(C)[OH2+] + O
→ *C(=O)C(C)OC(=O)C(C)O + [OH3+]
```

```text
*C(=O)C(C)OC(=O)C(C)O + *OC(C)C(=O)O + [OH3+] + O + O
```


## pc_base_phenoxide_fragment


### 1. real polymer continuation expansion [context_expansion]

```text
*Oc1ccc(C(C)(C)c2ccc(OC(*)=O)cc2)cc1
→ *Oc1ccc(C(C)(C)c2ccc(OC(=O)Oc3ccc(C(C)(C)c4ccc(OC(*)=O)cc4)cc3)cc2)cc1
```

### 2. nucleophilic carbonyl addition [chemical_reaction]

```text
*Oc1ccc(C(C)(C)c2ccc(OC(=O)Oc3ccc(C(C)(C)c4ccc(OC(*)=O)cc4)cc3)cc2)cc1 + O
→ *Oc1ccc(C(C)(C)c2ccc(OC([O-])([OH2+])Oc3ccc(C(C)(C)c4ccc(OC(*)=O)cc4)cc3)cc2)cc1
```

### 3. proton transfer [chemical_reaction]

```text
*Oc1ccc(C(C)(C)c2ccc(OC([O-])([OH2+])Oc3ccc(C(C)(C)c4ccc(OC(*)=O)cc4)cc3)cc2)cc1
→ *Oc1ccc(C(C)(C)c2ccc(OC([O-])(O)[OH+]c3ccc(C(C)(C)c4ccc(OC(*)=O)cc4)cc3)cc2)cc1
```

### 4. proton transfer [chemical_reaction]

```text
*Oc1ccc(C(C)(C)c2ccc(OC([O-])(O)[OH+]c3ccc(C(C)(C)c4ccc(OC(*)=O)cc4)cc3)cc2)cc1 + [OH-]
→ *Oc1ccc(C(C)(C)c2ccc(OC([O-])([O-])[OH+]c3ccc(C(C)(C)c4ccc(OC(*)=O)cc4)cc3)cc2)cc1 + O
```

### 5. tetrahedral carbonyl elimination [chemical_reaction]

```text
*Oc1ccc(C(C)(C)c2ccc(OC([O-])([O-])[OH+]c3ccc(C(C)(C)c4ccc(OC(*)=O)cc4)cc3)cc2)cc1
→ *Oc1ccc(C(C)(C)c2ccc(OC(=O)[O-])cc2)cc1 + *C(=O)Oc1ccc(C(C)(C)c2ccc(O)cc2)cc1
```

```text
*Oc1ccc(C(C)(C)c2ccc(OC(=O)[O-])cc2)cc1 + *C(=O)Oc1ccc(C(C)(C)c2ccc(O)cc2)cc1 + O
```


## pa6_acid_aminocaproate


### 1. proton transfer [chemical_reaction]

```text
*NCCCCCC(=O)NCCCCCC(=O)NCCCCCC(*)=O + [OH3+]
→ *NCCCCCC(=O)NCCCCCC(=[OH+])NCCCCCC(*)=O + O
```

### 2. nucleophilic carbonyl addition [chemical_reaction]

```text
*NCCCCCC(=O)NCCCCCC(=[OH+])NCCCCCC(*)=O + O
→ *NCCCCCC(=O)NCCCCCC(O)([OH2+])NCCCCCC(*)=O
```

### 3. proton transfer [chemical_reaction]

```text
*NCCCCCC(=O)NCCCCCC(O)([OH2+])NCCCCCC(*)=O
→ *NCCCCCC(=O)NCCCCCC(O)(O)[NH2+]CCCCCC(*)=O
```

### 4. tetrahedral carbonyl elimination [chemical_reaction]

```text
*NCCCCCC(=O)NCCCCCC(O)(O)[NH2+]CCCCCC(*)=O
→ *NCCCCCC(=O)NCCCCCC(O)=[OH+] + *C(=O)CCCCCN
```

### 5. proton transfer [chemical_reaction]

```text
*NCCCCCC(=O)NCCCCCC(O)=[OH+] + *C(=O)CCCCCN
→ *C(=O)CCCCC[NH3+] + *NCCCCCC(=O)NCCCCCC(=O)O
```

```text
*C(=O)CCCCC[NH3+] + *NCCCCCC(=O)NCCCCCC(=O)O + O + O + O
```


## pu_acid_carbamic_fragment


### 1. proton transfer [chemical_reaction]

```text
*OCCCCOC(=O)NCCNC(*)=O + [OH3+]
→ *OCCCCOC(=[OH+])NCCNC(*)=O + O
```

### 2. nucleophilic carbonyl addition [chemical_reaction]

```text
*OCCCCOC(=[OH+])NCCNC(*)=O + O
→ *OCCCCOC(O)([OH2+])NCCNC(*)=O
```

### 3. proton transfer [chemical_reaction]

```text
*OCCCCOC(O)([OH2+])NCCNC(*)=O
→ *OCCCC[OH+]C(O)(O)NCCNC(*)=O
```

### 4. tetrahedral carbonyl elimination [chemical_reaction]

```text
*OCCCC[OH+]C(O)(O)NCCNC(*)=O
→ *C(=O)NCCNC(O)=[OH+] + *OCCCCO
```

### 5. proton transfer [chemical_reaction]

```text
*C(=O)NCCNC(O)=[OH+] + O
→ *C(=O)NCCNC(=O)O + [OH3+]
```

```text
*OCCCCO + *C(=O)NCCNC(=O)O + [OH3+] + O
```


## pvc_thermal_hcl


### 1. real polymer continuation expansion [context_expansion]

```text
*CC(*)Cl
→ *CC(Cl)CC(Cl)CC(*)Cl
```

### 2. neutral beta-HCl elimination [chemical_reaction]

```text
*CC(Cl)CC(Cl)CC(*)Cl
→ *CC(Cl)C=CCC(*)Cl + Cl
```

```text
*CC(Cl)C=CCC(*)Cl + Cl
```


## ptfe_thermal_tfe


### 1. real polymer continuation expansion [context_expansion]

```text
*C(F)(F)C(*)(F)F
→ *C(F)(F)C(F)(F)C(F)(F)C(F)(F)C(F)(F)C(*)(F)F
```

### 2. sigma homolysis [chemical_reaction]

```text
*C(F)(F)C(F)(F)C(F)(F)C(F)(F)C(F)(F)C(*)(F)F
→ *C(F)(F)C(F)(F)[C](F)F + *C(F)(F)C(F)(F)[C](F)F
```

### 3. real polymer continuation expansion [context_expansion]

```text
*C(F)(F)C(F)(F)[C](F)F
→ *C(F)(F)C(F)(F)C(F)(F)C(F)(F)[C](F)F
```

### 4. beta scission [chemical_reaction]

```text
*C(F)(F)C(F)(F)C(F)(F)C(F)(F)[C](F)F
→ *C(F)(F)C(F)(F)[C](F)F + FC(F)=C(F)F
```

```text
*C(F)(F)C(F)(F)[C](F)F + *C(F)(F)C(F)(F)[C](F)F + FC(F)=C(F)F
```


## brominated_sidechain_methoxide


### 1. real polymer continuation expansion [context_expansion]

```text
*CC(*)CBr
→ *CC(CBr)CC(CBr)CC(*)CBr
```

### 2. nucleophilic substitution [chemical_reaction]

```text
*CC(CBr)CC(CBr)CC(*)CBr + C[O-]
→ *CC(CBr)CC(COC)CC(*)CBr + [Br-]
```

```text
*CC(CBr)CC(COC)CC(*)CBr + [Br-]
```


## pdms_acid_silanol


### 1. real polymer continuation expansion [context_expansion]

```text
*O[Si](*)(C)C
→ *O[Si](C)(C)O[Si](C)(C)O[Si](*)(C)C
```

### 2. acid-assisted siloxane substitution [chemical_reaction]

```text
*O[Si](C)(C)O[Si](C)(C)O[Si](*)(C)C + [OH3+] + O
→ *[Si](C)(C)O[Si](C)(C)[OH2+] + *O[Si](C)(C)O + O
```

### 3. proton transfer [chemical_reaction]

```text
*[Si](C)(C)O[Si](C)(C)[OH2+] + O
→ *[Si](C)(C)O[Si](C)(C)O + [OH3+]
```

```text
*O[Si](C)(C)O + *[Si](C)(C)O[Si](C)(C)O + [OH3+] + O
```


## disulfide_thermal_scission


### 1. real polymer continuation expansion [context_expansion]

```text
*CSSC*
→ *CSSCCSSC*
```

### 2. polymer reaction window activation [context_expansion]

```text
*CSSCCSSC*
→ *CSSCCSSC*
```

### 3. real polymer continuation expansion [context_expansion]

```text
*CSSCCSSC*
→ *CSSCCSSCCSSC*
```

### 4. sigma homolysis [chemical_reaction]

```text
*CSSCCSSCCSSC*
→ *CSSCC[S] + *CSSCC[S]
```

```text
*CSSCC[S] + *CSSCC[S]
```


## pps_peroxide_sulfoxide


### 1. real polymer continuation expansion [context_expansion]

```text
*Sc1ccc(*)cc1
→ *Sc1ccc(Sc2ccc(*)cc2)cc1
```

### 2. sulfide peroxide oxygen transfer [chemical_reaction]

```text
*Sc1ccc(Sc2ccc(*)cc2)cc1 + OO
→ *Sc1ccc(S(=O)c2ccc(*)cc2)cc1 + O
```

```text
*Sc1ccc(S(=O)c2ccc(*)cc2)cc1 + O
```


## holdout_pbt_base_terephthalate


### 1. nucleophilic substitution [chemical_reaction]

```text
*OCCCCOC(=O)c1ccc(C(*)=O)cc1 + [OH-]
→ *C(=O)c1ccc(C(=O)[O-])cc1 + *OCCCCO
```

```text
*C(=O)c1ccc(C(=O)[O-])cc1 + *OCCCCO + [OH-] + O + O
```


## holdout_pa66_acid_adipic_acid


### 1. proton transfer [chemical_reaction]

```text
*NCCCCCCNC(=O)CCCCC(*)=O + [OH3+]
→ *NCCCCCCNC(=[OH+])CCCCC(*)=O + O
```

### 2. nucleophilic carbonyl addition [chemical_reaction]

```text
*NCCCCCCNC(=[OH+])CCCCC(*)=O + O
→ *NCCCCCCNC(O)([OH2+])CCCCC(*)=O
```

### 3. proton transfer [chemical_reaction]

```text
*NCCCCCCNC(O)([OH2+])CCCCC(*)=O
→ *NCCCCCC[NH2+]C(O)(O)CCCCC(*)=O
```

### 4. tetrahedral carbonyl elimination [chemical_reaction]

```text
*NCCCCCC[NH2+]C(O)(O)CCCCC(*)=O
→ *NCCCCCCN + *C(=O)CCCCC(O)=[OH+]
```

### 5. proton transfer [chemical_reaction]

```text
*NCCCCCCN + *C(=O)CCCCC(O)=[OH+]
→ *C(=O)CCCCC(=O)O + *NCCCCCC[NH3+]
```

```text
*C(=O)CCCCC(=O)O + *NCCCCCC[NH3+] + O + O + O
```


## holdout_mixed_siloxane_silanol


### 1. real polymer continuation expansion [context_expansion]

```text
*O[Si](*)(C)C
→ *O[Si](C)(O[Si](C)(C)O[Si](*)(C)c1ccccc1)c1ccccc1
```

### 2. acid-assisted siloxane substitution [chemical_reaction]

```text
*O[Si](C)(O[Si](C)(C)O[Si](*)(C)c1ccccc1)c1ccccc1 + [OH3+] + O
→ *O[Si](C)(O)c1ccccc1 + *[Si](C)(O[Si](C)(C)[OH2+])c1ccccc1 + O
```

### 3. proton transfer [chemical_reaction]

```text
*[Si](C)(O[Si](C)(C)[OH2+])c1ccccc1 + O
→ *[Si](C)(O[Si](C)(C)O)c1ccccc1 + [OH3+]
```

```text
*[Si](C)(O[Si](C)(C)O)c1ccccc1 + *O[Si](C)(O)c1ccccc1 + [OH3+] + O
```


## holdout_shared_crosslink_cycle


### 1. real polymer continuation expansion [context_expansion]

```text
*CCCC*
→ C1CCCCC1
```

### 2. sigma homolysis [chemical_reaction]

```text
C1CCCCC1
→ [CH2]CCCC[CH2]
```

### 3. beta scission [bond_reaction]

```text
[CH2]CCCC[CH2]
→ C=C + [CH2]CC[CH2]
```

```text
C=C + [CH2]CC[CH2]
```
