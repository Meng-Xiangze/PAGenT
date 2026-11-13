"""PE/PP: nominal bond energies and explicit carbonyl diradical nodes."""
import argparse,json,itertools
from pathlib import Path
from collections import defaultdict,Counter
from functools import lru_cache
from polymer_photo_search import model,inventory
from explicit_bond_network import ExplicitBondNetwork
from bond_energy_model import TABLE,DESCRIPTION
from ester_rules import mapped_species
from reaction_rules_v3 import molecule
from ethyl_acetate_co2 import co2_origins

B=Path(__file__).resolve().parent
def main():
    ap=argparse.ArgumentParser();ap.add_argument('--model',default='CCC(C)CC');ap.add_argument('--target',type=int,default=3)
    ap.add_argument('--beam',type=int,default=24,help='per photon stratum');ap.add_argument('--depth',type=int,default=15)
    ap.add_argument('--budget',type=int,default=900);ap.add_argument('--local',type=int,default=64);ap.add_argument('--out',default='pp_explicit_bond.json');a=ap.parse_args()
    net=ExplicitBondNetwork(a.local);fuel,roles=model(a.model);o2=mapped_species('O=O')
    start=tuple(sorted(net.ordinary(s) for s in (fuel,o2,o2)));expected=inventory(tuple(net.graph(t) for t in start))
    @lru_cache(None)
    def prop(token):
        m=molecule(net.graph(token));rad=sum(x.GetNumRadicalElectrons() for x in m.GetAtoms());feature=None
        for x in m.GetAtoms():
            if x.GetAtomMapNum()!=a.target:continue
            ns=x.GetNeighbors();feature=(sum(n.GetSymbol()=='C' for n in ns),sum(n.GetSymbol()=='O' for n in ns),
                     sum(m.GetBondBetweenAtoms(x.GetIdx(),n.GetIdx()).GetBondTypeAsDouble() for n in ns if n.GetSymbol()=='O'),x.GetNumRadicalElectrons())
        return m.GetNumAtoms()==1,rad,feature
    def feat(st):return next(prop(t)[2] for t in st if prop(t)[2] is not None)
    def rank(st):
        c,o,pi,r=feat(st)
        return 1.5*c+max(0,2-o)+.3*max(0,4-pi)+.15*sum(prop(s)[1] for s in st)+3*sum(prop(s)[0] for s in st)
    def root_sig(e):
        sites={e['source_atom_maps'][i] for ed in e['edits'] for i in ed['atoms'] if e['source_atom_maps'][i]}
        return e['family'],tuple(sorted(sites))
    front=[(start,[],0,('start',()))];visited=set();goals=[];history=[];expanded=0
    for depth in range(a.depth):
        nxt={};stopped=False
        for st,path,ph,root in front:
            if expanded>=a.budget:stopped=True;break
            expanded+=1;visited.add((st,ph,root))
            unique=sorted(set(st));combos=[(t,) for t in unique]+list(itertools.combinations_with_replacement(unique,2))
            for rs in combos:
                if any(st.count(t)<rs.count(t) for t in rs):continue
                edges=net.candidates(rs)+(net.excitation(rs[0]) if len(rs)==1 and ph<3 else [])
                for edge in edges:
                    nph=ph+edge['photons'];ns=list(st)
                    for t in rs:ns.remove(t)
                    ns=tuple(sorted(ns+list(edge['product_tokens'])));nr=root if path else root_sig(edge)
                    if (ns,nph,nr) in visited:continue
                    gs=tuple(net.graph(t) for t in ns);assert inventory(gs)==expected
                    p=path+[edge];origins=co2_origins(gs)
                    # An excited graph matching CO2 is not a ground-product goal.
                    ordinary_origins=co2_origins(tuple(net.graph(t) for t in ns if t.startswith('G|')))
                    if any(o['C_map']==a.target for o in ordinary_origins):
                        dh=sum(e['energy']['dH_bond_kJ_mol'] for e in p)
                        direct=net.energy.reaction(tuple(net.graph(t) for t in start),gs,0,
                            [net.potential_model(t) for t in start],[net.potential_model(t) for t in ns])['dH_bond_kJ_mol'];assert abs(dh-direct)<1e-7
                        goals.append({'steps':p,'photons':nph,'CO2_origins':ordinary_origins,'root':nr,
                                      'final_tokens':ns,'net_dH_bond_kJ_mol':dh});continue
                    key=(ns,nph,nr)
                    cost=sum(max(0,e['energy']['dH_bond_kJ_mol']) for e in p)
                    if key not in nxt or cost<sum(max(0,e['energy']['dH_bond_kJ_mol']) for e in nxt[key][1]):nxt[key]=(ns,p,nph,nr)
        groups=defaultdict(list)
        for v in nxt.values():
            st,p,ph,root=v
            groups[(ph,root,feat(st),any(t.startswith('E|') for t in st),p[-1]['family'])].append(v)
        for g in groups.values():g.sort(key=lambda v:(rank(v[0]),sum(max(0,e['energy']['dH_bond_kJ_mol']) for e in v[1]),v[0]))
        front=[]
        for ph in (0,1,2,3):
            keys=sorted((k for k in groups if k[0]==ph),key=lambda k:(rank(groups[k][0][0]),sum(max(0,e['energy']['dH_bond_kJ_mol']) for e in groups[k][0][1]),str(k)))
            level=0;selected=[]
            while len(selected)<a.beam:
                added=False
                for k in keys:
                    if level<len(groups[k]):selected.append(groups[k][level]);added=True
                    if len(selected)>=a.beam:break
                if not added:break
                level+=1
            front+=selected
        row={'depth':depth+1,'expanded':expanded,'candidate_states':len(nxt),'kept':len(front),'goals':len(goals),'generated_local':net.generated}
        history.append(row);print(row,flush=True)
        result={'args':vars(a),'start':start,'carbon_roles':roles,'mandatory_intermediates':[],'seed_intermediates':[],
                'no_DFT':True,'energy_table':TABLE,'energy_model':DESCRIPTION,'history':history,'expanded':expanded,
                'all_goal_paths':goals,'electronic_states':net.descriptors,
                'scope':'Finite molecular models + 2 O2; explicit excited nodes carry kind/spin identity. No macro photo product shortcuts.',
                'screening':'Bond-energy estimates rank candidates only; no energetic impossibility cutoff. Beam/local/depth budgets remain.',
                'limitations':['No solid-state diffusion/cage dynamics','Unresolved spin crossings and excited-state energies beyond bond proxy',
                               'Product ordinary-state assignment is a coarse graph-model assumption, not proven surface access',
                               'Only supported carbonyl/peroxide absorbers; no spectrum or quantum yields supplied',
                               'No proven minimum photon count or completeness']}
        (B/a.out).write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
        if stopped or not front:break
    print('DONE',len(goals),'paths',flush=True)
if __name__=='__main__':main()
