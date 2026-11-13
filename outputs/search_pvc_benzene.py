"""Bounded, unseeded thermal search from a protected PVC segment to benzene.

Graph rules propose every event. Structural metrics only distribute a limited
beam; no named intermediate, HCl, H2, radical or aromatic precursor is added
to the starting inventory or made mandatory. No light, O2 or DFT is used.
"""
import argparse
import hashlib
import itertools
import json
import time
from collections import Counter,defaultdict
from functools import lru_cache
from pathlib import Path

import networkx as nx
from rdkit import Chem

from elementary_event_network import ElementaryBondNetwork,EVENT_POLICY
from pvc_models import build_model
from reaction_rules_v3 import molecule,STATE_POLICY
from bond_energy_model import TABLE,DESCRIPTION

B=Path(__file__).resolve().parent


@lru_cache(maxsize=100000)
def molecular_features(graph):
    m=molecule(graph);atoms=list(m.GetAtoms());counts=Counter(a.GetSymbol() for a in atoms)
    carbons=[a.GetIdx() for a in atoms if a.GetSymbol()=='C']
    cc=nx.Graph();cc.add_nodes_from(carbons)
    for bond in m.GetBonds():
        a,b=bond.GetBeginAtomIdx(),bond.GetEndAtomIdx()
        if a in cc and b in cc:cc.add_edge(a,b,order=int(bond.GetBondTypeAsDouble()))
    # Longest conjugated sequence, not a prescribed species or pathway.
    # A longest simple alternating path is at most the number of carbon atoms.
    pi_run=0
    def visit(current,seen,last,doubles):
        nonlocal pi_run
        pi_run=max(pi_run,doubles)
        for nxt,attrs in cc[current].items():
            order=attrs['order']
            if nxt in seen or order not in (1,2) or order==last:continue
            visit(nxt,seen|{nxt},order,doubles+(order==2))
    for u,v,attrs in cc.edges(data=True):
        if attrs['order']==2:
            visit(v,{u,v},2,1);visit(u,{u,v},2,1)
    rings=[]
    for ids in nx.cycle_basis(cc):
        if len(ids)!=6:continue
        aset=set(ids)
        pi=sum(cc.edges[u,v]['order']==2 for u,v in cc.subgraph(aset).edges)
        external=sum(n.GetIdx() not in aset and n.GetSymbol()!='H' for i in ids for n in atoms[i].GetNeighbors())
        rings.append((pi,external))
    radicals=sum(a.GetNumRadicalElectrons() for a in atoms)
    benzene=False
    if (counts==Counter({'C':6,'H':6}) and len(carbons)==6 and len(atoms)==12 and
        radicals==0 and len(rings)==1 and rings[0][0]==3 and len(Chem.GetMolFrags(m))==1):
        # Formula + six-ring + three double bonds is insufficient: a cyclic
        # cumulene has the same formula but is not benzene.  Sanitize and
        # demand the canonical aromatic graph, ignoring atom maps only for
        # this identity check; source maps remain on the result token.
        candidate=Chem.Mol(m)
        for a in candidate.GetAtoms():a.SetAtomMapNum(0)
        Chem.SanitizeMol(candidate)
        benzene=Chem.MolToSmiles(Chem.RemoveHs(candidate),canonical=True)=='c1ccccc1'
    return {'counts':dict(counts),'carbons':len(carbons),
            'carbon_maps':sorted(atoms[i].GetAtomMapNum() for i in carbons),
            'pi_run':pi_run,'rings':rings,
            'radicals':radicals,'atomic':len(atoms)==1,
            'hcl':counts==Counter({'H':1,'Cl':1}) and radicals==0,
            'h2':counts==Counter({'H':2}) and radicals==0,'benzene':benzene,
            'benzene_C_maps':sorted(a.GetAtomMapNum() for a in atoms if a.GetSymbol()=='C') if benzene else []}


def state_features(net,state):
    fs=[molecular_features(net.graph(t)) for t in state]
    rings=[r for f in fs for r in f['rings']]
    candidates=[(3-pi,ext) for pi,ext in rings]
    best=min(candidates,key=lambda x:(2*x[0]+3*x[1],x)) if candidates else None
    return {'HCl_count':sum(f['hcl'] for f in fs),
            'H2_count':sum(f['h2'] for f in fs),
            'max_conjugated_double_bonds':max((f['pi_run'] for f in fs),default=0),
            'six_carbon_rings':len(rings),'best_ring_pi':3-best[0] if best else 0,
            'minimum_ring_exocyclic_heavy_bonds':best[1] if best else None,
            'C_fragments':sum(f['carbons']>0 for f in fs),
            'carbon_fragment_sizes':tuple(sorted(f['carbons'] for f in fs if f['carbons'])),
            'unguarded_six_carbon_fragments':sum(f['carbons']==6 and not(set(f['carbon_maps']) & net.guard_maps) for f in fs),
            'atomic_fragments':sum(f['atomic'] for f in fs),
            'formal_unpaired_total':sum(f['radicals'] for f in fs)}


