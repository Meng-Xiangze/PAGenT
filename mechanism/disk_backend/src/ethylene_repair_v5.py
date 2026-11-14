"""Coverage repair and unconstrained representative selection. NO new chemistry.
The Rules generator is frozen v4. Metadata distinguish H migrations from
intermolecular abstraction. Scores are explicit heuristics, NOT barriers.
"""
import argparse,heapq,itertools,json,math
from collections import Counter,deque
from pathlib import Path
import networkx as nx
from rdkit import Chem
from .ethylene_search import Rules,Thermo
from .reaction_rules_v3 import molecule,canonical

BASE=Path(__file__).resolve().parent

def metadata(r,s,inf,t,new,edge):
    """Use atom mappings, not molecule names, to identify electronic risk."""
    component={a:k for k,c in enumerate(inf['components']) for a in c}
    shifts=[]
    for h,e in enumerate(r.elements):
        if e!='H' or len(inf['neighbors'][h])!=1 or len(new['neighbors'][h])!=1:continue
        donor=inf['neighbors'][h][0]; accept=new['neighbors'][h][0]
        if donor==accept:continue
        same=component[donor]==component[accept]
        ring=None
        if same:
            todo=deque([(donor,0)]); seen={donor}
            while todo:
                a,d=todo.popleft()
                if a==accept: ring=d+2;break
                for b in inf['neighbors'][a]:
                    if b not in seen and r.elements[b]!='H':seen.add(b);todo.append((b,d+1))
        shifts.append({'H_atom':h,'donor_atom':donor,'acceptor_atom':accept,
                       'intramolecular':same,'transition_cycle_size':ring})
    old_singletons={c[0] for c in inf['components'] if len(c)==1}
    new_singletons={c[0] for c in new['components'] if len(c)==1}
    family=edge['family']
    if any(x['intramolecular'] for x in shifts) and family=='H atom abstraction':
        family='intramolecular H migration'
    return {**edge,'original_family':edge['family'],'family':family,'H_transfers':shifts,
            'new_atomic_fragments':len(new_singletons-old_singletons),
            'atomic_fragments_present':len(new_singletons),
            'source_smiles_atom_order':inf['key'],
            'spin_pairing_unresolved':edge.get('intramolecular_spin_coupling_unresolved',False)}

def prepare_thermo():
    th=Thermo(); aliases={}
    for s,e in list(th.refs.items()):
        r=Rules(s); inf=r.info(r.initial)
        if inf:aliases.setdefault(inf['key'],e)
    th.refs.update(aliases)
    return th

def reaction_energy(a,b,th):
    delta=Counter(b.split('.'));delta.subtract(a.split('.'))
    changed=[(s,n) for s,n in delta.items() if n]
    es=[th.species(s) for s,n in changed]
    h=sum(n*e['H'] for (s,n),e in zip(changed,es)) if all(e['H'] is not None for e in es) else None
    supported=all(not e['source'].startswith(('rough','unknown')) for e in es)
    margin=5*sum(abs(n) for s,n in changed)
    return h,supported,margin

def state_features(key,th):
    molecules=[molecule(f) for f in key.split('.')]
    unknown=sum(th.species(f)['source'].startswith(('rough','unknown')) for f in key.split('.'))
    local_multiradical=sum(a.GetNumRadicalElectrons()>=2 for m in molecules if m.GetNumAtoms()>1 for a in m.GetAtoms())
    return unknown,local_multiradical

def edge_cost(e,unknown,multi,geometry_scale=1.):
    # No term refers to OH, CH2, acetaldehyde or another named species.
    geometry=sum((8 if (x['transition_cycle_size'] or 99)<=4 else 3)*geometry_scale
                 for x in e['H_transfers'] if x['intramolecular'])
    heat=max(0,e['dH'] or 0)*.02
    return 1+heat+12*e['atomic_fragments_present']+4*multi+3*unknown+geometry+5*e.get('spin_pairing_unresolved',False)

