"""Audit PMMA-to-MMA searches and render their persistent A/F/port paths.

Only searches from the saturated protected PMMA model are accepted. A path
is grouped by its actual absorption and oxygen events after exact state-cycle
and exact token-subsequence replay; operating conditions are recorded
separately. No target intermediate is seeded or fabricated here.
"""
import argparse
import hashlib
import json
from collections import Counter,defaultdict
from copy import deepcopy
from pathlib import Path

import networkx as nx
from rdkit import Chem,RDLogger

from analyze_pbat import prune_cycles,risks
from bond_energy_model import BondEnergy
from ester_rules import EsterRules,mapped_species
from normalize_pbat_elementary import replay_stateful,state_labels,relevant_labels,render_stateful_fragments
from normalize_region_paths import check_valence
from photo_rules import PhotoRules
from polymer_boundary import components as boundary_components
from polymer_photo_search import inventory
from reaction_rules_v3 import molecule,STATE_POLICY
from region_graph import RegionGraph
from report_pbat_candidates import explain_flags
from report_pbat_elementary import (descriptor,graph,all_allowed,label_kind,edit_fingerprint,
    membership,special_membership,component_signature,oxygen_term,oxygen_in_ensemble,
    oxygen_count,oxygen_balance_text,endpoint_energy,delta_text,edit_text,
    EVENT_LABEL,OPERATION_LABEL,excitation_consumed)

B=Path(__file__).resolve().parent
RDLogger.DisableLog('rdApp.warning')
MMA_CANONICAL=Chem.MolToSmiles(Chem.MolFromSmiles('C=C(C)C(=O)OC'),canonical=True)
CONDITIONS={
    'pmma_dark_o0.json':('无光、无氧',False,False),
    'pmma_dark_o2.json':('无光、有氧',False,True),
    'pmma_light_o0.json':('有光、无氧',True,False),
    'pmma_light_o2.json':('有光、有氧',True,True),
}
GROUPS=[(False,False),(False,True),(True,False),(True,True)]
GROUP_LABELS={(False,False):'未吸光、O₂ 未参与',
              (False,True):'未吸光、有 O₂ 参与',
              (True,False):'发生吸光、O₂ 未参与',
              (True,True):'发生吸光、有 O₂ 参与'}
OXYGEN_LABELS={'X3Sigma_g-':'³O₂(X³Σg⁻)','a1Delta_g':'¹O₂(a¹Δg)',
               'b1Sigma_g+':'¹O₂(b¹Σg⁺)','unknown':'O₂（电子态待定）'}


def plain_canonical(smiles):
    m=molecule(smiles)
    for a in m.GetAtoms():a.SetAtomMapNum(0)
    return Chem.MolToSmiles(Chem.RemoveHs(m),canonical=True)


def mma_token(token,states):
    """Match only a separate, ordinary closed-shell neutral MMA molecule."""
    if not token.startswith('G|'):return False
    m=molecule(graph(token,states))
    if len(Chem.GetMolFrags(m))!=1:return False
    if any(a.GetFormalCharge() or a.GetNumRadicalElectrons() for a in m.GetAtoms()):return False
    if Counter(a.GetSymbol() for a in m.GetAtoms())!=Counter({'C':5,'H':8,'O':2}):return False
    return plain_canonical(graph(token,states))==MMA_CANONICAL


def initial_polymer(start,states):
    candidates=[t for t in start if t.startswith('G|') and any(a.GetSymbol()=='C' for a in molecule(graph(t,states)).GetAtoms())]
    if len(candidates)!=1:raise ValueError(('Expected one initial PMMA component',len(candidates)))
    return candidates[0]


def product_provenance(token,start,states,model):
    """Use source heavy-atom connectivity, not arbitrary repeat-unit labels."""
    product=molecule(graph(token,states));source=molecule(graph(initial_polymer(start,states),states))
    src={a.GetAtomMapNum():a for a in source.GetAtoms() if a.GetSymbol()!='H' and a.GetAtomMapNum()}
    if len(src)!=sum(a.GetSymbol()!='H' for a in source.GetAtoms()):
        raise ValueError('Initial PMMA heavy atoms require unique positive source maps')
    feed_oxygen={a.GetAtomMapNum() for t in start if oxygen_term(t,states) is not None
                 for a in molecule(graph(t,states)).GetAtoms() if a.GetAtomMapNum()}
    heavy=[a for a in product.GetAtoms() if a.GetSymbol()!='H']
    roles=model.get('roles',{})
    atom_rows=[]
    for a in heavy:
        mapping=a.GetAtomMapNum()
        where='初始 PMMA' if mapping in src else ('初始 O₂' if mapping in feed_oxygen else '待定')
        atom_rows.append({'element':a.GetSymbol(),'map':mapping,'source':where,
                          'model_role':roles.get(str(mapping),roles.get(mapping,'unknown'))})
    original_bonds=[];reconstructed=[];converted=[]
    for bond in product.GetBonds():
        a,b=bond.GetBeginAtom(),bond.GetEndAtom()
        if 'H' in (a.GetSymbol(),b.GetSymbol()):continue
        x,y=a.GetAtomMapNum(),b.GetAtomMapNum();old=None
        if x in src and y in src:
            found=source.GetBondBetweenAtoms(src[x].GetIdx(),src[y].GetIdx())
            if found is not None:old=int(found.GetBondTypeAsDouble())
        entry={'maps':sorted((x,y)),'elements':sorted((a.GetSymbol(),b.GetSymbol())),
               'initial_order':old,'product_order':int(bond.GetBondTypeAsDouble())}
        if old is None:reconstructed.append(entry)
        elif old!=entry['product_order']:converted.append(entry)
        else:original_bonds.append(entry)
    backbone=set(model.get('backbone_maps',[]))
    expected_double=[]
    for bond in product.GetBonds():
        a,b=bond.GetBeginAtom(),bond.GetEndAtom()
        if (a.GetSymbol()==b.GetSymbol()=='C' and bond.GetBondTypeAsDouble()==2 and
            {a.GetAtomMapNum(),b.GetAtomMapNum()}<=backbone):
            expected_double.append(sorted((a.GetAtomMapNum(),b.GetAtomMapNum())))
    local_release=(len(expected_double)==1 and not reconstructed and len(converted)==1 and
                   converted[0]['maps']==expected_double[0] and converted[0]['initial_order']==1)
    # This checks bond identity and side-group retention, even if repeat-unit
    # labels differ on the two adjacent backbone atoms.
    return {'atoms':atom_rows,'MMA_heavy_maps':sorted(a.GetAtomMapNum() for a in heavy),
            'backbone_double_bond_maps':expected_double,
            'preserved_heavy_bonds':original_bonds,'changed_heavy_bond_orders':converted,
            'new_heavy_bonds':reconstructed,'intact_local_repeat_skeleton':local_release,
            'interpretation':('原有相邻主链及甲基／酯侧基连接完整；重复单元标签可平移。'
                              if local_release else
                              'MMA 的双键不符合原相邻主链对的简单释放，或存在新连接／外源原子；须逐键检查，不能仅凭重复单元标签判为重排。')}


