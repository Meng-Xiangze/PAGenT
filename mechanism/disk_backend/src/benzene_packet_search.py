"""Integer-stoichiometry, factored molecular multiset search. NO DFT.
Two benzenes +15 O2, local unary/binary graph transforms, exact full inventory.
No reaction mechanism or intermediate whitelist is stored.
"""
import argparse,heapq,itertools,json,math,time
from collections import Counter
from pathlib import Path
import numpy as np
import yaml
import networkx as nx
from rdkit import Chem
from .aromatic_rules import AromaticRules,canonical_species
from .ethylene_search import Thermo
from .screen_thermo import library_refs,nasa_h
from .reaction_rules_v3 import molecule
from .ethylene_repair_v5 import metadata as reaction_metadata

BASE=Path(__file__).resolve().parent

class AromaticThermo(Thermo):
    def __init__(self):
        super().__init__()
        nasa=yaml.safe_load((BASE.parent/'work/nasa_gas.yaml').read_text())
        src={s['name']:s for s in nasa['species']}
        aliases={'C6H6':'c1ccccc1','C6H5,phenyl':'[c]1ccccc1',
                 'C6H5O,phenoxy':'[O]c1ccccc1','C6H5OH,phenol':'Oc1ccccc1',
                 'C5H6,1,3cyclo-':'C1=CCC=C1'}
        for name,s in aliases.items():
            self.refs[canonical_species(s)]={'H':nasa_h(src[name]),'name':name,'source':'Cantera NASA gas library'}
        for fn in ('FFCM1.py','primaryThermoLibrary.py','CHO.py'):
            for s,e in library_refs(BASE.parent/'work'/fn,max_carbon=6):
                try:k=canonical_species(s)
                except ValueError:continue
                self.refs.setdefault(k,{**e,'source':'RMG '+fn})
        aliases={}
        for s,e in self.refs.items():
            try:aliases.setdefault(canonical_species(s),e)
            except ValueError:pass
        self.refs.update(aliases)
        # Include aromatic stabilization as a fitted feature. This is a crude
        # surrogate; no calibrated confidence intervals are claimed.
        old=self.features
        def feat(s):
            d=old(s)
            m=molecule(s);Chem.SetAromaticity(m)
            d['aromatic_C']=sum(a.GetIsAromatic() and a.GetSymbol()=='C' for a in m.GetAtoms())
            return d
        self.features=feat
        self.columns=sorted({k for s in self.refs for k in feat(s)})
        self.vector=lambda s:np.array([feat(s)[f] for f in self.columns],float)
        train=[s for s in self.refs if molecule(s).GetNumBonds() and not any(a.GetFormalCharge() for a in molecule(s).GetAtoms())]
        X=np.array([self.vector(s) for s in train]);y=np.array([self.atomic(s)-self.refs[s]['H'] for s in train])
        self.coeff=np.linalg.lstsq(X,y,rcond=None)[0];self.cache={}

    def species(self,s):
        # One energy for a resonance equivalence class, independent of the
        # lexicographic drawing used for graph deduplication.
        key=canonical_species(s)
        if key in self.cache:return self.cache[key]
        r=AromaticRules(key);inf=r.info(r.initial)
        forms=sorted({r.raw(v)['key'] for v in inf['resonance_forms']})
        refs=[self.refs[f] for f in forms if f in self.refs]
        if refs:
            e=dict(refs[0])
        else:
            values=[(float(self.atomic(f)-self.vector(f)@self.coeff),f) for f in forms]
            h,form=min(values)
            e={'H':h,'name':key,'source':'rough resonance-envelope bond additivity',
               'selected_form':form,'form_estimates':dict((f,h) for h,f in values),
               'form_spread_kJ':max(h for h,f in values)-min(h for h,f in values),
               'note':'Lower surrogate envelope, not computed resonance stabilization or calibrated uncertainty'}
        self.cache[key]=e
        return e

