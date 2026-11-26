"""A small ester hydrolysis still matches after one later proton transfer.

The neutral acid can appear before the last step. A following transfer that
leaves that acid in the mixture used to be rejected as
a specific reason_code.
"""
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parents[1]
for folder in ('mechanism_agent', 'mechanism', 'workbench'):
    sys.path.insert(0, str(ROOT / folder))

from polymer_mechanism_agent import session
from polymer_mechanism_agent.step_check import _bond_key, _events_for, _mol, _plain_smiles, check_step, open_ledger

ACID = 'CC(=O)O'
HYDROLYSIS = (
    ('COC(C)=[OH+]',),
    ('COC(C)(O)[OH2+]',),
    ('C[OH+]C(C)(O)O',),
    ('CC(O)=[OH+]', 'CO'),
    (ACID, 'C[OH2+]'),
)
# Protonated methanol gives its proton to water. Acetic acid is unchanged.
LATER_TRANSFER = ('CO', '[OH3+]')
# This transfer protonates the acid, so the neutral target is gone.
CONSUMES_ACID = ('CC(=O)[OH2+]', 'CO')


def _job(**endpoint):
    return {
        'mode': 'paths',
        'reactants': ['CC(=O)OC',
                      {'smiles': '[OH3+]', 'count': 1, 'role': 'explicit_reagent'},
                      {'smiles': 'O', 'count': 1, 'role': 'explicit_reagent'}],
        'target': {'smiles': ACID, 'scope': 'molecule'},
        'endpoint': {'level': 'products', 'product_states': [{'smiles': ACID, 'scope': 'molecule', 'count': 1}],
                     **endpoint},
        'conditions': {'allow_thermal': False, 'enable_ionic': True, 'max_photons': 0},
        'search': {'depth': 8, 'budget': 8, 'max_paths': 4, 'stop_after_paths': 1},
    }


def _products(ledger, edge):
    network = ledger['network']
    return tuple(sorted(_plain_smiles(_mol(network, token)) for token in edge.get('product_tokens') or []))


def _changes(key):
    return [{'atom_maps': list(pair), 'before': before, 'after': after}
            for pair, before, after in key]


def _pick(ledger, products):
    hits = [(prods, _bond_key(edge)) for edge in _events_for(ledger).values()
            if (prods := _products(ledger, edge)) and all(item in prods for item in products)]
    exact = [hit for hit in hits if hit[0] == tuple(sorted(products))]
    hits = exact or hits
    assert hits, products
    hits.sort(key=lambda hit: str(hit[1]))
    return {'bond_changes': _changes(hits[0][1])}


def _chain(job, markers):
    ledger = open_ledger(job)
    steps = []
    for marker in markers:
        step = _pick(ledger, marker)
        outcome = check_step(ledger, step)
        assert outcome['status'] == 'accepted', outcome
        steps.append(step)
    return steps


def _submit(job, steps):
    with TemporaryDirectory() as tmp:
        root = Path(tmp)
        state = {'language': 'en', 'job_path': str(root / 'task-job.json'), 'task_digest': session.digest(job)}
        session.write(Path(state['job_path']), job)
        return session.execute(root, state, 'submit_mechanism',
                               {'task_digest': session.digest(job), 'steps': steps}, 'ester')


def test_later_proton_transfer_keeps_a_mixture_that_still_holds_the_acid():
    job = _job()
    formed = _chain(job, HYDROLYSIS)
    extended = formed + _chain(job, HYDROLYSIS + (LATER_TRANSFER,))[-1:]
    early = _submit(job, formed[:4])
    assert early['reason_code'] == 'target_never_matched', early
    assert 'endpoint' not in early['detail'] or early['detail'].get('endpoint') is None
    assert _submit(job, formed)['status'] == 'accepted'
    kept = _submit(job, extended)
    assert kept['status'] == 'accepted', kept
    assert kept['step_count'] == 6
    consumed = formed + _chain(job, HYDROLYSIS + (CONSUMES_ACID,))[-1:]
    consumed_receipt = _submit(job, consumed)
    assert consumed_receipt['reason_code'] == 'target_never_matched', consumed_receipt


def test_one_acid_molecule_does_not_satisfy_a_count_of_two():
    job = _job()
    steps = _chain(job, HYDROLYSIS + (LATER_TRANSFER,))
    counted = _job()
    counted['endpoint']['product_states'][0]['count'] = 2
    counted_receipt = _submit(counted, steps)
    assert counted_receipt['reason_code'] == 'endpoint_incomplete', counted_receipt
    assert counted_receipt['detail']['endpoint']['complete'] is False


def test_local_endpoint_accepts_the_acid_after_a_later_proton_transfer():
    job = _job()
    job['endpoint'] = {'level': 'local'}
    steps = _chain(job, HYDROLYSIS + (LATER_TRANSFER,))
    accepted = _submit(job, steps)
    assert accepted['status'] == 'accepted', accepted
    partial = _submit(job, steps[:4])
    assert partial['reason_code'] == 'target_never_matched', partial
