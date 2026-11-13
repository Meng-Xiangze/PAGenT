"""Stratified endpoint search, no required intermediates, no quantum jobs."""
import argparse,json,itertools,time
from collections import Counter,defaultdict
from pathlib import Path
from functools import lru_cache
from polymer_photo_search import model,inventory
from ethyl_acetate_co2 import ProvenanceThermo,co2_origins,unmap
from ester_rules import EsterRules,mapped_species
from photo_rules import PhotoRules
from benzene_packet_search import LocalNetwork
from reaction_rules_v3 import molecule

B=Path(__file__).resolve().parent
def main():
    ap=argparse.ArgumentParser();ap.add_argument('--beam',type=int,default=72);ap.add_argument('--depth',type=int,default=14);ap.add_argument('--budget',type=int,default=1000);ap.add_argument('--local',type=int,default=80);ap.add_argument('--target',type=int,default=3);ap.add_argument('--model',default='CCC(C)CC');ap.add_argument('--out',default='pp_diverse_paths.json');args=ap.parse_args()
    fuel,roles=model(args.model);target=args.target
    assert roles[target]=='backbone_internal'
    start=tuple(sorted([fuel,mapped_species('O=O'),mapped_species('O=O')]))
    expected=inventory(start);th=ProvenanceThermo();local=LocalNetwork(th,args.local,EsterRules,atom_limit=28)
    @lru_cache(None)
    def properties(s):
        m=molecule(s);atomic=m.GetNumAtoms()==1;rad=sum(a.GetNumRadicalElectrons() for a in m.GetAtoms());feature=None
        for a in m.GetAtoms():
            if a.GetAtomMapNum()==target:
                ns=a.GetNeighbors();feature=(sum(n.GetSymbol()=='C' for n in ns),sum(n.GetSymbol()=='O' for n in ns),
                    sum(m.GetBondBetweenAtoms(a.GetIdx(),n.GetIdx()).GetBondTypeAsDouble() for n in ns if n.GetSymbol()=='O'),a.GetNumRadicalElectrons())
        return atomic,rad,feature
    @lru_cache(None)
    def photo(s):
        r=PhotoRules(s);inf=r.info(r.initial)
        return [{'reactants':(s,),'products':tuple(sorted(n['key'].split('.'))),'family':e['family'],
                  'photons':1,'edits':e['edits']} for _,n,e in r.light_channels(r.initial,inf)]
    def features(st):return next(properties(s)[2] for s in st if properties(s)[2] is not None)
    def rank(st):
        c,o,pi,r=features(st)
        return 1.5*c+max(0,2-o)+.3*max(0,4-pi)+.2*sum(properties(s)[1] for s in st)
    def root_sig(e):
        changed={a for ed in e['edits'] for a in ed['atoms']}
        r=EsterRules('.'.join(e['reactants']))
        sites=tuple(sorted(r.atom_maps[i] for i in changed if r.elements[i]=='C'))
        return (e['family'],sites)
    def mechanism(path):
        # Reporting/deduplication observes chemistry; never gates a required species.
        return tuple(e['family'] for e in path)
    front=[(start,[],0,('start',()))];visited=set();found=[];stats=[];expanded=0;born=0;stopped=False
    for depth in range(args.depth):
        nxt={};candidates=0
        for state,path,ph,root in front:
            if expanded>=args.budget:stopped=True;break
            expanded+=1;visited.add((state,ph,root))
            unique=sorted(set(state));combos=[(s,) for s in unique]+list(itertools.combinations_with_replacement(unique,2))
            for rs in combos:
                if any(state.count(s)<rs.count(s) for s in rs):continue
                edges=local.candidates(rs)+(photo(rs[0]) if len(rs)==1 and ph<3 else [])
                for edge in edges:
                    np=ph+edge.get('photons',0);ns=list(state)
                    for s in rs:ns.remove(s)
                    ns=tuple(sorted(ns+list(edge['products'])))
                    if any(properties(s)[0] for s in ns):continue
                    nr=root if path else root_sig(edge)
                    if (ns,np,nr) in visited:continue
                    assert inventory(ns)==expected
                    e={**edge,'photons':edge.get('photons',0)};p=path+[e];origins=co2_origins(ns)
                    if any(o['C_map']==target for o in origins):
                        found.append({'steps':p,'photons':np,'CO2_origins':origins,'final_state':ns,'root':nr});continue
                    # Non-target CO2 is allowed to remain a spectator, not a terminal rejection.
                    key=(ns,np,nr)
                    if key not in nxt:nxt[key]=(ns,p,np,nr)
                    candidates+=1
        # Round-robin structural niches. No single scalar winner takes all.
        groups=defaultdict(list)
        for v in nxt.values():
            st,p,ph,root=v
            groups[(ph,root,features(st),p[-1]['family'],str(p[-1].get('carbonyl_addition',{})))].append(v)
        for g in groups.values():g.sort(key=lambda v:(rank(v[0]),sum(max(0,e.get('dH',0) or 0) for e in v[1]),v[0]))
        keys=sorted(groups,key=lambda k:(len(groups[k][0][1]),rank(groups[k][0][0]),str(k)))
        front=[];roundno=0
        while len(front)<args.beam:
            added=False
            for k in keys:
                if roundno<len(groups[k]):front.append(groups[k][roundno]);added=True
                if len(front)>=args.beam:break
            if not added:break
            roundno+=1
        # States discarded by a beam are NOT marked permanently visited.
        row={'depth':depth+1,'expanded':expanded,'candidates':len(nxt),'niches':len(groups),'kept':len(front),'goals':len(found),'local_generated':local.generated}
        stats.append(row);print(row,flush=True)
        selected=[];seen=set()
        for p in sorted(found,key=lambda p:(len(p['steps']),p['photons'])):
            sig=(p['photons'],mechanism(p['steps']))
            if sig not in seen:seen.add(sig);selected.append(p)
        result={'no_DFT':True,'initial_intermediates':[],'mandatory_intermediates':[],
                'literature_used_for_search_weights':False,'args':vars(args),'start':start,'carbon_roles':roles,
                'target_carbon':target,'history':stats,'expanded':expanded,'goal_records':len(found),
                'typical_paths':selected[:40],'all_goal_paths':found,'local_deferred':local.deferred,
                'limitations':['Bounded search; no completeness or minimum-photon proof','No solid-state kinetics or spectral data','Atom inventory conserved; radicals and spin channels remain uncertain']}
        (B/args.out).write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
        if stopped or not front:break
    print('DONE',len(found),'goals',len(selected),'mechanism classes',flush=True)
if __name__=='__main__':main()