def main():
    p=argparse.ArgumentParser();p.add_argument('--max-expand',type=int,default=1800)
    p.add_argument('--depth',type=int,default=22);p.add_argument('--samples',type=int,default=80)
    args=p.parse_args();th=prepare_thermo()
    start=canonical('C=C.O=O.O=O.O=O');goal=canonical('O=C=O.O=C=O.O.O')
    target_features=th.features(goal)
    graph=nx.DiGraph();graph.add_node(start)
    seen={start};expanded=set();depth={start:0};costs={start:0.};serial=0
    queues=[[],[]];heapq.heappush(queues[0],(0.,serial,start));rejected=0;history=[]
    feature_cache={}
    def features(key):
        if key not in feature_cache:feature_cache[key]=state_features(key,th)
        return feature_cache[key]
    def push(key):
        nonlocal serial
        unknown,multi=features(key)
        k=1 if unknown else 0
        c=th.features(key); mismatch=sum(abs(c[x]-target_features[x]) for x in set(c)|set(target_features))
        # A weak goal heuristic, not the old beam's dominant bond-count filter.
        priority=costs[key]+.1*mismatch
        serial+=1;heapq.heappush(queues[k],(priority,serial,key))
    while len(expanded)<args.max_expand:
        # Alternate coverage of library-supported and uncertain branches.
        preferred=1 if len(expanded)%4==3 else 0
        chosen=None
        for k in (preferred,1-preferred):
            while queues[k]:
                _,_,a=heapq.heappop(queues[k])
                if a not in expanded and depth[a]<args.depth and a!=goal:
                    chosen=a;break
            if chosen is not None:break
        if chosen is None:break
        a=chosen;expanded.add(a)
        r=Rules(a);s=r.initial;inf=r.info(s)
        assert inf['key']==a,(a,inf['key'])
        for t,new,edge in r.generate(s,inf):
            b=new['key'];h,known,margin=reaction_energy(a,b,th)
            e=metadata(r,s,inf,t,new,edge)
            e.update(dH=h,library_supported=known,engineering_margin=margin,
                     local_source_atom_order=r.elements,validation='local atom-edit replay')
            # Verify independently against atom-indexed source structure.
            replay=list(s)
            for edit in e['edits']:
                k=r.ix(*edit['atoms']);assert replay[k]==edit['before'];replay[k]=edit['after']
            assert r.info(tuple(replay))['key']==b
            if known and h is not None and h-margin>300:
                rejected+=1;continue
            u,m=features(b);e['weight']=edge_cost(e,u,m)
            if graph.has_edge(a,b):
                if e['weight']>=graph.edges[a,b]['weight']:continue
            graph.add_edge(a,b,**e)
            if b not in seen:seen.add(b);depth[b]=depth[a]+1
            else:depth[b]=min(depth[b],depth[a]+1)
            newcost=costs[a]+e['weight']
            if newcost<costs.get(b,math.inf):costs[b]=newcost;push(b)
        if len(expanded)%100==0:
            row={'expanded':len(expanded),'states':len(seen),'edges':graph.number_of_edges(),'goal':goal in graph}
            history.append(row);print(row,flush=True)
    print('coverage done',len(expanded),len(seen),graph.number_of_edges(),flush=True)
    assert goal in graph and nx.has_path(graph,start,goal),'No complete path within budget'
    expected=Counter({'C':2,'H':4,'O':6})
    for key in seen:
        mol=molecule(key)
        assert Counter(a.GetSymbol() for a in mol.GetAtoms())==expected
        assert sum(a.GetFormalCharge() for a in mol.GetAtoms())==0
    # No named intermediate anchor. Sample complete paths, THEN group by the
    # initiation and actual C-C fragmentation environment/family.
    viable=nx.ancestors(graph,goal)|{goal}
    pool=[]
    for first in graph.successors(start):
        if first not in viable:continue
        view=nx.subgraph_view(graph,filter_node=lambda s:s!=start)
        try:
            paths=nx.shortest_simple_paths(view,first,goal,weight='weight')
            for tail in itertools.islice(paths,args.samples):pool.append([start]+tail)
        except (nx.NetworkXNoPath,nx.NodeNotFound):continue
    def carbon_parts(state):
        return sorted(sum(a.GetSymbol()=='C' for a in molecule(f).GetAtoms()) for f in state.split('.') if 'C' in f)
    def signature(path):
        init=graph.edges[path[0],path[1]]['family']
        for a,b in zip(path,path[1:]):
            if carbon_parts(a)==[2] and carbon_parts(b)==[1,1]:
                fragment=next(f for f in a.split('.') if sum(at.GetSymbol()=='C' for at in molecule(f).GetAtoms())==2)
                # Reaction-center environment, not a required named molecule.
                counts=tuple(sorted(th.features(fragment).items()))
                return init,graph.edges[a,b]['family'],counts
        return init,'no C-C cleavage',()
    groups={}
    for path in pool:
        sig=signature(path);cost=sum(graph.edges[a,b]['weight'] for a,b in zip(path,path[1:]))
        if sig not in groups or cost<groups[sig][0]:groups[sig]=(cost,path)
    chosen=sorted(groups.values(),key=lambda x:x[0])[:6]
    results=[]
    for cost,path in chosen:
        steps=[]
        for a,b in zip(path,path[1:]):steps.append({'before':a,'after':b,**graph.edges[a,b]})
        assert abs(sum(s['dH'] for s in steps if s['dH'] is not None)-(th.state(goal)-th.state(start)))<1e-7 if all(s['dH'] is not None for s in steps) else True
        results.append({'score':cost,'signature':signature(path),'steps':steps,
                        'carbon_states':[[f for f in s.split('.') if any(a.GetSymbol()=='C' for a in molecule(f).GetAtoms())] for s in path],
                        'atomic_states':sum(any(molecule(f).GetNumAtoms()==1 for f in s.split('.')) for s in path),
                        'local_multiunpaired_states':sum(features(s)[1]>0 for s in path)})
    # Diagnostic routes under the same graph, without naming them in rules.
    diagnostics=diagnose(graph,th,start,goal)
    out={'start':start,'target':goal,'chemistry_generator':'unchanged v4 Rules',
         'expanded':len(expanded),'states':len(seen),'edges':graph.number_of_edges(),'history':history,
         'search':'coverage-first separate supported/uncertain queues, no species anchors',
         'depth':args.depth,'sampled_complete_paths':len(pool),'distinct_fragmentation_classes':len(groups),
         'known_uphill_rejected':rejected,'step_enthalpy_cap':300,'net_dH_298':th.state(goal)-th.state(start),
         'paths':results,'diagnostics':diagnostics,
         'thermo':{f:th.species(f) for key in seen for f in key.split('.')},
         'network':{'nodes':list(seen),'edges':list(graph.edges(data=True))},
         'limitations':['Scores are qualitative, not activation barriers','Intramolecular H shifts have unresolved geometric barriers',
                       'No DFT or full spin dynamics','Finite coverage and incomplete reaction family set',
                       'Association stabilization and pressure dependence unresolved']}
    (BASE/'ethylene_v5.json').write_text(json.dumps(out,indent=2),encoding='utf-8')
    print('paths',[(len(p['steps']),round(p['score'],1),p['atomic_states'],p['local_multiunpaired_states']) for p in results],flush=True)
    print('PASS edge replays, atom/charge balance, complete path energy sums',flush=True)

def diagnose(graph,th,start,goal):
    old=json.loads((BASE/'ethylene_typical_paths.json').read_text(encoding='utf-8'))
    aldehyde=next(p for p in old['paths'] if p['title']=='乙醛分支')
    a=aldehyde['steps'][2]['before'];b=aldehyde['steps'][3]['after']
    old_net=json.loads((BASE/'ethylene_v4.json').read_text());og=nx.DiGraph();og.add_edges_from(old_net['network']['edges'])
    methyl=aldehyde['steps'][5]['before']
    alternative=[]
    for _,target,e in og.out_edges(methyl,data=True):
        if e['family'] in ('radical recombination','radical addition to pi bond'):
            alternative.append({'product':target,'family':e['family'],'old_out_degree':og.out_degree(target),
                                'new_out_degree':graph.out_degree(target) if target in graph else 0})
    result={'old_direct_migration_already_existed':og.has_edge(a,b),
            'new_direct_migration_present':graph.has_edge(a,b),
            'old_methyl_alternatives':alternative,
            'conclusion':'Existing reaction templates; anchor and frontier coverage defects, plus missing geometric-risk classification.'}
    if graph.has_edge(a,b):result['migration_annotation']=graph.edges[a,b]
    return result

if __name__=='__main__':main()