def oxygen_events(steps,states):
    chemical=[];energy_transfer=[];created=[]
    for j,e in enumerate(steps,1):
        kind=label_kind(e)[0]
        before=[oxygen_term(t,states) for t in e['reactant_tokens'] if oxygen_term(t,states) is not None]
        after=[oxygen_term(t,states) for t in e['product_tokens'] if oxygen_term(t,states) is not None]
        if before and kind not in ('photon_absorption','electronic_transition','energy_transfer','intersystem_crossing','fragment_separation'):
            chemical.append({'step':j,'family':e['family'],'reactant_terms':before,'product_terms':after})
        if before and (kind=='energy_transfer' or 'energy transfer' in e['family'].lower()):
            energy_transfer.append({'step':j,'family':e['family'],'reactant_terms':before,'product_terms':after})
        if after and not before:
            created.append({'step':j,'family':e['family'],'product_terms':after})
    return {'chemical':chemical,'energy_transfer':energy_transfer,'generated_oxygen':created,
            'participated':bool(chemical or energy_transfer)}


def oxygen_state_names(tokens,states):
    result=[]
    for t in tokens:
        term=oxygen_term(t,states)
        if term is not None:result.append(OXYGEN_LABELS.get(term,'O₂（'+str(term)+'）'))
        result += ['相关片段中的 O₂（电子态待定）']*oxygen_in_ensemble(t,states)
    return result


def cycle_rank(graphs):
    rank=0
    for s in graphs:
        m=molecule(s)
        rank+=m.GetNumBonds()-m.GetNumAtoms()+len(Chem.GetMolFrags(m))
    return rank


def reporting_kind(e):
    # The network stores conditional O2 sensitization under the more general
    # electronic_transition category. Its source family identifies the actual
    # event more precisely; preserve the source kind separately.
    if 'energy transfer' in e.get('family','').lower():return 'energy_transfer'
    return label_kind(e)[0]


def acyl_bond_note(e,model):
    if e['family'] not in ('sigma homolysis','excited carbonyl alpha cleavage'):return None
    roles={int(k):v for k,v in model.get('roles',{}).items()}
    for edit in e.get('physical_edits',[]):
        if (edit['before'],edit['after'])!=(1,0):continue
        maps=[e['source_atom_maps'][i] for i in edit['atoms']]
        pair={roles.get(m) for m in maps}
        if pair=={'ester_carbonyl','ester_oxygen'}:
            return '断裂的是酯的酰基 C—O 键（C—OCH₃），不是酰基 C—主链 C 键。'
        if 'ester_carbonyl' in pair and ('backbone_quaternary' in pair or 'backbone_methylene' in pair):
            return '断裂的是酰基 C—主链 C 键。'
    return None


def mapped_net_edits(p):
    changes={}
    for e in p['steps']:
        for edit in e.get('physical_edits',[]):
            maps=tuple(sorted(e['source_atom_maps'][i] for i in edit['atoms']))
            if 0 in maps or maps[0]==maps[1]:return None
            if maps in changes and changes[maps][1]!=edit['before']:return None
            changes[maps]=(changes[maps][0] if maps in changes else edit['before'],edit['after'])
    return tuple(sorted((maps,a,b) for maps,(a,b) in changes.items() if a!=b))


def replay_subsequence(start,steps,target):
    """Replay exact molecule/state tokens. A changed byproduct is allowed."""
    state=Counter(start)
    for e in steps:
        need=Counter(e['reactant_tokens'])
        if any(state[t]<n for t,n in need.items()):return None
        state.subtract(need)
        state.update(e['product_tokens'])
        state=+state
    return state if state[target]>0 else None


def reduced_subsequence(start,steps,target,states,cap=4096):
    """Minimize photons, O2 events, then steps *within this recorded sequence*.

    Paths sharing an identical complete token multiset have the same available
    future; the least-cost history suffices. When the frontier exceeds cap,
    use verifiable interval deletions instead and report optimization as
    incomplete. Neither case proves necessity across the whole reaction graph.
    """
    if cap<1:raise ValueError('frontier cap must be positive')
    oxygen=[int(oxygen_events([e],states)['participated']) for e in steps]
    # Values: (photon count, oxygen event count, length, original indices).
    frontier={tuple(sorted(start)):(0,0,0,())}
    overflow=False
    for i,e in enumerate(steps):
        updated=dict(frontier);need=Counter(e['reactant_tokens'])
        for token_tuple,cost in frontier.items():
            current=Counter(token_tuple)
            if any(current[t]<n for t,n in need.items()):continue
            current.subtract(need);current.update(e['product_tokens'])
            key=tuple(sorted((+current).elements()))
            candidate=(cost[0]+e.get('photons',0),cost[1]+oxygen[i],cost[2]+1,cost[3]+(i,))
            if key not in updated or candidate<updated[key]:updated[key]=candidate
        if len(updated)>cap:
            overflow=True
            break
        frontier=updated
    if not overflow:
        goals=[(cost,tokens) for tokens,cost in frontier.items() if target in tokens]
        if not goals:raise ValueError('No replayable target subsequence')
        cost,tokens=min(goals)
        indices=list(cost[3]);return [steps[i] for i in indices],indices,Counter(tokens),True
    # Keep a replayable route while deleting entire contiguous event blocks.
    # Multi-step photophysics can regenerate the original substrate and thus
    # cannot necessarily be removed one event at a time.
    indices=list(range(len(steps)))
    assert replay_subsequence(start,steps,target) is not None
    while True:
        options=[]
        for left in range(len(indices)):
            for right in range(left+1,len(indices)+1):
                rem=indices[left:right]
                trial=indices[:left]+indices[right:]
                if replay_subsequence(start,[steps[i] for i in trial],target) is None:continue
                gain=(sum(steps[i].get('photons',0) for i in rem),sum(oxygen[i] for i in rem),len(rem))
                options.append((gain,-left,trial))
        if not options:break
        indices=max(options)[2]
    selected=[steps[i] for i in indices]
    return selected,indices,replay_subsequence(start,selected,target),False


