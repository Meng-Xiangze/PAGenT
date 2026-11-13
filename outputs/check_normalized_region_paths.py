"""Audit the actual saved graph/port snapshots used by the phone image."""
import json
from pathlib import Path
from collections import Counter
import networkx as nx
from normalize_region_paths import check_valence,fragments,render_component
from region_graph import RegionGraph

B=Path(__file__).resolve().parent
def graph(snapshot):
    g=nx.Graph()
    for a in snapshot['atoms']:g.add_node(a['id'],**{k:v for k,v in a.items() if k!='id'})
    for b in snapshot['bonds']:g.add_edge(b['a'],b['b'],order=b['order'])
    return g
def check_snapshot(s):
    g=graph(s);v=s['partition'];a=set(v['active_atoms']);f=set();byid={}
    for frag in v['frozen_fragments']:
        ids=set(frag['atoms']);assert ids and not ids&f and not ids&a
        assert nx.is_connected(g.subgraph(ids));f|=ids;byid[frag['id']]=ids
    assert a|f==set(g)
    expected={frozenset((u,w)) for u,w in g.edges if (u in a)!=(w in a)}
    actual={frozenset((p['active_atom'],p['frozen_atom'])) for p in v['ports']}
    assert expected==actual and len(actual)==len(v['ports'])
    for p in v['ports']:
        assert p['active_atom'] in a and p['frozen_atom'] in byid[p['fragment']]
        assert g.edges[p['active_atom'],p['frozen_atom']]['order']==p['order']
    assert {frozenset(c) for c in nx.connected_components(g)}=={frozenset(c) for c in v['full_components']}
    check_valence(g);return g,a
def main():
    d=json.loads((B/'pe_pp_region_paths.json').read_text(encoding='utf-8'));source=json.loads((B/'pe_pp_bond_typical_paths.json').read_text(encoding='utf-8'))
    assert d['mandatory_intermediates']==[] and d['no_DFT']
    total=expansions=photo=0
    for route,old in zip(d['routes'],source['representatives']):
        g,a=check_snapshot(route['initial']);uids=set(g);inventory=Counter(x['element'] for u,x in g.nodes(data=True))
        # Boundary substitutions preserve the real local PE/PP H counts.
        for cap in route['grafts']:
            atom=cap['anchor'];h=sum(g.nodes[u]['element']=='H' for u in g.neighbors(atom))
            assert h==(2 if route['polymer']=='PE' else 1)
        for step,origin in zip(route['steps'],old['path']['steps']):
            before,aa=check_snapshot(step['before']);after,ab=check_snapshot(step['after'])
            assert set(before)==set(after)==uids and aa==ab
            assert all(Counter(x['element'] for u,x in gg.nodes(data=True))==inventory for gg in (before,after))
            assert step['energy']==origin['energy'] and step['photons']==origin['photons']
            frozen=uids-aa
            assert nx.utils.graphs_equal(before.subgraph(frozen),after.subgraph(frozen))
            for edit in step['edits']:
                u,v=edit['a'],edit['b'];assert u in aa and v in aa
                assert before.get_edge_data(u,v,{}).get('order',0)==edit['before']
                assert after.get_edge_data(u,v,{}).get('order',0)==edit['after']
            for which,gg,active in [('before',before,aa),('after',after,ab)]:
                excited={u for e in step[which].get('electronic_labels',[]) for u in e['atoms']}
                assert fragments(gg,active,step[which]['partition'],step['source_order_atom_ids'],excited)==step['reactants_latex' if which=='before' else 'products_latex']
            assert not any('P_L' in text or 'P_R' in text for text in step['reactants_latex']+step['products_latex'])
            expansions+=bool(step['expanded']['added_atoms']);photo+=step['photons'];total+=1
        assert sum(s['photons'] for s in route['steps'])==route['photons']
        assert sum(s['energy']['dH_bond_kJ_mol'] for s in route['steps'])==route['net_dH_bond_kJ_mol']
    # Rendering of two active pieces connected THROUGH frozen material must
    # not present them as independent molecules or discard one piece.
    ring=nx.cycle_graph(6)
    ring=nx.relabel_nodes(ring,{i:'c'+str(i) for i in ring})
    for u in list(ring):
        ring.nodes[u].update(element='C',radicals=0,charge=0,source_map=0)
        for j in range(2):
            h=u+'h'+str(j);ring.add_node(h,element='H',radicals=0,charge=0,source_map=0);ring.add_edge(u,h,order=1)
    nx.set_edge_attributes(ring,1,'order')
    active={'c0','c2'}|{u for u in ring if u.startswith(('c0h','c2h'))}
    rg=RegionGraph(ring,active);v=rg.view();latex=render_component(rg.graph,rg.active,v)
    assert r'\Vert' in latex and '+' not in latex
    assert len(v['full_components'])==1 and len(v['ports'])==4
    result={'routes':len(d['routes']),'steps':total,'absorption_events_in_representatives':photo,
            'steps_with_actual_active_expansion':expansions,'snapshot_and_formula_checks':'passed','crosslinked_rendering':'passed',
            'checks':['partition coverage','actual boundary bonds','shared frozen connectivity','atom IDs and counts',
                      'local H counts','valence and radicals','unchanged frozen graphs','source energy/photon equality','formulas regenerated from graph']}
    (B/'region_expression_checks.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
    print('PASS',len(d['routes']),'routes',total,'steps;',expansions,'adaptive expansions; graph-derived formulas and crosslink rendering')
if __name__=='__main__':main()
