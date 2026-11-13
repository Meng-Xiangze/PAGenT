"""PBAT finite A/B/T neighborhoods, explicit photo states, no pathway seeds."""
import argparse,json,itertools,time,hashlib
from pathlib import Path
from collections import Counter,defaultdict
from functools import lru_cache
from rdkit import Chem
from pbat_models import build_model
from elementary_event_network import ElementaryBondNetwork,EVENT_POLICY,is_oxygen
from ester_rules import mapped_species
from polymer_photo_search import inventory
from reaction_rules_v3 import molecule,STATE_POLICY
from bond_energy_model import TABLE,DESCRIPTION

B=Path(__file__).resolve().parent
GROUPS={'carbonyl':['inner_A_carbonyl','inner_T_carbonyl'],'BDO':['BDO_alpha_O','BDO_inner_CH2'],
        'adipate':['adipate_alpha_CH2','adipate_inner_CH2'],'aryl':['aryl_ipso','aryl_CH']}

def interleave(sequences):
    return [item for row in itertools.zip_longest(*sequences) for item in row if item is not None]

def physical_subtype(edge):
    if 'reaction_subtype' in edge:return tuple(edge['reaction_subtype'])
    atoms=list(molecule('.'.join(edge['reactants'])).GetAtoms())
    return tuple(sorted(f"{'-'.join(sorted(atoms[i].GetSymbol() for i in ed['atoms']))}:"
                        f"{ed['before']}>{ed['after']}" for ed in edge.get('physical_edits',edge['edits'])))

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--case',default='AT');ap.add_argument('--goals',default='carbonyl,BDO,adipate,aryl')
    ap.add_argument('--beam',type=int,default=4);ap.add_argument('--depth',type=int,default=11);ap.add_argument('--budget',type=int,default=90)
    ap.add_argument('--local',type=int,default=32);ap.add_argument('--out',default=None)
    ap.add_argument('--max-photons',type=int,default=2,help='Maximum absorption events per path')
    ap.add_argument('--oxygen-molecules',type=int,default=2,help='Initial ground-state O2 inventory; 0 permits oxygen-free searches')
    ap.add_argument('--root-balanced',action='store_true',help='Balance first and latest reaction families and physical subtypes within each photon stratum');a=ap.parse_args()
    if a.max_photons<0:ap.error('--max-photons must be nonnegative')
    if a.oxygen_molecules<0:ap.error('--oxygen-molecules must be nonnegative')
    model=build_model(a.case);net=ElementaryBondNetwork(a.local,atom_limit=80,guard_maps=model['guard_maps'])
    start=tuple(sorted(net.initial(s) for s in [model['smiles']]+[mapped_species('O=O')]*a.oxygen_molecules))
    source_files=['search_pbat.py','elementary_event_network.py','explicit_bond_network.py','quantum_elementary_rules.py','carbonyl_excited_rules.py','ester_rules.py','electronic_states.py','photo_rules.py','bond_energy_model.py','reaction_rules_v3.py']
    source_hashes={f:hashlib.sha256((B/f).read_bytes()).hexdigest() for f in source_files}
    expected=inventory(tuple(net.graph(t) for t in start));roles={int(k):v for k,v in model['roles'].items()}
    @lru_cache(None)
    def prop(token):
        m=molecule(net.graph(token));features={}
        for x in m.GetAtoms():
            if x.GetSymbol()!='C':continue
            ns=x.GetNeighbors();features[x.GetAtomMapNum()]=(sum(n.GetSymbol()=='C' for n in ns),sum(n.GetSymbol()=='O' for n in ns),
                sum(m.GetBondBetweenAtoms(x.GetIdx(),n.GetIdx()).GetBondTypeAsDouble() for n in ns if n.GetSymbol()=='O'),x.GetNumRadicalElectrons())
        co2=None
        if token.startswith('G|') and m.GetNumAtoms()==3 and sum(x.GetSymbol()=='C' for x in m.GetAtoms())==1 and sum(x.GetSymbol()=='O' for x in m.GetAtoms())==2:
            c=next(x for x in m.GetAtoms() if x.GetSymbol()=='C')
            if all(b.GetBondTypeAsDouble()==2 for b in c.GetBonds()) and c.GetDegree()==2 and not any(x.GetNumRadicalElectrons() for x in m.GetAtoms()):co2=c.GetAtomMapNum()
        return features,m.GetNumAtoms()==1,sum(x.GetNumRadicalElectrons() for x in m.GetAtoms()),co2,sum(x.GetNumRadicalElectrons()>=2 for x in m.GetAtoms())
    def root_sig(edge):
        sites={edge['source_atom_maps'][i] for e in edge.get('physical_edits',edge['edits']) for i in e['atoms'] if edge['source_atom_maps'][i] in roles}
        sites.update(edge['source_atom_maps'][i] for i in edge.get('event_center_atom_indices',[]) if edge['source_atom_maps'][i] in roles)
        return edge['family'],tuple(sorted(sites))
    def cost(path):
        uncertain=sum(bool(e['energy'].get('aromatic_or_conjugated_edit')) for e in path if not e['photons'])
        known=sum(max(0,e['energy']['dH_bond_kJ_mol']) for e in path if not e['energy'].get('aromatic_or_conjugated_edit') and not e['photons'])
        return uncertain,known  # Missing aromatic correction is a separate rank category, never zero physical energy.
    results=[];total_started=time.time()
    def save():
        out={'substrate':'PBAT','model':model,'start':start,'mandatory_intermediates':[],'seed_intermediates':[],
             'state_policy':STATE_POLICY,'event_policy':EVENT_POLICY,'source_sha256':source_hashes,
             'no_DFT':True,'new_literature_lookup':True,'copolymer_ratio':None,'settings':vars(a),
             'energy_table':TABLE,'energy_model':DESCRIPTION,'strata':results,'electronic_states':net.descriptors,
             'deferred':net.deferred,'limitations':['Finite protected methyl-ester caps; guarded atoms are frozen and cannot supply H or react',
                'No aromatic-ring direct excitation template; absence of ring-carbon CO2 is not exclusion',
                'Aromatic/conjugation correction and excited-state energies pending; formal bond values are not barriers',
                'Bounded search and finite configurable O2 inventory, not flux/yield prediction','No composition or sequence probabilities assigned',
                'No default triplet assignment for chemically produced O2; singlet/unknown O2 graph reactions deferred',
                'State transitions, product surface assignment and correlated-fragment release are conditional hypotheses, not computed PBAT minima']}
        target=B/(a.out or ('pbat_'+a.case+'_elementary_paths.json'))
        temp=target.with_suffix('.tmp');temp.write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding='utf-8');temp.replace(target)
    for goal in a.goals.split(','):
        targets={i for k in GROUPS[goal] for i in model['target_maps'][k]}
        if not targets:continue
        def feature(state):
            items=[(1.5*c+max(0,2-o)+.3*max(0,4-pi)-.35*min(r,1),i,(c,o,pi,r)) for t in state for i,(c,o,pi,r) in prop(t)[0].items() if i in targets]
            return min(items)
        def rank(state):return feature(state)[0]+.15*sum(prop(t)[2] for t in state)+4*sum(prop(t)[1] for t in state)+3*sum(prop(t)[4] for t in state)
        front=[(start,[],0,('start',()))];visited=set();found=[];history=[];expanded=0
        result={'goal_class':goal,'target_maps':sorted(targets),'expanded':0,'history':history,'paths':found,'complete':False};results.append(result)
        for depth in range(a.depth):
            nxt={};stopped=False
            for state,path,ph,root in front:
                if expanded>=a.budget:stopped=True;break
                expanded+=1;visited.add((state,ph,root));unique=sorted(set(state))
                combos=[(t,) for t in unique]+list(itertools.combinations_with_replacement(unique,2))
                for rs in combos:
                    if any(state.count(t)<rs.count(t) for t in rs):continue
                    for e in net.candidates(rs)+net.state_channels(rs)+(net.excitation(rs[0]) if len(rs)==1 and ph<a.max_photons else []):
                        nph=ph+e['photons']
                        if nph>a.max_photons:continue
                        ns=list(state)
                        for t in rs:ns.remove(t)
                        ns=tuple(sorted(ns+list(e['product_tokens'])));nr=root if path else root_sig(e)
                        if (ns,nph,nr) in visited:continue
                        assert inventory(tuple(net.graph(t) for t in ns))==expected
                        p=path+[e];co2=[prop(t)[3] for t in ns if prop(t)[3] is not None]
                        if any(i in targets for i in co2):
                            endpoint=net.energy.reaction(tuple(net.graph(t) for t in start),tuple(net.graph(t) for t in ns),nph,
                                [net.potential_model(t) for t in start],[net.potential_model(t) for t in ns])
                            found.append({'steps':p,'photons':nph,'CO2_maps':co2,'CO2_roles':[roles.get(i,'other') for i in co2],
                                'final_tokens':ns,'net_dH_bond_kJ_mol':sum(f['energy']['dH_bond_kJ_mol'] for f in p),
                                'net_dH_state_aware_kJ_mol':endpoint['dH_state_aware_kJ_mol'],
                                'O2_net_consumed':a.oxygen_molecules-sum(is_oxygen(net.graph(t)) for t in ns)})
                            continue
                        key=(ns,nph,nr)
                        if key not in nxt or cost(p)<cost(nxt[key][1]):nxt[key]=(ns,p,nph,nr)
            groups=defaultdict(list)
            for v in nxt.values():
                st,p,ph,root=v;best=feature(st)
                groups[(ph,root,roles.get(best[1]),best[2],any(t.startswith('E|') for t in st),p[-1]['family'],physical_subtype(p[-1]),bool(cost(p)[0]),
                        tuple(sorted((net.descriptor(t)['kind'],str(net.descriptor(t).get('manifold'))) for t in st if t.startswith('E|'))))].append(v)
            for g in groups.values():g.sort(key=lambda v:(rank(v[0]),cost(v[1]),v[0]))
            front=[]
            for ph in range(a.max_photons+1):
                keys=sorted((k for k in groups if k[0]==ph),key=lambda k:(rank(groups[k][0][0]),cost(groups[k][0][1]),str(k)))
                selected=[];level=0
                if a.root_balanced:
                    # Reserve across initial families, then latest families and
                    # physical bond-edit subtypes, independently of species.
                    families=defaultdict(lambda:defaultdict(lambda:defaultdict(list)))
                    for k in keys:families[k[1][0]][k[5]][k[6]].append(k)
                    streams=[interleave([interleave(subtypes.values()) for subtypes in last.values()])
                             for last in families.values()]
                    keys=interleave(streams)
                while len(selected)<a.beam:
                    added=False
                    for k in keys:
                        if level<len(groups[k]):selected.append(groups[k][level]);added=True
                        if len(selected)>=a.beam:break
                    if not added:break
                    level+=1
                front+=selected
            row={'depth':depth+1,'expanded':expanded,'candidate_states':len(nxt),'kept':len(front),'CO2_paths':len(found),'elapsed_s':round(time.time()-total_started,1)}
            history.append(row);print(a.case,goal,row,flush=True)
            result['expanded']=expanded;save()
            if stopped or not front:break
        result['complete']=True;save()
        print('STRATUM DONE',a.case,goal,len(found),'paths',flush=True)
    print('DONE',a.case,flush=True)
if __name__=='__main__':main()
