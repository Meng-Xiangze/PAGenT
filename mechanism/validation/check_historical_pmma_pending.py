"""Replay 53 pending fragments recorded in an earlier PMMA light search.

When copied to mechanism/validation, the repository and fixture are found
automatically. An external checkout can be supplied explicitly with --repo.
No reaction-network search is started.
"""
import argparse
import hashlib
import json
import sys
from pathlib import Path

parser = argparse.ArgumentParser()
parser.add_argument('--repo', type=Path, default=Path(__file__).resolve().parents[2])
parser.add_argument('--fixture', type=Path,
                    default=Path(__file__).resolve().parent / 'fixtures' / 'historical_pmma_pending_53.json')
parser.add_argument('--output', type=Path)
args = parser.parse_args()
sys.path.insert(0, str(args.repo.resolve() / 'mechanism'))
from disk_backend.src.event_policy import validate_event as replay_event
from disk_backend.src.reaction_engine import UnifiedReactionNetwork


def event_id(event):
    return hashlib.sha256(json.dumps(event, sort_keys=True, ensure_ascii=True,
                          separators=(',', ':')).encode()).hexdigest()


fixture = json.loads(args.fixture.read_text(encoding='utf-8'))
outcomes = []
for case in fixture['cases']:
    network = UnifiedReactionNetwork(policy='restricted_ions', enable_ionic=True)
    source = network.register_pending_fragment(case['graph'], origin=case['origin_family'])
    outcome = {'graph': case['graph'], 'historical_content_id': case['historical_content_id']}
    try:
        events = network.state_channels((source,))
        assert len(events) == 1, f'Expected one state event, got {len(events)}'
        event = json.loads(json.dumps(events[0]))
        outcome['event_id'] = event_id(event)
        assert outcome['event_id'] == case['expected_event_id'], 'Event ID changed'
        outcome['replay'] = replay_event(event, policy='restricted_ions')
        assert outcome['replay']['valid'], 'Mapped event replay failed'
        if 'previous_error' in case:
            assert event['photons'] == 0, 'Unexpected extra absorption'
            assert event['physical_edits'] == [], 'Unexpected physical bond edits'
            maps = event['source_atom_maps']
            edits = [dict(edit, atom_maps=[maps[index] for index in edit['atoms']])
                     for edit in event['electronic_representation_edits']]
            assert edits == case['expected_electronic_edits'], 'Representation edits changed'
            assert event['radical_edits'] == case['expected_radical_edits'], 'Radical edits changed'
            assert event['product_tokens'] == case['expected_products'], 'Products changed'
            outcome['registered_event_replay'] = network.validate_event(event)
            assert outcome['registered_event_replay']['valid'], 'Registered-event replay failed'
            outcome.update(photons=event['photons'], physical_edits=event['physical_edits'],
                           electronic_representation_edits=edits, radical_edits=event['radical_edits'])
        outcome['status'] = 'pass'
    except Exception as exc:
        outcome.update(status='fail', error_type=type(exc).__name__, error=str(exc))
    outcomes.append(outcome)

report = {'fixture_version': fixture['fixture_version'],
          'source_sha256': fixture['source']['checkpoint_sha256'],
          'total': len(outcomes), 'passed': sum(x['status'] == 'pass' for x in outcomes),
          'previous_failures': sum('previous_error' in x for x in fixture['cases']),
          'outcomes': outcomes}
if args.output:
    args.output.write_text(json.dumps(report, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
print(json.dumps({k: v for k, v in report.items() if k != 'outcomes'}))
for item in outcomes:
    if item['status'] != 'pass':
        print(f"FAIL {item['historical_content_id']}: {item['error_type']}: {item['error']}")
raise SystemExit(0 if report['passed'] == report['total'] else 1)