def audit(p):
    """Validate state/token replay, rule membership, inventory and energy."""
    states=p['states'];start=p['start'];state=list(start);energy=BondEnergy()
    expected=inventory(tuple(graph(t,states) for t in start));guards=set(p['model']['guard_maps'])
    total=0.;photons=0
    def potential(t):
        d=descriptor(t,states)
        return energy.electronic_species(d) if t.startswith(('E|','O|')) else energy.species(d['graph'])
    for j,e in enumerate(p['steps'],1):
        kind=label_kind(e)[0];ph=e.get('photons',0);photons+=ph
        assert ph in (0,1) and bool(ph)==(kind=='photon_absorption'),(j,'photon count')
        for tokens,graphs in ((e['reactant_tokens'],e['reactants']),(e['product_tokens'],e['products'])):
            assert len(tokens)==len(graphs)
            assert all(graph(t,states)==s for t,s in zip(tokens,graphs)),(j,'token/graph mismatch')
        assert inventory(tuple(e['reactants']))==inventory(tuple(e['products'])),(j,'event inventory')
        physical=e.get('physical_edits',e.get('edits',[]))
        assert not ({e['source_atom_maps'][i] for x in physical for i in x['atoms']} & guards),(j,'protected boundary')
        if ph:
            rule=PhotoRules(e['reactants'][0]);inf=rule.info(rule.initial)
            assert len(e['reactants'])==1 and e['reactant_tokens'][0].startswith('G|') and rule.can_absorb(rule.initial,inf)
            assert any('E|'+s['state_key'] in e['product_tokens'] and a['family']==e['family']
                       for s,a in rule.elementary_absorptions(rule.initial,inf)),(j,'absorption rule')
        if e.get('edits'):
            r=EsterRules('.'.join(e['reactants']));after=list(r.initial)
            for edit in e['edits']:
                k=r.ix(*edit['atoms']);assert after[k]==edit['before'],(j,edit);after[k]=edit['after']
            product=r.info(tuple(after));assert product is not None,(j,'invalid edited graph')
            assert product['key']==mapped_species('.'.join(e['products'])),(j,'product graph mismatch')
            if not ph and kind not in ('electronic_transition','energy_transfer','intersystem_crossing','fragment_separation'):
                if e['family'] in ('excited carbonyl alpha cleavage','excited peroxide O-O cleavage'):
                    valid=special_membership(e,states)
                else:
                    valid=membership(tuple(e['reactants']),product['key'],e.get('original_family',e['family']),
                                     edit_fingerprint(e.get('physical_edits')))
                    if not valid:valid=special_membership(e,states)
                assert valid,(j,'reaction family or physical center mismatch',e['family'])
        else:
            assert component_signature(e['reactants'])==component_signature(e['products']),(j,'state-only graph changed')
        check=energy.reaction(e['reactants'],e['products'],ph,
                              [potential(t) for t in e['reactant_tokens']],
                              [potential(t) for t in e['product_tokens']])
        for field in ('dH_bond_kJ_mol','dH_state_aware_kJ_mol'):
            x,y=check.get(field),e['energy'].get(field)
            assert (x is None and y is None) or (x is not None and y is not None and abs(x-y)<1e-7),(j,field,x,y)
        total+=check['dH_bond_kJ_mol']
        for t in e['reactant_tokens']:state.remove(t)
        state+=e['product_tokens']
        assert inventory(tuple(graph(t,states) for t in state))==expected,(j,'global inventory')
    assert photons==p['ph'] and p['target'] in state and mma_token(p['target'],states)
    end=endpoint_energy(start,state,states)
    assert abs(total-end['dH_bond_kJ_mol'])<1e-7,('non-telescoping energy',total,end)
    p['endpoint_energy']=end;p['end']=state


def source_chain_ports(model,core):
    """Keep actual polymer continuation distinct from movable A/F ports."""
    result=[]
    for j,port in enumerate(model.get('ports') or model.get('boundaries',[]),1):
        mapping=port.get('guard_backbone_map',port.get('anchor_map'))
        anchors=[u for u,a in core.nodes(data=True) if a.get('source_map')==mapping]
        if len(anchors)!=1:raise ValueError(('Original chain port anchor missing or ambiguous',mapping))
        result.append({'id':port.get('id','continuation_'+str(j)),
                       'side':port.get('side'),'anchor_map':mapping,'anchor_atom_id':anchors[0],
                       'continuation':port.get('continuation'),
                       'meaning':'original chain continuation; not a free end',
                       'source_metadata':port})
    return result