class LocalNetwork:
    def __init__(self,th,pair_limit=18,rule_class=AromaticRules,atom_limit=22):
        self.atom_limit=atom_limit
        self.th=th;self.limit=pair_limit;self.cache={};self.props_cache={};self.records={};self.generated=0;self.deferred=[];self.rule_class=rule_class
    def props(self,s):
        if s in self.props_cache:return self.props_cache[s]
        m=molecule(s);Chem.SetAromaticity(m)
        atoms=Counter(a.GetSymbol() for a in m.GetAtoms())
        out={'atoms':dict(atoms),'n':m.GetNumAtoms(),'C':atoms['C'],'O':atoms['O'],
             'radicals':sum(a.GetNumRadicalElectrons() for a in m.GetAtoms()),
             'multi':sum(a.GetNumRadicalElectrons()>=2 for a in m.GetAtoms()) if m.GetNumAtoms()>1 else 0,
             'unresolved_radical_pairs':m.GetNumAtoms()>1 and sum(a.GetNumRadicalElectrons() for a in m.GetAtoms())>=2 and s!=canonical_species('O=O'),
             'aromatic':sum(a.GetIsAromatic() for a in m.GetAtoms()),
             'rings':len(m.GetRingInfo().AtomRings()),
             'strained_ring_triples':sum(b.GetBondTypeAsDouble()==3 and any(b.IsInRingSize(k) for k in range(3,8)) for b in m.GetBonds()),
             'strained_linear_centers':sum(a.GetSymbol()=='C' and (not a.GetIsAromatic() or any(b.GetBondTypeAsDouble()==3 for b in a.GetBonds())) and any(a.IsInRingSize(k) for k in range(3,8)) and len([b for b in a.GetBonds() if b.IsInRing()])==2 and sum(b.GetBondTypeAsDouble() for b in a.GetBonds() if b.IsInRing())>=4 for a in m.GetAtoms()),
             'features':dict(self.th.features(s))}
        self.props_cache[s]=out;return out
    def candidates(self,reactants):
        reactants=tuple(sorted(reactants))
        if reactants in self.cache:return self.cache[reactants]
        props=[self.props(s) for s in reactants]
        # Explicit local exploration budgets, never interpreted as forbidden chemistry.
        if sum(p['C'] for p in props)>6 or sum(p['O'] for p in props)>6 or sum(p['n'] for p in props)>self.atom_limit:
            self.cache[reactants]=[];return []
        if len(props)==2 and not any(p['radicals'] for p in props) and not any(s==canonical_species('O=O') for s in reactants):
            self.cache[reactants]=[];return []
        r=self.rule_class('.'.join(reactants));inf=r.info(r.initial)
        if inf is None:self.cache[reactants]=[];return []
        before_atoms=Counter(r.elements);all_candidates={}
        for t,new,edge in r.generate(r.initial,inf):
            edge=reaction_metadata(r,r.initial,inf,t,new,edge)
            affected={i for edit in edge['edits'] for i in edit['atoms']}
            touched=sum(bool(set(f)&affected) for f in inf['components'])
            if touched!=len(reactants):continue  # No spectators in a binary reaction.
            products=tuple(sorted(new['key'].split('.')))
            d=Counter(products);d.subtract(reactants)
            if not any(d.values()):continue
            after_atoms=Counter()
            for s in products:after_atoms.update(self.props(s)['atoms'])
            assert after_atoms==before_atoms
            active=[(s,n) for s,n in d.items() if n]
            known=all(not self.th.species(s)['source'].startswith(('rough','unknown')) for s,n in active)
            hs=[self.th.species(s)['H'] for s,n in active]
            h=sum(n*self.th.species(s)['H'] for s,n in active) if all(x is not None for x in hs) else None
            margin=sum(abs(n)*(5 if not self.th.species(s)['source'].startswith(('rough','unknown')) else 150) for s,n in active)
            if h is None:
                self.deferred.append({'reactants':reactants,'products':products,'family':edge['family'],
                                      'dH':None,'reason':'Unscored electronic configuration; deferred, never treated as zero energy'})
                continue
            # Unknown-energy channels are not exempt from energetic triage.
            # These are engineering tolerances, not statistical error bars;
            # deferred candidates remain recorded, not declared impossible.
            if h is not None and h-margin>320:
                self.deferred.append({'reactants':reactants,'products':products,'family':edge['family'],'dH':h,'margin':margin})
                continue
            unknown=sum(self.th.species(s)['source'].startswith(('rough','unknown')) for s in products)
            atomic=sum(self.props(s)['n']==1 for s in products)
            multi=sum(self.props(s)['multi'] for s in products)
            # A weak preference for breaking carbon-carbon connectivity and
            # forming oxidation products; no intermediate identities used.
            features_before=Counter();features_after=Counter()
            for s in reactants:features_before.update(self.props(s)['features'])
            for s in products:features_after.update(self.props(s)['features'])
            cc_change=sum(features_after.get(k,0)-features_before.get(k,0) for k in ('C-C:1','C-C:2','C-C:3'))
            co_gain=features_after.get('C-O:2',0)-features_before.get('C-O:2',0)
            strain=sum(self.props(s)['strained_linear_centers'] for s in products)
            migration_risk=sum(8 if (x['transition_cycle_size'] or 99)<=4 else 3 for x in edge['H_transfers'] if x['intramolecular'])
            rank=3*atomic+multi+.3*unknown+5*strain+migration_risk+.002*max(0,h or 0)+cc_change-co_gain
            from .carbonyl_channels import addition_tag,evidence
            carbonyl=addition_tag(r,edge)
            if carbonyl:
                # C=O consumption / C-C formation is the addition itself,
                # not evidence that this channel is chemically disfavored.
                rank-=cc_change-co_gain
            key=(reactants,products)
            record={'reactants':reactants,'products':products,'family':edge['family'],
                    'dH':h,'library_supported':known,'source_quality':{s:self.th.species(s)['source'] for s,n in active},
                    'edits':edge['edits'],'source_atom_order':r.elements,'resonance_expanded':edge.get('reactant_resonance_expanded',False),
                    'source_atom_maps':getattr(r,'atom_maps',None),
                    'spin_validated':False,'score':rank,'engineering_margin':margin,
                    'H_transfers':edge['H_transfers'],'migration_risk':migration_risk}
            if carbonyl:
                record['carbonyl_addition']=carbonyl
                record['kinetic_evidence']=evidence(reactants,products,carbonyl)
            if key not in all_candidates or rank<all_candidates[key]['score']:all_candidates[key]=record
        ranked=sorted(all_candidates.values(),key=lambda e:(e['score'],e['family'],e['products']))
        # Preserve family diversity instead of exclusively shortest/lowest-energy guesses.
        keep=[];families=Counter()
        for e in ranked:
            niche=(e['family'],str(e.get('carbonyl_addition',{})))
            if families[niche]<2:keep.append(e);families[niche]+=1
            if len(keep)>=self.limit//2:break
        signatures={tuple(e['products']) for e in keep}
        keep +=[e for e in ranked if tuple(e['products']) not in signatures][:max(0,self.limit-len(keep))]
        for e in keep:
            identifier=str(len(self.records));e['id']=identifier;self.records[identifier]=e
            # Independently replay each selected local graph transformation.
            replay=list(r.initial)
            for edit in e['edits']:
                k=r.ix(*edit['atoms']);assert replay[k]==edit['before'];replay[k]=edit['after']
            assert tuple(sorted(r.info(tuple(replay))['key'].split('.')))==tuple(e['products']),(reactants,e['products'],r.info(tuple(replay))['key'])
        self.generated+=len(ranked)
        self.cache[reactants]=keep
        return keep

