"""Unseeded PVC-to-benzene search with a mapped-HCl production budget.

The only input species is the protected, saturated PVC model. The goal is
free neutral benzene with three HCl molecules, with at most three HCl
molecules formed in total. Six-pi closure and other ring-formation families are
tracked for diversity and reporting, never required in the starting mixture.
"""
import argparse
import hashlib
import itertools
import json
import time
from collections import Counter,defaultdict
from pathlib import Path

from rdkit import Chem
from elementary_event_network import ElementaryBondNetwork,EVENT_POLICY
from pvc_models import build_model
from reaction_rules_v3 import molecule,STATE_POLICY
from bond_energy_model import TABLE,DESCRIPTION
from search_pvc_benzene import molecular_features,state_features,rank,inventory,chlorine_fates

B=Path(__file__).resolve().parent
SOURCES=('search_pvc_hcl_budget.py','search_pvc_benzene.py','pvc_models.py',
         'reaction_rules_v3.py','ethylene_search.py','aromatic_rules.py','ester_rules.py',
         'elementary_event_network.py','explicit_bond_network.py','bond_energy_model.py',
         'thermal_pi_rules.py','halogen_rules.py','quantum_elementary_rules.py',
         'carbonyl_excited_rules.py','electronic_states.py','photo_rules.py',
         'ethylene_repair_v5.py','screen_thermo.py')
SIX_PI='thermal 6pi electrocyclic closure'


def hcl_entities(net,tokens):
    """Count actual HCl by its uniquely mapped Cl, not by a filename or guess."""
    out=Counter()
    for token in tokens:
        graph=net.graph(token);feat=molecular_features(graph)
        if not feat['hcl']:continue
        mol=molecule(graph)
        chlorine=next(a for a in mol.GetAtoms() if a.GetSymbol()=='Cl')
        mapping=chlorine.GetAtomMapNum()
        if not mapping:raise ValueError('HCl chlorine requires a stable source atom map')
        out[mapping]+=1
    return out


def hcl_created(net,edge):
    """New HCl entries by Cl identity; repeated release of the same Cl counts again."""
    before=hcl_entities(net,edge['reactant_tokens'])
    after=hcl_entities(net,edge['product_tokens'])
    return sum((after-before).values())


def hcl_budget_ok(gross,net_count,required=3):
    return gross==required and net_count==required


def ring_count(net,tokens):
    """Cyclomatic graph number, independent of ring rendering or aromaticity."""
    count=0
    for token in tokens:
        m=molecule(net.graph(token))
        count+=m.GetNumBonds()-m.GetNumAtoms()+len(Chem.GetMolFrags(m))
    return count


def update_ring_history(net,history,edge):
    """Record a family only when its actual bond edits introduce a cycle."""
    if ring_count(net,edge['product_tokens'])>ring_count(net,edge['reactant_tokens']):
        return history+(edge['family'],)
    return history


def mechanism(history):
    if SIX_PI in history:return 'thermal_6pi'
    if 'radical recombination' in history:return 'radical_ring_closure'
    if history:return 'other_ring_formation'
    return 'no_recorded_ring_formation'


def history_key(state,root,gross,ring_history):
    """Same mixture after different productive ring histories is not merged."""
    return (state,root,gross,ring_history)


def select_frontier(net,values,beam):
    """Round-robin by observed mechanism history, then structural features."""
    groups=defaultdict(list)
    for v in values:
        state,path,root,gross,rings=v;features=state_features(net,state);last=path[-1]
        key=(mechanism(rings),gross,min(features['HCl_count'],3),
             min(features['max_conjugated_double_bonds'],4),
             min(features['six_carbon_rings'],3),features['best_ring_pi'],
             features['minimum_ring_exocyclic_heavy_bonds'],
             bool(features['unguarded_six_carbon_fragments']),features['carbon_fragment_sizes'],
             root,last['family'],tuple(last.get('reaction_subtype',())))
        groups[key].append(v)
    for values in groups.values():
        values.sort(key=lambda v:(rank(net,v[0],v[1]),v[0]))
    classes=defaultdict(list)
    for k in sorted(groups,key=lambda k:(rank(net,groups[k][0][0],groups[k][0][1]),str(k))):
        classes[k[0]].append(k)
    # Each observed class gets an opportunity before the next group from any
    # single class; mechanism categories arise from actual events only.
    keys=[k for row in itertools.zip_longest(*classes.values()) for k in row if k is not None]
    selected=[];level=0
    while len(selected)<beam:
        added=False
        for key in keys:
            if level<len(groups[key]):selected.append(groups[key][level]);added=True
            if len(selected)>=beam:break
        if not added:break
        level+=1
    return selected


