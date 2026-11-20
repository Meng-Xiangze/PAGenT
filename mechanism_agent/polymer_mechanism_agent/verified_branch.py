"""Search forward from the exact accepted prefix, without changing that chain."""
from copy import deepcopy

from disk_backend.src.mechanism_search import _digest, _execute, normalize_job


def search_verified_prefix(ledger, *, depth, count, progress=None, stop=None):
    from search_observer import observe
    original = ledger['session']
    tip = ledger['node_id']
    if not ledger['edges']:
        raise ValueError('A verified branch needs an accepted prefix')
    session = deepcopy(original)
    network = ledger['network']
    job = deepcopy(session['job'])
    existing = session['nodes'][tip]['depth']
    limits = job['search']
    if depth <= existing:
        raise ValueError('Search depth must exceed the depth of the current verified state')
    # A conversational branch is an interruptible slice, not an exhaustive job.
    # These execution limits neither change the chemistry nor rewrite the job.
    limits.update(depth=depth, stop_after_paths=count, strategy='adaptive',
                  time_budget_seconds=min(limits.get('time_budget_seconds') or 30, 30))
    session['job'] = normalize_job(job)
    session['search_sha256'] = _digest(session['job']['search'])
    session.update(frontier=[tip], cursor=0, next_candidates=[], backlog=[], work=None,
                   expanded_ids=[nid for nid in session['nodes'] if nid != tip], expanded=0)
    with observe(progress, stop):
        return _execute(session, network, include_checkpoint=False)
