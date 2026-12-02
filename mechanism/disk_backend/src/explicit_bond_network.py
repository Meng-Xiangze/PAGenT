"""Graph-local reactions plus genuine explicit excited search nodes."""
import itertools,json
from functools import lru_cache
from collections import Counter
from rdkit import Chem
from .ester_rules import EsterRules
from .photo_rules import PhotoRules
from .bond_energy_model import BondEnergy
from .reaction_rules_v3 import molecule,charge_state_allowed
from .ethylene_repair_v5 import metadata

def reaction_subtype(r,edits):
    """Element/bond-order changes, independent of any species name."""
    return tuple(sorted(f"{'-'.join(sorted((r.elements[e['atoms'][0]],r.elements[e['atoms'][1]])))}:"
                        f"{e['before']}>{e['after']}" for e in edits))

def interleave(groups,rank):
    """Stable round-robin over ordered nonempty candidate groups."""
    keys=sorted(groups,key=lambda k:(rank(groups[k][0]),str(k)))
    out=[];level=0
    while True:
        added=False
        for k in keys:
            if level<len(groups[k]):out.append(groups[k][level]);added=True
        if not added:return out
        level+=1

def subtype_site_stream(subtypes,rank):
    """Keep two sites across adjacent subtype pairs before later rounds.

    With a finite local limit, selecting one site from every subtype first can
    still erase all other reactive sites of the same bond-change class. This
    bounded allocation is uniform for every family and does not name species.
    """
    streams={sub:interleave(sites,rank) for sub,sites in subtypes.items()}
    keys=sorted(streams,key=lambda k:(rank(streams[k][0]),str(k)))
    out=[]
    for start in range(0,len(keys),2):
        pair=keys[start:start+2]
        for level in range(2):
            out.extend(streams[k][level] for k in pair if level<len(streams[k]))
    remaining={k:v[2:] for k,v in streams.items() if len(v)>2}
    return out+interleave(remaining,rank)

