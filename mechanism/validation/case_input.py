"""Read an optional, content-verified set of frozen study inputs."""
import hashlib
import json
import os
from pathlib import Path


def read_case(original, group, name):
    directory = os.environ.get('PAGENT_CASE_INPUTS')
    if not directory:
        return Path(original).read_bytes(), False
    root = Path(directory)
    key = group + '/' + name
    expected = json.loads((root / 'manifest.json').read_text(encoding='utf-8'))['cases'][key]['sha256']
    raw = (root / group / (name + '.job.json')).read_bytes()
    if hashlib.sha256(raw).hexdigest() != expected:
        raise ValueError('Frozen study input changed: ' + key)
    job = json.loads(raw)
    if job['search'].get('time_budget_seconds', 'missing') is not None:
        raise ValueError('Frozen study input has a time limit: ' + key)
    return raw, True
