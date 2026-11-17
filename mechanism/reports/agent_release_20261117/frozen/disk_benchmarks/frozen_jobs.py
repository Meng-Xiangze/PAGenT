"""Translate the immutable benchmark inputs into unconstrained network jobs.

This module deliberately has no chemistry imports: neither expectations nor
reference intermediates are supplied to the generator.  Verify the frozen
bytes before parsing, including when a caller supplies an explicit path.
"""
from copy import deepcopy
import hashlib
import json
from pathlib import Path

FROZEN_SHA256 = 'c9c9289ca1fc90aded0600674d4f68d7cfa0d40f7f3e4b47759e737c1cc59a0f'
FROZEN_VERSION = 'polymer_mechanism_benchmark_freeze_v1'
DEFAULT_MANIFEST = Path(__file__).with_name('frozen_manifest.json')


def load_manifest(path=DEFAULT_MANIFEST):
    raw = Path(path).read_bytes()
    if hashlib.sha256(raw).hexdigest() != FROZEN_SHA256:
        raise ValueError('Frozen benchmark manifest differs; use a new benchmark version')
    data = json.loads(raw)
    if data.get('version') != FROZEN_VERSION:
        raise ValueError('Unknown benchmark version')
    cases = data.get('cases')
    if not isinstance(cases, list) or len(cases) != 22:
        raise ValueError('Frozen benchmark must contain all 22 cases')
    ids = [case['id'] for case in cases]
    if len(ids) != len(set(ids)):
        raise ValueError('Duplicate benchmark ID')
    for case in cases:
        acceptance = case['acceptance']
        if acceptance.get('intermediates_seeded') or not acceptance.get('families_are_evaluation_only'):
            raise ValueError('Reference expectations cannot be seeds or search constraints')
    return data


def case_to_job(case):
    """Match the frozen benchmark's original pure-data conversion exactly."""
    model = case['substrate']
    if model['kind'] != 'periodic_repeat':
        raise ValueError('Only periodic chemical cases are converted to a network job')
    repeat = model['repeat_smiles']
    polymer = {'id': 'substrate', 'minimum_repeats': model['minimum_materialized_repeats'],
               'atom_budget': case['search']['atom_limit']}
    if isinstance(repeat, list):
        names = ['R' + str(i) for i in range(len(repeat))]
        polymer.update(templates=dict(zip(names, repeat)), sequence=names)
    else:
        polymer['repeat_smiles'] = repeat
    feed = deepcopy(case['feed'])
    condition = case['conditions']
    for i in range(condition.get('oxygen_molecules', 0)):
        feed.append({'id': 'oxygen_' + str(i), 'smiles': 'O=O', 'count': 1,
                     'role': 'oxygen', 'oxygen_term': condition['oxygen_feed_term']})
    return {'schema_version': 'mechanism-job-v1', 'mode': 'network', 'polymer': polymer,
            'reactants': feed, 'target': deepcopy(case['target']),
            'constraints': {'via': [], 'ordered': [], 'scope': 'target_dependency'},
            'conditions': {'allow_thermal': condition['allow_thermal'],
                           'max_photons': condition['max_photons'],
                           'enable_ionic': True, 'policy': 'restricted_ions'},
            'search': deepcopy(case['search'])}


def frozen_jobs(path=DEFAULT_MANIFEST):
    cases = load_manifest(path)['cases']
    jobs = {case['id']: case_to_job(case) for case in cases
            if case['substrate']['kind'] == 'periodic_repeat'}
    if len(jobs) != 21:
        raise ValueError('Frozen benchmark must contain 21 chemical jobs')
    return jobs


def canonical_bytes(value):
    return json.dumps(value, sort_keys=True, ensure_ascii=False,
                      separators=(',', ':'), allow_nan=False).encode('utf-8')