class ExplicitBondNetwork:
    def __init__(self,limit=64,atom_limit=28,guard_maps=()):
        self.energy=BondEnergy();self.limit=limit;self.atom_limit=atom_limit;self.guard_maps=set(guard_maps)
        self.descriptors={};self.cache={};self.photo_cache={};self.generated=0;self.deferred=[];self._deferred_keys=set()
    def ordinary(self,s):
        if ('+' in s or '-' in s) and not charge_state_allowed(s):
            raise ValueError('Ionic/charge-separated species outside current model')
        return 'G|'+s
    def descriptor(self,token):
        if token.startswith('G|'):return {'graph':token[2:],'kind':'ordinary_graph','spin':'unresolved_for_radicals'}
        return self.descriptors[token]
    def graph(self,token):return self.descriptor(token)['graph']
    def potential_model(self,token):
        return self.energy.electronic_species(self.descriptor(token)) if token.startswith('E|') else self.energy.species(self.graph(token))
    def excitation(self,token,*,focus_atom_maps=None,family=None):
        from .site_focus import focus_active, focus_scope, generator_relevant
        with focus_scope(focus_atom_maps, family):
            if not generator_relevant('excitation'):
                return []
            focused = focus_active()
            if not focused and token in self.photo_cache:return self.photo_cache[token]
            out=[]
            if not token.startswith('G|'):return []
            s=self.graph(token);r=PhotoRules(s);i=r.info(r.initial)
            for state,edge in r.light_absorptions(r.initial,i):
                if any(r.atom_maps[a] in self.guard_maps for ed in edge['edits'] for a in ed['atoms']):continue
                if state['kind']=='carbonyl_excited_diradical':
                    t='E|'+state['state_key'];self.descriptors[t]=state;products=(t,)
                else:
                    products=tuple(sorted(self.ordinary(x) for x in state['graph'].split('.')))
                out.append(self.record((token,),products,edge,r,electronic_state=state))
            if not focused:
                self.photo_cache[token]=out
            return out
    def record(self,reactants,products,edge,r,electronic_state=None):
        rr=tuple(self.graph(s) for s in reactants);pp=tuple(self.graph(s) for s in products)
        try:
            energy=self.energy.reaction(rr,pp,edge.get('photons',0),
                [self.potential_model(t) for t in reactants],[self.potential_model(t) for t in products])
        except ValueError as exc:
            # The bond table has no parameter for this bond. The event stays;
            # the missing number is not an element ban and is not zero.
            energy={'dH_bond_kJ_mol':None,'dH_state_aware_kJ_mol':None,
                    'state_energy_status':'pending','state_energy_pending_reason':str(exc),
                    'interpretation':'Unknown energy is not zero, a barrier, or a photon energy.'}
        e={**edge,'reactant_tokens':reactants,'product_tokens':products,'reactants':rr,'products':pp,
           'photons':edge.get('photons',0),'source_atom_maps':r.atom_maps,
           'electronic_transition':any(t.startswith('E|') for t in reactants+products),
           'energy':energy}
        if electronic_state:e['explicit_electronic_state']=electronic_state
        molecule_for_context=Chem.MolFromSmiles('.'.join(rr))
        product_context=Chem.MolFromSmiles('.'.join(pp))
        aromatic_atoms=[a for m in (molecule_for_context,product_context) for a in m.GetAtoms() if a.GetIsAromatic()]
        aromatic_maps={a.GetAtomMapNum() for a in aromatic_atoms if a.GetAtomMapNum()}
        changed={a for ed in edge['edits'] for a in ed['atoms']}
        nearby=changed|{b for a in changed for b in range(r.n) if a!=b and r.initial[r.ix(a,b)]}
        if any(r.atom_maps[a] in aromatic_maps for a in nearby) or (changed and any(not a.GetAtomMapNum() for a in aromatic_atoms)):
            e['energy']['aromatic_or_conjugated_edit']=True
            e['energy']['missing_correction']='Aromatic/conjugation stabilization and excited surfaces not parameterized; keep as formal bond-table value, not validated ranking.'
        if any(t.startswith('E|') for t in reactants):
            e['surface_assignment']='product/relaxation surface unresolved; spin crossing not validated'
        return e
    def candidates(self,reactants,*,focus_atom_maps=None,family=None):
        from .site_focus import focus_active, focus_scope, generator_relevant
        with focus_scope(focus_atom_maps, family):
            if not generator_relevant('chemistry'):
                return []
            return self._candidates(reactants)

    def _candidates(self,reactants):
        from .site_focus import focus_active
        reactants=tuple(sorted(reactants))
        focused=focus_active()
        if not focused and reactants in self.cache:return self.cache[reactants]
        graphs=tuple(self.graph(t) for t in reactants)
        mols=[molecule(s) for s in graphs]
        if sum(m.GetNumAtoms() for m in mols)>self.atom_limit:
            if reactants not in self._deferred_keys:
                self._deferred_keys.add(reactants);self.deferred.append({'reactants':reactants,'status':'window_insufficient',
                    'reason':'local atom budget','atom_count':sum(m.GetNumAtoms() for m in mols),'limit':self.atom_limit})
            return []
        try:
            r=EsterRules('.'.join(graphs))
        except ValueError as exc:
            if reactants not in self._deferred_keys:
                self._deferred_keys.add(reactants)
                self.deferred.append({'reactants': reactants, 'status': 'enumerator_unavailable',
                                      'reason': str(exc)})
            return []
        r.gas_phase_pyrolysis = getattr(self, 'gas_phase_pyrolysis', False)
        i=r.info(r.initial)
        if i is None:return []
        # Own atoms by consumed token, including explicit excited molecules.
        owners=[]
        for j,m in enumerate(mols):owners += [j]*m.GetNumAtoms()
        if any(t.startswith('E|') for t in reactants):
            permitted=[]
            for v in i['resonance_forms']:
                raw=r.raw(v);valid=True
                for j,token in enumerate(reactants):
                    if not token.startswith('E|'):continue
                    ids=[k for k,x in enumerate(owners) if x==j]
                    if sorted(raw['r'][k] for k in ids)!=sorted(i['r'][k] for k in ids):valid=False
                    if any(bool(v[k])!=bool(r.initial[k]) for k,(x,y) in enumerate(r.pairs) if owners[x]==owners[y]==j):valid=False
                if valid:permitted.append(v)
            i={**i,'resonance_forms':tuple(permitted)}
        candidates={}
        from search_observer import enumeration_expired
        stopped=False
        for t,n,edge in r.generate(r.initial,i):
            if enumeration_expired():
                stopped=True
                break
            physical=edge.get('physical_edits',edge['edits'])
            affected={a for e in physical for a in e['atoms']}
            if any(r.atom_maps[a] in self.guard_maps for a in affected):continue
            if {owners[a] for a in affected}!=set(range(len(reactants))):continue
            products=tuple(sorted(self.ordinary(s) for s in n['key'].split('.')))
            if products==reactants:continue
            resonance_affected={a for edit in edge.get('resonance_edits',()) for a in edit['atoms']}
            if any(r.atom_maps[a] in self.guard_maps for a in resonance_affected):
                # A frozen boundary must be expanded before applying the
                # representation change; do not mistake it for chemistry.
                edge={**edge,'resonance_requires_boundary_expansion':True}
            edge=metadata(r,r.initial,i,t,n,edge)
            subtype=reaction_subtype(r,physical)
            # Hydrogen positions are not independently mapped in the legacy
            # model; retain distinct heavy centers, not equivalent H copies.
            sites=tuple(sorted((r.elements[x],r.atom_maps[x] if r.atom_maps[x] else -x-1)
                               for x in affected if r.elements[x]!='H'))
            key=(products,edge['family'],subtype,sites)
            if key in candidates:continue
            e=self.record(reactants,products,edge,r)
            e['reaction_subtype']=subtype;e['physical_center_sites']=sites
            candidates[key]=e
        # Atoms changed, then a stable identity. Bond energy is not an order.
        def _changed(e):
            edits=e.get('physical_edits') or e.get('edits') or ()
            return len({atom for edit in edits for atom in edit['atoms']})
        rank=lambda e:(_changed(e),e['family'],e['products'],e['reaction_subtype'],e['physical_center_sites'])
        ranked=sorted(candidates.values(),key=rank)
        families={}
        for e in ranked:
            families.setdefault(e['family'],{}).setdefault(e['reaction_subtype'],{}).setdefault(e['physical_center_sites'],[]).append(e)
        # First give each reaction family opportunities, then within each
        # family distribute across physical bond-change subtypes and sites.
        family_streams={}
        for fam,subtypes in families.items():
            family_streams[fam]=subtype_site_stream(subtypes,rank)
        keep=interleave(family_streams,rank)
        self.generated+=len(ranked)
        if stopped:
            if reactants not in self._deferred_keys:
                self._deferred_keys.add(reactants)
                self.deferred.append({'reactants': reactants, 'status': 'enumeration_time_bound',
                    'reason': 'event enumeration reached the search time bound; later candidates were not generated',
                    'kept': len(keep)})
            return keep
        if not focused:
            self.cache[reactants]=keep
        return keep
