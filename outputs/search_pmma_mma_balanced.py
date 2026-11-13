"""PMMA search with event-family-balanced frontier selection.

This changes candidate prioritization only. It does not require or seed any
species, reaction family, intermediate, light event, or oxygen participation.
See the base search's finite-window and electronic-state limitations.
"""
import argparse
from collections import Counter, defaultdict
import json
from pathlib import Path

from rdkit import RDLogger
import search_pmma_mma as base

TRACE = []


def chemical_event(edge):
    return (edge.get('physical_event') is not False and
            edge.get('event_kind') not in ('photon_absorption',
                                           'electronic_transition',
                                           'fragment_separation'))


def event_identity(edge):
    if edge is None:
        return ('none', (), ())
    return (edge['family'], tuple(edge.get('reaction_subtype', ())),
            tuple(sorted(str(s.get('kind')) for s in edge.get('reactant_states', ()))))


def path_family(path, state, net):
    absorption = next((i for i,e in enumerate(path) if e.get('photons',0)), None)
    before = path if absorption is None else path[:absorption]
    after = () if absorption is None else path[absorption+1:]
    first_before = next((e for e in before if chemical_event(e)), None)
    first_after = next((e for e in after if chemical_event(e)), None)
    a, b = event_identity(first_before), event_identity(first_after)
    pending = tuple(sorted((str(net.descriptor(t).get('kind')),
                            str(net.descriptor(t).get('manifold')))
                           for t in state if t.startswith('E|')))
    # The main bucket is family-level, so different locations/subtypes of a
    # numerous family cannot fill the beam before other families get a turn.
    family = (a[0], b[0], b[2])
    subfamily = (a[1:], b[1:], pending)
    return family, subfamily


def balanced_frontier(net, values, beam, native):
    strata = defaultdict(lambda: defaultdict(lambda: defaultdict(list)))
    candidate_counts = Counter()
    for value in values:
        state,path,photons,oxygen_used,_ = value
        feature = base.structural_feature(net,state,native)
        family,subfamily = path_family(path,state,net)
        stratum = (photons,bool(oxygen_used))
        strata[stratum][family][subfamily].append((value,feature))
        candidate_counts[(stratum,family)] += 1

    def score(item):
        value,feature=item
        energy=sum(max(0,e['energy']['dH_bond_kJ_mol']) for e in value[1])
        return (feature['distance']+2*feature['atomic_fragments']+
                .12*feature['formal_unpaired_total']+.0007*energy,
                len(value[1]),value[0])

    selected=[];selected_counts=Counter()
    for stratum in sorted(strata):
        families=strata[stratum]
        for subfamilies in families.values():
            for group in subfamilies.values():group.sort(key=score)
        families_ordered=sorted(families,
            key=lambda f:(min(score(g[0]) for g in families[f].values()),str(f)))
        positions={f:0 for f in families}
        suborders={f:sorted(families[f],key=lambda s:(score(families[f][s][0]),str(s)))
                   for f in families}
        kept=0
        while kept<beam:
            progressed=False
            for family in families_ordered:
                order=suborders[family]
                for offset in range(len(order)):
                    pos=(positions[family]+offset)%len(order)
                    group=families[family][order[pos]]
                    if not group:continue
                    value,_=group.pop(0)
                    positions[family]=(pos+1)%len(order)
                    selected.append(value);selected_counts[(stratum,family)]+=1
                    kept+=1;progressed=True
                    break
                if kept>=beam:break
            if not progressed:break
    def serial(counter):
        return [{'photons':k[0][0],'oxygen_involved':k[0][1],
                 'first_before_family':k[1][0],'first_after_family':k[1][1],
                 'first_after_reactant_kinds':k[1][2],'count':v}
                for k,v in sorted(counter.items(),key=lambda x:str(x[0]))]
    TRACE.append({'depth':len(TRACE)+1,'candidate_families':serial(candidate_counts),
                  'selected_families':serial(selected_counts)})
    print('FRONTIER_BALANCED depth',len(TRACE),'candidate_families',len(candidate_counts),
          'selected_families',len(selected_counts),flush=True)
    return selected


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--repeats',type=int,default=3)
    parser.add_argument('--oxygen-molecules',type=int,default=0)
    parser.add_argument('--max-photons',type=int,default=0)
    parser.add_argument('--beam',type=int,default=12)
    parser.add_argument('--depth',type=int,default=10)
    parser.add_argument('--budget',type=int,default=200)
    parser.add_argument('--local',type=int,default=48)
    parser.add_argument('--atom-limit',type=int,default=88)
    parser.add_argument('--class-cap',type=int,default=128)
    parser.add_argument('--out',default='pmma_light_o0_balanced.json')
    parser.add_argument('--frontier-policy',choices=('event_family_round_robin',),
                        default='event_family_round_robin')
    args=parser.parse_args()
    if args.oxygen_molecules<0 or args.max_photons<0 or min(
            args.beam,args.depth,args.budget,args.local,args.atom_limit,args.class_cap)<1:
        parser.error('Invalid non-positive budget or negative feed/photons')
    RDLogger.DisableLog('rdApp.warning')
    base.select_frontier=balanced_frontier
    base.SOURCES=base.SOURCES+(Path(__file__).name,)
    result=base.run(args)
    filename=Path(result['path'])
    data=json.loads(filename.read_text(encoding='utf-8'))
    data['frontier_family_trace']=TRACE
    temp=filename.with_suffix('.tmp')
    temp.write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf-8')
    temp.replace(filename)


if __name__=='__main__':
    main()
