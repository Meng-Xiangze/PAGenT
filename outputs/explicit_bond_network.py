"""Graph-local reactions plus genuine explicit excited search nodes."""
import itertools,json
from functools import lru_cache
from collections import Counter
from rdkit import Chem
from ester_rules import EsterRules
from photo_rules import PhotoRules
from bond_energy_model import BondEnergy
from reaction_rules_v3 import molecule
from ethylene_repair_v5 import metadata

class ExplicitBondNetwork:
    def __init__(self,limit=64,atom_limit=28,guard_maps=()):
        self.energy=BondEnergy();self.limit=limit;self.atom_limit=atom_limit;self.guard_maps=set(guard_maps)
        self.descriptors={};self.cache={};self.photo_cache={};self.generated=0;self.deferred=[];self._deferred_keys=set()
    def ordinary(self,s):return 'G|'+s
    def descriptor(self,token):
        if token.startswith('G|'):return {'graph':token[2:],'kind':'ordinary_graph','spin':'unresolved_for_radicals'}
        return self.descriptors[token]
    def graph(self,token):return self.descriptor(token)['graph']
    def potential_model(self,token):
        return self.energy.electronic_species(self.descriptor(token)) if token.startswith('E|') else self.energy.species(self.graph(token))
    def excitation(self,token):
        if token in self.photo_cache:return self.photo_cache[token]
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
        self.photo_cache[token]=out;return out
    def record(self,reactants,products,edge,r,electronic_state=None):
        rr=tuple(self.graph(s) for s in reactants);pp=tuple(self.graph(s) for s in products)
        e={**edge,'reactant_tokens':reactants,'product_tokens':products,'reactants':rr,'products':pp,
           'photons':edge.get('photons',0),'source_atom_maps':r.atom_maps,
           'electronic_transition':any(t.startswith('E|') for t in reactants+products),
           'energy':self.energy.reaction(rr,pp,edge.get('photons',0),
               [self.potential_model(t) for t in reactants],[self.potential_model(t) for t in products])}
        if electronic_state:e['explicit_electronic_state']=electronic_state
        molecule_for_context=Chem.MolFromSmiles('.'.join(rr))
        aromatic_maps={a.GetAtomMapNum() for a in molecule_for_context.GetAtoms() if a.GetIsAromatic() and a.GetAtomMapNum()}
        changed={a for ed in edge['edits'] for a in ed['atoms']}
        nearby=changed|{b for a in changed for b in r.info(r.initial)['neighbors'][a]}
        if any(r.atom_maps[a] in aromatic_maps for a in nearby):
            e['energy']['aromatic_or_conjugated_edit']=True
            e['energy']['missing_correction']='Aromatic/conjugation stabilization and excited surfaces not parameterized; keep as formal bond-table value, not validated ranking.'
        if any(t.startswith('E|') for t in reactants):
            e['surface_assignment']='product/relaxation surface unresolved; spin crossing not validated'
        return e
    def candidates(self,reactants):
        reactants=tuple(sorted(reactants))
        if reactants in self.cache:return self.cache[reactants]
        graphs=tuple(self.graph(t) for t in reactants)
        mols=[molecule(s) for s in graphs]
        if sum(m.GetNumAtoms() for m in mols)>self.atom_limit:
            if reactants not in self._deferred_keys:
                self._deferred_keys.add(reactants);self.deferred.append({'reactants':reactants,'status':'window_insufficient',
                    'reason':'local atom budget','atom_count':sum(m.GetNumAtoms() for m in mols),'limit':self.atom_limit})
            return []
        r=EsterRules('.'.join(graphs));i=r.info(r.initial)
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
        for t,n,edge in r.generate(r.initial,i):
            affected={a for e in edge['edits'] for a in e['atoms']}
            if any(r.atom_maps[a] in self.guard_maps for a in affected):continue
            if {owners[a] for a in affected}!=set(range(len(reactants))):continue
            products=tuple(sorted(self.ordinary(s) for s in n['key'].split('.')))
            if products==reactants:continue
            edge=metadata(r,r.initial,i,t,n,edge)
            e=self.record(reactants,products,edge,r)
            h=e['energy']['dH_bond_kJ_mol'];atoms=sum(molecule(self.graph(s)).GetNumAtoms()==1 for s in products)
            risk=sum(5 if (x['transition_cycle_size'] or 99)<=4 else 1 for x in edge['H_transfers'] if x['intramolecular'])
            e['screen_score']=.004*max(0,h)+4*atoms+risk
            # High uphill estimates are retained; this is ordering, not a ban.
            key=(products,e['family'])
            if key not in candidates:candidates[key]=e
        ranked=sorted(candidates.values(),key=lambda e:(e['screen_score'],e['family'],e['products']))
        groups={}
        for e in ranked:
            sites=tuple(sorted({r.atom_maps[a] for ed in e['edits'] for a in ed['atoms'] if r.elements[a]=='C'}))
            groups.setdefault((e['family'],sites),[]).append(e)
        keep=[];level=0
        while len(keep)<self.limit:
            added=False
            for g in groups.values():
                if level<len(g):keep.append(g[level]);added=True
                if len(keep)>=self.limit:break
            if not added:break
            level+=1
        self.generated+=len(ranked);self.cache[reactants]=keep;return keep
