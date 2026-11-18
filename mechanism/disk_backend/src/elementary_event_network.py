"""State-aware candidate events, never a claim of a computed PBAT PES.

The inherited graph generator is retained for historical replay. This entry
point separates absorption, conditional state changes and chemical edits.
"""
import json
from copy import deepcopy
from functools import lru_cache
import networkx as nx
from rdkit import Chem
from .explicit_bond_network import ExplicitBondNetwork,reaction_subtype
from .ester_rules import EsterRules,mapped_species
from .photo_rules import PhotoRules
from .electronic_states import oxygen_state,state_from_graph,clone_electronic_state
from .reaction_rules_v3 import molecule
from .carbonyl_excited_rules import generate as carbonyl_alpha_candidates
from .ethylene_repair_v5 import metadata

EVENT_POLICY={
    'version':'elementary_state_events_v3_single_use_excitation',
    'new_oxygen_without_state_evidence':'unknown; not permitted to use triplet/singlet-specific graph chemistry',
    'absorption':'ordinary neutral closed-shell carbonyl or peroxide sites only',
    'chemical_event':'local elementary candidate; concerted changes remain one event',
    'electronic_surfaces':'explicit conditional S/T/relaxation hypotheses, not computed PBAT eigenstates',
    'fragment_ensemble':'correlation bookkeeping, not an assertion of a stable cage minimum',
    'excitation_use':'one local chemical event consumes the source excitation; product assignment is pending, never a retained photon credit',
    'no_DFT':True,
}

@lru_cache(maxsize=128)
def is_oxygen(graph):
    m=molecule(graph)
    return (m.GetNumAtoms()==2 and m.GetNumBonds()==1 and
            all(a.GetSymbol()=='O' for a in m.GetAtoms()) and
            m.GetBondWithIdx(0).GetBondTypeAsDouble() in (1,2))

def representation_edits(rule,target):
    """Align sigma-identical electronic drawings; no chemical atoms added."""
    src=molecule('.'.join(rule.source_graphs));dst=molecule(target)
    def graph(m):
        g=nx.Graph()
        for a in m.GetAtoms():g.add_node(a.GetIdx(),element=a.GetSymbol(),mapping=a.GetAtomMapNum())
        for b in m.GetBonds():g.add_edge(b.GetBeginAtomIdx(),b.GetEndAtomIdx())
        return g
    match=nx.algorithms.isomorphism.GraphMatcher(graph(src),graph(dst),
        node_match=lambda a,b:a==b)
    if not match.is_isomorphic():raise ValueError('Electronic event changed sigma connectivity')
    mapping=match.mapping;edits=[]
    for k,(a,b) in enumerate(rule.pairs):
        bond=dst.GetBondBetweenAtoms(mapping[a],mapping[b]);order=0 if bond is None else int(bond.GetBondTypeAsDouble())
        if order!=rule.initial[k]:edits.append({'atoms':[a,b],'before':rule.initial[k],'after':order})
    return edits

