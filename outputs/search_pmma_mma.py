"""Bounded PMMA-to-free-MMA search; no seeded intermediates or DFT.

Oxygen availability and photon budget are independent. Every emitted edge
comes from the shared event network; the goal test is graph identity, not a
stored monomer-release recipe. Finite protected caps never react.
"""
import argparse,hashlib,itertools,json,time
from collections import Counter,defaultdict
from functools import lru_cache
from pathlib import Path
from rdkit import Chem,RDLogger
from elementary_event_network import ElementaryBondNetwork,EVENT_POLICY,is_oxygen
from pmma_models import build_model
from reaction_rules_v3 import molecule,STATE_POLICY
from bond_energy_model import TABLE,DESCRIPTION
from polymer_boundary import pmma_boundary

B=Path(__file__).resolve().parent
TARGET='C=C(C)C(=O)OC'
SOURCES=('search_pmma_mma.py','pmma_models.py','polymer_boundary.py','reaction_rules_v3.py','ethylene_search.py',
    'aromatic_rules.py','ester_rules.py','elementary_event_network.py','explicit_bond_network.py',
    'bond_energy_model.py','thermal_pi_rules.py','halogen_rules.py','quantum_elementary_rules.py',
    'carbonyl_excited_rules.py','electronic_states.py','photo_rules.py','ethylene_repair_v5.py','screen_thermo.py')


def atom_inventory(net,state):
    return Counter((a.GetSymbol(),a.GetIsotope(),a.GetAtomMapNum())
                   for token in state for a in molecule(net.graph(token)).GetAtoms())


@lru_cache(maxsize=60000)
def is_mma(graph):
    m=molecule(graph)
    if len(Chem.GetMolFrags(m))!=1:return False
    if Counter(a.GetSymbol() for a in m.GetAtoms())!=Counter({'C':5,'H':8,'O':2}):return False
    if any(a.GetFormalCharge() or a.GetNumRadicalElectrons() for a in m.GetAtoms()):return False
    for a in m.GetAtoms():a.SetAtomMapNum(0)
    return Chem.MolToSmiles(Chem.RemoveHs(m),isomericSmiles=False)==TARGET


def native_candidates(model):
    """Unmodified adjacent backbone/side-chain sets for ranking/provenance.

    Both Q-CH2 directions are eligible, independent of assigned repeat labels.
    The goal matcher itself never requires these original atom combinations.
    """
    m=molecule(model['smiles']);by={a.GetAtomMapNum():a for a in m.GetAtoms() if a.GetAtomMapNum()}
    active=set(model['active_backbone_maps']);out=[]
    for u in model['units']:
        q=u['backbone_quaternary']
        side=[u['pendant_methyl'],u['carbonyl_C'],u['carbonyl_O'],u['ester_O'],u['methoxy_C']]
        for atom in by[q].GetNeighbors():
            b=atom.GetAtomMapNum()
            if b in active and atom.GetSymbol()=='C' and model['roles'][b]=='backbone_methylene':
                out.append({'quaternary_C':q,'methylene_C':b,'heavy_maps':sorted([q,b]+side),
                            'side_groups':side,'unit_label':u['index']})
    return out


def mma_origin(net,token,native,model,feed_maps):
    m=molecule(net.graph(token));heavy=sorted(a.GetAtomMapNum() for a in m.GetAtoms() if a.GetSymbol()!='H')
    elements=defaultdict(list)
    for a in m.GetAtoms():
        if a.GetSymbol()!='H':elements[a.GetSymbol()].append(a.GetAtomMapNum())
    hits=[x for x in native if x['heavy_maps']==heavy]
    return {'heavy_maps':heavy,'element_maps':{k:sorted(v) for k,v in elements.items()},
            'original_adjacent_backbone_with_quat_side_groups_preserved':bool(hits),
            'matching_original_local_motifs':hits,
            'oxygen_feed_atoms_in_MMA':sorted(set(elements.get('O',()))&set(feed_maps)),
            'interpretation':'Matched original adjacent backbone/side-group motif' if hits else
                 'Other atom composition; inspect mapped steps before inferring rearrangement'}


def eligible_mma(net,token,boundary):
    """A target must be complete; a continuation port triggers real grafting."""
    return (token.startswith('G|') and
            boundary.resolve_target(net.graph(token),is_mma)['status']=='target')


