"""Bounded ethylene oxidation search, reusable CHO rules, no DFT.
New chemistry is a general open-shell-pi/closed-shell-pi addition family.
Radical resonance forms share one species key and are expanded for reactivity.
Species libraries affect heuristic scores, never permitted-species membership.
"""
import argparse, itertools, json, math
from collections import Counter,defaultdict
from pathlib import Path
import numpy as np
import yaml
import networkx as nx
from rdkit import Chem
from .reaction_rules_v3 import Rules as BaseRules,canonical,molecule
from .screen_thermo import ALIASES,library_refs,nasa_h

BASE=Path(__file__).resolve().parent

class Rules(BaseRules):
    def __init__(self,s):
        self.raw_cache={}; self.cache={}
        super().__init__(s)
    def raw(self,s):
        if s not in self.raw_cache: self.raw_cache[s]=super().info(s)
        return self.raw_cache[s]
    def _state_mol(self,s,inf):
        rw=Chem.RWMol()
        for i,element in enumerate(self.elements):
            atom=Chem.Atom(element)
            atom.SetNoImplicit(True)
            atom.SetFormalCharge(inf['q'][i])
            atom.SetNumRadicalElectrons(inf['r'][i])
            rw.AddAtom(atom)
        for (i,j),order in zip(self.pairs,s):
            if order:
                rw.AddBond(i,j,{1:Chem.BondType.SINGLE,2:Chem.BondType.DOUBLE,3:Chem.BondType.TRIPLE}[order])
        mol=rw.GetMol()
        Chem.SanitizeMol(mol,sanitizeOps=Chem.SanitizeFlags.SANITIZE_ALL^Chem.SanitizeFlags.SANITIZE_FINDRADICALS)
        for i,radical in enumerate(inf['r']):
            mol.GetAtomWithIdx(i).SetNumRadicalElectrons(radical)
        return mol
    def info(self,s):
        if s in self.cache: return self.cache[s]
        first=self.raw(s)
        if first is None: self.cache[s]=None; return None
        # Resonance encodings share one species. They are not reaction steps.
        from .resonance import bond_order_states
        try:
            states,truncated=bond_order_states(self._state_mol(s,first),self.pairs,max_forms=24)
        except (ValueError,RuntimeError):
            states,truncated=(s,),False
        forms={}
        for t in states:
            new=first if t==s else self.raw(t)
            if new and new['q']==first['q'] and sum(new['r'])==sum(first['r']):
                forms[t]=new
        if s not in forms: forms[s]=first
        normalized=min(inf['key'] for inf in forms.values())
        form_states=tuple(forms)
        for v,inf in forms.items():
            self.cache[v]={**inf,'key':normalized,'resonance_forms':form_states,
                           'resonance_truncated':truncated}
        return self.cache[s]
    def generate(self,s,info):
        from .resonance import alternate_drawing_focus, misses_event_focus
        from search_observer import enumeration_expired
        foci=alternate_drawing_focus(self,s,info['resonance_forms'])
        emitted=set()
        for v in info['resonance_forms']:
            if enumeration_expired():
                break
            self.event_focus=foci.get(v)
            try:
                inf={**self.raw(v),'key':info['key']}
                candidates=list(super().generate(v,inf))
                # General alpha fragmentation: the leaving group need not be H.
                # A radical center and a neighboring lone-pair donor form a
                # stronger pi bond while ANY singly bound group departs radical.
                # This extends the electronic recipe, not a stored acyl reaction.
                for center in range(self.n):
                    if not inf['r'][center]: continue
                    if misses_event_focus(self,(center,)): continue
                    for donor in inf['neighbors'][center]:
                        if not inf['lone'][donor] or v[self.ix(center,donor)]>=3: continue
                        for leaving in inf['neighbors'][center]:
                            if leaving==donor or v[self.ix(center,leaving)]!=1: continue
                            if misses_event_focus(self,(center,donor,leaving)): continue
                            t=list(v); t[self.ix(center,leaving)]-=1; t[self.ix(center,donor)]+=1; t=tuple(t)
                            new=self.info(t)
                            if new:
                                candidates.append((t,new,{'family':'lone-pair-assisted alpha fragment elimination',
                                                         'channel':'dissociation','spin_validated':False}))
                # Generic open-shell pi pair + closed-shell pi bond -> biradical.
                for a,b in inf['open_pi']:
                    for (c,d),order in zip(self.pairs,v):
                        if order!=2 or set((a,b))&set((c,d)) or (c,d) in inf['open_pi']: continue
                        if inf['r'][c] or inf['r'][d] or inf['q'][c] or inf['q'][d]: continue
                        if misses_event_focus(self,(a,b,c,d)): continue
                        for oxygen_end in (a,b):
                            for pi_end in (c,d):
                                t=list(v)
                                t[self.ix(a,b)]-=1; t[self.ix(c,d)]-=1
                                t[self.ix(oxygen_end,pi_end)]+=1; t=tuple(t)
                                new=self.info(t)
                                if new:
                                    candidates.append((t,new,{'family':'open-shell pi / closed-shell pi addition',
                                                             'channel':'association','spin_validated':False}))
            finally:
                self.event_focus=None
            for t,new,edge in candidates:
                physical=[{'atoms':list(self.pairs[k]),'before':v[k],'after':t[k]} for k in range(len(s)) if v[k]!=t[k]]
                resonance=[{'atoms':list(self.pairs[k]),'before':s[k],'after':v[k]} for k in range(len(s)) if s[k]!=v[k]]
                # Distinct physical centers can lead to the same canonical
                # products/family from different resonance forms. Preserve
                # them until boundary and site-diversity filtering.
                sig=(new['key'],edge['family'],tuple((tuple(x['atoms']),x['before'],x['after']) for x in physical))
                if new['key']==info['key'] or sig in emitted: continue
                emitted.add(sig)
                edit=[{'atoms':list(self.pairs[k]),'before':s[k],'after':t[k]} for k in range(len(s)) if s[k]!=t[k]]
                affected={i for k in range(len(s)) if s[k]!=t[k] for i in self.pairs[k]}
                if sum(bool(set(f)&affected) for f in info['components'])>2: continue
                edge={**edge,'edits':edit,'physical_edits':physical,'resonance_edits':resonance,
                      'reactant_resonance_graph':self.raw(v)['key'],'reactant_resonance_expanded':v!=s,
                      'intramolecular_spin_coupling_unresolved':edge['family']=='radical recombination' and len(new['components'])==len(info['components'])}
                yield t,new,edge