class ElementaryBondNetwork(ExplicitBondNetwork):
    def __init__(self,*args,**kwargs):
        super().__init__(*args,**kwargs)
        self.event_cache={};self.chemical_cache={};self.template_cache={};self.state_build_cache={}
        self.event_policy=EVENT_POLICY

    def register(self,state,prefix='E|'):
        token=prefix+state['state_key'];self.descriptors[token]=state;return token

    def ordinary(self,s,oxygen_term='unknown'):
        if is_oxygen(s):return self.register(oxygen_state(s,oxygen_term),'O|')
        # Keep explicit H before multi-token concatenation, so atom ownership
        # follows the same ordering used by the rule graph.
        m=molecule(s)
        if any(sum(a.GetNumRadicalElectrons() for a in part.GetAtoms())>2 for part in Chem.GetMolFrags(m,asMols=True)):
            raise ValueError('Outside current model: each connected species permits at most two formal unpaired electrons')
        return super().ordinary(Chem.MolToSmiles(m))

    def initial(self,s):
        return self.ordinary(s,'X3Sigma_g-')

    def descriptor(self,token):
        if token.startswith('O|') and token not in self.descriptors:
            _,term,graph=json.loads(token[2:]);self.register(oxygen_state(graph,term),'O|')
        return super().descriptor(token)

    def potential_model(self,token):
        return self.energy.electronic_species(self.descriptor(token)) if not token.startswith('G|') else self.energy.species(self.graph(token))

    def excitation(self,token):
        if token in self.photo_cache:return self.photo_cache[token]
        if not token.startswith('G|'):return []
        r=PhotoRules(self.graph(token));inf=r.info(r.initial);out=[]
        for state,edge in r.elementary_absorptions(r.initial,inf):
            sites=edge['excitation_bond_atoms']
            if any(r.atom_maps[a] in self.guard_maps for a in sites):continue
            r.source_graphs=(self.graph(token),)
            if state['kind']=='photodissociation_radical_pair':
                products=tuple(sorted(self.ordinary(g) for g in state['graph'].split('.')))
                edge={**edge,'physical_edits':edge['edits'],
                      'electronic_representation_edits':[], 'resonance_edits':[],
                      'event_center_atom_indices':sites,
                      'event_operations':['photon_absorption','bond_cleavage']}
                out.append(self.record((token,),products,edge,r))
                continue
            full_representation=representation_edits(r,state['graph'])
            edge={**edge,'local_excitation_representation_edits':edge['edits'],
                  'edits':full_representation,'electronic_representation_edits':full_representation,
                  'physical_edits':[],'resonance_edits':[],
                  'event_center_atom_indices':sites,
                  'event_operations':['photon_absorption','electronic_representation_change']}
            product=self.register(state)
            out.append(self.record((token,),(product,),edge,r,electronic_state=state))
        self.photo_cache[token]=out;return out

    def record(self,reactants,products,edge,r,electronic_state=None):
        e=super().record(reactants,products,edge,r,electronic_state)
        e['reactant_states']=[{'token':t,'kind':self.descriptor(t)['kind'],
                              'spin':self.descriptor(t).get('spin'),
                              'term':self.descriptor(t).get('term'),
                              'manifold':self.descriptor(t).get('manifold')} for t in reactants]
        e['product_states']=[{'token':t,'kind':self.descriptor(t)['kind'],
                             'spin':self.descriptor(t).get('spin'),
                             'term':self.descriptor(t).get('term'),
                             'manifold':self.descriptor(t).get('manifold')} for t in products]
        e.setdefault('photons',0)
        e.setdefault('event_kind','hydrogen_transfer' if e.get('H_transfers') else 'bond_reaction')
        if e['event_kind']=='chemical':e['event_kind']='bond_reaction'
        physical=e.get('physical_edits',e.get('edits',[]));operations=set(e.get('event_operations',()))
        if e['event_kind'] not in ('photon_absorption','electronic_transition','fragment_separation'):
            if any(x['before'] and not x['after'] for x in physical):operations.add('bond_cleavage')
            if any(not x['before'] and x['after'] for x in physical):operations.add('bond_formation')
            if any(x['before'] and x['after'] for x in physical):operations.add('bond_order_change')
            if e.get('H_transfers'):operations.add('hydrogen_transfer')
            if 'oxygen transfer' in e['family'].lower():operations.add('oxygen_transfer')
        e['event_operations']=sorted(operations)
        e.setdefault('elementary_status','graph-local candidate; stationary point/connection not computed')
        e.setdefault('substrate_validation','pending')
        e.setdefault('spin_validated',False)
        return e

    def _rule(self,reactants):
        graphs=tuple(self.graph(t) for t in reactants);r=EsterRules('.'.join(graphs));r.source_graphs=graphs;return r

    def _electronic_edge(self,reactants,products,family,kind='electronic_transition',**details):
        r=self._rule(reactants)
        target='.'.join(self.graph(t) for t in products)
        edits=representation_edits(r,target)
        edge={'family':family,'event_kind':kind,'photons':0,'edits':edits,
              'physical_edits':[],'resonance_edits':[],
              'electronic_representation_edits':edits,
              'event_operations':[kind],
              'elementary_status':'conditional state/physical event; PBAT surface and rate pending',
              'substrate_validation':'pending','spin_validated':False,**details}
        return self.record(tuple(reactants),tuple(products),edge,r)

    def state_channels(self,reactants):
        from .photo_state_channels import channel_kind, channel_name, plan
        reactants=tuple(sorted(reactants))
        if reactants in self.event_cache:return self.event_cache[reactants]
        out=[]
        if len(reactants)==1 and reactants[0].startswith('O|'):
            t=reactants[0];s=self.descriptor(t);m=molecule(s['graph'])
            if 'o2_notation' in plan(profile='legacy', kind=s.get('kind'), manifold=s.get('manifold'),
                    spin=s.get('spin'), n_reactants=1, oxygen_is_double=m.GetBondWithIdx(0).GetBondTypeAsDouble()==2):
                m.GetBondWithIdx(0).SetBondType(Chem.BondType.DOUBLE)
                for a in m.GetAtoms():a.SetNumRadicalElectrons(0)
                Chem.SanitizeMol(m)
                p=self.ordinary(Chem.MolToSmiles(m),s['term'])
                out.append(self._electronic_edge((t,),(p,),channel_name('o2_notation'), channel_kind('o2_notation'),
                    elementary_status='notation only; same electronic term, not a physical process',
                    physical_event=False))
        if len(reactants)==1 and reactants[0].startswith('E|'):
            t=reactants[0];s=self.descriptor(t);kind=s['kind']
            channels=plan(profile='legacy', kind=kind, manifold=s.get('manifold'), spin=s.get('spin'),
                          n_reactants=1, has_parent=bool(s.get('parent_ground_species')))
            if 'fragment_release' in channels or 'relax' in channels:
                channel='fragment_release' if 'fragment_release' in channels else 'relax'
                if channel=='fragment_release':
                    fragments=[]
                    for g in s['graph'].split('.'):
                        if is_oxygen(g):
                            fragments.append(self.ordinary(g));continue
                        key=('separated_fragment_pending',g)
                        if key not in self.state_build_cache:
                            rr=EsterRules(g)
                            ss=state_from_graph(rr,rr.initial,kind='separated_fragment_pending',parent=None,
                                spin='unknown',manifold='product_surface_pending')
                            ss.update({'electronic_assignment_status':'pending; fragment separation does not imply electronic relaxation',
                                       'stable_cage_minimum_asserted':False})
                            self.state_build_cache[key]=self.register(ss)
                        fragments.append(self.state_build_cache[key])
                    products=tuple(sorted(fragments))
                else:
                    products=tuple(sorted(self.ordinary(g) for g in s['graph'].split('.')))
                out.append(self._electronic_edge((t,),products, channel_name(channel), channel_kind(channel),
                    source_spin=s.get('spin'),spin_correlation='pending after fragment separation',
                    stable_cage_minimum_asserted=False,cage_escape_rate=None,
                    evidence={'doi':['10.1021/acs.jpca.3c08043'],
                              'scope':'Fragment correlation is bookkeeping; no stable cage minimum or escape barrier inferred.'}))
            else:
                if 'internal_conversion' in channels:
                    p=self.register(clone_electronic_state(s,manifold='S1_model'))
                    out.append(self._electronic_edge((t,),(p,),channel_name('internal_conversion'), channel_kind('internal_conversion'),
                        evidence={'doi':['10.1039/C2CP40819H'],
                                  'scope':'Known carbonyl photophysical families; exact states and availability at this site pending.'}))
                if 'intersystem_crossing' in channels:
                    p=self.register(clone_electronic_state(s,spin='triplet',manifold='T1_model'))
                    out.append(self._electronic_edge((t,),(p,),channel_name('intersystem_crossing'), channel_kind('intersystem_crossing'),
                        evidence={'doi':['10.1039/D0SC04370B'],
                                  'scope':'Carbonyl S/T channel hypothesis; crossing geometry, SOC, lifetime and energy pending.'}))
                if 'deactivation' in channels:
                    parent=self.initial(s['parent_ground_species'])
                    out.append(self._electronic_edge((t,),(parent,),channel_name('deactivation'), channel_kind('deactivation'),
                        evidence={'doi':['10.1039/C2CP40819H'],
                                  'scope':'Return to parent closed-shell depiction is a conditional electronic transition, not physical C-O bond formation.'}))
        if len(reactants)==2:
            donors=[t for t in reactants if t.startswith('E|') and self.descriptor(t)['kind']=='carbonyl_excited_diradical']
            acceptors=[t for t in reactants if t.startswith('O|') and self.descriptor(t)['term']=='X3Sigma_g-' and molecule(self.graph(t)).GetBondWithIdx(0).GetBondTypeAsDouble()==2]
            for d in donors:
                state=self.descriptor(d)
                if 'energy_transfer' not in plan(profile='legacy', kind=state.get('kind'), manifold=state.get('manifold'),
                        spin=state.get('spin'), n_reactants=2, oxygen_term='X3Sigma_g-', has_parent=bool(state.get('parent_ground_species')),
                        oxygen_is_double=True):
                    continue
                for o in acceptors:
                    parent=state.get('parent_ground_species')
                    if not parent:continue
                    p=self.initial(parent);a=self.ordinary(self.graph(o),'a1Delta_g')
                    out.append(self._electronic_edge(reactants,(p,a),channel_name('energy_transfer'),
                        energetic_feasibility='pending donor triplet excitation energy',
                        oxygen_state_evidence={'term':'a1Delta_g','conditional':True,
                            'doi':['10.1016/0009-2614(93)85427-P']},
                        evidence={'doi':['10.1016/0009-2614(93)85427-P'],
                                  'evidence_grade':'time-resolved experiment in specified aromatic ketones; computational connection pending',
                                  'scope':'Conditional T1 -> O2 sensitization; PBAT ester triplet energy and transfer surface pending; b1Sigma_g+ branch not yet searched.'}))
        self.event_cache[reactants]=out;return out

    def _product_state(self,graphs,reactants,edge):
        sources=[self.descriptor(t) for t in reactants if t.startswith('E|')]
        if not sources:return tuple(sorted(self.ordinary(g) for g in graphs))
        # Keep the whole correlated product ensemble until a separate physical
        # or electronic assignment event; never silently turn it into S0.
        whole='.'.join(graphs);r=EsterRules(whole);inf=r.info(r.initial)
        spins={s.get('spin') for s in sources};spin=next(iter(spins)) if len(spins)==1 and len(reactants)==1 else 'unknown'
        kind=('correlated_fragment_ensemble' if len(graphs)>1 else
              'post_reaction_closed_shell' if not any(inf['r']) else 'separated_fragment_pending')
        phase='product_surface_pending'
        key=(whole,kind,spin,phase)
        if key not in self.state_build_cache:
            state=state_from_graph(r,r.initial,kind=kind,parent=None,spin=spin,manifold=phase)
            state.update({'electronic_assignment_status':'pending; inherited coarse surface, not a proved eigenstate/minimum',
                          'stable_cage_minimum_asserted':False,'origin_event_family':edge['family']})
            state['source_excitation_consumed']=True
            self.state_build_cache[key]=self.register(state)
        return (self.state_build_cache[key],)

    def _peroxide_cleavage(self,token):
        state=self.descriptor(token);r=self._rule((token,));a,b=state['excitation_site']['atom_indices']
        k=r.ix(a,b)
        if r.initial[k]!=1 or any(r.atom_maps[x] in self.guard_maps for x in (a,b)):return []
        t=list(r.initial);t[k]=0;new=r.info(tuple(t))
        if new is None:return []
        edits=[{'atoms':[a,b],'before':1,'after':0}]
        edge={'family':'excited peroxide O-O cleavage','event_kind':'bond_reaction','photons':0,
              'edits':edits,'physical_edits':edits,'resonance_edits':[],
              'event_operations':['bond_cleavage'],'H_transfers':[],
              'elementary_status':'model-compound photodissociation family; PBAT surface and spin pending',
              'evidence':{'doi':['10.1021/acs.jpca.5c00762','10.1021/acs.jpca.1c07785'],
                          'evidence_grade':'excited-state potential profiles and nonadiabatic trajectories in small ROOH models',
                          'scope':'282 nm substituted ROOH profiles and 193 nm methyl-ROOH surface-hopping support family, not PBAT wavelength or stable excited minimum.'}}
        products=self._product_state(tuple(sorted(new['key'].split('.'))),(token,),edge)
        return [self.record((token,),products,edge,r)]

    def candidates(self,reactants):
        reactants=tuple(sorted(reactants))
        if reactants in self.chemical_cache:return self.chemical_cache[reactants]
        # A graph-only triplet recipe must not consume unknown or singlet O2.
        if any(t.startswith('O|') and self.descriptor(t)['term']!='X3Sigma_g-' for t in reactants):return []
        if any(t.startswith('O|') and molecule(self.graph(t)).GetBondWithIdx(0).GetBondTypeAsDouble()!=2 for t in reactants):return []
        excited=[t for t in reactants if t.startswith('E|')]
        if any(self.descriptor(t)['kind'] in ('correlated_fragment_ensemble','post_reaction_closed_shell','separated_fragment_pending') for t in excited):return []
        if any(self.descriptor(t)['kind']=='peroxide_excited' for t in excited):
            out=self._peroxide_cleavage(reactants[0]) if len(reactants)==1 else []
            self.chemical_cache[reactants]=out;return out
        # Reuse graph templates across S/T and IC hypotheses; retain current
        # state tokens and recompute their state-dependent energies below.
        signature=tuple((self.graph(t),t.startswith('E|')) for t in reactants)
        if signature not in self.template_cache:
            self.template_cache[signature]=deepcopy(super().candidates(reactants))
        raw=self.template_cache[signature];out=[]
        r=None
        if len(reactants)==1 and excited and self.descriptor(reactants[0])['kind']=='carbonyl_excited_diradical':
            r=self._rule(reactants);info=r.info(r.initial);special=[]
            for target,product,edge in carbonyl_alpha_candidates(r,r.initial,info,self.guard_maps):
                edge=metadata(r,r.initial,info,target,product,edge)
                edge['products']=tuple(sorted(product['key'].split('.')))
                edge['reaction_subtype']=reaction_subtype(r,edge['physical_edits'])
                special.append(edge)
            keys={e['products'] for e in special}
            raw=special+[e for e in raw if tuple(e['products']) not in keys]
        for old in raw:
            if len(reactants)==1 and excited and old['family']=='radical recombination':
                src=self.descriptor(reactants[0]);parent=src.get('parent_ground_species')
                if src['kind']=='carbonyl_excited_diradical' and parent and len(old['products'])==1 and mapped_species(old['products'][0])==mapped_species(parent):
                    continue  # Formal excitation reversal belongs to state_channels.
            if any(self.descriptor(t)['kind']=='carbonyl_excited_diradical' for t in excited):
                # A remote dark edit cannot spend a carbonyl excitation while
                # leaving its pairable C/O depiction artificially unpaired.
                if r is None:r=self._rule(reactants)
                src_info=r.info(r.initial)
                changed={a for ed in old.get('physical_edits',old['edits']) for a in ed['atoms']}
                changed.update(a for ed in old.get('electronic_representation_edits',[]) for a in ed['atoms'])
                offset=0;active_sets=[]
                for token in reactants:
                    count=molecule(self.graph(token)).GetNumAtoms()
                    if token.startswith('E|') and self.descriptor(token)['kind']=='carbonyl_excited_diradical':
                        active_sets.append({i for i in range(offset,offset+count) if src_info['r'][i]})
                    offset+=count
                if any(not(active & changed) for active in active_sets):continue
                retained=False
                for g in old['products']:
                    m=molecule(g)
                    for atom in m.GetAtoms():
                        if atom.GetSymbol()!='O' or atom.GetNumRadicalElectrons()!=1 or atom.GetDegree()!=1:continue
                        other=atom.GetNeighbors()[0]
                        if other.GetSymbol()=='C' and other.GetNumRadicalElectrons()==1 and m.GetBondBetweenAtoms(atom.GetIdx(),other.GetIdx()).GetBondTypeAsDouble()==1:
                            retained=True
                if retained:continue
            if r is None:r=self._rule(reactants)
            edge={k:v for k,v in old.items() if k not in ('energy','reactants','products','reactant_tokens','product_tokens','reactant_states','product_states')}
            products=self._product_state(tuple(old['products']),reactants,edge)
            if excited:
                edge['surface_assignment']='pending; explicit product surface/correlation preserved'
                edge['source_excitation_consumed']=True
            if any(t.startswith('O|') and self.descriptor(t)['term']=='unknown' for t in products):
                edge['oxygen_state_evidence']={'term':'unknown','reason':'graph rule alone does not establish O2 electronic term'}
            e=self.record(reactants,products,edge,r)
            out.append(e)
        self.chemical_cache[reactants]=out;return out
