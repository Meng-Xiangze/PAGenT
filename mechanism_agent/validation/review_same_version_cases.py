"""Compare the separately recorded one-plus-21 live cases and their frozen sources."""
import importlib.util
import json
from pathlib import Path

ROOT=Path(__file__).resolve().parents[2]
REPORT=ROOT/'mechanism_agent/reports/user-release-20261118'


def read(name):
    return json.loads((REPORT/name).read_text(encoding='utf-8'))


def normalise(mapping):
    return {key.replace('\\','/'):value for key,value in mapping.items()}


def graph(document):
    atoms=[{key:atom.get(key) for key in ('id','element','charge','radical','isotope','hydrogen_mode','hydrogens')} for atom in document['atoms']]
    return {'mode':document['mode'],'atoms':atoms,'bonds':document['bonds'],'connections':document['connections']}


def main():
    first=read('prepare-contract-manifest.json');single=read('prepare-contract-frozen-assessment.json')
    other=read('after-save-other21-manifest.json');summary=read('after-save-other21-summary.json')
    spec=importlib.util.spec_from_file_location('pagent_cases',ROOT/'mechanism_agent/validation/live_acceptance.py')
    cases=importlib.util.module_from_spec(spec);spec.loader.exec_module(cases)
    first_sources=normalise(first['source_sha256']);other_sources=normalise(other['sources'])
    relevant=lambda key:key.startswith(('mechanism_agent/polymer_mechanism_agent/','mechanism/disk_backend/src/')) or key=='mechanism_agent/validation/live_acceptance.py'
    first_common={key:value for key,value in first_sources.items() if relevant(key)}
    other_common={key:value for key,value in other_sources.items() if relevant(key)}
    expected_other={key:value for key,value in cases.CASES.items() if key!='explicit_reactants'}
    observed=[item['case'] for item in summary['cases']]
    checks={'same_agent_kernel_and_case_script':bool(first_common) and first_common==other_common,
            'single_input_matches_original':first['case']==cases.CASES['explicit_reactants'],
            'single_starting_graph_matches_original':graph(first['drawing'])==graph(cases.document('CCOC(C)=O')),
            'other_inputs_match_original':other['cases']==expected_other,
            'other_results_complete_and_unique':len(observed)==len(set(observed))==21 and set(observed)==set(expected_other),
            'source_unchanged_during_runs':single['checks']['source_unchanged'] and all(item['source_unchanged'] for item in summary['cases']),
            'per_case_call_limit':single['api_calls']<=6 and all(item.get('api_calls',7)<=6 for item in summary['cases'])}
    out={'schema':'pagent-same-version-review-v1','shared_source_entries':len(first_common),
         'separate_explicit_reactants':{'passed':single['passed'],'api_calls':single['api_calls']},
         'other_cases':{'total':len(summary['cases']),'passed':summary['passed'],'api_calls':summary['api_calls'],
                        'failed':[{'case':item['case'],'checks':[key for key,value in item['checks'].items() if not value]} for item in summary['cases'] if not item['passed']]},
         'checks':checks,'integrity_passed':all(checks.values())}
    print(json.dumps(out,ensure_ascii=False,indent=2))
    return 0 if out['integrity_passed'] else 1


if __name__=='__main__':raise SystemExit(main())
