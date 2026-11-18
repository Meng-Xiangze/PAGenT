import sys,json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
if (ROOT/'disk_backend').exists():sys.path.insert(0,str(ROOT))
else:
 sys.path.insert(0,str(ROOT/'work'))
 from run_typical_acceptance import setup
 setup()
from rdkit import Chem
from disk_backend.src.mechanism_search import normalize_job,_make_network,_source_roles,_target_distance
from disk_backend.src.photochemical_event_rules import photo_absorption_specs,photo_chemical_specs,apply_spec
from disk_backend.src.chemical_state import assign_global_maps,parse_molecule

def score(smiles,target):
 j=normalize_job({'reactants':[smiles]});n=_make_network(j);t,_=_source_roles(j,n)
 return _target_distance(n,t,{'smiles':target,'scope':'molecule'})
assert score('C[CH]CC','C=CC')==.25
assert score('CCCC','C=CC')>.25
assert score('[CH2]C=C','C=CC')>0
assert score('C=CC','C=CC')==0
for substrate in ['CC(=O)OC','CC(=O)C','C=CC(=O)N','C=O']:
 m=parse_molecule(assign_global_maps([substrate])[0]);a=next(x for x in photo_absorption_specs(m) if x['kind']=='localized_carbonyl_excited')
 excited=apply_spec(m,a)
 if not isinstance(excited,Chem.Mol):
  print(type(excited));raise TypeError('Unexpected apply_spec result')
 rules=photo_chemical_specs(excited,{'kind':a['kind'],'site_maps':a['site_maps']})
 assert not any(x['family'] in ('beta scission','sigma homolysis','acyl radical decarbonylation') for x in rules)
 assert any(x['family']=='excited carbonyl alpha cleavage' for x in rules)
from disk_backend.src.generic_radical_rules import generate
from disk_backend.src.reaction_rules_v3 import Rules
for substrate in ['C[CH]CC', '[CH2]CC', 'C[O]']:
 graph=assign_global_maps([substrate])[0]
 for event in generate([graph]):
  assert not any(e['before'] and e['after'] > e['before'] for e in event['radical_edits'])
 legacy=Rules(graph);info=legacy.info(legacy.initial)
 for _,out,_ in legacy.generate(legacy.initial,info):
  assert not any(a and b>a for a,b in zip(info['r'],out['r']))
print(json.dumps({'generic_radical_goal_ranking':True,'radical_not_closed_shell_goal':True,'no_ordinary_excited_scission':True,'dedicated_alpha_retained':True,'no_on_atom_radical_multiplication_both_backends':True,'substrates':4,'no_DFT':True}))