def rank(net,state,path):
    f=state_features(net,state);ext=f['minimum_ring_exocyclic_heavy_bonds']
    energy=sum(max(0,e['energy']['dH_bond_kJ_mol']) for e in path)
    # Screening only: keeps structural diversity; no activation-barrier claim.
    ring=(-7-2*f['best_ring_pi']+3*ext+3*max(0,f['six_carbon_rings']-1)) if ext is not None else 0
    return (ring-8*f['unguarded_six_carbon_fragments']
            -2*min(f['max_conjugated_double_bonds'],3)-.5*f['HCl_count']
            +2*f['atomic_fragments']+.15*f['formal_unpaired_total']+.001*energy)


def select_beam(net,values,beam):
    # Round-robin in bins by generated HCl count, pi extent, cycle presence,
    # fragmentation and latest rule. These are observed features, never
    # required pathway intermediates; initial/frontier chemistry is unchanged.
    groups=defaultdict(list)
    for v in values:
        st,path,root=v;f=state_features(net,st);last=path[-1]
        key=(min(f['HCl_count'],7),min(f['max_conjugated_double_bonds'],4),
             min(f['six_carbon_rings'],3),f['best_ring_pi'],
             None if f['minimum_ring_exocyclic_heavy_bonds'] is None else min(f['minimum_ring_exocyclic_heavy_bonds'],6),
             bool(f['unguarded_six_carbon_fragments']),f['carbon_fragment_sizes'],
             root,last['family'],tuple(last.get('reaction_subtype',())))
        groups[key].append(v)
    for g in groups.values():g.sort(key=lambda v:(rank(net,v[0],v[1]),v[0]))
    # Ensure a fair share of different HCl inventories before selecting more
    # within one category; within each, preserve the family/type diversity.
    by_count=defaultdict(list)
    for key in sorted(groups,key=lambda k:(rank(net,groups[k][0][0],groups[k][0][1]),str(k))):
        by_count[key[0]].append(key)
    keys=[k for row in itertools.zip_longest(*by_count.values()) for k in row if k is not None]
    out=[];level=0
    while len(out)<beam:
        added=False
        for k in keys:
            if level<len(groups[k]):out.append(groups[k][level]);added=True
            if len(out)>=beam:break
        if not added:break
        level+=1
    return out


def inventory(net,state):
    return Counter((a.GetSymbol(),a.GetIsotope(),a.GetAtomMapNum())
                   for t in state for a in molecule(net.graph(t)).GetAtoms())


def chlorine_fates(net,state):
    out={'HCl':[],'Cl_radical':[],'organic_or_other':[]}
    for token in state:
        m=molecule(net.graph(token));f=molecular_features(net.graph(token))
        for a in m.GetAtoms():
            if a.GetSymbol()!='Cl':continue
            key='HCl' if f['hcl'] else 'Cl_radical' if m.GetNumAtoms()==1 else 'organic_or_other'
            out[key].append(a.GetAtomMapNum())
    return {k:sorted(v) for k,v in out.items()}


