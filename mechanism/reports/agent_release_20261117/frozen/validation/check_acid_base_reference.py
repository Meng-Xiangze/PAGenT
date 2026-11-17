import sys,json,gzip
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from run_typical_acceptance import setup
setup()
from disk_backend.src import ionic_event_rules as rules
from disk_backend.src.acid_base_reference import proton_transfer_reference,pending_acid_base_pairs
from disk_backend.src.mechanism_io import _network
from disk_backend.src.mechanism_search import _mol,_endpoint_status
from rdkit import Chem

def model(smiles):
 m=Chem.AddHs(Chem.MolFromSmiles(smiles))
 for i,a in enumerate(m.GetAtoms(),1):a.SetAtomMapNum(i)
 return m

def refs(smiles):return [x['proton_transfer_assessment'] for x in rules.generate([Chem.MolToSmiles(p) for p in Chem.GetMolFrags(model(smiles),asMols=True)]) if x['family']=='proton transfer']
a=refs('Oc1ccccc1.COC(=O)[O-]');assert any(x['direction']=='disfavored' for x in a)
b=refs('[O-]c1ccccc1.COC(=O)O');assert any(x['direction']=='favored' for x in b)
assert pending_acid_base_pairs([model('[O-]c1ccccc1.COC(=O)O')])
assert not pending_acid_base_pairs([model('Oc1ccccc1.COC(=O)[O-]')])
assert any(x['direction']=='favored' for x in refs('CC(=O)O.C[O-]'))
# Do not impose the simple-phenol envelope on electron-withdrawing nitrophenols.
# A nitro Lewis graph remains usable for a pure acidity-reference query;
# it is not silently admitted as a reacting ordinary-state exception.
from disk_backend.src.chemical_state import validate_molecule,ChemicalStateError
nitro=model('Oc1ccc([N+](=O)[O-])cc1.CC(=O)[O-]')
acceptor=next(a for a in nitro.GetAtoms() if a.GetSymbol()=='O' and a.GetFormalCharge()==-1 and any(n.GetSymbol()=='C' for n in a.GetNeighbors()))
assert proton_transfer_reference(nitro.GetAtomWithIdx(0),acceptor)['donor'] is None
try:validate_molecule(nitro)
except ChemicalStateError:pass
else:raise AssertionError('An undeclared nitro Lewis exception was admitted')
r=json.loads(gzip.decompress((ROOT/'reports/current_typical_sweep/representatives/pc_base_phenoxide_fragment.result.json.gz').read_bytes()));n=_network(r);p=r['paths'][0];last=p['steps'][-1]
joined=_mol(n,last['reactant_tokens'][0])
for t in last['reactant_tokens'][1:]:joined=Chem.CombineMols(joined,_mol(n,t))
by={a.GetAtomMapNum():a for a in joined.GetAtoms()};broken=next(x for x in last['physical_edits'] if x['after']==0);formed=next(x for x in last['physical_edits'] if x['before']==0)
def heavy(edit):return next(by[last['source_atom_maps'][i]] for i in edit['atoms'] if by[last['source_atom_maps'][i]].GetSymbol()!='H')
reference=proton_transfer_reference(heavy(broken),heavy(formed));assert reference['direction']=='disfavored'
job=json.loads(json.dumps(r['job']));job['conditions']['acid_base_reference']='aqueous_qualitative'
old_status=_endpoint_status(n,p['final_tokens'],job,steps=p['steps'],initial=r['initial_tokens'],dependency_indices=p['target_dependency']['event_indices'])
assert not old_status['complete'] and old_status['acid_base_relaxation_pending']
O=ROOT/'reports/pc_acid_base_fix';O.mkdir(exist_ok=True);(O/'old_direction_diagnosis.json').write_text(json.dumps({'old_step':last,'direction':reference,'old_endpoint_under_reference':old_status},ensure_ascii=False,indent=2),encoding='utf-8')
q=Chem.MolFromSmarts('[O+0H1X2,O-1X1]-[c]');print(q.GetAtomWithIdx(0).DescribeQuery());assert Chem.MolFromSmiles('Oc1ccccc1').HasSubstructMatch(q);assert Chem.MolFromSmiles('[O-]c1ccccc1').HasSubstructMatch(q);assert not Chem.MolFromSmiles('COc1ccccc1').HasSubstructMatch(q)
print('PASS common acidity directions, unknown substituted sites, old PC step/endpoint and charge-neutral target alternatives')
