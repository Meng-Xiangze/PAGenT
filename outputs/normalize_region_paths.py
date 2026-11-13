"""Replay stored paths, graft consistent continuations, export A/F/port graphs.
No reaction search goals/intermediates are inserted by this representation layer.
"""
import json,itertools
from copy import deepcopy
from pathlib import Path
from collections import Counter
import networkx as nx
from rdkit import Chem
from ester_rules import EsterRules
from reaction_rules_v3 import molecule
from region_graph import RegionGraph
from bond_energy_model import BondEnergy

B=Path(__file__).resolve().parent
def atom_attrs(a):
    return {'element':a.GetSymbol(),'charge':a.GetFormalCharge(),
            'radicals':a.GetNumRadicalElectrons(),'source_map':a.GetAtomMapNum()}
def mol_graph(s):
    m=molecule(s);g=nx.Graph()
    for a in m.GetAtoms():g.add_node(a.GetIdx(),**atom_attrs(a))
    for b in m.GetBonds():g.add_edge(b.GetBeginAtomIdx(),b.GetEndAtomIdx(),order=int(b.GetBondTypeAsDouble()))
    return g
def same_atom(a,b):return all(a.get(k)==b.get(k) for k in ('element','charge','radicals','source_map'))
def align(g,s):
    target=mol_graph(s)
    gm=nx.algorithms.isomorphism.GraphMatcher(g,target,node_match=same_atom,edge_match=lambda a,b:a['order']==b['order'])
    if not gm.is_isomorphic():raise ValueError(('Cannot align serialized component',s))
    inv={v:k for k,v in gm.mapping.items()}
    return [inv[i] for i in range(len(target))]
def replay_core(start,steps):
    g=nx.Graph();components=[];counter=itertools.count(1)
    for token in start:
        s=token[2:];mg=mol_graph(s);ids=['a'+str(next(counter)).zfill(4) for _ in mg]
        gg=nx.relabel_nodes(mg,dict(enumerate(ids)));g.update(gg)
        components.append({'token':token,'smiles':s,'ids':ids})
    initial=deepcopy(g);records=[];touched=set()
    for edge in steps:
        before_components=deepcopy(components)
        ids=[];taken=[]
        for token,s in zip(edge['reactant_tokens'],edge['reactants']):
            comp=next(c for c in components if c not in taken and c['token']==token)
            order=align(g.subgraph(comp['ids']),s);ids+=order;taken.append(comp)
        r=EsterRules('.'.join(edge['reactants']));assert r.n==len(ids)
        t=list(r.initial)
        for edit in edge['edits']:t[r.ix(*edit['atoms'])]=edit['after']
        info=r.info(tuple(t));desired=Chem.MolToSmiles(molecule('.'.join(edge['products'])))
        forms=[v for v in info['resonance_forms'] if Chem.MolToSmiles(molecule(r.raw(v)['key']))==desired]
        if not forms:raise ValueError('Product resonance representation unavailable')
        v=min(forms);raw=r.raw(v);edits=[]
        for k,(a,b) in enumerate(r.pairs):
            if r.initial[k]==v[k]:continue
            u,w=ids[a],ids[b];edits.append({'a':u,'b':w,'before':r.initial[k],'after':v[k]});touched|={u,w}
        before=deepcopy(g)
        for e in edits:
            if e['after']:g.add_edge(e['a'],e['b'],order=e['after'])
            else:g.remove_edge(e['a'],e['b'])
        attrs={u:{'charge':raw['q'][j],'radicals':raw['r'][j]} for j,u in enumerate(ids)}
        for u,a in attrs.items():g.nodes[u].update(a)
        for c in taken:components.remove(c)
        parts=[set(c) for c in nx.connected_components(g.subgraph(ids))]
        for token,s in zip(edge['product_tokens'],edge['products']):
            for part in parts:
                try:order=align(g.subgraph(part),s)
                except ValueError:continue
                components.append({'token':token,'smiles':s,'ids':order});parts.remove(part);break
            else:raise ValueError(('No product component',s))
        assert not parts
        records.append({'edge':edge,'before_core':before,'after_core':deepcopy(g),'edits':edits,'attrs':attrs,'reactant_ids':ids,
                        'before_components':before_components,'after_components':deepcopy(components)})
    return initial,records,touched