def run(args):
    model=build_model(args.repeats)
    net=ElementaryBondNetwork(args.local,atom_limit=args.atom_limit,guard_maps=model['guard_maps'])
    start=(net.initial(model['smiles']),);expected=inventory(net,start)
    sources=['pvc_models.py','search_pvc_benzene.py','reaction_rules_v3.py','ethylene_search.py',
             'aromatic_rules.py','ester_rules.py','elementary_event_network.py','explicit_bond_network.py',
             'bond_energy_model.py','thermal_pi_rules.py','halogen_rules.py',
             'quantum_elementary_rules.py','carbonyl_excited_rules.py','electronic_states.py',
             'photo_rules.py','ethylene_repair_v5.py','screen_thermo.py']
    hashes={f:hashlib.sha256((B/f).read_bytes()).hexdigest() for f in sources if (B/f).exists()}
    settings=vars(args).copy();front=[(start,[],None)];visited=set();history=[];found=[];expanded=0
    begun=time.monotonic();outpath=B/args.out
    def save(complete=False,reason=None):
        obj={'substrate':'PVC','target':'free neutral benzene C6H6','model':model,'start':start,
             'mandatory_intermediates':[],'seed_intermediates':[],'no_DFT':True,'light':False,
             'external_oxygen':False,'state_policy':STATE_POLICY,'event_policy':EVENT_POLICY,
             'energy_table':TABLE,'energy_model':DESCRIPTION,'source_sha256':hashes,'settings':settings,
             'history':history,'expanded':expanded,'paths':found,'electronic_states':net.descriptors,
             'deferred':net.deferred,'complete':complete,'stop_reason':reason,
             'limitations':['Finite protected head-to-tail PVC neighborhood, not an infinite-chain kinetics calculation.',
                'Frozen cap atoms and their attached H cannot react; a candidate touching the boundary requires expansion.',
                'No temperature, barrier, flux, yield, stereochemistry, material morphology, or experimental concentrations are modeled.',
                'Bond-energy differences are formal screening proxies, not barriers; aromatic and conjugation corrections are pending.',
                'Beam/local/depth and expansion budgets can miss reaction families; no pathway is required.',
                'Explicit hydrogens are map 0; source carbon and chlorine atoms retain unique maps.',
                'Closed HCl/H2 + closed molecules are skipped as co-reactants only when small_bath_policy=skip-closed-pairs.']}
        tmp=outpath.with_suffix('.tmp');tmp.write_text(json.dumps(obj,ensure_ascii=False,indent=2),encoding='utf-8');tmp.replace(outpath)
    reason='depth_limit'
    for level in range(args.depth):
        nxt={};stopped=False
        for st,path,root in front:
            if expanded>=args.budget:reason='expansion_budget';stopped=True;break
            expanded+=1;visited.add((st,root));unique=sorted(set(st))
            combinations=[(t,) for t in unique]+list(itertools.combinations_with_replacement(unique,2))
            for rs in combinations:
                if any(st.count(t)<rs.count(t) for t in rs):continue
                if len(rs)==2 and args.small_bath_policy=='skip-closed-pairs':
                    f=[molecular_features(net.graph(t)) for t in rs]
                    if any(x['hcl'] or x['h2'] for x in f) and not any(x['radicals'] for x in f):continue
                for e in net.candidates(rs):
                    assert e['photons']==0
                    ns=list(st)
                    for t in rs:ns.remove(t)
                    ns=tuple(sorted(ns+list(e['product_tokens'])))
                    nr=root if root is not None else e['family']
                    if (ns,nr) in visited:continue
                    if inventory(net,ns)!=expected:raise AssertionError('Atom identity/count changed')
                    p=path+[e]
                    benzene=[t for t in e['product_tokens'] if t.startswith('G|') and molecular_features(net.graph(t))['benzene']]
                    if benzene:
                        target=benzene[0]
                        endpoint=net.energy.reaction(tuple(net.graph(t) for t in start),tuple(net.graph(t) for t in ns),0,
                            [net.potential_model(t) for t in start],[net.potential_model(t) for t in ns])
                        dh=sum(x['energy']['dH_bond_kJ_mol'] for x in p)
                        assert abs(dh-endpoint['dH_bond_kJ_mol'])<1e-7
                        found.append({'steps':p,'photons':0,'benzene_token':target,
                            'benzene_C_maps':molecular_features(net.graph(target))['benzene_C_maps'],
                            'HCl_count':state_features(net,ns)['HCl_count'],'H2_count':state_features(net,ns)['H2_count'],
                            'chlorine_fates':chlorine_fates(net,ns),'final_tokens':ns,
                            'net_dH_bond_kJ_mol':dh,'endpoint_energy':endpoint,'root_family':nr})
                        if len(found)>=args.max_paths:reason='max_paths';stopped=True;break
                        continue
                    key=(ns,nr)
                    if key not in nxt or rank(net,ns,p)<rank(net,ns,nxt[key][1]):nxt[key]=(ns,p,nr)
                if stopped:break
            if stopped:break
        front=select_beam(net,list(nxt.values()),args.beam)
        history.append({'depth':level+1,'expanded':expanded,'candidate_states':len(nxt),'kept':len(front),
                        'benzene_paths':len(found),'elapsed_s':round(time.monotonic()-begun,2),
                        'frontier_feature_ranges':{
                            'HCl':sorted({state_features(net,x[0])['HCl_count'] for x in front}),
                            'pi_run':sorted({state_features(net,x[0])['max_conjugated_double_bonds'] for x in front}),
                            'six_ring':sorted({state_features(net,x[0])['six_carbon_rings'] for x in front}),
                            'unguarded_six_carbon_fragment':sorted({state_features(net,x[0])['unguarded_six_carbon_fragments'] for x in front}),
                            'carbon_fragment_sizes':sorted({state_features(net,x[0])['carbon_fragment_sizes'] for x in front})}})
        print('PVC',history[-1],flush=True);save(False,reason)
        if stopped:break
        if not front:reason='frontier_exhausted';break
    save(True,reason);print('DONE',len(found),'benzene paths',flush=True)
    return {'path':str(outpath),'paths':len(found),'expanded':expanded,'reason':reason}


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--repeats',type=int,default=6);ap.add_argument('--beam',type=int,default=24)
    ap.add_argument('--depth',type=int,default=16);ap.add_argument('--budget',type=int,default=220)
    ap.add_argument('--local',type=int,default=48);ap.add_argument('--atom-limit',type=int,default=80)
    ap.add_argument('--max-paths',type=int,default=30)
    ap.add_argument('--small-bath-policy',choices=['all','skip-closed-pairs'],default='skip-closed-pairs')
    ap.add_argument('--out',default='pvc_benzene_search.json');args=ap.parse_args()
    if min(args.beam,args.depth,args.budget,args.local,args.atom_limit,args.max_paths)<1:ap.error('Budgets must be positive')
    run(args)