def normalize(p):
    """Replay chemistry on the full input graph; expose real support on demand."""
    states=p['states'];core,records=replay_stateful(p['start'],p['steps'],states)
    continuation_ports=source_chain_ports(p['model'],core)
    anchors={port['anchor_atom_id'] for port in continuation_ports}
    for rec in records:
        for c in rec['after_components']:
            if c['token']==p['target'] and set(c['ids']) & anchors:
                raise ValueError('Candidate MMA still contains an unexpanded polymer continuation port')
    guard={u for u,a in core.nodes(data=True) if a['source_map'] in set(p['model']['guard_maps'])}
    guard|={v for u in list(guard) for v in core.neighbors(u) if core.nodes[v]['element']=='H'}
    # Keep even spectator O2 visible. An entirely frozen small component is
    # not a frozen polymer port and must never render as an H radical.
    initial_oxygen={u for c in (records[0]['before_components'] if records else [])
                    if oxygen_term(c['token'],states) is not None for u in c['ids']}
    if initial_oxygen & guard:raise ValueError('Oxygen unexpectedly overlaps protected cap')
    region=RegionGraph(core,initial_oxygen,atom_budget=1000);initial=region.snapshot()
    initial['electronic_labels']=state_labels(records[0]['before_components'],core,states) if records else []
    expected_atoms=Counter(a['element'] for _,a in core.nodes(data=True));nodes=set(core)
    result=[];boundary_pending=False
    for j,rec in enumerate(records,1):
        e,ids=rec['edge'],rec['reactant_ids'];physical=e.get('physical_edits',e.get('edits',[]))
        actual={ids[i] for edit in physical for i in edit['atoms']}
        if actual & guard:raise ValueError(('Protected artificial end participates',j,sorted(actual&guard)))
        authored=list(physical)+list(e.get('electronic_representation_edits') or [])
        authored_pairs={tuple(sorted(ids[i] for i in edit['atoms'])) for edit in authored}
        resonance_display=[edit for edit in rec['edits']
                           if tuple(sorted((edit['a'],edit['b']))) not in authored_pairs]
        centers={ids[i] for i in e.get('event_center_atom_indices',[])}
        off=0;oxygen_ids=set()
        for t,s in zip(e['reactant_tokens'],e['reactants']):
            n=molecule(s).GetNumAtoms()
            if oxygen_term(t,states) is not None:oxygen_ids.update(ids[off:off+n])
            off+=n
        required={u for edit in rec['edits'] for u in (edit['a'],edit['b'])}|set(rec['attrs'])|actual|centers|oxygen_ids
        required.update(ids[i] for edit in e.get('resonance_edits',[]) for i in edit['atoms'])
        # Once MMA is released, show its complete molecular structure rather
        # than disguising the methoxy or carbonyl O behind frozen ports.
        for c in rec['after_components']:
            if c['token']==p['target'] and p['target'] in e['product_tokens']:
                required.update(c['ids'])
        if required & guard:raise ValueError(('window_insufficient: representation touches protected end',j))
        vicinity=required|{v for u in required for v in region.graph.neighbors(u)}
        boundary=bool(vicinity & guard) or bool(e.get('resonance_requires_boundary_expansion'))
        boundary_pending|=boundary
        # Keep PMMA's side groups legible wherever a quaternary backbone atom
        # enters the real local context. This only exposes currently connected
        # atoms; it never adds bonds, capping hydrogens or reactive sites.
        roles={int(k):v for k,v in p['model'].get('roles',{}).items()}
        for q in list(vicinity-guard):
            if roles.get(region.graph.nodes[q]['source_map'])!='backbone_quaternary':continue
            for side in region.graph.neighbors(q):
                role=roles.get(region.graph.nodes[side]['source_map'])
                if side in guard or role not in ('pendant_methyl','ester_carbonyl'):continue
                vicinity.add(side)
                if role=='ester_carbonyl':
                    for o in region.graph.neighbors(side):
                        if o in guard or region.graph.nodes[o]['element']!='O':continue
                        vicinity.add(o)
                        if roles.get(region.graph.nodes[o]['source_map'])=='ester_oxygen':
                            vicinity.update(v for v in region.graph.neighbors(o)
                                            if v not in guard and roles.get(region.graph.nodes[v]['source_map'])=='methoxy_carbon')
        expansion=region.ensure_support(vicinity-guard,context_radius=0)
        if expansion['status']!='ready':raise ValueError(('window_insufficient',j,expansion))
        expansion['protected_boundary_pending']=boundary
        before=region.snapshot();before['electronic_labels']=state_labels(rec['before_components'],region.graph,states)
        lhs=render_stateful_fragments(region.graph,region.active,before['partition'],ids,before['electronic_labels'])
        resonance_lhs=[]
        if e.get('resonance_edits'):
            resonance=deepcopy(region.graph);rule=EsterRules('.'.join(e['reactants']));form=list(rule.initial)
            for edit in e['resonance_edits']:
                a,b=edit['atoms'];k=rule.ix(a,b)
                if form[k]!=edit['before']:raise ValueError(('Reactant resonance precondition',j,edit))
                form[k]=edit['after'];u,v=ids[a],ids[b]
                if edit['after']:resonance.add_edge(u,v,order=edit['after'])
                elif resonance.has_edge(u,v):resonance.remove_edge(u,v)
            raw=rule.raw(tuple(form))
            for k,u in enumerate(ids):
                resonance.nodes[u]['charge']=raw['q'][k];resonance.nodes[u]['radicals']=raw['r'][k]
            check_valence(resonance)
            resonance_lhs=render_stateful_fragments(resonance,region.active,before['partition'],ids,before['electronic_labels'])
        done=region.apply(rec['edits'],rec['attrs'],required=required,context_radius=0)
        if done['status']!='ready':raise ValueError((j,done))
        assert set(region.graph)==nodes and not region.active&guard
        assert Counter(a['element'] for _,a in region.graph.nodes(data=True))==expected_atoms
        assert all(all(region.graph.nodes[u][k]==rec['after_core'].nodes[u][k]
                       for k in ('element','charge','radicals','source_map')) for u in nodes)
        actual_bonds={tuple(sorted((u,v))):a['order'] for u,v,a in region.graph.edges(data=True)}
        target_bonds={tuple(sorted((u,v))):a['order'] for u,v,a in rec['after_core'].edges(data=True)}
        assert actual_bonds==target_bonds,(j,'full graph mismatch')
        check_valence(region.graph)
        after=region.snapshot();after['electronic_labels']=state_labels(rec['after_components'],region.graph,states)
        rhs=render_stateful_fragments(region.graph,region.active,after['partition'],ids,after['electronic_labels'])
        result.append({'step':j,'family':e['family'],'event_kind':reporting_kind(e),
            'source_event_kind':e.get('event_kind'),
            'event_operations':e.get('event_operations',[]),'photons':e.get('photons',0),'energy':e['energy'],
            'excitation_bond_maps':e.get('excitation_bond_maps',[]),
            'acyl_bond_note':acyl_bond_note(e,p['model']),
            'source_excitation_consumed':excitation_consumed(e,states),
            'reactants_latex':lhs,'products_latex':rhs,'source_order_atom_ids':ids,
            'reactant_resonance_latex':resonance_lhs,
            'source_physical_edits':physical,'source_resonance_edits':e.get('resonance_edits',[]),
            'source_electronic_representation_edits':e.get('electronic_representation_edits',[]),
            'display_resonance_edits':resonance_display,
            'before_states':relevant_labels(before['electronic_labels'],ids),
            'after_states':relevant_labels(after['electronic_labels'],ids),
            'before':before,'after':after,'edits':rec['edits'],'expanded':expansion})
    assert sum(x['photons'] for x in result)==p['ph']
    final=region.snapshot();labels=state_labels(records[-1]['after_components'],region.graph,states) if records else []
    finals=render_stateful_fragments(region.graph,region.active,final['partition'],set(region.graph),labels)
    return {'title':p['title'],'source_file':p['file'],'source_index':p['index'],
            'photons':p['ph'],'O2_net_consumed':p['O2_net'],'O2_participation':p['oxygen'],
            'MMA_provenance':p['MMA_provenance'],'endpoint_energy':p['endpoint_energy'],
            'original_chain_ports':continuation_ports,'boundary_resolution':p.get('boundary_resolution'),
            'guard_atom_ids':sorted(guard),'protected_boundary_pending':boundary_pending,
            'initial':initial,'steps':result,'final_components_latex':finals}