def extend_initial(core,touched,polymer):
    g=deepcopy(core);active=set(g);serial=itertools.count(1);grafts=[]
    def node(element):
        u='x'+str(next(serial)).zfill(4);g.add_node(u,element=element,charge=0,radicals=0,source_map=0,extension=True);return u
    def carbon(parent):
        u=node('C');g.add_edge(parent,u,order=1);return u
    caps=(1,5) if polymer=='PE' else (1,6)
    for cap in caps:
        anchor=next(u for u,a in core.nodes(data=True) if a['source_map']==cap)
        available=sorted(v for v in core.neighbors(anchor) if core.nodes[v]['element']=='H' and v not in touched)
        need=1 if polymer=='PE' else 2
        if len(available)<need:raise ValueError('No path-consistent spectator H available for chain continuation')
        removed=available[:need]
        for h in removed:g.remove_node(h);active.remove(h)
        side=None
        if polymer=='PP':side=carbon(anchor);active.add(side)
        tail=[];prev=anchor
        for j in range(6):
            c=carbon(prev);tail.append(c);prev=c
            if polymer=='PP' and j%2==1:carbon(c)
        g.nodes[tail[-1]]['unexpanded_boundary']=True
        grafts.append({'source_cap_map':cap,'anchor':anchor,'removed_spectator_H':removed,
                       'tail_atoms':tail,'explicit_side_methyl':side})
    # Fill newly materialized saturated atoms only, not existing active atoms.
    for u in list(g):
        if not g.nodes[u].get('extension') or g.nodes[u]['element']!='C':continue
        for _ in range(4-sum(g.edges[u,v]['order'] for v in g.neighbors(u))):
            h=node('H');g.add_edge(u,h,order=1)
            if u in active:active.add(h)
    return g,active,grafts

def as_smiles(g):
    rw=Chem.RWMol();ids={}
    for u,a in sorted(g.nodes(data=True)):
        atom=Chem.Atom(a['element']);atom.SetNoImplicit(True);atom.SetFormalCharge(a['charge']);atom.SetNumRadicalElectrons(a['radicals']);ids[u]=rw.AddAtom(atom)
    for u,v,a in g.edges(data=True):rw.AddBond(ids[u],ids[v],{1:Chem.BondType.SINGLE,2:Chem.BondType.DOUBLE,3:Chem.BondType.TRIPLE}[a['order']])
    return Chem.MolToSmiles(rw.GetMol())
def check_valence(g):
    for u,a in g.nodes(data=True):
        val=sum(g.edges[u,v]['order'] for v in g.neighbors(u))
        expected=0 if a['charge'] else {'C':4,'O':2,'H':1}[a['element']]-val
        assert expected==a['radicals'],(u,a,val)
def potential(energy,g):
    return sum(energy.species(as_smiles(g.subgraph(c)))['potential'] for c in nx.connected_components(g))

