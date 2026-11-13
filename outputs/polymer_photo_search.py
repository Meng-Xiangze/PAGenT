"""Bounded rule search on PE/PP surrogate molecules; no literature/DFT."""
import json,itertools,argparse
from pathlib import Path
from collections import Counter
from rdkit import Chem
from ester_rules import EsterRules,mapped_species
from photo_rules import PhotoRules
from ethyl_acetate_co2 import ProvenanceThermo,unmap,co2_origins
from benzene_packet_search import LocalNetwork
from reaction_rules_v3 import molecule

BASE=Path(__file__).resolve().parent
def model(s):
    m=Chem.MolFromSmiles(s);roles={}
    for i,a in enumerate(m.GetAtoms(),1):
        a.SetAtomMapNum(i)
        if a.GetSymbol()=='C':
            degree=sum(n.GetSymbol()=='C' for n in a.GetNeighbors())
            roles[i]='terminal_or_pendant_methyl' if degree==1 else 'backbone_internal'
    return mapped_species(Chem.MolToSmiles(m)),roles
def inventory(state):
    atoms=Counter();maps=Counter()
    for s in state:
        for a in molecule(s).GetAtoms():
            atoms[a.GetSymbol()]+=1
            if a.GetAtomMapNum():maps[a.GetAtomMapNum()]+=1
    return atoms,maps
def main():
    ap=argparse.ArgumentParser();ap.add_argument('--beam',type=int,default=8);ap.add_argument('--depth',type=int,default=9);ap.add_argument('--pristine-only',action='store_true');ap.add_argument('--internal-carbon-goal',action='store_true');args=ap.parse_args()
    th=ProvenanceThermo();local=LocalNetwork(th,10,EsterRules,atom_limit=28);pcache={}
    cases=[('PE_pristine','CCCCC'),('PE_OOH','CCC(OO)CC'),('PE_carbonyl','CCC(=O)CC'),
           ('PP_pristine','CCC(C)CC'),('PP_OOH','CCC(C)(OO)CC'),('PP_carbonyl_fragment','CCC(=O)C')]
    if args.pristine_only:cases=[c for c in cases if c[0].endswith('_pristine')]
    def photo(s):
        if s not in pcache:
            r=PhotoRules(s);inf=r.info(r.initial)
            pcache[s]=[{'reactants':(s,),'products':tuple(sorted(n['key'].split('.'))),
                         'family':e['family'],'photons':1,'edits':e['edits'],
                         'spectral_evidence':'not consulted; pending'} for _,n,e in r.light_channels(r.initial,inf)]
        return pcache[s]
    def rank(st):
        best=20
        for s in st:
            m=molecule(s)
            for a in m.GetAtoms():
                if a.GetSymbol()!='C':continue
                if args.internal_carbon_goal and roles.get(a.GetAtomMapNum())!='backbone_internal':continue
                ns=a.GetNeighbors();o=sum(n.GetSymbol()=='O' for n in ns)
                c=sum(n.GetSymbol()=='C' for n in ns)
                best=min(best,3*max(0,2-o)+2*c)
        return best+sum(4 for s in st if molecule(s).GetNumAtoms()==1)
    results=[]
    for name,s in cases:
        fuel,roles=model(s);start=tuple(sorted([fuel,mapped_species('O=O'),mapped_species('O=O')]))
        expected=inventory(start);front=[(start,[],0)];seen={(start,0)};found=[];expanded=0
        for depth in range(args.depth):
            nxt=[]
            for state,path,photons in front:
                expanded+=1
                unique=sorted(set(state));combos=[(x,) for x in unique]+list(itertools.combinations_with_replacement(unique,2))
                for rs in combos:
                    if any(state.count(x)<rs.count(x) for x in rs):continue
                    for edge in local.candidates(rs)+ (photo(rs[0]) if len(rs)==1 and photons<2 else []):
                        ph=photons+edge.get('photons',0)
                        ns=list(state)
                        for x in rs:ns.remove(x)
                        ns=tuple(sorted(ns+list(edge['products'])))
                        if (ns,ph) in seen:continue
                        seen.add((ns,ph));assert inventory(ns)==expected
                        # Exclude free atomic fragments from typical paths,
                        # retain thermal radical pairs as explicitly uncertain.
                        if any(molecule(x).GetNumAtoms()==1 for x in ns):continue
                        e={**edge,'photons':edge.get('photons',0)};p=path+[e]
                        if co2_origins(ns):
                            if not args.internal_carbon_goal or any(roles.get(o['C_map'])=='backbone_internal' for o in co2_origins(ns)):
                                found.append({'steps':p,'photons':ph,'CO2_origins':co2_origins(ns),'final_state':ns})
                        else:nxt.append((ns,p,ph))
            # Keep each photon stratum; no energy-based ban on uncertain initiation.
            front=[]
            for ph in (0,1,2):
                group=[v for v in nxt if v[2]==ph]
                front+=sorted(group,key=lambda v:(rank(v[0]),len(v[1]),v[0]))[:args.beam]
            if not front:break
        selected=[];classes=set()
        for p in sorted(found,key=lambda p:(len(p['steps']),p['photons'])):
            sig=(p['photons'],tuple(o['C_map'] for o in p['CO2_origins']),any(any(unmap(s)=='[C-]#[O+]' for s in e['products']) for e in p['steps']))
            if sig not in classes:classes.add(sig);selected.append(p)
        results.append({'case':name,'model':s,'start':start,'carbon_roles':roles,'expanded':expanded,'found_count':len(found),'typical_paths':selected[:12],
                        'initial_photo_channels':len(photo(fuel))})
        print(name,'expanded',expanded,'found',len(found),'typical',len(selected[:12]),flush=True)
        (BASE/('polymer_internal_paths.json' if args.internal_carbon_goal else 'polymer_pristine_paths.json' if args.pristine_only else 'polymer_photo_paths.json')).write_text(json.dumps({'no_DFT':True,'literature_consulted':False,'beam':args.beam,'depth':args.depth,
          'scope':'finite molecular surrogates, 2 O2 each; defect models are separate initial conditions, not free products from pristine polymer',
          'count':'observed productive photo events on selected path, not proven global minimum',
          'limitations':['No solid-state cage, diffusion, chain-length or crystallinity model','No wavelengths or quantum yields assigned','PP carbonyl model is a chain-scission fragment, not an intact tertiary backbone carbonyl'],
          'cases':results},ensure_ascii=False,indent=2),encoding='utf-8')
if __name__=='__main__':main()
