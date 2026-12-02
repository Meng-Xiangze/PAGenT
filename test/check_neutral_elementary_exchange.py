"""Stepwise neutral feed ester exchange, not a net reaction rule."""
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
    'mode': 'paths', 'reactants': [initial],
    'target': {'smiles': lactide, 'scope': 'molecule'},
    'endpoint': {'level': 'products', 'product_states': [{'smiles': 'C[C@H](O)C(=O)O', 'scope': 'molecule'}]},
    'conditions': {'enable_ionic': True, 'allow_thermal': True, 'max_photons': 0},
    'search': {'depth': 6, 'budget': 16}})
spec = [
    [(1, 9, 0, 1), (9, 10, 2, 1)],
    [(1, 17, 1, 0), (11, 17, 0, 1)],
    [(9, 10, 1, 2), (9, 11, 1, 0)]]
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
    wrong = session.execute(root, state, 'submit_mechanism', {**args, 'steps': [steps[1]]}, 'wrong')
    assert wrong['reason'] == 'step_not_accepted' and wrong['step_number'] == 1
    short = session.execute(root, state, 'submit_mechanism', {**args, 'steps': steps[:-1]}, 'short')
    assert short['reason_code'] == 'target_never_matched', short
    assert '\n' not in short['message']
    assert state == previous and not (root / 'verification.json').exists()
    correct = session.execute(root, state, 'submit_mechanism', args, 'correct')
    assert correct['status'] == 'accepted', correct
    assert correct['verification']['paths_replayed'] == 1 and correct['verification']['transitions_verified'] == 3
    result = session.read(state['result_path'])
    saved_digest = session.digest(result)
    assert correct['verification']['result_sha256'] == saved_digest
    assert state['inspection']['result_sha256'] == saved_digest
    assert session.read(root/'verification.json')['result_sha256'] == saved_digest
    path, = result['paths']
    assert len(path['steps']) == 3
    from unittest.mock import patch
    from polymer_pathway_ui import server
    with patch.object(server,'directory',return_value=root):
        session.write(root/'session.json',state)
        fallback=server.written_mechanism('fixture',1,'en',saved_digest)
        assert fallback['status']=='verified' and fallback['source']=='event_fallback'
        assert fallback['markdown'] and fallback['language']=='en'
        assert server.written_mechanism('fixture',1,'en','0'*64)['status']=='not_verified'
        reviewed={**state,'review':{'selected_ranks':[1],
                        **session.authored_summary(state,result,'Saved model interpretation.')}}
        session.write(root/'session.json',reviewed)
        authored=server.written_mechanism('fixture',1,'zh',saved_digest)
        assert authored['source']=='model_summary' and authored['markdown']=='Saved model interpretation.'
        assert authored['language']=='en'
    record = result['electronic_states'][path['target_token']]['validation']
    assert record['net_charge'] == record['formal_unpaired_electrons'] == 0
    mol = Chem.MolFromSmiles(path['target_token'].split('|', 1)[1])
    rdCIPLabeler.AssignCIPLabels(mol)
    assert sorted(x.GetProp('_CIPCode') for x in mol.GetAtoms() if x.HasProp('_CIPCode')) == ['S', 'S']
    net = [{'atom_maps':[a,b],'before':before,'after':after} for a,b,before,after in
           ((1,17,1,0),(1,9,0,1),(9,11,1,0),(11,17,0,1))]
    assert session.execute(root,state,'submit_mechanism',{**args,'steps':[{'bond_changes':net}]},
                           'net')['reason']=='step_not_accepted'
    ctx={'language':'en'}
    session.execute(root,ctx,'define_explicit_context',{'name':'hydroxy polyester','mapped_smiles':initial,
                    'active_atom_maps':list(range(1,17)),'assumptions':[]},'define')
    task=session.execute(root,ctx,'build_search_task',{'material':'EXPLICIT_CONTEXT','target_smiles':lactide,
       'target_scope':'molecule','reactants':[],'thermal':True,'photons':0,'enable_ionic':True,'research_scope':'other',
       'endpoint':{'level':'products','product_states':[{'smiles':'C[C@H](O)C(=O)O','scope':'molecule'}]}}, 'build')
    assert task['validated'],task
    planned=list(steps)
    for _ in range(5):
        res=session.execute(root,ctx,'submit_mechanism',{'task_digest':task['task_digest'],'steps':planned},'ctx')
        if res['status']=='accepted':
            break
        assert res['step_receipt'].get('continuation_reason')=='exact_edit_needs_window_support',res
        event = res['step_receipt']['continuation_options'][0]['event_id']
        planned.insert(res['step_number']-1,{'event_id':event})
    assert res['status']=='accepted',res
    path,=session.read(ctx['result_path'])['paths']
    assert [s['family'] for s in path['steps'] if s['event_kind']=='chemical_reaction']==[
        'nucleophilic carbonyl addition','proton transfer','carbonyl-forming elimination']
    from disk_backend.src.chemical_state import normalize_ordinary_pairs, parse_molecule, validate_molecule, ChemicalStateError
    for smiles in ('[NH3+]CC(=O)[O-]', 'C[OH+]C([O-])(OC)C'):
        mol = parse_molecule(smiles)
        charge = sum(atom.GetFormalCharge() for atom in mol.GetAtoms())
        try:
            validate_molecule(smiles)
        except ChemicalStateError:
            paired = normalize_ordinary_pairs(mol)
            assert charge == sum(atom.GetFormalCharge() for atom in paired['mol'].GetAtoms())
            validate_molecule(paired['mol'])
    assert path['photons']==0 and not path['oxygen_involved']
print('PASS explicit submission: invalid step, incomplete endpoint, verified three-step neutral-feed route')
