# Methods and modelling assumptions

## 1. Problem and state representation

Given explicit starting materials, conditions and optional queries, the generator enumerates reachable local graph events under finite rules and a finite search budget. The intended output is a set of inspectable mechanistic hypotheses for polymers, not a fitted degradation-rate law.

An executable search state is a **coexisting mixture**, not a bag of species collected from incompatible branches. Molecular graphs retain explicit mapped atoms, isotopes, bond orders, formal charges and formal unpaired-electron counts. Species descriptors additionally carry electronic-state information. Multi-reactant/multi-product events consume and produce actual mixture inventory.

A polymer context stores the real graph, active region, unreacted region, continuation ports and external instances. The same external instance is not duplicated when reached through multiple ports. Ports encode connectivity and valence support: they are not atoms, reagents, reaction centres or sources of capping H. A rule requiring unavailable support first materializes the real surrounding structure, then is re-enumerated on that structure. Existing chemical edits survive expansion. Chemical events conserve material within the then-materialized window; an expansion has its own provenance ledger and is not a chemical reaction.

A complete molecular target cannot be satisfied by an open-port fragment. A polymer-fragment query has different semantics and does not assert monomer release. PBAT AA/AT/TT are separate local sequence environments around a butanediol connection, not a forced pathway or an assumed composition distribution.

## 2. Local rules and admissible states

Local rules match mapped atoms, their neighbours and their electronic state. The same edits apply to a small molecule, a chain segment or a crosslink. A target only guides search. It cannot supply a reactant or authorize a bond change.

| Operation | Graph change and scope |
| --- | --- |
| Thermal homolysis | Break one nonaromatic single bond and leave one electron at each end. Direct severing of a double or triple bond is outside this operation. Use the tabulated bond enthalpy when available; its numerical activation barrier remains unknown. |
| Radical abstraction | X· + Y–A → X–A + Y·, where A is a terminal, singly bonded atom. Within one molecule the donor and acceptor must be separated by at least three skeletal bonds (a five-member or larger transfer arrangement). This is a topology filter for accessibility. |
| Radical association and addition | Two compatible centres may pair. A radical may also bind one end of a multiple bond, reducing its order by one and leaving a radical at the other end. Both carry a qualitative low-barrier preference within candidates lacking a numerical barrier. |
| Beta scission | A·–B–C → A=B + C·. On a biradical, when the same sigma bond is beta to both radical centres, both unpaired electrons pair into the new pi bonds in one step (Norrish type II: enol + vinyl). Which bond changes determines whether a chain opens, a small product is released, or a side group detaches. |
| Proton transfer | Move one H⁺ from an allowed acid site to an allowed base site. Donor and acceptor charges change by −1 and +1 respectively. Ring size is not a cutoff. A solvent molecule that carries the proton is real inventory. Matched aqueous conjugate-acid pKa ranges describe equilibrium direction, independently of the barrier. |
| Single hydrogen shift | Exactly one hydrogen moves as H·, H⁺ or H⁻, within one molecule or between two. There is no ring-size or distance cutoff beyond the requirements of the named rule. Abstraction, disproportionation, proton transfer, E2, four-centre X–Y elimination across a pi bond (including collapse of a neutral tetrahedral intermediate), 1,3-tautomerization, the 1,5-sigmatropic shift and ester pyrolysis are this step under their existing names. |
| Double hydrogen shift | Exactly two hydrogens move. A bond-graph search must close one cycle of exactly six atoms that contains both of them and has no chord among those six atoms. Side chains and rings that use an atom outside the six do not reject that cycle. At most one partner molecule takes part, and it may be regenerated or consumed. Five-, seven- and eight-atom cycles, including a two-water shuttle, are not this step. An H–H bond is formed only for a 1,4-cyclohexadiene, and that is the only double shift with two carbon donors. A carbon acceptor must be an end of a nonaromatic pi bond. A carbon–carbon bond does not break, and the product is not a cumulene or an alkyne. |

Specialized rules specify chemistry that needs a particular electronic state or local group, including CO, typed dioxygen, superoxide and coupled changes at heteroatoms. The two oxygen atoms, protons and continuation labels keep their identities through each edit.

