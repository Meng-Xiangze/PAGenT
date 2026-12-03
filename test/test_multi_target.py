"""A path counts only when every listed product is satisfied in its own way.

Ethyl hydroperoxide absorbs one photon and splits into the ethoxy radical and
hydroxyl. A later cleavage uses the ethoxy radical up and leaves formaldehyde.
"""

import sys
import tempfile
from pathlib import Path

from rdkit import Chem

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "mechanism"))

from mechanism_api import verify_result
from disk_backend.src.mechanism_search import run_job


def _plain(token):
    raw = token[2:] if token.startswith(('G|', 'C|')) else token
    molecule = Chem.MolFromSmiles(raw)
    if molecule is None:
        return raw
    for atom in molecule.GetAtoms():
        atom.SetAtomMapNum(0)
    return Chem.MolToSmiles(Chem.RemoveHs(molecule))


def _job(target=None, targets=None, *, stop_after_paths=1, budget=8):
    task = {
        'mode': 'paths',
        'reactants': [{'smiles': 'CCOO', 'count': 1}],
        'constraints': {'via': [], 'ordered': [], 'scope': 'target_dependency'},
        'conditions': {'allow_thermal': True, 'max_photons': 1, 'enable_ionic': False,
                       'policy': 'restricted_ions'},
        'search': {'depth': 4, 'budget': budget, 'beam': 8, 'family_cap': 16, 'local': 16,
                   'atom_limit': 40, 'max_paths': 4, 'stop_after_paths': stop_after_paths,
                   'time_budget_seconds': None, 'checkpoint_every': 1000000,
                   'min_photons': 1, 'strategy': 'adaptive'},
    }
    if targets is not None:
        task['targets'] = targets
    else:
        task['target'] = target
    return task


def _families(path):
    return [step.get('family') for step in path['steps'] if step.get('event_kind') == 'chemical_reaction'
            or step.get('family')]


def test_two_final_products_are_both_in_the_ending_mixture():
    result = run_job(_job(targets=[
        {'smiles': '[OH]', 'mode': 'final'},
        {'smiles': 'CC[O]', 'mode': 'final'},
    ]))
    assert result['paths'], result.get('stop_reason')
    assert verify_result(result)['status'] == 'passed'
    path = result['paths'][0]
    present = {_plain(token) for token in path['final_tokens']}
    assert {'[OH]', 'CC[O]'} <= present
    assert all(item['mode'] == 'final' and item['present'] is not False for item in _summary_matches(path))
    assert 'peroxide photodissociation' in _families(path)
    assert 'beta scission' not in _families(path)


def test_a_formed_product_may_be_used_up_before_the_final_one():
    result = run_job(_job(targets=[
        {'smiles': 'CC[O]', 'mode': 'formed'},
        {'smiles': 'C=O', 'mode': 'final'},
    ], budget=24))
    assert result['paths'], result.get('stop_reason')
    assert verify_result(result)['status'] == 'passed'
    path = result['paths'][0]
    present = {_plain(token) for token in path['final_tokens']}
    assert 'C=O' in present
    assert 'CC[O]' not in present
    modes = {item['mode']: item for item in path['target_matches']}
    assert modes['formed']['token'] not in path['final_tokens']
    assert modes['final']['token'] in path['final_tokens']
    families = _families(path)
    assert families[0] == 'peroxide photodissociation'
    assert len(families) >= 2
    assert set(path['target_dependency']['event_indices']) >= {0, 1}


def test_reaching_only_one_of_two_products_is_not_a_path():
    result = run_job(_job(targets=[
        {'smiles': 'CC[O]', 'mode': 'final'},
        {'smiles': 'C=O', 'mode': 'final'},
    ], budget=12))
    assert result['expanded'] >= 1
    assert result['paths'] == []
    assert result['stop_reason'] != 'path_limit'


def test_a_single_target_is_unchanged():
    result = run_job(_job({'smiles': 'C=O', 'scope': 'molecule'}, stop_after_paths=1, budget=16))
    assert result['paths'], result.get('stop_reason')
    assert verify_result(result)['status'] == 'passed'
    path = result['paths'][0]
    assert 'targets' not in result['job']
    assert 'target_matches' not in path
    assert path['target_token'] in path['final_tokens']
    assert _plain(path['target_token']) == 'C=O'
    assert path['photons'] == 1


def _summary_matches(path):
    return [{'mode': item['mode'], 'present': item['token'] in path['final_tokens']}
            for item in path['target_matches']]


def test_the_structure_tool_records_one_target_or_a_list():
    from polymer_mechanism_agent.session import execute, tool_definitions
    spec = next(item['function'] for item in tool_definitions({'language': 'en'})
                if item['function']['name'] == 'define_structure')
    field = spec['parameters']['properties']['targets']
    assert 'formed' in field['description'] and 'final' in field['description']
    assert field['items']['properties']['mode']['enum'] == ['formed', 'final']
    base = {'name': 'ethyl hydroperoxide', 'mapped_smiles': '[CH3:1][CH2:2][O:3][OH:4]',
            'assumptions': [], 'photons': 1}
    with tempfile.TemporaryDirectory() as directory:
        root = Path(directory)
        state = {}
        single = execute(root, state, 'define_structure',
                         {**base, 'targets': [{'smiles': 'C=O', 'mode': 'formed'}]}, 'one')
        assert single['status'] == 'structure_ready'
        assert [item['smiles'] for item in single['targets']] == ['C=O']
        assert state['model_conditions']['targets'] == single['targets']
        several = execute(root, {}, 'define_structure', {**base, 'targets': [
            {'smiles': '[OH]', 'mode': 'final', 'name': 'hydroxyl'},
            {'smiles': 'CC[O]', 'mode': 'formed'},
        ]}, 'many')
        assert several['status'] == 'structure_ready'
        assert [item['mode'] for item in several['targets']] == ['final', 'formed']
        assert several['targets'][0]['name'] == 'hydroxyl'
        wrong = execute(root, {}, 'define_structure',
                        {**base, 'targets': [{'smiles': 'C=O', 'mode': 'sometimes'}]}, 'wrong')
        assert wrong['status'] == 'rejected'
        assert [p['code'] for p in wrong['problems']] == ['targets_invalid']
