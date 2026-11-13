"""Regression for mapped net/gross HCl and ring-history search diversity."""
import argparse
import json
from pathlib import Path
from elementary_event_network import ElementaryBondNetwork
from search_pvc_hcl_budget import (B,SOURCES,SIX_PI,hcl_entities,hcl_created,
    hcl_budget_ok,ring_count,update_ring_history,mechanism,history_key,select_frontier,run)


class Graphs:
    def graph(self,token):return token


g=Graphs()
def edge(reactants,products,family='chemical'):
    return {'reactant_tokens':reactants,'product_tokens':products,'family':family}


# Mapped Cl identities distinguish production, consumption and a second
# release. The latter must increment gross even though it is the same Cl.
org='[CH3:1][Cl:9]';chlorine='[Cl:9]';hcl='[H][Cl:9]'
first=edge((org,),(hcl,'[CH2:1]'))
consume=edge((hcl,'[CH3:1]'),(chlorine,'[CH4:1]'))
again=edge((chlorine,'[CH4:1]'),(hcl,'[CH3:1]'))
assert hcl_created(g,first)==1 and hcl_created(g,consume)==0 and hcl_created(g,again)==1
assert hcl_entities(g,(hcl,))=={9:1} and not hcl_entities(g,(chlorine,))
assert hcl_created(g,edge((hcl,),(hcl,)))==0

# Four cumulative releases followed by one loss leave three HCl but violate
# the requested upper bound, even if the fourth was a different chlorine.
net=(hcl,'[H][Cl:10]','[H][Cl:11]')
assert sum(hcl_entities(g,net).values())==3
assert hcl_budget_ok(3,3) and not hcl_budget_ok(4,3)
assert not hcl_budget_ok(3,2) and not hcl_budget_ok(2,3)

# Topology rather than the family name alone determines whether an event is
# credited as ring formation; different ring histories must remain distinct.
open_chain='C=CC=CC=C';closed='C1=CCCC=C1'
assert ring_count(g,(open_chain,))==0 and ring_count(g,(closed,))==1
unreal=edge((open_chain,),(open_chain,),SIX_PI)
real=edge((open_chain,),(closed,),SIX_PI)
assert update_ring_history(g,(),unreal)==()
assert update_ring_history(g,(),real)==(SIX_PI,)
state=('same-mixture',)
assert history_key(state,'root',3,())!=history_key(state,'root',3,(SIX_PI,))
assert history_key(state,'root',2,(SIX_PI,))!=history_key(state,'root',3,(SIX_PI,))
assert mechanism((SIX_PI,))=='thermal_6pi'

# Within the same current structure and score, a beam of three must preserve
# observed 6pi, radical ring and no-ring categories before filling duplicates.
netw=ElementaryBondNetwork(32,atom_limit=80)
st=(netw.initial('C1=CCCC=C1'),)
def candidate(label,rings):
    event={'family':label,'energy':{'dH_bond_kJ_mol':0},'reaction_subtype':()}
    return (st,[event],'root',2,rings)
options=[candidate('dark',()),candidate('dark',()),
         candidate('recombination',('radical recombination',)),candidate('sixpi',(SIX_PI,))]
chosen=select_frontier(netw,options,3)
assert {mechanism(x[4]) for x in chosen}=={'no_recorded_ring_formation','radical_ring_closure','thermal_6pi'}

# Actual one-level searches start from only saturated PVC; they retain both
# HCl-producing and alternative branches without seeding a named intermediate.
for n in (4,6):
    args=argparse.Namespace(repeats=n,hcl_budget=3,beam=8,depth=1,budget=1,
        local=64,atom_limit=80,class_cap=4,small_bath_policy='skip-closed-pairs',
        out=f'../work/check_pvc{n}_hcl_budget_smoke.json')
    (B/'../work').mkdir(parents=True,exist_ok=True)
    summary=run(args);data=json.loads((B/args.out).read_text(encoding='utf-8'))
    assert data['complete'] and not data['paths'] and summary['expanded']==1
    assert len(data['start'])==1 and not data['mandatory_intermediates'] and not data['seed_intermediates']
    assert not data['light'] and not data['external_oxygen'] and data['no_DFT']
    assert data['history'][0]['candidate_states']>0
    assert set(data['history'][0]['frontier_hcl_gross'])=={0,1}
    assert set(data['source_sha256'])==set(SOURCES)

print('PASS mapped HCl gross/net counts, loss and re-formation, and strict three-molecule goal')
print('PASS actual ring topology, separate visited histories and mechanism-balanced beam')
print('PASS unseeded n4/n6 zero-photon, no-oxygen one-level actual searches')