Every saved event retains mapped edits, rule identity/version, charge/radical changes, photons, electronic/oxygen labels, evidence scope and estimated or pending energy. Replay validates atom/isotope/map inventory, total charge, electron bookkeeping, valence, actual input availability and generated products. Resonance redrawings and electronic depiction changes are recorded separately from physical bond edits. Bookkeeping correctness does not establish a minimum or a transition state.

A state has one identity: atom connectivity, total charge and total radical count. The engine enumerates the Lewis drawings of that state by redistributing bond orders, lone pairs and radical sites inside conjugated pieces, with the valence and octet limits already used for ordinary states. Pieces are memoized and capped, and a distant ring is not multiplied into the reactive piece. That enumeration is not an elementary step, not a rule and not an agent tool. It never appears as a mechanism edge and it does not cost a step. Site-matching rules see every drawing, so an acyl radical finds the ortho or para carbon of a phenoxy group whether the group is drawn Ar–O· or as the cyclohexadienone. The product is emitted as one valid drawing. The canonical key does not depend on which drawing was supplied. An optional `resonance_form` on the step and mixture tools selects a drawing by index or SMILES; when it is omitted the engine's drawing is used.

Restricted ions arise from the supplied acid/base/reagent chemistry. In the current revision, an ordinary connected species cannot contain both positive and negative formal charge, even if its net charge is nonzero. Isolated CO, ozone drawn [O−][O+]=O, a carbonyl oxide drawn C=[O+]–[O−], a persulfoxide, a perepoxide and the documented cyclic tetrahedral or pentacoordinate-silicon ion pairs are the charge-separation exceptions. Legal adjacent opposite-charge Lewis pairs and ordinary adjacent radical pairs are closed using only existing sigma connectivity and allowed valence; the established carboxylic Lewis normalization keeps each H on its original O. Closure is included in the original event's net edits and recorded in `ordinary_pairing_adjustments`, not stored as another reaction step. Explicit excited radical pairs and the separate O2 term service are exceptions to ordinary radical closure, not permission for arbitrary intramolecular charge separation. Identity/resonance services may inspect alternative representations without admitting them as reaction states. Separate ions are not joined automatically. Ion-pair annotations do not create fictitious covalent bonds or binding energies. Isolated neutral CO may use its required `[C-]#[O+]` Lewis encoding without enabling arbitrary charge-driven chemistry.

Ordinary templates do not create unsupported isolated atomic radicals; documented dedicated photochannels, including the formaldehyde H-loss test, are explicit exceptions. A connected species may carry any number of formal unpaired electrons that the valence rules allow, including three or more. Independent radical fragments remain separate species. Ordinary single-radical templates also cannot add a second unpaired electron onto an already radical atom; a carbene-like channel requires its own rule. These are model-domain restrictions, not statements that excluded species never exist.