def read_runs(extra=()):
    runs=[];specs=[(B/name,label,light,oxygen) for name,(label,light,oxygen) in CONDITIONS.items()]
    for candidate in extra:
        file=Path(candidate)
        if not file.is_absolute() and not file.is_file():file=B/file
        if not file.is_file():raise ValueError(('Supplemental search result missing',str(file)))
        data=json.loads(file.read_text(encoding='utf-8'));s=data['settings']
        light=bool(s.get('max_photons',0));oxygen=bool(s.get('oxygen_molecules',0))
        label=next(label for label,l,o in CONDITIONS.values() if l==light and o==oxygen)
        specs.append((file,label,light,oxygen))
    for file,label,light,oxygen in specs:
        filename=file.name
        if not file.is_file():raise ValueError(('Search result missing',filename))
        data=json.loads(file.read_text(encoding='utf-8'))
        if data.get('substrate')!='PMMA' or data.get('complete') is not True:
            raise ValueError(('Wrong substrate or incomplete search',filename))
        if data.get('mandatory_intermediates') or data.get('seed_intermediates') or not data.get('no_DFT'):
            raise ValueError(('Input is seeded or uses unsupported methods',filename))
        ports=data.get('model',{}).get('ports',[])
        if (len(ports)<2 or len({x.get('id') for x in ports})!=len(ports)
            or len({x.get('anchor_map') for x in ports})!=len(ports)
            or not data.get('boundary_policy')):
            raise ValueError(('Missing or ambiguous explicit continuation-port policy',filename))
        hashes=data.get('source_sha256')
        if not hashes:raise ValueError(('Missing source hashes',filename))
        stale=[name for name,sha in hashes.items() if not (B/name).is_file() or hashlib.sha256((B/name).read_bytes()).hexdigest()!=sha]
        if stale:raise ValueError(('Search code changed; rerun required',filename,stale))
        states=data['electronic_states'];start=data['start']
        initial_polymer(start,states)
        found_oxygen=oxygen_count(start,states)>0
        if found_oxygen!=oxygen:raise ValueError(('Starting O2 conflicts with condition',filename))
        runs.append((file,data,label,light,oxygen))
    return runs


def collect(runs):
    candidates=[];summary={}
    for file,data,label,light,oxygen in runs:
        states=data['electronic_states'];start=data['start'];counts=Counter()
        for index,rec in enumerate(data['paths']):
            observed=rec['steps']
            if not all_allowed(start,observed,states):raise ValueError((file.name,index,'state policy'))
            steps,removed=prune_cycles(start,observed);current=list(start)
            for e in steps:
                for t in e['reactant_tokens']:current.remove(t)
                current+=e['product_tokens']
            targets=[t for t in current if mma_token(t,states)]
            recorded=rec.get('MMA_token')
            if recorded in targets:targets=[recorded]
            if not targets:raise ValueError((file.name,index,'no ordinary free MMA'))
            for target in targets:
                chosen,indices,final,optimal=reduced_subsequence(start,steps,target,states)
                final_tokens=[t for t,n in final.items() for _ in range(n)]
                photons=sum(x.get('photons',0) for x in chosen)
                if photons and not light:raise ValueError(('Absorption in dark run',file.name,index))
                oe=oxygen_events(chosen,states)
                if oe['participated'] and not oxygen:raise ValueError(('O2 in oxygen-free run',file.name,index))
                key=(bool(photons),oe['participated']);counts[GROUP_LABELS[key]]+=1
                origins=product_provenance(target,start,states,data['model'])
                ports=data['model'].get('ports',[])
                classified=boundary_components(graph(target,states),ports)
                if len(classified)!=1 or classified[0]['kind']!='complete_species':
                    raise ValueError(('MMA has an open polymer continuation port',file.name,index))
                resolution=dict(rec.get('boundary_resolution') or {})
                if resolution.get('target',{}).get('status')!='target':
                    raise ValueError(('MMA lacks a successful continuation-port identity check',file.name,index))
                # A valid token subsequence can change spectator byproducts.
                # Reclassify *its* terminal components, not the original path's.
                resolution['final_components']=[{'token':t,'components':boundary_components(graph(t,states),ports)}
                                                for t in final_tokens]
                resolution['finite_window_replay']=resolution.get('finite_window_replay','pending')
                flags=risks(chosen)
                if any((h.get('transition_cycle_size') or 99)<=4 for e in chosen for h in e.get('H_transfers',[])):
                    flags.append('short H-transfer transition')
                if any(e['family']=='sigma homolysis' and
                       any(sum(a.GetNumRadicalElectrons() for a in molecule(s).GetAtoms())>0 for s in e['reactants']) and
                       any(sum(a.GetNumRadicalElectrons() for a in molecule(s).GetAtoms())>=2 for s in e['products'])
                       for e in chosen):
                    flags.append('开壳层再均裂产生双自由基；即时配对与驻留时间待验证')
                if any(any(a.GetSymbol()=='O' and
                               sum(n.GetSymbol()=='O' for n in a.GetNeighbors())>=2
                               for a in molecule(s).GetAtoms())
                       for e in chosen for s in e['products']):
                    flags.append('含连续 O—O—O 结构；其形成的自旋面、势垒和稳定性待验证')
                if any(cycle_rank(e['products'])>cycle_rank(e['reactants']) for e in chosen):
                    flags.append('形成新的环结构；成环构象、应变和势垒待验证')
                if any(e['family']=='radical addition to pi bond' and len(e['reactants'])>1 for e in chosen):
                    flags.append('自由基加成需要分离片段相遇；浓度、扩散与笼效应待验证')
                if any(excitation_consumed(e,states) and
                       e['family'] not in ('excited carbonyl alpha cleavage','excited peroxide O-O cleavage')
                       for e in chosen):
                    flags.append('通用拓扑改键作用于形式激发双自由基；对应激发态势能面可达性待验证')
                if any(e.get('resonance_requires_boundary_expansion') for e in chosen):flags.append('resonance crosses guarded boundary; expansion pending')
                if any(oxygen_term(t,states)=='unknown' or oxygen_in_ensemble(t,states) for t in final_tokens):flags.append('new oxygen electronic state pending')
                original_numbers={id(e):i+1 for i,e in enumerate(observed)}
                p={'file':file.name,'condition':label,'light_enabled':light,'oxygen_enabled':oxygen,'index':index,
                   'model':data['model'],'start':start,'states':states,'settings':data['settings'],
                   'boundary_resolution':resolution,
                   'steps':chosen,'target':target,'ph':photons,'oxygen':oe,'group':GROUP_LABELS[key],
                   'MMA_provenance':origins,'flags':sorted(set(flags)),
                   'original_step_numbers':[original_numbers[id(steps[i])] for i in indices],
                   'original_count':len(observed),'original_photons':sum(x.get('photons',0) for x in observed),
                   'removed_exact_cycles':removed,'subsequence_optimization_complete':optimal,
                   'O2_net':oxygen_count(start,states)-oxygen_count(final_tokens,states),
                   'net_bond_energy':sum(x['energy']['dH_bond_kJ_mol'] for x in chosen)}
                candidates.append(p)
        record={'file':file.name,'expanded':data.get('expanded'),
                'observed_candidates':len(data['paths']),'after_molecular_dependency_group_counts':dict(counts),
                'stop_reason':data.get('stop_reason'),'history':data.get('history',[]),
                'original_class_counts':data.get('class_counts',{}),
                'boundary_resolution_counts':data.get('boundary_resolution_counts',{}),
                'boundary_deferred_count':len(data.get('boundary_deferred',[])),
                'boundary_policy':data.get('boundary_policy'),'settings':data['settings']}
        if label not in summary:
            summary[label]={**record,'runs':[record]}
        else:
            group=summary[label];group['runs'].append(record)
            group['expanded']+=record['expanded'];group['observed_candidates']+=record['observed_candidates']
            group['after_molecular_dependency_group_counts']=dict(Counter(group['after_molecular_dependency_group_counts'])+counts)
            group['stop_reason']='multiple bounded searches'
    return candidates,summary