def port_label(port):return r'F_{'+port['fragment'][1:]+r'}^{(p_{'+port['id'][1:]+r'})}'
def render_component(g,active,view,display_nodes=None):
    included=set(g)&active;heavy=sorted(u for u in included if g.nodes[u]['element']!='H')
    if not heavy:
        return r'H_2' if len(included)==2 and all(g.nodes[u]['element']=='H' for u in included) else r'H^{\bullet}'
    if len(heavy)==2 and {g.nodes[u]['element'] for u in heavy}=={'C','O'} and len(included)==2:return 'CO'
    h=nx.Graph()
    for u in heavy:h.add_node(u,port=False)
    for u,v,a in sorted(g.edges(data=True),key=lambda e:tuple(sorted(e[:2]))):
        if u in heavy and v in heavy:h.add_edge(u,v,order=a['order'])
    for p in view['ports']:
        if p['active_atom'] in included and p['frozen_atom'] in g:
            u='port:'+p['id'];h.add_node(u,port=True,label=port_label(p));h.add_edge(u,p['active_atom'],order=p['order'])
    if display_nodes is not None:
        h=h.subgraph(display_nodes).copy();heavy=[u for u in heavy if u in h]
    parts=sorted(nx.connected_components(h),key=lambda c:sorted(c))
    if len(parts)>1:
        # These remain one true molecule through frozen connectivity. Never
        # use a reaction-mixture '+' to imply independent molecules here.
        return r'\ \Vert\ '.join(render_component(g,active,view,set(c)) for c in parts)
    def label(u):
        if h.nodes[u]['port']:return h.nodes[u]['label']
        a=g.nodes[u];nh=sum(g.nodes[v]['element']=='H' for v in g.neighbors(u))
        s=a['element']+('H' if nh==1 else 'H_{'+str(nh)+'}' if nh else '')
        if a['radicals']:s+=r'^{'+r'\bullet'*a['radicals']+'}'
        if a['charge']:s+='^{'+('+' if a['charge']>0 else '-')+'}'
        return s
    bond=lambda k:{1:'{-}',2:'{=}',3:r'{\equiv}'}[k]
    # General networks retain their authoritative graph; a non-tree displayed
    # active fragment uses an explicit edge-closure legend rather than losing edges.
    ports=sorted(u for u in h if h.nodes[u]['port']);carbons=[u for u in heavy if g.nodes[u]['element']=='C']
    leaves=sorted(u for u in h if h.degree(u)<=1)
    starts=ports[:1] or carbons[:1] or leaves[:1] or list(h)[:1]
    paths=[]
    for root in starts:
        for end in leaves or list(h):
            p=nx.shortest_path(h,root,end)
            score=4*sum(u in carbons for u in p)+1000*sum(u in ports for u in p)+.1*len(p)
            paths.append((score,p))
    main=max(paths,key=lambda x:(x[0],x[1]))[1];tree=nx.dfs_tree(h,source=main[0],sort_neighbors=sorted).to_undirected()
    closures=[(u,v) for u,v in h.edges if not tree.has_edge(u,v)]
    if closures:
        # A deterministic DFS with labeled ring closures, valid for arbitrary graphs.
        marks={u:[] for u in h}
        for j,(u,v) in enumerate(closures,1):marks[u].append(j);marks[v].append(j)
        visited=set()
        def rec(u,parent=None):
            visited.add(u);s=label(u)+''.join(r'\langle e_{'+str(j)+r'}\rangle' for j in marks[u])
            children=sorted(v for v in tree.neighbors(u) if v!=parent)
            for j,v in enumerate(children):
                sub=bond(h.edges[u,v]['order'])+rec(v,u)
                s+=sub if j==len(children)-1 else '('+sub+')'
            return s
        return rec(main[0])
    def branch(u,parent,blocked):
        s=label(u);children=sorted(v for v in h.neighbors(u) if v!=parent and v not in blocked)
        for j,v in enumerate(children):
            sub=bond(h.edges[u,v]['order'])+branch(v,u,blocked)
            s+=sub if j==len(children)-1 else '('+sub+')'
        return s
    out=''
    for j,u in enumerate(main):
        if j:out+=bond(h.edges[main[j-1],u]['order'])
        out+=label(u)
        for v in sorted(h.neighbors(u)):
            if v not in main:out+='('+bond(h.edges[u,v]['order'])+branch(v,u,set(main))+')'
    return out
def fragments(g,active,view,scope,electronic_atoms=()):
    result=[]
    for comp in sorted(nx.connected_components(g),key=lambda c:sorted(c)):
        if comp&set(scope):result.append(render_component(g.subgraph(comp),active,view)+(r'\ [E]' if comp&set(electronic_atoms) else ''))
    return result
def electronic_labels(components,g):
    labels=[]
    for c in components:
        if not c['token'].startswith('E|'):continue
        core=set(c['ids'])&set(g)
        full=set().union(*(comp for comp in nx.connected_components(g) if comp&core))
        kind,spin,_old_graph=json.loads(c['token'][2:])
        labels.append({'source_state_key':c['token'][2:],
                       'state_key':json.dumps([kind,spin,as_smiles(g.subgraph(full))],separators=(',',':')),
                       'kind':kind,'spin':spin,'atoms':sorted(full)})
    return labels

