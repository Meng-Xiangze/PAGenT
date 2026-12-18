"""Offline benchmark definitions. The runtime and benchmark use the same graph checks."""
import json
from pathlib import Path


def targets():
    rows = json.loads((Path(__file__).resolve().parents[1] / 'test' / 'flash_targets.json').read_text('utf-8'))
    by_case = {n: r for r in rows for n in r['cases']}
    if len(by_case) != sum(len(r['cases']) for r in rows) or set(by_case) != set(range(1, 90)):
        raise ValueError('Missing or duplicated test case')
    return by_case


def quoted_target(target, source):
    """Scripted fixtures use the complete question. They do not test intent parsing."""
    return {field: source if field == 'same' else [
        {'quote': source, ('smiles' if field in ('free', 'present') else 'pattern'): value} for value in items]
        for field, items in target.items()} if target is not None else {'open': dict(quote=source, reason='No fixture target.')}