def select(paths,max_per_group=2):
    def decomposition_key(p):
        """Deduplicate an immediately collapsing bond scission/recombination.

        This is a display equivalence only when the mapped net physical bond
        edits and all other named steps match a direct beta scission. Hydrogen
        maps are deliberately not guessed; ambiguous cases remain separate.
        """
        net=mapped_net_edits(p);families=[e['family'] for e in p['steps']]
        if net is None:return None
        normalized=[];i=0
        while i<len(families):
            if families[i:i+2]==['sigma homolysis','radical recombination']:
                normalized.append('beta scission');i+=2
            else:normalized.append(families[i]);i+=1
        return tuple(normalized),net,tuple(p['MMA_provenance']['MMA_heavy_maps'])
    def has_atomic_h(p):
        return sum(any(molecule(g).GetNumAtoms()==1 and molecule(g).GetAtomWithIdx(0).GetSymbol()=='H'
                       for g in e['products']) for e in p['steps'])
    def quality(p):
        initial_photo_delay=next((i for i,e in enumerate(p['steps']) if e.get('photons',0)),0)
        return (sum('boundary' in f for f in p['flags']),has_atomic_h(p),initial_photo_delay,
                sum('small/bridged' in f or 'one-center' in f or 'short H-transfer' in f or '双自由基' in f or 'O—O—O' in f or '环结构' in f or '分离片段相遇' in f for f in p['flags']),
                len(p['steps']),sum(max(0,e['energy']['dH_bond_kJ_mol']) for e in p['steps']),p['file'],p['index'])
    chosen=[];groups=defaultdict(list)
    for p in paths:groups[(bool(p['ph']),p['oxygen']['participated'])].append(p)
    for group in GROUPS:
        seen=set();seen_decompositions=set();n=0
        for p in sorted(groups[group],key=quality):
            sig=tuple(e['family'] for e in p['steps'])
            if sig in seen:continue
            net=decomposition_key(p)
            if net is not None and net in seen_decompositions:continue
            seen.add(sig)
            if net is not None:seen_decompositions.add(net)
            chosen.append(p);n+=1
            if n>=max_per_group:break
    return chosen


def reference_text(e):
    ref=e.get('evidence') or e.get('reference') or e.get('source_reference')
    if not ref:return '具体计算化学依据待定'
    if not isinstance(ref,dict):return str(ref)
    links=[f'[{d}](https://doi.org/{d})' for d in ref.get('doi',[])]
    links += [f'[模型研究 {i}]({u})' for i,u in enumerate(ref.get('url',[]),1)]
    scope=ref.get('reference_scope') or ref.get('scope')
    return '；'.join((['、'.join(links)] if links else [])+([str(scope)] if scope else [])) or '具体计算化学依据待定'


def replayable_conditions(p,runs):
    """Test the selected sequence against each actual condition's start set.

    This is a replay on identical source atom maps with the light toggle, not
    a claim that every finite search found or sampled the sequence.
    """
    result=[]
    for _,data,label,light,_ in runs:
        if p['ph'] and not light:continue
        if label not in result and replay_subsequence(data['start'],p['steps'],p['target']) is not None:
            result.append(label)
    return result


def apply_boundary_replay(paths,file):
    """Attach independently re-enumerated selected subsequences by hash."""
    audit_bytes=Path(file).read_bytes();audit_sha256=hashlib.sha256(audit_bytes).hexdigest()
    checks=json.loads(audit_bytes.decode('utf-8'))
    script=B/'check_pmma_boundary_extension.py'
    expected_script=hashlib.sha256(script.read_bytes()).hexdigest()
    bykey={(Path(x['source']).name,x['path_index'],tuple(x.get('source_step_numbers',[]))):x
           for x in checks.get('routes',[])}
    for p in paths:
        key=(p['file'],p['index'],tuple(p['original_step_numbers']))
        result=bykey.get(key)
        if result is None:continue
        source_hash=hashlib.sha256((B/p['file']).read_bytes()).hexdigest()
        if result.get('source_sha256')!=source_hash or result.get('replay_script_sha256')!=expected_script:
            raise ValueError(('Stale finite-window replay verification',key))
        if result.get('status')=='passed' and not all(result.get(k) for k in
           ('same_mapped_MMA','no_cap_reaction','mapped_atom_inventory_conserved',
            'photon_count_unchanged','all_formal_bond_energies_equal')):
            raise ValueError(('Incomplete finite-window verification',key))
        p['boundary_resolution']['finite_window_replay']={**result,'audit_file':Path(file).name,
                                                         'audit_file_sha256':audit_sha256}


def boundary_replay_text(value):
    if not isinstance(value,dict):return '待定。'
    if value.get('status')=='passed':
        return '通过：两侧各接入一个真实重复单元，逐事件重新枚举并核对映射、光子数和形式键能；这不是无限链穷尽搜索。'
    return '未通过：'+str(value.get('error','原因待核查'))+'。'


def annotate_light_dark_pairs(paths):
    for p in paths:p['same_net_physical_edits_as']=[]
    for i,p in enumerate(paths):
        net=mapped_net_edits(p)
        if net is None:continue
        for j,q in enumerate(paths):
            if i==j or bool(p['ph'])==bool(q['ph']):continue
            if p['oxygen']['participated']!=q['oxygen']['participated']:continue
            if p['target']!=q['target'] or net!=mapped_net_edits(q):continue
            p['same_net_physical_edits_as'].append({'path_number':j+1,'file':q['file'],'index':q['index'],
                'meaning':'Same mapped net physical bond edits; initiation, electronic states and kinetic feasibility are separate.'})


