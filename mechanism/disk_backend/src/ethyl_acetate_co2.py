"""Partial-oxidation / first CO2 exploration with exact atom provenance.
Initial C maps: 1 acyl methyl, 2 carbonyl, 3 O-CH2, 4 terminal ethyl.
O maps: 5 original carbonyl O, 6 original ester alkoxy O; O2 has map 0.
OH-seeded comparison uses O map 7 and is NOT claimed to self-initiate.
"""
import argparse,heapq,json,math
from collections import Counter
from functools import lru_cache
from pathlib import Path
from rdkit import Chem
from .ester_rules import EsterRules,mapped_species
from .aromatic_rules import canonical_species
from .benzene_packet_search import AromaticThermo,LocalNetwork
from .reaction_rules_v3 import molecule

BASE=Path(__file__).resolve().parent
@lru_cache(maxsize=128)
def unmap(s):
    m=molecule(s)
    for a in m.GetAtoms():a.SetAtomMapNum(0)
    return canonical_species(Chem.MolToSmiles(m))

class ProvenanceThermo(AromaticThermo):
    def species(self,s):
        e=super().species(unmap(s))
        return {**e,'unmapped_species':unmap(s)}

def co2_origins(state):
    found=[]
    for s in state:
        if unmap(s)!=canonical_species('O=C=O'):continue
        m=molecule(s)
        found.append({'species':s,'C_map':next(a.GetAtomMapNum() for a in m.GetAtoms() if a.GetSymbol()=='C'),
                      'O_maps':sorted(a.GetAtomMapNum() for a in m.GetAtoms() if a.GetSymbol()=='O')})
    return found