def path_signature(path,benzene_maps,hcl_maps,ring_history):
    """Coalesce ordering permutations with identical family counts and sites."""
    families=Counter(edge['family'] for edge in path)
    return (tuple(benzene_maps),tuple(hcl_maps),tuple(sorted(families.items())),ring_history)


def run(args):
    model=build_model(args.repeats)
    net=ElementaryBondNetwork(args.local,atom_limit=args.atom_limit,guard_maps=model['guard_maps'])
    start=(net.initial(model['smiles']),);expected=inventory(net,start)
    hashes={f:hashlib.sha256((B/f).read_bytes()).hexdigest() for f in SOURCES}
    settings=vars(args).copy();front=[(start,[],None,0,())]
    visited=set();history=[];results=[];signatures=set();class_counts=Counter();expanded=0
    started=time.monotonic();outpath=B/args.out;reason='depth_limit'

    def save(complete=False):
        data={'substrate':'PVC','target':'free neutral aromatic benzene C6H6',
              'HCl_goal':{'net_molecules':args.hcl_budget,'gross_generation_limit':args.hcl_budget,
                          'counted_by':'actual HCl molecules keyed by unique mapped chlorine atom',
                          'gross_definition':'sum of net newly formed mapped HCl per event; regenerated HCl counts again'},
              'model':model,'start':start,'mandatory_intermediates':[],'seed_intermediates':[],
              'no_DFT':True,'light':False,'external_oxygen':False,'state_policy':STATE_POLICY,
              'event_policy':EVENT_POLICY,'energy_table':TABLE,'energy_model':DESCRIPTION,
              'source_sha256':hashes,'settings':settings,'history':history,'expanded':expanded,
              'paths':results,'classes':dict(class_counts),'electronic_states':net.descriptors,
              'deferred':net.deferred,'complete':complete,'stop_reason':reason,
              'limitations':['Finite protected head-to-tail PVC neighborhood, not an infinite-chain dynamics calculation.',
                 'No specific ring-closure family or named intermediate is required.',
                 'Three retained HCl is a user-imposed final inventory and gross production budget, not a mechanism assumption.',
                 'HCl count uses mapped Cl identity; H atoms have map 0 and equivalent H are not isotope-resolved.',
                 'When selected, the closed HCl/H2 bath policy omits pairs of closed-shell species.',
                 'Aromatic, conjugation, polymer conformation, barriers and temperatures are not predicted by nominal bond energies.',
                 'Beam, depth, local and expansion limits can miss viable mechanisms; absence is not exclusion.',
                 'Per-mechanism storage caps and identical-family/site ordering deduplication do not estimate frequencies.']}
        temp=outpath.with_suffix('.tmp');temp.write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf-8');temp.replace(outpath)

    for level in range(args.depth):
        nxt={};stopped=False;generated=0;budget_pruned=0
        for state,path,root,gross,rings in front:
            if expanded>=args.budget:reason='expansion_budget';stopped=True;break
            expanded+=1;visited.add(history_key(state,root,gross,rings));unique=sorted(set(state))
            combinations=[(t,) for t in unique]+list(itertools.combinations_with_replacement(unique,2))
            for reactants in combinations:
                if any(state.count(t)<reactants.count(t) for t in reactants):continue
                if len(reactants)==2 and args.small_bath_policy=='skip-closed-pairs':
                    features=[molecular_features(net.graph(t)) for t in reactants]
                    if any(x['hcl'] or x['h2'] for x in features) and not any(x['radicals'] for x in features):continue
                for raw in net.candidates(reactants):
                    assert raw.get('photons',0)==0
                    added=hcl_created(net,raw);next_gross=gross+added
                    if next_gross>args.hcl_budget:budget_pruned+=1;continue
                    after=list(state)
                    for t in reactants:after.remove(t)
                    after=tuple(sorted(after+list(raw['product_tokens'])))
                    if inventory(net,after)!=expected:raise AssertionError('Atom identity or count changed')
                    next_rings=update_ring_history(net,rings,raw)
                    next_root=root if root is not None else raw['family']
                    if history_key(after,next_root,next_gross,next_rings) in visited:continue
                    e={**raw,'HCl_created_this_event':added,'HCl_gross_produced':next_gross,
                       'HCl_current_count':sum(hcl_entities(net,after).values()),
                       'ring_formation_history':next_rings,'six_pi_used':SIX_PI in next_rings}
                    newpath=path+[e];generated+=1
                    benzene=[t for t in e['product_tokens'] if t.startswith('G|')
                             and molecular_features(net.graph(t))['benzene']]
                    if benzene and hcl_budget_ok(next_gross,e['HCl_current_count'],args.hcl_budget):
                        target=benzene[0];f=molecular_features(net.graph(target));hcl=hcl_entities(net,after)
                        key=path_signature(newpath,f['benzene_C_maps'],sorted(hcl.elements()),next_rings)
                        category=mechanism(next_rings)
                        if key not in signatures and class_counts[category]<args.class_cap:
                            endpoint=net.energy.reaction(tuple(net.graph(t) for t in start),tuple(net.graph(t) for t in after),0,
                                [net.potential_model(t) for t in start],[net.potential_model(t) for t in after])
                            dh=sum(x['energy']['dH_bond_kJ_mol'] for x in newpath)
                            assert abs(dh-endpoint['dH_bond_kJ_mol'])<1e-7
                            results.append({'steps':newpath,'photons':0,'benzene_token':target,
                                'benzene_C_maps':f['benzene_C_maps'],'HCl_count':e['HCl_current_count'],
                                'HCl_gross_produced':next_gross,'HCl_chlorine_maps':sorted(hcl.elements()),
                                'H2_count':state_features(net,after)['H2_count'],'chlorine_fates':chlorine_fates(net,after),
                                'ring_formation_history':next_rings,'six_pi_used':SIX_PI in next_rings,
                                'mechanism_category':category,'final_tokens':after,'root_family':next_root,
                                'net_dH_bond_kJ_mol':dh,'endpoint_energy':endpoint})
                            signatures.add(key);class_counts[category]+=1
                        continue
                    key=history_key(after,next_root,next_gross,next_rings)
                    record=(after,newpath,next_root,next_gross,next_rings)
                    if key not in nxt or rank(net,after,newpath)<rank(net,after,nxt[key][1]):nxt[key]=record
        front=select_frontier(net,list(nxt.values()),args.beam)
        history.append({'depth':level+1,'expanded':expanded,'generated':generated,'hcl_budget_pruned':budget_pruned,
            'candidate_states':len(nxt),'kept':len(front),'benzene_paths':len(results),'classes':dict(class_counts),
            'frontier_classes':dict(Counter(mechanism(v[4]) for v in front)),
            'frontier_hcl_gross':sorted({v[3] for v in front}),
            'frontier_hcl_net':sorted({state_features(net,v[0])['HCl_count'] for v in front}),
            'frontier_pi_run':sorted({state_features(net,v[0])['max_conjugated_double_bonds'] for v in front}),
            'frontier_six_rings':sorted({state_features(net,v[0])['six_carbon_rings'] for v in front}),
            'elapsed_s':round(time.monotonic()-started,2)})
        print('PVC_HCL',history[-1],flush=True);save(False)
        if stopped:break
        if not front:reason='frontier_exhausted';break
    save(True)
    print('DONE',len(results),'paths',dict(class_counts),'expanded',expanded,flush=True)
    return {'path':str(outpath),'paths':len(results),'classes':dict(class_counts),'expanded':expanded,'reason':reason}


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--repeats',type=int,default=6);ap.add_argument('--hcl-budget',type=int,default=3)
    ap.add_argument('--beam',type=int,default=32);ap.add_argument('--depth',type=int,default=10)
    ap.add_argument('--budget',type=int,default=320);ap.add_argument('--local',type=int,default=64)
    ap.add_argument('--atom-limit',type=int,default=80);ap.add_argument('--class-cap',type=int,default=30)
    ap.add_argument('--small-bath-policy',choices=['all','skip-closed-pairs'],default='skip-closed-pairs')
    ap.add_argument('--out',default='pvc6_hcl3_budget.json');args=ap.parse_args()
    if min(args.beam,args.depth,args.budget,args.local,args.atom_limit,args.class_cap)<1:ap.error('Search budgets must be positive')
    if args.hcl_budget<0:ap.error('HCl budget must be nonnegative')
    run(args)
