"""Review the saved PE/sketch case without a model call or a new search."""
import gzip
import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'mechanism'))

from disk_backend.src.mechanism_io import _network
from mechanism_api import verify_result


def digest(value):
    data = json.dumps(value, sort_keys=True, ensure_ascii=False, separators=(',', ':')).encode()
    return hashlib.sha256(data).hexdigest()


def main():
    report = ROOT / 'mechanism_agent' / 'reports' / 'user-release-20261118'
    fixture = json.loads((report / 'sketch-switch-audit-input.json').read_text(encoding='utf-8'))
    source = ROOT / 'mechanism' / 'examples' / 'pe_thermal_alkene.json'
    template = json.loads(source.read_text(encoding='utf-8'))
    with gzip.open(report / fixture['result_file'], 'rt', encoding='utf-8') as stream:
        result = json.load(stream)
    contexts = fixture['actual_contexts']
    target = result['paths'][0]['target_token'] if result.get('paths') else None
    descriptor = _network(result).descriptor(target) if target else {}
    verification = verify_result(result)
    checks = {
        'template_file_unchanged': hashlib.sha256(source.read_bytes()).hexdigest() == fixture['template_sha256'],
        'selected_context_matches_pe_template': digest(contexts) == digest(template['contexts']),
        'result_context_matches_selected_context': digest(result['job']['contexts']) == digest(contexts),
        'sketch_matches_test_fixture': fixture['saved_sketch'] == fixture['expected_starting_sketch'],
        'ethylene_target': result['job'].get('target') == {'smiles': 'C=C', 'scope': 'molecule'},
        'dark_oxygen_free': result['job']['conditions']['max_photons'] == 0 and not result['job']['reactants'],
        'at_least_one_path': bool(result.get('paths')),
        'free_target': descriptor.get('kind') == 'ordinary_graph' and all(
            not component.get('open_port_ids') for component in descriptor.get('components', [])),
        'replay_passed': verification.get('status') == 'passed' and verification.get('paths_replayed', 0) >= 1,
    }
    receipt = {
        'schema': 'pagent-sketch-switch-review-v1',
        'original_automated_case_passed': fixture['original_automated_case_passed'],
        'original_failed_check': fixture['original_failed_check'],
        'template_context_sha256': digest(template['contexts']),
        'selected_context_sha256': digest(contexts),
        'result_context_sha256': digest(result['job']['contexts']),
        'saved_sketch_sha256': digest(fixture['saved_sketch']),
        'fixture_sketch_sha256': digest(fixture['expected_starting_sketch']),
        'path_count': len(result.get('paths', [])),
        'stop_reason': result.get('stop_reason'),
        'verification': {key: verification.get(key) for key in ('status', 'events_verified', 'transitions_verified', 'paths_replayed')},
        'checks': checks,
        'review_passed': all(checks.values()),
    }
    print(json.dumps(receipt, ensure_ascii=False, indent=2))
    return 0 if receipt['review_passed'] else 1


if __name__ == '__main__':
    raise SystemExit(main())