def main():
    p=argparse.ArgumentParser();p.add_argument('--expand',type=int,default=300)
    p.add_argument('--local-limit',type=int,default=18);p.add_argument('--depth',type=int,default=100)
    p.add_argument('--initiation',choices=['any','open-shell pi H abstraction','open-shell pi / closed-shell pi addition'],default='any')
    p.add_argument('--out',default='benzene_packet.json')
    args=p.parse_args();th=AromaticThermo();local=LocalNetwork(th,args.local_limit)
    fuel=canonical_species('c1ccccc1');o2=canonical_species('O=O');co2=canonical_species('O=C=O');water=canonical_species('O')
    start=tuple(sorted([fuel]*2+[o2]*15));goal=tuple(sorted([co2]*12+[water]*6))
    expected=Counter({'C':12,'H':12,'O':30})
    target_features=Counter()
    for s in goal:target_features.update(local.props(s)['features'])
    graph=nx.DiGraph();graph.add_node(start);cost={start:0.};depth={start:0};frontier=[];serial=0
    cache={};expanded=set();history=[]
    def state_info(state):
        if state in cache:return cache[state]
        f=Counter();atomic=multi=unknown=radicals=strain=0;H=0.;valid=True
        for s in state:
            pr=local.props(s);f.update(pr['features']);atomic+=pr['n']==1;multi+=pr['multi'];radicals+=pr['radicals'];strain+=pr['strained_linear_centers']
            e=th.species(s);unknown+=e['source'].startswith(('rough','unknown'))
            if e['H'] is None:valid=False
            else:H+=e['H']
        # Aromatic_C is not a chemical bond and cannot be counted as target distance.
        mismatch=sum((4 if k.startswith('C-C:') else 2 if k=='C-O:2' else 1)*abs(f[k]-target_features[k]) for k in (set(f)|set(target_features))-{'aromatic_C'})
        value=1.2*mismatch+4*atomic+1.5*multi+8*strain+.25*unknown+.15*radicals
        cache[state]=(value,H if valid else None);return cache[state]
    heapq.heappush(frontier,(state_info(start)[0],serial,start));goal_states=[]
    while frontier and len(expanded)<args.expand:
        _,_,state=heapq.heappop(frontier)
        if state in expanded:continue
        if state==goal:
            goal_states.append(state);print('GOAL',len(expanded),'steps',depth[state],flush=True)
            break
        if depth[state]>=args.depth:continue
        expanded.add(state);counts=Counter(state);species=sorted(counts)
        sets=[(s,) for s in species]
        sets +=[(a,b) for i,a in enumerate(species) for b in species[i:] if a!=b or counts[a]>=2]
        for reactants in sets:
            for e in local.candidates(reactants):
                if state==start and args.initiation!='any' and e['family']!=args.initiation:continue
                nxt=counts.copy();nxt.subtract(reactants);nxt.update(e['products'])
                assert min(nxt.values())>=0
                packet=tuple(sorted(nxt.elements()))
                actual=Counter()
                for s,n in nxt.items():
                    for element,k in local.props(s)['atoms'].items():actual[element]+=n*k
                assert actual==expected
                h=e['dH']
                quality=sum(th.species(s)['source'].startswith(('rough','unknown')) for s in e['products'])
                pair_risk=sum(local.props(s)['unresolved_radical_pairs'] for s in e['products'])
                geometric_risk=sum(local.props(s)['strained_linear_centers'] for s in e['products'])
                atom_risk=sum(local.props(s)['n']==1 for s in e['products'])
                multi_risk=sum(local.props(s)['multi'] for s in e['products'])
                increment=1+.04*max(0,h or 0)+quality+2*pair_risk+3*geometric_risk+e['migration_risk']+8*atom_risk+2*multi_risk
                newcost=cost[state]+increment
                if packet not in cost or newcost<cost[packet]:
                    cost[packet]=newcost;depth[packet]=depth[state]+1
                    serial+=1;heur,_=state_info(packet)
                    heapq.heappush(frontier,(newcost+heur,serial,packet))
                graph.add_edge(state,packet,reaction_id=e['id'],weight=increment)
        if len(expanded)%10==0:
            row={'expanded':len(expanded),'states':len(cost),'local_sets':len(local.cache),'local_reactions':len(local.records),'best_depth':depth[state]}
            history.append(row);print(row,flush=True)
    result={'reaction':'2 C6H6 + 15 O2 -> 12 CO2 + 6 H2O(g)','start':start,'target':goal,
            'found':goal in graph,'expanded':len(expanded),'states':len(cost),'history':history,
            'local_sets':len(local.cache),'local_reactions':len(local.records),'local_candidates':local.generated,
            'atom_inventory':dict(expected),'net_dH_298':state_info(goal)[1]-state_info(start)[1],
            'limits':{'max_local_C':6,'max_local_O':6,'max_local_atoms':22,'local_radical_cap':4,
                      'max_packet_depth':args.depth,'max_expanded':args.expand,'local_candidates_kept':args.local_limit},
            'initiation_stratum':args.initiation,'deferred_energy_channels':local.deferred,
            'reactions':local.records,'thermo':th.cache,
            'limitations':['No DFT, barriers or rates','Aromatic graph/resonance approximation, no full spin dynamics',
                           'Local C<=6 excludes intermolecular C-C growth beyond a single ring',
                           'Rough bond model outside library coverage; no calibrated errors',
                           'Association stabilization unresolved; finite search'],
            'packet_edges':[[list(a),list(b),e] for a,b,e in graph.edges(data=True)]}
    if goal in graph:
        path=nx.shortest_path(graph,start,goal,weight='weight')
        result['path']=[{'before':a,'after':b,**local.records[graph.edges[a,b]['reaction_id']]} for a,b in zip(path,path[1:])]
        hs=[s['dH'] for s in result['path']]
        if all(h is not None for h in hs):assert abs(sum(hs)-result['net_dH_298'])<1e-6
        print('COMPLETE',len(result['path']),'steps',result['net_dH_298'],flush=True)
    else:
        nearest=min(graph,key=lambda s:state_info(s)[0]);result['nearest_state']=nearest
        result['nearest_path']=[local.records[graph.edges[a,b]['reaction_id']] for a,b in zip(nx.shortest_path(graph,start,nearest),nx.shortest_path(graph,start,nearest)[1:])]
        print('INCOMPLETE nearest',nearest,flush=True)
    (BASE/args.out).write_text(json.dumps(result,indent=2),encoding='utf-8')
    print('PASS all packet atom inventories and selected local edit replays',flush=True)

if __name__=='__main__':main()