def write(runs,summary,selected,out,json_out,region_out):
    annotate_light_dark_pairs(selected)
    audits={p['boundary_resolution'].get('finite_window_replay',{}).get('audit_file_sha256')
            for p in selected if isinstance(p['boundary_resolution'].get('finite_window_replay'),dict)}
    audits.discard(None)
    if len(audits)>1:raise ValueError('Selected routes have mismatched audit files')
    audit_sha=next(iter(audits),None)
    lines=['# PMMA 在四种光／氧条件下生成 MMA：候选路径','',
        '四种工况使用同一个受保护的饱和 PMMA 有限邻域，目标是独立的中性 MMA 分子；起始 PMMA 不含自由基，也不预置必经中间体。',
        r'链段参考：$\cdots{-}CH_2{-}C(CH_3)(C(=O)OCH_3){-}CH_2{-}C(CH_3)(C(=O)OCH_3){-}\cdots$。',
        '初始模型边界的续链口表示真实聚合链继续，不是游离端基；链内均裂后产生的新断端是实际产物，可继续反应。',
        '涉及原始续链口的候选小分子须真实延链再判身份；A/F 活动范围扩展只改变显示，不能代替接入真实续链的检验。',
        '这里的续链接入适配器只覆盖线性 PMMA 的两个独立续链口；交联网络中多个口可能连接同一外部网络，整体扩展仍待实现。',
        '有光、有氧是允许的外部条件；逐条路径按实际吸光和 O₂ 参与分组。无光子路径可同样存在于允许光照的工况。',
        'A 表示活动区，Fᵢ 表示保留原连接的冻结片段，pⱼ 是真实跨界键；遇到所需结构时按实际连接扩展，不凭空产生封端。',
        '组分标为 complete_species 仅指没有开放续链口；若令牌仍为 E，电子态或片段分离仍待定，不代表已证明稳定。',
        '吸光、电子态转换、转移与断键单独记录；协同改键属于同一候选事件。激发态精确能量和 PMMA 波段缺数据时标待定。',
        '键能差为工程平均键能模型，既不是势垒，也不是光子能量；温度、速率、构象、固相形貌与自旋面均未求解。',
        '按原物料重放原候选事件的子序列，在该序列内优先减少吸光次数、O₂ 参与和步骤；完整分子令牌与电子态必须匹配。',
        '相同 PMMA 再生后的无关吸光／传能前缀可以整段删除；同一长链上的远端变化可能保留，因此 O₂ 参与不等于已证明局部必需。',
        '这不是对整个反应网络做光子数下界或机理必要性的证明；优化若超过状态上限，改用可重放区段删除并标明未完成。',
        '各路径的“可重放工况”从对应初态的原子映射物料出发核验，并检查有无光；表示规则允许，不能等同于有限搜索均已命中。',
        '本次无 DFT、无组成比例或产率预测；重复预算搜索的记录数可能重复，不可直接当作产率。','',
        '## 四工况搜索记录','']
    for name in CONDITIONS.values():
        label=name[0];s=summary[label]
        lines.append(f"- {label}：扩展 {s['expanded']} 个状态，记录 {s['observed_candidates']} 条候选；停止原因 `{s['stop_reason']}`；裁剪后的实际吸光/O₂ 分类 `{json.dumps(s['after_molecular_dependency_group_counts'],ensure_ascii=False)}`。")
        for run in s['runs']:
            lines.append(f"  - `{run['file']}`：扩展 {run['expanded']}，记录 {run['observed_candidates']}，停止原因 `{run['stop_reason']}`。")
    lines+=['','命中范围受束宽、深度、局部候选数和有限模型限制；未发现不代表过程不可能。','']
    exported=[];normalized=[];previous=None
    for i,p in enumerate(selected,1):
        audit(p);p['title']=f"{p['group']} / 典型 {i}"
        p['replayable_conditions']=replayable_conditions(p,runs)
        n=normalize(p);normalized.append(n)
        if p['group']!=previous:lines+=['',f"## {p['group']}"];previous=p['group']
        end=p['endpoint_energy'];origin=p['MMA_provenance'];fates=p['oxygen']
        lines += ['',f"### 路径 {i}",f"来源：`{p['file']}` 的第 {p['index']+1} 条（JSON 索引 {p['index']}）；工况：{p['condition']}；吸光 {p['ph']} 次；{oxygen_balance_text(p['O2_net'])}。",
            '可重放工况：'+'、'.join(p['replayable_conditions'])+'。',
            f"O₂ 化学参与步骤：`{json.dumps(fates['chemical'],ensure_ascii=False)}`；O₂ 能量转移：`{json.dumps(fates['energy_transfer'],ensure_ascii=False)}`。",
            f"MMA 重原子来源：`{json.dumps(origin['atoms'],ensure_ascii=False)}`。{origin['interpretation']}",
            f"MMA 原有主链双键来源映射：`{origin['backbone_double_bond_maps']}`；新重原子连接：`{origin['new_heavy_bonds']}`。",
            f"整体形式键能差 {delta_text(end.get('dH_bond_kJ_mol'))} kJ/mol；计入已知态修正后的整体差 {delta_text(end.get('dH_state_aware_kJ_mol'))} kJ/mol。",
            f"原始 {p['original_count']} 步/{p['original_photons']} 光子；展示 {len(p['steps'])} 步/{p['ph']} 光子；原步号 `{p['original_step_numbers']}`。",
            '最终全部组分：$$'+' + '.join(n['final_components_latex'])+'$$']
        if p['same_net_physical_edits_as']:
            numbers='、'.join(str(x['path_number']) for x in p['same_net_physical_edits_as'])
            lines.append(f'与路径 {numbers} 的映射净物理改键相同，但吸光／引发事件和末态电子赋值不同；不能据此认定二者势垒或几率相同。')
        if not p['subsequence_optimization_complete']:
            lines.append('**子序列优化达到上限，仅完成可回放区段删除；光／氧必要性待定。**')
        if p['flags']:lines.append('待核查：'+'；'.join(explain_flags(p['flags']))+'。')
        ports=n['original_chain_ports']
        lines.append('原始续链口：'+'；'.join(f"{x['side']} 侧锚点映射 {x['anchor_map']}" for x in ports)+'。')
        boundary=p['boundary_resolution']
        lines.append('MMA 身份检查：无未展开续链口，判为完整小分子；该目标本体无需因续链口而延链。')
        lines.append('整条路径两侧接入真实链段后的逐步复核：'+boundary_replay_text(boundary['finite_window_replay']))
        end_oxygen=oxygen_state_names(p['end'],p['states'])
        if end_oxygen:lines.append('末态分子氧电子态：'+'、'.join(end_oxygen)+'。')
        replay=boundary['finite_window_replay']
        if n['protected_boundary_pending'] and not (isinstance(replay,dict) and replay.get('status')=='passed'):
            lines.append('**邻接原始续链口，需要扩展真实链段核查。**')
        lines.append('')
        for j,(e,view) in enumerate(zip(p['steps'],n['steps']),1):
            kind=EVENT_LABEL.get(reporting_kind(e),reporting_kind(e));en=e['energy']
            lines += [f"{j}. **{kind}**（`{e['family']}`；原步 {p['original_step_numbers'][j-1]}）",
                      '   $$'+' + '.join(view['reactants_latex'])+r'\longrightarrow '+' + '.join(view['products_latex'])+'$$',
                      f"   吸光 {e.get('photons',0)} 次；形式键能差 {delta_text(en.get('dH_bond_kJ_mol'))}；计入已知态修正的差 {delta_text(en.get('dH_state_aware_kJ_mol'))} kJ/mol。"]
            if view['reactant_resonance_latex']:
                lines.append('   物理改键采用的等价反应物共振式（不是额外反应）：$$'+' + '.join(view['reactant_resonance_latex'])+'$$')
            if e.get('event_operations'):
                operations=['energy_transfer'] if reporting_kind(e)=='energy_transfer' else e['event_operations']
                lines.append('   操作：'+'、'.join(OPERATION_LABEL.get(x,x) for x in operations)+'。')
            if e.get('physical_edits'):lines.append('   真实改键：'+edit_text(e,e['physical_edits'])+'。')
            if view.get('acyl_bond_note'):lines.append('   '+view['acyl_bond_note'])
            if e.get('electronic_representation_edits'):lines.append('   电子图示变化：'+edit_text(e,e['electronic_representation_edits'])+'。')
            before_o=oxygen_state_names(e['reactant_tokens'],p['states']);after_o=oxygen_state_names(e['product_tokens'],p['states'])
            if before_o or after_o:
                lines.append('   本步分子氧电子态：'+('、'.join(before_o) or '无')+' → '+('、'.join(after_o) or '无')+'。')
            if view['display_resonance_edits']:
                lines.append('   端点显示包含共振重绘；图中额外键级变化不是新增反应步骤，实际改键以上述清单为准。')
            if e.get('photons'):lines.append('   具体吸收波段与激发态能量：待定。')
            if e['family']=='carbonyl diradical excitation':
                lines.append('   C/O 双自由基是形式激发图示，羰基 σ 连接仍在。')
            if e['family'] in ('beta scission','excited carbonyl alpha cleavage') and view['source_excitation_consumed']:
                label='β 裂解' if e['family']=='beta scission' else '羰基 α 断键'
                lines.append(f'   这是形式激发双自由基上的 {label}候选；PMMA 酯激发态势能面可达性待定，不标作已证实的 Norrish I/II。该形式键能差不是真实反应焓。')
            if p['ph'] and e['family']=='H atom abstraction':
                lines.append('   片段之间的供氢构象、相遇和扩散待定。')
            if e.get('resonance_requires_boundary_expansion'):lines.append('   **共振触及保护边界，须扩窗。**')
            lines.append('   依据：'+reference_text(e)+'。');lines.append('')
        used=set(p['start'])|{t for e in p['steps'] for t in e['reactant_tokens']+e['product_tokens']}
        item={k:v for k,v in p.items() if k!='states'}
        item['states']={t:descriptor(t,p['states']) for t in sorted(used) if t.startswith(('E|','O|'))}
        exported.append({'title':p['title'],'condition':p['condition'],
            'source_kind':p['group'],'actual_photons':p['ph'],
            'oxygen_involved':p['oxygen']['participated'],
            'replayable_conditions':p['replayable_conditions'],'path':item,'normalized':n})
    missing=[GROUP_LABELS[k] for k in GROUPS if not any((bool(p['ph']),p['oxygen']['participated'])==k for p in selected)]
    if missing:lines+=['','本轮没有选出的实际参与类别：'+'；'.join(missing)+'。这表示有限搜索未命中，并不排除这些机制。']
    if audit_sha:lines+=['',f'逐步扩链复核记录：`pmma_boundary_extension_audit.json`；SHA256：`{audit_sha}`。']
    out.write_text('\n'.join(lines)+'\n',encoding='utf-8')
    json_out.write_text(json.dumps({'substrate':'PMMA','target':'MMA','no_DFT':True,'state_policy':STATE_POLICY,
        'summary':summary,'boundary_audit_sha256':audit_sha,'routes':exported},ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    region_out.write_text(json.dumps({'substrate':'PMMA','target':'MMA','no_DFT':True,
        'scope':'Protected finite PMMA graph; persistent active/frozen representation.',
        'summary':summary,'boundary_audit_sha256':audit_sha,'routes':normalized},ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print('PASS',len(selected),'representatives',sum(len(p['steps']) for p in selected),'steps',flush=True)


def main():
    ap=argparse.ArgumentParser();ap.add_argument('--out',type=Path,default=B/'pmma_mma_comparison.md')
    ap.add_argument('--json-out',type=Path,default=B/'pmma_mma_comparison.json')
    ap.add_argument('--region-out',type=Path,default=B/'pmma_mma_region_paths.json')
    ap.add_argument('--extra',type=Path,action='append',default=[],help='additional completed unseeded free-search JSON')
    ap.add_argument('--boundary-replay',type=Path,help='hash-verified guided continuation replays for displayed subsequences')
    ap.add_argument('--max-per-group',type=int,default=2);a=ap.parse_args()
    if a.max_per_group<1:ap.error('--max-per-group must be positive')
    runs=read_runs(a.extra);paths,summary=collect(runs);chosen=select(paths,a.max_per_group)
    if a.boundary_replay:
        apply_boundary_replay(chosen,a.boundary_replay)
        missing=[(p['file'],p['index']) for p in chosen
                 if not isinstance(p['boundary_resolution'].get('finite_window_replay'),dict)
                 or p['boundary_resolution']['finite_window_replay'].get('status')!='passed']
        if missing:raise ValueError(('Selected routes lack passing finite-window replay',missing))
    write(runs,summary,chosen,a.out,a.json_out,a.region_out)


if __name__=='__main__':main()
