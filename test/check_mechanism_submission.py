"""Model-owned submission reuses the graph engine, with no model/API call."""
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parents[1]
for folder in ('mechanism_agent', 'mechanism', 'workbench'):
    sys.path.insert(0, str(ROOT / folder))

from jsonschema import validate
from polymer_mechanism_agent import session
from rdkit import Chem
from disk_backend.src.mechanism_search import normalize_job
from rdkit.Chem import rdCIPLabeler

lactide = 'C[C@@H]1OC(=O)[C@H](C)OC1=O'
initial = '[OH:1][C@@H:2]([CH3:3])[C:4](=[O:5])[O:6][C@@H:7]([CH3:8])[C:9](=[O:10])[O:11][C@@H:12]([CH3:13])[C:14](=[O:15])[OH:16]'
job = normalize_job({
    'mode': 'paths', 'reactants': [initial, {'smiles': '[OH-:60]', 'count': 1, 'role': 'catalyst'}],
    'target': {'smiles': lactide, 'scope': 'molecule'},
    'endpoint': {'level': 'cycle', 'product_states': [{'smiles': 'C[C@H](O)C(=O)O', 'scope': 'molecule'}],
                 'catalysts': [{'smiles': '[OH-]', 'scope': 'molecule'}]},
    'conditions': {'enable_ionic': True, 'allow_thermal': False, 'max_photons': 0},
    'search': {'depth': 6, 'budget': 16}})
spec = [
    [(1, 17, 1, 0), (60, 17, 0, 1)],
    [(1, 9, 0, 1), (9, 10, 2, 1)],
    [(9, 10, 1, 2), (9, 11, 1, 0)],
    [(60, 17, 1, 0), (11, 17, 0, 1)]]
steps = [{'bond_changes': [{'atom_maps': [a, b], 'before': x, 'after': y}
                          for a, b, x, y in edits]} for edits in spec]
params = next(t['function']['parameters'] for t in session.tool_definitions({'language': 'en'})
              if t['function']['name'] == 'submit_mechanism')
args = {'task_digest': session.digest(job), 'steps': steps}
validate(args, params)
with TemporaryDirectory() as tmp:
    root = Path(tmp)
    state = {'language': 'en', 'job_path': str(root / 'task-job.json'), 'task_digest': session.digest(job)}
    session.write(Path(state['job_path']), job)
    previous = dict(state)
    wrong = session.execute(root, state, 'submit_mechanism', {**args, 'steps': [steps[2]]}, 'wrong')
    assert wrong['reason'] == 'step_not_accepted' and wrong['step_number'] == 1
    short = session.execute(root, state, 'submit_mechanism', {**args, 'steps': steps[:-1]}, 'short')
    assert short['reason_code'] == 'endpoint_incomplete', short
    assert short['detail']['endpoint']['complete'] is False
    assert '\n' not in short['message']
    assert state == previous and not (root / 'verification.json').exists()
    correct = session.execute(root, state, 'submit_mechanism', args, 'correct')
    assert correct['status'] == 'accepted', correct
    assert correct['verification']['paths_replayed'] == 1 and correct['verification']['transitions_verified'] == 4
    result = session.read(state['result_path'])
    path, = result['paths']
    assert len(path['steps']) == 4
    record = result['electronic_states'][path['target_token']]['validation']
    assert record['net_charge'] == record['formal_unpaired_electrons'] == 0
    mol = Chem.MolFromSmiles(lactide)
    rdCIPLabeler.AssignCIPLabels(mol)
    assert sorted(x.GetProp('_CIPCode') for x in mol.GetAtoms() if x.HasProp('_CIPCode')) == ['S', 'S']
print('PASS explicit submission: invalid step, incomplete endpoint, verified four-step cycle')
