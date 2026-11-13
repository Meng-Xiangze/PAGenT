"""Bounded PMMA search with adaptive, family-complete frontier widths.

The beam is a soft minimum for each photon/oxygen stratum. It expands to
cover observed event-family combinations and state/separation continuations,
up to a recorded hard limit. No species or reaction family is preselected.
"""
import argparse
from collections import Counter,defaultdict
import json
from pathlib import Path

from rdkit import RDLogger
import search_pmma_mma as base
import search_pmma_mma_balanced as balanced

TRACE=[]
MAX_WIDTH=64
SPECIAL_KINDS={'electronic_transition','fragment_separation'}


def adaptive_frontier(net,values,beam,native):
    strata=defaultdict(lambda:defaultdict(lambda:defaultdict(list)))
    candidate_counts=Counter()
    for value in values:
        state,path,photons,oxygen,_=value
        family,previous=balanced.path_family(path,state,net)
        last=path[-1]
        last_kind=str(last.get('event_kind'))
        last_family=last['family']
        subfamily=(last_kind,last_family,previous)
        stratum=(photons,bool(oxygen))
        feature=base.structural_feature(net,state,native)
        strata[stratum][family][subfamily].append((value,feature))
        candidate_counts[(stratum,family)]+=1

    def score(item):
        value,feature=item
        energy=sum(max(0,e['energy']['dH_bond_kJ_mol']) for e in value[1])
        return (feature['distance']+2*feature['atomic_fragments']+
                .12*feature['formal_unpaired_total']+.0007*energy,
                len(value[1]),value[0])

    selected=[];selected_counts=Counter();widths=[]
    for stratum in sorted(strata):
        families=strata[stratum]
        for subs in families.values():
            for group in subs.values():group.sort(key=score)
        ordered=sorted(families,key=lambda f:(min(score(g[0]) for g in families[f].values()),str(f)))
        selected_keys=set();local=[]
        def take(family,sub):
            group=families[family][sub]
            if not group:return False
            value,_=group.pop(0)
            local.append(value);selected_counts[(stratum,family)]+=1
            selected_keys.add((family,sub[0],sub[1]))
            return True
        # The requested width expands to include at least one per actual
        # family, plus separately observable state/separation continuations.
        special={(family,sub[0],sub[1]) for family in families for sub in families[family]
                 if sub[0] in SPECIAL_KINDS}
        desired=max(beam,len(families)+len(special))
        width=min(MAX_WIDTH,desired)
        unrepresented=[]
        for family in ordered:
            if len(local)>=width:
                unrepresented.append(family);continue
            sub=min(families[family],key=lambda x:(score(families[family][x][0]),str(x)))
            take(family,sub)
        # Physical separation / state change are separate event classes and
        # must be able to survive alongside a cheaper chemical editing event.
        for family,kind,event in sorted(special,key=str):
            if len(local)>=width:break
            if (family,kind,event) in selected_keys:continue
            options=[sub for sub,group in families[family].items()
                     if sub[0]==kind and sub[1]==event and group]
            if options:
                take(family,min(options,key=lambda x:(score(families[family][x][0]),str(x))))
        # Fill any remaining slots with subtype/state round robin by family.
        while len(local)<width:
            progressed=False
            for family in ordered:
                options=[sub for sub,group in families[family].items() if group]
                if not options:continue
                options.sort(key=lambda x:((family,x[0],x[1]) in selected_keys,
                                            score(families[family][x][0]),str(x)))
                if take(family,options[0]):progressed=True
                if len(local)>=width:break
            if not progressed:break
        uncovered_special=sorted(special-selected_keys,key=str)
        selected.extend(local)
        widths.append({'photons':stratum[0],'oxygen_involved':stratum[1],
            'requested_width':beam,'distinct_families':len(families),
            'special_continuations':len(special),'soft_desired_width':desired,
            'hard_width_cap':MAX_WIDTH,'actual_width':len(local),
            'deferred_families':[list(f) for f in unrepresented],
            'deferred_continuations':[list(x) for x in uncovered_special]})
    def serial(counter):
        return [{'photons':k[0][0],'oxygen_involved':k[0][1],
                 'first_before_family':k[1][0],'first_after_family':k[1][1],
                 'first_after_reactant_kinds':k[1][2],'count':v}
                for k,v in sorted(counter.items(),key=lambda x:str(x[0]))]
    TRACE.append({'depth':len(TRACE)+1,'strata':widths,
                  'candidate_families':serial(candidate_counts),
                  'selected_families':serial(selected_counts)})
    print('FRONTIER_ADAPTIVE depth',len(TRACE),
          'widths',[(x['photons'],x['oxygen_involved'],x['actual_width'],
                     x['distinct_families'],len(x['deferred_families'])) for x in widths],flush=True)
    return selected


def main():
    global MAX_WIDTH
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--repeats',type=int,default=3)
    parser.add_argument('--oxygen-molecules',type=int,default=0)
    parser.add_argument('--max-photons',type=int,default=0)
    parser.add_argument('--beam',type=int,default=12)
    parser.add_argument('--family-cap',type=int,default=64)
    parser.add_argument('--depth',type=int,default=10)
    parser.add_argument('--budget',type=int,default=600)
    parser.add_argument('--local',type=int,default=48)
    parser.add_argument('--atom-limit',type=int,default=88)
    parser.add_argument('--class-cap',type=int,default=128)
    parser.add_argument('--out',default='pmma_light_o0_adaptive.json')
    parser.add_argument('--frontier-policy',choices=('adaptive_family_round_robin',),
                        default='adaptive_family_round_robin')
    args=parser.parse_args()
    if args.oxygen_molecules<0 or args.max_photons<0 or min(
            args.beam,args.family_cap,args.depth,args.budget,args.local,args.atom_limit,args.class_cap)<1:
        parser.error('Invalid non-positive budget or negative feed/photons')
    MAX_WIDTH=args.family_cap
    RDLogger.DisableLog('rdApp.warning')
    base.select_frontier=adaptive_frontier
    base.SOURCES=base.SOURCES+(Path(balanced.__file__).name,Path(__file__).name)
    result=base.run(args)
    filename=Path(result['path'])
    data=json.loads(filename.read_text(encoding='utf-8'))
    data['frontier_family_trace']=TRACE
    temp=filename.with_suffix('.tmp')
    temp.write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf-8')
    temp.replace(filename)


if __name__=='__main__':
    main()