class Thermo:
    def __init__(self):
        data=yaml.safe_load((BASE.parent/'work/gri30.yaml').read_text())
        source={s['name']:s for s in data['species']}
        aliases={**ALIASES,'C2H':'[C]#C','C2H2':'C#C','C2H3':'[CH]=C',
                 'C2H4':'C=C','C2H5':'C[CH2]','C2H6':'CC','HCCO':'[CH]=C=O',
                 'CH2CO':'C=C=O','CH3CHO':'CC=O','CH2CHO':'[CH2]C=O'}
        self.refs={canonical(s):{'H':nasa_h(source[n]),'name':n,'source':'GRI NASA7'} for n,s in aliases.items() if n in source}
        for filename in ('FFCM1.py','primaryThermoLibrary.py','CHO.py'):
            for s,e in library_refs(BASE.parent/'work'/filename,max_carbon=2):
                if s==canonical('[O][O]'): continue
                self.refs.setdefault(s,{**e,'source':'RMG '+filename})
        self.atoms={e:nasa_h(source[e]) for e in 'CHO'}
        def features(s):
            counts=Counter()
            for b in molecule(s).GetBonds():
                i,j=sorted((b.GetBeginAtom().GetSymbol(),b.GetEndAtom().GetSymbol()))
                counts[f'{i}-{j}:{int(b.GetBondTypeAsDouble())}']+=1
            return counts
        self.features=features
        self.columns=sorted({k for s in self.refs for k in features(s)})
        self.vector=lambda s:np.array([features(s)[f] for f in self.columns],float)
        self.atomic=lambda s:sum(self.atoms[a.GetSymbol()] for a in molecule(s).GetAtoms())
        train=[s for s in self.refs if molecule(s).GetNumBonds() and not any(a.GetFormalCharge() for a in molecule(s).GetAtoms())]
        X=np.array([self.vector(s) for s in train]); y=np.array([self.atomic(s)-self.refs[s]['H'] for s in train])
        self.coeff=np.linalg.lstsq(X,y,rcond=None)[0]
        self.cache={}
    def species(self,s):
        if s in self.cache: return self.cache[s]
        if s in self.refs: e=self.refs[s]
        elif any(a.GetFormalCharge() for a in molecule(s).GetAtoms()): e={'H':None,'name':s,'source':'unknown charged configuration'}
        else: e={'H':float(self.atomic(s)-self.vector(s)@self.coeff),'name':s,'source':'rough fitted bond additivity'}
        self.cache[s]=e; return e
    def state(self,s):
        es=[self.species(f) for f in s.split('.')]
        return sum(e['H'] for e in es) if all(e['H'] is not None for e in es) else None