def main():
    p=argparse.ArgumentParser();p.add_argument('--seed-oh',action='store_true')
    p.add_argument('--target-carbon',type=int,default=0);p.add_argument('--expand',type=int,default=450)
    p.add_argument('--out',default='ethyl_acetate_co2.json');args=p.parse_args()
    th=ProvenanceThermo();local=LocalNetwork(th,22,rule_class=EsterRules)
    fuel=mapped_species('[CH3:1][C:2](=[O:5])[O:6][CH2:3][CH3:4]')
    o2=mapped_species('O=O');co=canonical_species('[C-]#[O+]')
    o2_count=lambda state:sum(unmap(s)==o2 for s in state)
    start=tuple(sorted([fuel,o2,o2]+([mapped_species('[OH:7]')] if args.seed_oh else [])))
    expected=Counter();initial_maps=Counter()
    for s in start:
        expected.update(local.props(s)['atoms'])
        initial_maps.update(a.GetAtomMapNum() for a in molecule(s).GetAtoms() if a.GetAtomMapNum())
    cache={}
    def score(state):
        if state in cache:return cache[state]
        best=99;atomic=multi=strain=unknown=0
        for s in state:
            m=molecule(s);pr=local.props(s)
            atomic+=pr['n']==1;multi+=pr['multi'];strain+=pr['strained_linear_centers']
            unknown+=th.species(s)['source'].startswith(('rough','unknown'))
            for a in m.GetAtoms():
                if a.GetSymbol()!='C':continue
                if args.target_carbon and a.GetAtomMapNum()!=args.target_carbon:continue
                neighbors=a.GetNeighbors()
                oxygen=[n for n in neighbors if n.GetSymbol()=='O']
                other=sum(n.GetSymbol()!='O' for n in neighbors)
                pi=sum(max(0,2-m.GetBondBetweenAtoms(a.GetIdx(),n.GetIdx()).GetBondTypeAsDouble()) for n in oxygen)
                best=min(best,2*other+3*max(0,2-len(oxygen))+pi)
        val=2*best+3*atomic+2*multi+5*strain+.5*unknown
        cache[state]=val;return val
    # Root stratum is initial reaction family/site, not a required intermediate.
    root=('start',);node=(start,root,False);costs={node:0.};depths={node:0};prev={};expanded=set();queues={root:[]};serial=0
    branch_expansions=Counter()
    heapq.heappush(queues[root],(score(start),serial,node));found={};shortest={};thermal={};history=[]
    while any(queues.values()) and len(expanded)<args.expand:
        active=[r for r,q in queues.items() if q]
        selected_root=min(active,key=lambda r:(branch_expansions[r],queues[r][0][0],str(r)))
        _,_,node=heapq.heappop(queues[selected_root])
        if node in expanded:continue
        state,root,co_history=node
        origins=co2_origins(state)
        relevant=[o for o in origins if not args.target_carbon or o['C_map']==args.target_carbon]
        oxygen_consumed=o2_count(state)<2
        if relevant and (args.seed_oh or oxygen_consumed):
            sig=(root,tuple((o['C_map'],tuple(o['O_maps'])) for o in relevant),co_history)
            if sig not in found or costs[node]<costs[found[sig]]:found[sig]=node
            if sig not in shortest or depths[node]<depths[shortest[sig]]:shortest[sig]=node
            # Any-CO2 runs stop at the FIRST molecule, not complete oxidation.
            continue
        if relevant and not args.target_carbon:
            # CO2 already exists while O2 is still a spectator. Record it as
            # thermal/reference chemistry; do not consume O2 afterwards and
            # mislabel the earlier CO2 event as oxidative formation.
            sig=(root,tuple((o['C_map'],tuple(o['O_maps'])) for o in relevant),co_history)
            if sig not in thermal or costs[node]<costs[thermal[sig]]:thermal[sig]=node
            continue
        if depths[node]>=14:continue
        expanded.add(node);branch_expansions[root]+=1;counts=Counter(state);species=sorted(counts)
        sets=[(s,) for s in species]+[(a,b) for i,a in enumerate(species) for b in species[i:] if a!=b or counts[a]>1]
        for reactants in sets:
            for e in local.candidates(reactants):
                rroot=root
                if node[1]==('start',):
                    sites=tuple(sorted({e['source_atom_maps'][x['donor_atom']] for x in e['H_transfers']
                                        if e['source_atom_maps'] and e['source_atom_maps'][x['donor_atom']]}))
                    rroot=(e['family'],sites)
                nxt=counts.copy();nxt.subtract(reactants);assert min(nxt.values())>=0;nxt.update(e['products'])
                packet=tuple(sorted(nxt.elements()));nnode=(packet,rroot,co_history or any(unmap(s)==co for s in e['products']))
                inventory=Counter();maps=Counter()
                for s,n in nxt.items():
                    if not n:continue
                    for el,k in local.props(s)['atoms'].items():inventory[el]+=n*k
                    for a in molecule(s).GetAtoms():
                        if a.GetAtomMapNum():maps[a.GetAtomMapNum()]+=n
                assert inventory==expected and maps==initial_maps
                h=e['dH'];quality=sum(th.species(s)['source'].startswith(('rough','unknown')) for s in e['products'])
                pair=sum(local.props(s)['unresolved_radical_pairs'] for s in e['products'])
                atom=sum(local.props(s)['n']==1 for s in e['products'])
                increment=1+.025*max(0,h)+.5*quality+2*pair+e['migration_risk']+8*atom
                nc=costs[node]+increment
                if nc<costs.get(nnode,math.inf):
                    costs[nnode]=nc;depths[nnode]=depths[node]+1;prev[nnode]=(node,e['id'])
                    serial+=1;heapq.heappush(queues.setdefault(rroot,[]),(nc+score(packet),serial,nnode))
        if len(expanded)%50==0:
            row={'expanded':len(expanded),'states':len(costs),'CO2_classes':len(found),'local_sets':len(local.cache)}
            history.append(row);print(row,flush=True)
    results=[]
    selections=[];emitted=set()
    for source,selection in ((found,'lowest score observed'),(shortest,'fewest steps observed'),(thermal,'zero net O2 consumption reference')):
        for sig,finish in sorted(source.items(),key=lambda item:costs[item[1]]):
            if finish not in emitted:selections.append((sig,finish,selection));emitted.add(finish)
    for sig,finish,selection in selections:
        steps=[];cursor=finish
        while cursor in prev:
            parent,rid=prev[cursor];e=local.records[rid]
            steps.append({'before':parent[0],'after':cursor[0],**e});cursor=parent
        steps.reverse();final=finish[0];delta=Counter(final);delta.subtract(start)
        energy=sum(th.species(s)['H']*n for s,n in delta.items() if n)
        assert abs(energy-sum(s['dH'] for s in steps))<1e-7
        results.append({'root_stratum':sig[0],'selection':selection,'contains_CO_history':sig[2],'score':costs[finish],'steps':steps,
                        'CO2_origins':co2_origins(final),'final_state':final,
                        'net_flow':{s:n for s,n in delta.items() if n},'net_dH_298':energy,
                        'O2_net_consumed':2-o2_count(final)})
    result={'substrate':'ethyl acetate','seed_OH':args.seed_oh,'target_carbon_map':args.target_carbon,
            'start':start,'initial_maps':dict(initial_maps),'atom_inventory':dict(expected),
            'carbon_roles':{'1':'acyl methyl','2':'ester carbonyl','3':'ethoxy alpha CH2','4':'terminal ethyl CH3'},
            'oxygen_roles':{'5':'original carbonyl oxygen','6':'original alkoxy ester oxygen','0':'O2-derived','7':'OH seed'},
            'goal':'first CO2' if not args.target_carbon else 'CO2 from requested mapped carbon; other CO2 may form earlier',
            'oxygen_requirement':'net O2 consumed' if not args.seed_oh else 'O2 present; OH externally supplied',
            'expanded':len(expanded),'states':len(costs),'history':history,'paths':results,
            'deferred':local.deferred,'thermo':{s:th.species(s) for s in local.props_cache},
            'limits':{'local_C':6,'local_O':6,'local_atoms':22,'depth':14,'expanded_budget':args.expand},
            'limitations':['No DFT, activation barriers, temperature-dependent rates or yields',
                           'Three H-abstraction positions not kinetically ranked by crude heats',
                           'Partial products may still contain radicals; no claim of quenched final mixtures',
                           'No catalyst, NOx, surface or liquid-phase chemistry',
                           'OH-seeded run does not establish self-initiation by molecular O2']}
    (BASE/args.out).write_text(json.dumps(result,indent=2),encoding='utf-8')
    print('FOUND',len(results),'classes',len(expanded),'expanded',flush=True)
    for i,pth in enumerate(results[:12]):
        print(i+1,pth['root_stratum'],len(pth['steps']),pth['CO2_origins'],round(pth['net_dH_298'],1),flush=True)
    print('PASS exact element and initial-atom-map conservation; path heat sums',flush=True)

if __name__=='__main__':main()