def structural_feature(net,state,native):
    """Soft target-structure score, never an intermediate or membership rule."""
    maps={};orders={};component_ids={};component=0;radicals=0;atomic=0
    for token in state:
        mol=molecule(net.graph(token));atomic+=mol.GetNumAtoms()==1
        radicals+=sum(a.GetNumRadicalElectrons() for a in mol.GetAtoms())
        for fragment in Chem.GetMolFrags(mol,asMols=False):
            component+=1
            for i in fragment:
                a=mol.GetAtomWithIdx(i);mp=a.GetAtomMapNum()
                if mp:maps[mp]=a;component_ids[mp]=component
        for b in mol.GetBonds():
            a,c=b.GetBeginAtom(),b.GetEndAtom();x,y=a.GetAtomMapNum(),c.GetAtomMapNum()
            if x and y:orders[tuple(sorted((x,y)))]=int(b.GetBondTypeAsDouble())
    best=(999,None,None)
    for candidate in native:
        ids=set(candidate['heavy_maps']);q=candidate['quaternary_C'];b=candidate['methylene_C']
        if not ids<=maps.keys():continue
        fragments=len({component_ids[x] for x in ids})
        crossings=sum(1 for (x,y),order in orders.items() if (x in ids)!=(y in ids))
        # Existing native side-group bonds are not forced: a reconstructed MMA
        # can still match the goal, but fragmentation/reassembly ranks later.
        qi=next(u for u in native if u['quaternary_C']==q)
        unit=qi['side_groups'];me,carbonyl,oxo,ester_o,methoxy=unit
        required=[(q,me,1),(q,carbonyl,1),(carbonyl,oxo,2),(carbonyl,ester_o,1),(ester_o,methoxy,1),(q,b,2)]
        missing=sum(abs(orders.get(tuple(sorted((x,y))),0)-order) for x,y,order in required)
        local_rad=sum(maps[x].GetNumRadicalElectrons() for x in ids)
        score=4*(fragments-1)+2*crossings+1.5*missing-.15*min(local_rad,2)
        key=(score,q,b)
        if key<best:best=key
    return {'distance':best[0],'focus_quaternary_C':best[1],'focus_CH2_C':best[2],
            'atomic_fragments':atomic,'formal_unpaired_total':radicals}


def oxygen_participation(edge):
    if edge.get('physical_event') is False:return False
    return any(t.startswith('O|') for t in edge['reactant_tokens'])


def family_signature(edge):
    edits=edge.get('physical_edits',edge['edits']);maps=edge['source_atom_maps']
    sites=tuple(sorted({maps[i] for ed in edits for i in ed['atoms'] if maps[i]}))
    sites=sites or tuple(sorted({maps[i] for i in edge.get('event_center_atom_indices',[]) if maps[i]}))
    return edge['family'],sites


def select_frontier(net,values,beam,native):
    buckets=defaultdict(lambda:defaultdict(list))
    for v in values:
        state,path,ph,oxygen_used,root=v;f=structural_feature(net,state,native);last=path[-1]
        stratum=(ph,bool(oxygen_used))
        key=(root[0],f['focus_quaternary_C'],f['focus_CH2_C'],last['family'],
             tuple(last.get('reaction_subtype',())),
             tuple(sorted((net.descriptor(t)['kind'],str(net.descriptor(t).get('manifold'))) for t in state if t.startswith('E|'))))
        buckets[stratum][key].append((v,f))
    out=[]
    def score(pair):
        v,f=pair;path=v[1]
        energy=sum(max(0,e['energy']['dH_bond_kJ_mol']) for e in path)
        return (f['distance']+2*f['atomic_fragments']+.12*f['formal_unpaired_total']+.0007*energy,
                len(path),v[0])
    for stratum in sorted(buckets):
        groups=buckets[stratum]
        for group in groups.values():group.sort(key=score)
        keys=sorted(groups,key=lambda k:(score(groups[k][0]),str(k)))
        n=0;level=0
        while n<beam:
            added=False
            for key in keys:
                if level<len(groups[key]):out.append(groups[key][level][0]);n+=1;added=True
                if n>=beam:break
            if not added:break
            level+=1
    return out