Proton transfer within a connected graph has no ring-size cutoff. Explicit solvent or reagent partners can carry protons and must be present in the mixture. A cyclohexadienone becomes a phenol only by two such transfers with an external acid or base: O-protonation and C–H deprotonation, in either order. Capponi, Gut, and Wirz measured the aqueous phenol/2,4-cyclohexadienone equilibrium, [10.1002/anie.198603441](https://doi.org/10.1002/anie.198603441). The pH–rate profiles for ketonization of both cyclohexadienones, including acid and base catalysis, are in Capponi, Gut, Hellrung, Persy, and Wirz, [10.1139/v99-048](https://doi.org/10.1139/v99-048), and are reviewed by Wirz, [10.1351/pac199870112221](https://doi.org/10.1351/pac199870112221). The cyclohexadienone is the photo-Fries coupling product: phenyl acetate in Kalmus and Hercules, [10.1021/ja00809a021](https://doi.org/10.1021/ja00809a021), and Lochbrunner and coworkers, [10.1063/1.1752885](https://doi.org/10.1063/1.1752885); bisphenol A polycarbonate in Humphrey, Shultz, and Jacquiss, [10.1021/ma60033a001](https://doi.org/10.1021/ma60033a001), Rivaton, Sallet, and Lemaire, [10.1016/0144-2880(83)90102-1](https://doi.org/10.1016/0144-2880(83)90102-1), and Factor and Chu, [10.1016/0141-3910(80)90029-4](https://doi.org/10.1016/0141-3910(80)90029-4). With no such partner that rearomatization is not enumerated. No rule, including disproportionation, hydrogen-atom transfer or an intramolecular shift, may move a ring hydrogen of a cyclohexadienone onto that ring's carbonyl oxygen in one step. The check is applied to every candidate and to every resonance drawing of the reactant. Neither the 1,3-hydrogen tautomerization nor one double hydrogen shift moves a ring hydrogen onto that carbonyl. A double hydrogen shift may regenerate its partner or consume it. Allylic or tertiary C–Cl or C–Br heterolysis to a separated ion pair is emitted only when the mixture contains an explicit polar or protic medium (a neutral molecule with hydrogen on oxygen or a halogen, excluding the polymer token itself) or when `conditions.high_dielectric_solvent` is true. An undeclared or nonpolar mixture does not offer that ion pair. Declared gas-phase or neat pyrolysis instead uses one four-centre family: addition of any X–Y across a nonaromatic pi bond (C=C, C=O, C=N, C≡N, C≡C) and the reverse 1,2-elimination that forms that pi bond. X–Y is read from the structure (hydrogen halide, water, alcohol, ammonia or an amine, HCN, or a carboxylic acid), not from a species list. The addition consumes X–Y only when that molecule is already in the mixture. The same elimination covers saturated C–F, so –CH2–CF2– can give –CH=CF– and HF. C–F heterolysis is not emitted. Ionic variants of the same family (protonation of the pi bond, capture, departure of the protonated leaving group, and deprotonation next to the carbenium) are emitted only when ionic processes are enabled and the acid, base or X–Y is already present. Separately, an O–H or N–H already in the molecule may add across an adjacent C≡N or C=N when the transition state contains six atoms, including the transferred hydrogen. That intramolecular cyclization is a thermal step and does not require a pyrolysis declaration; polyacrylonitrile and an itaconic-acid copolymer use it for the carboxyl addition and for the following imine addition. When a separate acid is already in the mixture, that acid may protonate C≡N or C=N. No reactant is invented. Fu, Liu, Liu and Li, [10.1021/acs.iecr.8b01162](https://doi.org/10.1021/acs.iecr.8b01162), and Fu, Gui, Liu and Wang, [10.1002/app.40834](https://doi.org/10.1002/app.40834), identify these cyclizations. A six-atom double hydrogen shift, six-centre ester pyrolysis, and base-promoted E2 remain separate steps.

## 3. Photons, oxygen and electronic-state bookkeeping

An ordinary neutral closed-shell molecule may absorb one photon at a carbonyl, a peroxide bond, or a disulfide bond. This check covers the whole connected molecule; a radical in another molecule does not disqualify the absorber. Carbonyl excitation lowers C=O to a formal C•–O• pair. Peroxide photodissociation lowers O–O from one to zero, yielding two oxygen radical sites in the same photon event. Disulfide photohomolysis does the same for an S–S single bond, yielding two sulfur radical sites. A thioether or a thiol has no S–S bond and is not that channel. Dimethyl disulfide at 248 nm cleaves S–S directly to two CH₃S radicals, [Lee, Chiu, and Lin](https://doi.org/10.1063/1.466881). Ultraviolet irradiation of poly(alkylene polysulfide)s, including poly(ethylene disulfide), is the polymer observation, [Isaacs and Fox](https://doi.org/10.1002/app.1965.070091025).

The excited-state dispatcher reuses the beta-scission edit at the excited radical sites. For R–C(=O₁)–O₂–R′, the same operation can cut R–C, C–O₂ or O₂–R′. In the third channel O₂ becomes the carbonyl oxygen and O₁ carries the radical. Each channel consumes the excitation and gives two monoradicals directly. Branching fractions depend on the substrate and excitation. Lee measured the acyl C–O cut of neutral methyl formate at 193.3 nm: the main products are CH₃O and HCO, [10.1063/1.3020761](https://doi.org/10.1063/1.3020761). That measurement is the alpha channel, not alkoxy O–CH₃ cleavage. Sang, Orimoto, and Aoki locate N–C cleavage next to the carbonyl of excited N-ethylacetamide, the aliphatic-polyamide model, [10.1021/acs.jpca.4c03615](https://doi.org/10.1021/acs.jpca.4c03615). ·CH₃ loss from a γ-irradiated PMMA ester radical anion is a different electronic state and is not evidence for this neutral S1/T1 step.

O2 term labels distinguish `X3Sigma_g-`, `a1Delta_g`, `b1Sigma_g+` and `unknown`; they are not inferred solely from drawing O=O. Triplet capture/abstraction and implemented singlet-specific ene/diene candidates are separate channels. Conditional donor-to-O2 energy transfer does not by itself prove that singlet oxygen will be generated in a particular substrate/environment.

Recorded photons count events along the actual route. The evaluator checks first formation of a free molecular target and discounts only bounded photon cycles whose removal is proven by exact mixture replay. Neither graph dependency nor a one-photon example establishes a globally minimum photon count or unique physical causality.

## 4. Energy and acid-base estimates

The neutral formal bond estimate uses

`Delta H_bond = sum(D for bonds broken) - sum(D for bonds formed)`

with the existing tabulated average bond terms and recorded bond-order changes. Actual zero values are retained. Expansion is not assigned a reaction energy. Resonance/electronic depiction accounting is separated from physical edits, but the formal excitation drawing may still have a tabular bond contribution; it must not be interpreted as an absorption wavelength.

State-aware estimates additionally require the available electronic-state terms/corrections. Missing charged-state, excited-state or unlisted-bond information remains pending with a reason; it is not assigned zero, summed as known energy, or called a barrier. Known formal-bond totals may be reported alongside an unknown state-aware total. The uncertainty/tolerance fields are engineering estimates, not calibrated confidence intervals.

`conditions.acid_base_reference="aqueous_qualitative"` optionally enables conservative local acidity ranges and settling checks. `"none"` is the default. The ranges are not per-polymer pKa predictions, free energies or a nonbonded solvent model. Unknown or strongly modified sites remain unknown. Raw candidates retain their assessments; the selected reference can screen supported unfavourable directions at ordinary states. Charged final products are not banned: their validity depends on inventory and the declared endpoint. Details and existing source links are in [ACID_BASE_REFERENCE.md](ACID_BASE_REFERENCE.md).

## 5. Search and terminal queries

The default search is in memory with a finite adaptive frontier. Target similarity, local reaction readiness, reaction-family/electronic-state diversity, continuity and rough energy information influence scheduling. These scores are not reaction probabilities. An existing radical that can release the requested target in one beta-topology step receives a completion hint, including when its support needs expansion; the hint neither emits a reaction nor prescribes an intermediate.

The procedure is:

1. Register supplied mapped material and real polymer contexts.
2. Enumerate locally supported events on coexisting reactants; expand real support before chemistry when needed.
3. Apply common event policy, update mixture/query history and retain truncation diagnostics.
4. Rank/admit candidates under the declared budget and diversity limits.
5. A path is kept when every requested product is satisfied. Formed means that product appeared on the path, even if a later step used it up. Final means it is still in the mixture at the end. With one product this is the same as before. The dependency slice is the union of those products: a step stays if it serves any of them. Stop at the requested number of accepted representatives.
6. Save actual progress for compatible continuation and independently replay exported representatives.

Untargeted network mode does not stop because a particular product appeared. Targets and optional unordered/ordered intermediates are queries, never implicit stock. Intermediate constraints distinguish appearance anywhere from the target-feature dependency chain.

Endpoints have three levels: `local` (new target), `products` (declared product states) and `cycle` (also declared catalyst participation/regeneration). A cycle's final proton-transfer event may lie outside the target-feature slice while still being necessary to complete that endpoint. Such a note is not an automatic detour diagnosis. Removing a step requires an executable counterfactual, not merely omitting it from a dependency slice.

Checkpoints preserve actual frontier/progress, inventory, query history, electronic states, contexts and source/rule hashes. Same-setting continuation is checked against continuous execution. Wider continuation can use saved candidates, but cannot recover proposals not stored at an earlier truncation.

## 6. Evidence and interpretation

The [event evidence index](reports/academic_review/rule_evidence.json) collects the references and scope annotations actually attached to this snapshot's representative events. It preserves small-model support, extrapolation and explicit pending status; these references were not newly reviewed as a literature survey for this release. An evidence grade does not make a different polymer's candidate a verified elementary process.

The validation matrix tests candidate reachability, conditions, endpoints and representation/bookkeeping consistency. It does not estimate experimental accuracy, mechanism prevalence, activation energies or rate constants. In particular, ester excited C-O scission, concerted halogen elimination and some Si/S multi-edit templates remain candidate-level chemistry. Detailed Chinese routes are provided so these assumptions can be examined directly.

## Substitution-readiness revision

The generic sp3 substitution template additionally checks donor/leaving-group compatibility. Neutral donors no longer generically displace an unactivated neutral carboxylate leaving moiety just because the products can exist as separate ions. Anionic donors, explicit positive leaving sites or locally protonated acyl-oxo activation, and existing halide/sulfonate families retain their pending channels. The actual basis is recorded as substitution_readiness. This is a default applicability approximation, not a calculated barrier; it does not prescribe an obligatory intermediate or edit the search ranking. PLA plus PC/PU controls and proton maps are in reports/pla_sn2_readiness_fix.

## PAGen and the polymer aging genome

**PAGen — Polymer Aging Genome** is an agent-assisted reaction pathway generator for polymers. The current workbench develops the mechanism-generation component of the polymer aging genome direction, retaining real chain continuation, rule provenance and replayable reaction records. Existing package names and CLI commands are retained for compatibility.

### Conceptual reference

Meng, X.; Yang, R. **Polymer aging genome: from lifetime prediction to lifetime control.** *Chinese Science Bulletin* (2025). DOI: [10.1360/CSB-2025-5626](https://doi.org/10.1360/CSB-2025-5626).

This article motivates the research direction; individual chemical rules retain their own evidence and references.

The article motivates the research direction. Evidence for each chemical rule is recorded with that rule.
# ROS extension (2026-11-17)

The ROS layer distinguishes supplied neutral O2 electronic terms from
superoxide (charge −1, one formal unpaired electron), hydroperoxyl, organic
peroxyl, hydroperoxide and hydrogen peroxide graphs. Oxygen maps and isotopes
remain attached to individual atoms. Ordinary-pair normalization does not
remove these identities. A specifically matched R2S+–O–O− persulfoxide is an
allowed dipolar intermediate under the restricted-ion policy. A perepoxide is
the same kind of named exception: one three-membered C–C–O+ ring whose oxygen
carries exactly one exocyclic single-bonded O−, and the species is overall
neutral. Unrelated intramolecular charge separation remains excluded, including
across known external polymer reconnections. A neutral sulfurane (sulfur with
four single bonds and charge 0) is already allowed by sulfur's valence-electron
count; that count is not given to carbon or silicon.

Singlet-O2 ene chemistry is two elementary steps. Addition of supplied a¹Δg O2
consumes that term and gives the perepoxide. Allylic abstraction by the
exocyclic O− then gives the hydroperoxide. The perepoxide is kept as an
intermediate because condensed-phase QM/MM finds a charge-separated minimum
(Sheppard and Acevedo, JACS 2009, 131, 2530). Gas-phase calculations find a
perepoxide-like transition state and no minimum (Singleton, Houk, Foote and
coworkers, JACS 2003, 125, 1319). The old one-step ene template is withdrawn.
Conjugated-diene addition and diradical closure remain separate events. Sulfide
addition still gives the persulfoxide. Protic trapping is no longer one
concerted step: the existing proton transfer gives R2S+–OOH and R''O−, and
alkoxide addition at sulfur then gives the sulfurane reported as a minimum by
Jensen, Greer, and Clennan (JACS 1998, 120, 4439). Outer-oxygen transfer stays
a separate record. Superoxide protonation and O-alkyl substitution
reuse common ionic generators in both molecular and continuation-aware search,
with ROS-specific evidence annotations. Full state-resolved superoxide
disproportionation is outside the implemented channels; unassigned product O2
retains an unknown term.

See the current jobs in [examples/current_typical_sweep](examples/current_typical_sweep/) and
[the actual current-source case results](reports/ros_academic/README.md).
# Activation-reference screening and H2 scope revision

Reaction-enthalpy estimates remain in `energy`; independent `activation`
records identify the quantity, reference state, phase, temperature range,
source and transfer uncertainty. Missing activation values are null, never
zero. The first quantitative family uses the measured gas-phase Arrhenius Ea
for 1,4-cyclohexadiene aromatization (Benson and Shaw, 1967,
10.1039/TF9676300985). Substituted six-membered carbon rings borrow a zeroth-order
family reference, with polymer/substituent corrections and uncertainty pending.
The default concerted H2 template requires that actual aromatizing ring and
does not authorize an arbitrary acyclic H-C-C=C-C-H motif.

## Criegee ozonolysis and protonated-acetal cleavage

Ozone is admitted as the neutral Lewis structure [O−][O+]=O, and a carbonyl oxide as C=[O+]–[O−]. Adjacent pairing does not redraw those charges. The ozonolysis records are separate elementary steps and do not reuse the singlet-oxygen channels. They run when thermal and ionic enumeration are both enabled.

| Rule | Graph change | Located stationary point |
| --- | --- | --- |
| `dipolar_3_2_cycloaddition` | One concerted 1,3-dipolar cycloaddition. Allowed pairs stay [O−][O+]=O plus a nonaromatic C=C (1,2,3-trioxolane; both orientations) and C=[O+]–[O−] plus an aldehyde or ketone C=O (1,2,4-trioxolane). Terminal charge changes are taken from the dipole's actual charges. | Ozone plus ethylene: Wheeler, Ess, and Houk, [10.1021/jp710104d](https://doi.org/10.1021/jp710104d); experimental succession: Criegee, [10.1002/anie.197507451](https://doi.org/10.1002/anie.197507451). Carbonyl oxide plus aldehyde or ketone: Jalan, Allen, and Green, [10.1039/c3cp52598h](https://doi.org/10.1039/c3cp52598h). |
| `primary_ozonide_cycloreversion` | Concerted cleavage of the ring C–C bond and one O–O bond, giving a carbonyl and a carbonyl oxide. Both regiochemistries are emitted. This is not the reverse of the cycloaddition above. | Pfeifle, Klippenstein and coworkers start trajectories at the concerted cycloreversion transition state, [10.1063/1.5028117](https://doi.org/10.1063/1.5028117). Anglada, Crehuet, and Bofill studied that concerted cleavage, [10.1002/(sici)1521-3765(19990604)5:6<1809::aid-chem1809>3.0.co;2-n](https://doi.org/10.1002/(sici)1521-3765(19990604)5:6<1809::aid-chem1809>3.0.co;2-n). |
| `carbonyl_oxide_dioxirane_closure` | Unimolecular closure of C=[O+]–[O−] to a dioxirane. | Cremer, Schmidt, Gauss, and Radhakrishnan report the ab initio activation barrier, [10.1002/anie.198804271](https://doi.org/10.1002/anie.198804271). |

A generated 1,2,3-trioxolane has three directly connected oxygens. That product is the dipolar cycloaddition itself, so it is enumerated without `allow_extended_oxygen`. The generic oxygen-connectivity gate still defers every other generated component with more than two directly connected oxygens. The carbonyl oxide, the dioxirane and the 1,2,4-trioxolane pass the default gate. Vinyl-hydroperoxide tautomerization and oxygen-atom loss are not implemented: this library does not attach a located transition state to those steps.

`nucleophilic_carbonyl_addition` is addition of an allowed nucleophile to C=O or C=O+. The C–O bond order falls by one and the nucleophile's charge rises by one. Water or an alcohol adding to C=O+ keeps that sub-case's gate; an anion adding to the same carbon keeps the ordinary nucleophile gate. `carbonyl_forming_elimination` is the reverse electron flow: an oxygen lone pair forms C=O and the leaving group departs. A protonated acetal or hemiacetal is the sub-case in which OH+ leaves and the remaining oxygen becomes C=O+; a hemiacetal end thereby releases CH2=OH+. An oxyanion at the same carbon still collapses in preference to a neutral OH. Protonation and later deprotonation stay the existing proton transfer. Azofra, Alkorta, Elguero, and Toro-Labbé located the B3LYP transition states for acid-catalyzed addition of methanol to formaldehyde, [10.1021/jp304495f](https://doi.org/10.1021/jp304495f). Cordes and Bull review the experimental hydrolysis, [10.1021/cr60291a004](https://doi.org/10.1021/cr60291a004).

Search retains reaction-family diversity and separates referenced and pending
activation classes. Comparable activation references are an auxiliary ordering
key; the existing uphill reaction-enthalpy heuristic remains a separate
thermochemical key. No rate constants, fitted universal Evans–Polanyi slope,
pathway-rate model or lifetime calculation is introduced. See the
[affected-case comparison](reports/h2_scope_barrier/REPORT.md).