def main():
    source=json.loads((B/'pe_pp_bond_typical_paths.json').read_text(encoding='utf-8'))
    routes=[];energy=BondEnergy();checks=0
    for item in source['representatives']:
        start=json.loads((B/item['source']).read_text(encoding='utf-8'))['start']
        core,records,touched=replay_core(start,item['path']['steps'])
        polymer='PE' if item['source'].startswith('pe_') else 'PP'
        graph,active,grafts=extend_initial(core,touched,polymer)
        region=RegionGraph(graph,active,atom_budget=220);initial=region.snapshot();counts=Counter(a['element'] for u,a in graph.nodes(data=True))
        normalized=[]
        for j,rec in enumerate(records,1):
            e=rec['edge'];attrs={u:a for u,a in rec['attrs'].items() if u in region.graph}
            # Bond preconditions are checked by apply; all touched atoms must
            # be exposed before editing, including local chemical context.
            required={u for edit in rec['edits'] for u in (edit['a'],edit['b'])}
            expansion=region.ensure_support(required,context_radius=1)
            assert expansion['status']=='ready',expansion
            before=region.snapshot();before['electronic_labels']=electronic_labels(rec['before_components'],region.graph)
            excited_before={u for label in before['electronic_labels'] for u in label['atoms']}
            reactants=fragments(region.graph,region.active,before['partition'],rec['reactant_ids'],excited_before)
            before_pot=potential(energy,region.graph)
            result=region.apply(rec['edits'],attrs,context_radius=0)
            assert result['status']=='ready'
            check_valence(region.graph)
            assert Counter(a['element'] for u,a in region.graph.nodes(data=True))==counts
            after=region.snapshot();after['electronic_labels']=electronic_labels(rec['after_components'],region.graph)
            excited_after={u for label in after['electronic_labels'] for u in label['atoms']}
            products=fragments(region.graph,region.active,after['partition'],rec['reactant_ids'],excited_after)
            dh=potential(energy,region.graph)-before_pot
            assert abs(dh-e['energy']['dH_bond_kJ_mol'])<1e-7,(item['name'],j,dh,e['energy'])
            normalized.append({'step':j,'family':e['family'],'photons':e['photons'],'energy':e['energy'],
                'before':before,'after':after,'edits':rec['edits'],'expanded':expansion,'source_order_atom_ids':rec['reactant_ids'],
                'reactants_latex':reactants,'products_latex':products,
                'source_electronic_state':e.get('explicit_electronic_state'),
                'surface_assignment':e.get('surface_assignment')})
            checks+=1
        routes.append({'name':item['name'],'source':item['source'],'polymer':polymer,'photons':item['path']['photons'],
            'net_dH_bond_kJ_mol':sum(s['energy']['dH_bond_kJ_mol'] for s in normalized),
            'initial':initial,'grafts':grafts,'steps':normalized})
        print('NORMALIZED',item['name'],len(normalized),'steps',flush=True)
    result={'schema':'active-frozen-ports/v1','no_DFT':True,'mandatory_intermediates':[],
        'identity_policy':'All explicit atoms have unique persistent IDs; symmetric originally-unmapped H/O use a deterministic representative tracking convention, not experimentally distinguished identity.',
        'representation':'A is active_atoms; F_i are actual frozen connected subgraphs; p_j are persistent real boundary bonds. F and ports are views, never chemical dummy atoms.',
        'scope':'Existing finite-model paths replayed on a consistent explicit continuation graph, not a new infinite-network search.',
        'continuation':'PE/PP periodic neighborhood explicitly materialized around old model; far tail sentinels demand further input before becoming active.',
        'route_count':len(routes),'checked_steps':checks,'routes':routes}
    (B/'pe_pp_region_paths.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
    print('PASS',checks,'full-path steps: identity, valence, frozen connectivity, expansion and bond-energy invariance')
if __name__=='__main__':main()