def run(args):
    model=build_model(args.repeats);native=native_candidates(model)
    net=ElementaryBondNetwork(args.local,atom_limit=args.atom_limit,guard_maps=model['guard_maps'])
    oxygen_graphs=[f'[O:{1001+2*i}]=[O:{1002+2*i}]' for i in range(args.oxygen_molecules)]
    feed_maps={1001+2*i+j for i in range(args.oxygen_molecules) for j in (0,1)}
    if set(map(int,model['roles'])) & feed_maps:raise ValueError('PMMA and oxygen atom maps overlap')
    boundary,extended_model=pmma_boundary(model,feed_maps)
    start=tuple(sorted(net.initial(s) for s in [model['smiles']]+oxygen_graphs));expected=atom_inventory(net,start)
    hashes={name:hashlib.sha256((B/name).read_bytes()).hexdigest() for name in SOURCES}
    front=[(start,[],0,False,('start',()))];visited=set();history=[];paths=[];stored=set();class_counts=Counter()
    boundary_counts=Counter();boundary_deferred=[];boundary_seen=set()
    @lru_cache(maxsize=30000)
    def resolve_goal(token):
        return boundary.resolve_target(net.graph(token),is_mma)
    def record_deferred(edge):
        key=(edge['family'],family_signature(edge)[1])
        boundary_counts['resonance_expansion_requested']+=1
        if key in boundary_seen:return
        boundary_seen.add(key)
        event={'type':'expansion_requested','reason':'resonance_requires_boundary_expansion',
               'family':edge['family'],'physical_center_maps':list(key[1]),
               'reactant_tokens':edge['reactant_tokens'],
               'event_replay_status':'pending; candidate not applied in finite search'}
        try:
            reactants=[boundary.graft(x)['graph'] for x in edge['reactants']]
            products=[boundary.graft(x)['graph'] for x in edge['products']]
            def inv(graphs):
                return Counter((a.GetSymbol(),a.GetIsotope(),a.GetAtomMapNum())
                               for g in graphs for a in molecule(g).GetAtoms())
            event.update(expansion_status='expanded_context',expanded_reactants=reactants,
                         expanded_products=products,
                         expanded_atom_inventory_preserved=inv(reactants)==inv(products))
        except (ValueError,RuntimeError) as exc:
            event.update(expansion_status='deferred',expansion_reason=str(exc))
        if len(boundary_deferred)<30:boundary_deferred.append(event)
    begun=time.monotonic();expanded=0;reason='depth_limit';outpath=B/args.out
    def save(complete=False):
        data={'substrate':'PMMA','target':'free neutral methyl methacrylate, C5H8O2',
            'model':model,'start':start,'oxygen_feed_maps':sorted(feed_maps),'settings':vars(args),
            'mandatory_intermediates':[],'seed_intermediates':[],'state_policy':STATE_POLICY,
            'event_policy':EVENT_POLICY,'source_sha256':hashes,'no_DFT':True,'energy_table':TABLE,
            'energy_model':DESCRIPTION,'history':history,'expanded':expanded,'paths':paths,
            'boundary_policy':{'ports':model['ports'],'identity_rule':'open port means polymer_region, never complete small molecule',
                'adapter_scope':'linear PMMA, independent port continuations only',
                'search_scope':'finite frozen window; graft verifies identity, does not re-enumerate all boundary events',
                'crosslinked_networks':'whole-network multi-port expansion pending',
                'isotope_labeled_or_changed_cap':'expansion pending'},
            'boundary_resolution_counts':dict(boundary_counts),'boundary_deferred':boundary_deferred,
            'class_counts':{f'{p}_{o}':n for (p,o),n in class_counts.items()},
            'electronic_states':net.descriptors,'deferred':net.deferred,'complete':complete,
            'stop_reason':reason,'limitations':[
              'Saturated finite protected head-to-tail PMMA; initial cap atoms and their H cannot react.',
              'Internal cleavage may produce new radical chain ends; these are not initial polymer end-group effects.',
              'No temperature, concentrations, stereochemistry, diffusion, flux or activation barrier is predicted.',
              'Nominal bond energies are screening estimates; excited-state corrections remain pending.',
              'O2 participation tracks an actual event involving an O2 state, not necessarily causal participation in MMA generation.',
              'Light/O2 availability does not force either participant to be used.',
              'Beam, local rule cap and budgets limit coverage; native motif proximity is ranking only, not a required intermediate.',
              'Resonance redraw requiring a protected boundary is expanded for context and deferred; event replay remains pending.',
              'Port graft is a finite linear PMMA identity check, not automatic exploration of an infinite or crosslinked network.',
              'Direct excitation of an existing radical or O2 is excluded by the shared event model.']}
        tmp=outpath.with_suffix('.tmp');tmp.write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf-8');tmp.replace(outpath)
    for level in range(args.depth):
        nxt={};stop=False
        for state,path,ph,oxygen_used,root in front:
            if expanded>=args.budget:reason='expansion_budget';stop=True;break
            expanded+=1;visited.add((state,ph,oxygen_used,root));unique=sorted(set(state))
            combinations=[(t,) for t in unique]+list(itertools.combinations_with_replacement(unique,2))
            for rs in combinations:
                if any(state.count(t)<rs.count(t) for t in rs):continue
                edges=net.candidates(rs)+net.state_channels(rs)
                if len(rs)==1 and ph<args.max_photons:edges+=net.excitation(rs[0])
                for e in edges:
                    if e.get('resonance_requires_boundary_expansion'):
                        record_deferred(e);continue
                    new_ph=ph+e.get('photons',0)
                    if new_ph>args.max_photons:continue
                    after=list(state)
                    for t in rs:after.remove(t)
                    after=tuple(sorted(after+list(e['product_tokens'])))
                    used=oxygen_used or oxygen_participation(e)
                    new_root=family_signature(e) if not path else root
                    key=(after,new_ph,used,new_root)
                    if key in visited:continue
                    if atom_inventory(net,after)!=expected:raise AssertionError('Mapped atom inventory changed')
                    newpath=path+[e]
                    targets=[]
                    for token in e['product_tokens']:
                        if not token.startswith('G|') or not is_mma(net.graph(token)):continue
                        resolution=resolve_goal(token)
                        boundary_counts[resolution['status']]+=1
                        if resolution['initial_status']=='unresolved' and resolution['raw_graph_is_target']:
                            boundary_counts['apparent_target_with_open_port']+=1
                            key=('apparent_target',token)
                            if key not in boundary_seen and len(boundary_deferred)<30:
                                boundary_seen.add(key)
                                boundary_deferred.append({'type':'expansion_requested',
                                    'reason':'apparent_target_has_open_continuation',
                                    'token':token,'resolution':resolution})
                        if resolution['status']=='target':targets.append((token,resolution))
                    if targets:
                        for target,resolution in targets:
                            category=(new_ph,used);origin=mma_origin(net,target,native,model,feed_maps)
                            sig=(category,tuple(edge['family'] for edge in newpath),tuple(origin['heavy_maps']))
                            if sig in stored or class_counts[category]>=args.class_cap:continue
                            endpoint=net.energy.reaction(tuple(net.graph(t) for t in start),tuple(net.graph(t) for t in after),new_ph,
                                [net.potential_model(t) for t in start],[net.potential_model(t) for t in after])
                            dh=sum(edge['energy']['dH_bond_kJ_mol'] for edge in newpath)
                            if abs(dh-endpoint['dH_bond_kJ_mol'])>1e-7:raise AssertionError('Non-telescoping bond energy')
                            paths.append({'steps':newpath,'photons':new_ph,'oxygen_involved':bool(used),
                                'oxygen_participation_scope':'an O2-state reactant occurred; atom-level necessity not inferred',
                                'MMA_token':target,'MMA_atom_maps':origin['element_maps'],'MMA_provenance':origin,
                                'ports':model['ports'],
                                'boundary_resolution':{'target':resolution,
                                    'final_components':[{'token':t,'components':boundary.describe(net.graph(t))} for t in after],
                                    'finite_window_replay':'pending'},
                                'final_tokens':after,'O2_net_consumed':args.oxygen_molecules-sum(is_oxygen(g) for t in after for g in net.graph(t).split('.')),
                                'net_dH_bond_kJ_mol':dh,'net_dH_state_aware_kJ_mol':endpoint['dH_state_aware_kJ_mol'],
                                'endpoint_energy':endpoint,'root':new_root})
                            stored.add(sig);class_counts[category]+=1
                        continue
                    val=(after,newpath,new_ph,used,new_root)
                    if key not in nxt:nxt[key]=val
                    elif sum(max(0,x['energy']['dH_bond_kJ_mol']) for x in newpath)<sum(max(0,x['energy']['dH_bond_kJ_mol']) for x in nxt[key][1]):nxt[key]=val
        front=select_frontier(net,nxt.values(),args.beam,native)
        row={'depth':level+1,'expanded':expanded,'candidate_states':len(nxt),'kept':len(front),
             'MMA_paths':len(paths),'class_counts':{f'{p}_{o}':n for (p,o),n in class_counts.items()},
             'frontier_strata':dict(Counter(f'{v[2]}_{int(v[3])}' for v in front)),
             'elapsed_s':round(time.monotonic()-begun,2)}
        history.append(row);print('PMMA',row,flush=True);save(False)
        if stop:break
        if not front:reason='frontier_exhausted';break
    save(True);print('DONE',args.out,len(paths),'paths',flush=True)
    return {'path':str(outpath),'paths':len(paths),'expanded':expanded,'reason':reason}


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--repeats',type=int,default=3);p.add_argument('--oxygen-molecules',type=int,default=0)
    p.add_argument('--max-photons',type=int,default=0);p.add_argument('--beam',type=int,default=4)
    p.add_argument('--depth',type=int,default=8);p.add_argument('--budget',type=int,default=60)
    p.add_argument('--local',type=int,default=48);p.add_argument('--atom-limit',type=int,default=88)
    p.add_argument('--class-cap',type=int,default=12);p.add_argument('--out',default='pmma_mma_search.json')
    a=p.parse_args()
    if a.oxygen_molecules<0 or a.max_photons<0 or min(a.beam,a.depth,a.budget,a.local,a.atom_limit,a.class_cap)<1:p.error('Invalid non-positive budget or negative feed/photons')
    RDLogger.DisableLog('rdApp.warning');run(a)