def main():
    p=argparse.ArgumentParser(); p.add_argument('--width',type=int,default=100)
    p.add_argument('--depth',type=int,default=20); p.add_argument('--baseline',action='store_true')
    args=p.parse_args()
    cls=BaseRules if args.baseline else Rules
    rules=cls('C=C.O=O.O=O.O=O'); initial=rules.info(rules.initial)
    goal=canonical('O=C=O.O=C=O.O.O')
    thermo=Thermo(); model=Rules('C=C.O=O.O=O.O=O')
    # Normalize library keys under the same resonance equivalence.
    if not args.baseline:
        aliases={}
        for s,e in list(thermo.refs.items()):
            m=Rules(s); inf=m.info(m.initial)
            if inf: aliases.setdefault(inf['key'],e)
        thermo.refs.update(aliases)
    target_features=thermo.features(goal)
    score_cache={}; graph=nx.DiGraph(); graph.add_node(initial['key'])
    states={initial['key']:rules.initial}; expanded=set(); depths={initial['key']:0}
    beam=[initial['key']]; history=[]; h0=thermo.state(initial['key'])
    def score(key):
        if key in score_cache: return score_cache[key]
        fragments=key.split('.'); counts=thermo.features(key)
        mismatch=sum(abs(counts[k]-target_features[k]) for k in set(counts)|set(target_features))
        molecules=[molecule(f) for f in fragments]
        atomic=sum(m.GetNumAtoms()==1 and any(a.GetNumRadicalElectrons() for a in m.GetAtoms()) for m in molecules)
        unknown=sum(thermo.species(f)['source'].startswith(('rough','unknown')) for f in fragments)
        radicals=sum(a.GetNumRadicalElectrons() for m in molecules for a in m.GetAtoms())
        rings=sum(len(Chem.GetSSSR(m)) for m in molecules)
        h=thermo.state(key); energy=0 if h is None else max(-500,min(1000,h-h0))
        val=3*mismatch+3*atomic+.7*radicals+.6*unknown+1.5*rings+.002*energy
        cc=tuple(sorted(int(b.GetBondTypeAsDouble()) for m in molecules for b in m.GetBonds() if b.GetBeginAtom().GetSymbol()==b.GetEndAtom().GetSymbol()=='C'))
        stratum=(cc,counts.get('C-O:2',0),rings>0)
        score_cache[key]=(val,stratum)
        return val,stratum
    for level in range(args.depth):
        candidates=set()
        for a in beam:
            if a in expanded or a==goal: continue
            expanded.add(a); s=states[a]; inf=rules.info(s)
            for t,new,edge in rules.generate(s,inf):
                b=new['key']
                if b not in states: states[b]=t; depths[b]=level+1
                if not graph.has_edge(a,b): graph.add_edge(a,b,**edge)
                if b not in expanded: candidates.add(b)
        ranked=sorted(candidates,key=lambda s:(score(s)[0],s))
        # Reserve half the beam for diverse C-C / carbonyl / ring strata.
        selected=[]; strata=Counter()
        for k in ranked:
            st=score(k)[1]
            if strata[st]<max(2,args.width//20): selected.append(k); strata[st]+=1
            if len(selected)>=args.width//2: break
        selected+= [s for s in ranked if s not in set(selected)][:max(0,args.width-len(selected))]
        beam=selected
        history.append({'depth':level+1,'new_candidates':len(candidates),'unique_states':len(states),
                        'expanded':len(expanded),'target_found':goal in states})
        print(history[-1],flush=True)
        if not beam: break
    # Independent replay checks for all stored transitions, including implicit
    # resonance redistribution, and full state atom/electric-charge inventory.
    expected=Counter(rules.elements)
    for a,b,e in graph.edges(data=True):
        t=list(states[a])
        for edit in e['edits']:
            k=rules.ix(*edit['atoms']); assert t[k]==edit['before']; t[k]=edit['after']
        assert rules.info(tuple(t))['key']==b
    for key in states:
        m=molecule(key)
        assert Counter(a.GetSymbol() for a in m.GetAtoms())==expected
        assert sum(a.GetFormalCharge() for a in m.GetAtoms())==0
    print('PASS all stored edge edits and C2H4O6 balance',flush=True)
    result={'start':initial['key'],'target':goal,'found':goal in states,'history':history,
            'model':'frozen v3' if args.baseline else 'v4 open-shell pi addition and resonance expansion',
            'width':args.width,'depth':args.depth,'expanded':len(expanded),'states':len(states),
            'net_dH_298_gas':thermo.state(goal)-h0,
            'heuristic':'target bond counts + atom/radical/unknown/ring penalties + clipped rough enthalpy; NOT barriers',
            'thermo':{f:thermo.species(f) for key in states for f in key.split('.')},
            'network':{'nodes':list(states),'edges':list(graph.edges(data=True))}}
    filename='ethylene_baseline.json' if args.baseline else 'ethylene_v4.json'
    (BASE/filename).write_text(json.dumps(result,indent=2),encoding='utf-8')
    print('saved',filename,'states',len(states),'edges',graph.number_of_edges(),'found',result['found'],flush=True)

if __name__=='__main__': main()
