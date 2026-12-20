# Case 41

[All questions](../README.md) · [Operation record](record.json)

**not_achievable** · unconfirmed · 2 requests

## Original question

Saturated polyethylene (PE), repeating unit –CH2CH2–, is in contact with a trace of acetic acid, in the dark, under anaerobic conditions. Propose a plausible elementary pathway in which acetic acid catalyzes backbone chain scission of the polyethylene chain.

## Starting pool

Submitted SMILES · `[*:1]CC[*:2].CC(=O)O`

Mapped structures in the initial material pool

`*[CH2:1][CH2:2]*`

`[CH3:3][C:4](=[O:5])[O:6][H:7]`

### Modelling assumptions

The polyethylene is modeled as a regular linear chain of –CH2CH2– units with unknown continuation at both ends.

Branches and unsaturated sites are absent; all backbone C–C positions are chemically equivalent for scission in this model.

A trace of acetic acid is represented by one neutral acetic acid molecule per chain window.

Anaerobic means no O2 or other oxygen source is supplied; the stated dark condition means no photochemical initiation.

No reaction steps retained.

### Declared endpoint

- cleaved · `[CH2:1]-[CH2:2]`
- present · `CC(=O)O`

## Computation

no new calculation

## First answer

The declared pool (one –CH2–CH2– backbone window, one neutral acetic acid, no radicals, no O2, no water, no photons) contains no initiating species capable of starting backbone scission, and no elementary step in the library can convert it to C–C-scission products while regenerating acetic acid.

Basis, with the energetics stated as the source of the numbers (standard bond-dissociation enthalpies, not results from this engine):

1. Initiation is closed. Every route from the pool either needs a radical, a stabilized ion pair, or a pericyclic rearrangement. PE backbone C–C homolysis costs roughly 350 kJ/mol and acetic acid O–H homolysis roughly 460 kJ/mol; at 298 K the Boltzmann population of states needed to homolyse either bond is vanishing. Dark and anaerobic excludes the two real chain-scission initiators (photolysis and O2/autoxidation). No peroxide (needed by the R1 homolysis precedent), no unsaturated site, no catalyst or superacid is in the pool.

2. Electron transfer is unproductive. Alkane C–C sigma ionization needs far more energy than the electron affinity of acetic acid; the single-electron-transfer primitive would demand a strongly endergonic charge-separated pair with no stabilization available in a non-polar polyethylene matrix, and AcOH is not an oxidant. Reverse transfer (acetate donating to an alkane) is likewise excluded electronically.

3. Heterolytic cleavage has no partner. C–C heterolysis to a carbocation/carbanion pair in apolar PE is enormously uphill with no ion-pair stabilization, and there is no nucleophile present that could trap a cation.

4. Acid insertion would not be catalytic. Formally adding H and OAc across a backbone C–C bond (a four-centre addition, R–CH2–CH2–R' + HOAc → R–CH2OAc + R'–CH3) is endothermic by roughly +80 kJ/mol (breaking C–C plus O–H versus making C–O and C–H) before any concerted-barrier penalty; it also consumes the acid stoichiometrically. Regenerating acetic acid would need a subsequent C–O cleavage/hydrolysis of the ester, which requires water (absent from the pool) and a second high barrier (compare the H1/H2 precedents: aqueous tetrahedral-intermediate breakdown only works on a carbonyl-functionalized substrate and with explicit water relay, which PE is not). No step is available that cleaves the resulting C–O bond and returns CC(=O)O while leaving the backbone severed.

5. Real precedents for polyethylene chain scission all require conditions excluded here: thermo-oxidative autoxidation (O2 + heat), photo-oxidation, radical initiators, pyrolysis (ca. 400 °C), or strong acid/superacid cracking of the alkanes at elevated temperature. Trace acetic acid in the dark at ordinary temperature is chemically inert toward saturated C–C bonds.

What would change this conclusion: a radical initiator or O2 with heat/light; water plus a catalytic hydrolytic function on the backbone; a carbocation-generating superacid; or thermal conditions sufficient for homolysis. None of these is in the stated system.

Consequently no committed step was made (n = 1), no structures were withdrawn, and the exploration stops here rather than fabricating an unverifiable step.
