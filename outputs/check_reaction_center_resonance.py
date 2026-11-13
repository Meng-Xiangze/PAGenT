"""Regression: resonance edits, chemical centers and site/family diversity."""
from collections import Counter
from pathlib import Path
import json,time
from ester_rules import EsterRules
from explicit_bond_network import ExplicitBondNetwork
from pbat_models import build_model
from reaction_rules_v3 import molecule

def replay_provenance(edge):
    r=EsterRules('.'.join(edge['reactants']));s=list(r.initial);v=s.copy()
    for edit in edge['resonance_edits']:
        k=r.ix(*edit['atoms']);assert v[k]==edit['before'];v[k]=edit['after']
    assert r.raw(tuple(v))['key']==edge['reactant_resonance_graph']
    t=v.copy()
    for edit in edge['physical_edits']:
        k=r.ix(*edit['atoms']);assert t[k]==edit['before'];t[k]=edit['after']
    u=s.copy()
    for edit in edge['edits']:
        k=r.ix(*edit['atoms']);assert u[k]==edit['before'];u[k]=edit['after']
    assert u==t
    assert tuple(sorted(r.info(tuple(t))['key'].split('.')))==tuple(sorted(edge['products']))
    # Resonance keeps sigma connectivity; only the physical stage is chemistry.
    assert all(bool(e['before'])==bool(e['after']) for e in edge['resonance_edits'])
    return r

def has_bond_change(edge,maps,before,after):
    m=edge['source_atom_maps']
    return any({m[x] for x in ed['atoms']}==set(maps) and ed['before']==before and ed['after']==after
               for ed in edge['physical_edits'])

def main():
    # The closed-shell ester template must expose the same provenance fields.
    r=EsterRules('CCOC(C)=O');i=r.info(r.initial)
    n=next(e for _,_,e in r.generate(r.initial,i) if e['family']=='closed-shell six-center elimination')
    assert n['physical_edits'] and 'resonance_edits' in n and 'reactant_resonance_graph' in n

    # A protected atom used only by resonance is not a physical reaction
    # center. Keep the candidate and request boundary expansion explicitly.
    allyl='[CH2:1]=[CH:2][CH2:3]';r=EsterRules(allyl);i=r.info(r.initial)
    for _,new,e in r.generate(r.initial,i):
        physical={a for edit in e['physical_edits'] for a in edit['atoms']}
        resonant={a for edit in e['resonance_edits'] for a in edit['atoms']}
        if r.atom_maps.index(3) in resonant-physical:
            expected=tuple(sorted(new['key'].split('.')));family=e['family'];break
    else:raise AssertionError('Missing resonance-only guard fixture')
    g=ExplicitBondNetwork(limit=1000,atom_limit=28,guard_maps=(3,))
    pool=g.candidates((g.ordinary(allyl),))
    guarded=[e for e in pool if tuple(sorted(e['products']))==expected and e['family']==family]
    assert guarded and any(e.get('resonance_requires_boundary_expansion') for e in guarded)
    assert all(3 not in {e['source_atom_maps'][a] for d in e['physical_edits'] for a in d['atoms']} for e in pool)

    # In a two-reactant call, resonance redistribution in a spectator must
    # not disguise a physical transformation involving only one component.
    mixture=tuple(sorted((g.ordinary(allyl),g.ordinary('O'))))
    r=EsterRules('.'.join(g.graph(t) for t in mixture));boundary=molecule(g.graph(mixture[0])).GetNumAtoms()
    for e in g.candidates(mixture):
        affected={a for d in e['physical_edits'] for a in d['atoms']}
        assert {0 if a<boundary else 1 for a in affected}=={0,1}
    print('PASS resonance-only boundary touch flagged; physical guard and true reactant participation enforced',flush=True)

    case=build_model('TT');target=case['target_maps']['inner_T_carbonyl'][0]
    net=ExplicitBondNetwork(limit=32,atom_limit=80,guard_maps=case['guard_maps'])
    root=net.ordinary(case['smiles'])
    exc=next(e for e in net.excitation(root)
             if any(e['source_atom_maps'][x]==target for ed in e['edits'] for x in ed['atoms']))
    assert exc['photons']==1 and exc['explicit_electronic_state']['kind']=='carbonyl_excited_diradical'
    src=EsterRules(exc['explicit_electronic_state']['initial_representation'])
    c=src.atom_maps.index(target);info=src.info(src.initial)
    o=next(k for k in info['neighbors'][c] if src.elements[k]=='O' and src.raw(src.initial)['r'][k])
    ipso=src.atom_maps.index(case['acid_units'][0]['linker_maps'][3])
    wanted=list(src.initial);wanted[src.ix(c,o)]+=1;wanted[src.ix(c,ipso)]-=1
    expected=tuple(sorted(src.info(tuple(wanted))['key'].split('.')))

    print('Checking TT excited-state channels with local limit 32...',flush=True)
    t=time.monotonic();channels=net.candidates((exc['product_tokens'][0],))
    candidates=[e for e in channels if tuple(sorted(e['products']))==expected and e['family']=='beta scission']
    print('selected',len(channels),'elapsed',round(time.monotonic()-t,1),'s; target products',len(candidates),flush=True)
    target_o=src.atom_maps[o];target_ar=src.atom_maps[ipso]
    matches=[e for e in candidates if has_bond_change(e,(target,target_o),1,2)
             and has_bond_change(e,(target,target_ar),1,0)]
    assert matches,'Aryl-C cleavage + C=O restoration missing from the limit-32 physical centers'
    chosen=matches[0];replay_provenance(chosen)
    active={chosen['source_atom_maps'][x] for d in chosen['physical_edits'] for x in d['atoms']}
    assert not active.intersection(case['guard_maps'])
    ester_radical=next(t for t in chosen['product_tokens']
                       if any(a.GetAtomMapNum()==target for a in molecule(net.graph(t)).GetAtoms()))
    print('Checking subsequent acyl-oxy radical channels...',flush=True)
    t=time.monotonic();continuations=net.candidates((ester_radical,))
    matches=[]
    for e in continuations:
        for p in e['products']:
            m=molecule(p);atoms=list(m.GetAtoms())
            if len(atoms)!=3 or sum(a.GetSymbol()=='O' for a in atoms)!=2:continue
            cs=[a for a in atoms if a.GetSymbol()=='C']
            if len(cs)==1 and cs[0].GetAtomMapNum()==target and all(b.GetBondTypeAsDouble()==2 for b in m.GetBonds()):
                matches.append(e)
    print('selected',len(continuations),'elapsed',round(time.monotonic()-t,1),'s; CO2 channels',len(matches),flush=True)
    assert matches,'Subsequent carbonyl-carbon CO2 channel missing from local limit 32'
    replay_provenance(matches[0])
    assert all(e['photons']==0 for e in (chosen,matches[0]))
    print('PASS TT excitation -> physical aryl-C beta cleavage -> CO2, 1 photon, local limit 32')
    print('PASS complete s->resonance->product edit replay and guard check')

if __name__=='__main__':main()
