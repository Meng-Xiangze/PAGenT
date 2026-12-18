"""Run inside a staged payload. No connection, model, user data or source checkout."""
import json
import os
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from unittest.mock import patch


def check():
    root = Path.cwd()
    sys.path[:0] = [str(root / d) for d in ('workbench', 'mechanism_agent', 'mechanism')]
    for key in ('DEEPSEEK_API_KEY', 'OPENAI_API_KEY', 'TAVILY_API_KEY'):
        os.environ.pop(key, None)
    with TemporaryDirectory() as tmp:
        os.environ.update(POLYMER_KERNEL=str(root / 'mechanism'), POLYMER_UI_DATA=tmp,
                          POLYMER_MECHANISM_CONNECTION=str(Path(tmp) / 'settings.json'), PAGENT_EVIDENCE='on')
        from polymer_pathway_ui import worker, common
        from polymer_mechanism_agent import session
        if any(not Path(m.__file__).resolve().is_relative_to(root) for m in (worker, session)):
            raise RuntimeError('Smoke test must run against the staged payload')
        operations = iter([
            ('define_structure', dict(name='ethane', mapped_smiles='CC', photons=0, repeat_units=None,
                                      assumptions=['Offline fixture'],
                                      endpoint={'cleaved': [dict(quote='断开乙烷的碳碳键', pattern='[C:1]-[C:2]')]})),
            ('check_steps', dict(rule_id='primitive.homolysis_recombination', atom_roles=dict(a=1, b=2))),
            ('decide_rearrangement', dict(decision='none_needed', reason='Retain both radicals.')),
            ('confirm_path', {}),
        ])

        def respond(client, config, messages, tools):
            available = {t['function']['name'] for t in tools}
            if ('propose_added_rule' in available) != (mode == 'rule_intake'):
                raise RuntimeError('Rule editor tools exposed in the wrong mode')
            if ('evidence' in available) != (mode == 'research'):
                raise RuntimeError('Unexpected evidence tools')
            op = next(operations, None)
            if not op:
                return dict(role='assistant', content='Done.'), {}
            name, args = op
            snap = messages[-1]['content']
            current = json.loads(snap[snap.index('{'):])
            if name == 'decide_rearrangement':
                args = dict(args, check_id=current['check_id'])
            if name == 'confirm_path':
                args = dict(path_id=current['path']['path_id'])
            if name not in available:
                raise RuntimeError(name)
            call = dict(id=str(model.call_count), type='function', function=dict(name=name, arguments=json.dumps(args)))
            return dict(role='assistant', content='', tool_calls=[call]), {}

        settings = dict(base_url='https://offline.invalid', api_format='chat')
        for mode in ('research', 'rule_intake'):
            folder = Path(tmp) / mode
            common.write(folder / 'task.json', dict(id=mode, title='Test'))
            common.write(folder / 'request.json', dict(language='zh', text='请断开乙烷的碳碳键。' if mode == 'research' else '离线验证', origin=mode))
            with patch('openai.OpenAI'), patch('polymer_mechanism_agent.connection.api_settings',
                                              return_value=(settings, 'offline')), \
                    patch('polymer_mechanism_agent.provider.invoke', side_effect=respond) as model:
                worker.run(folder, 'ask')
            meta = common.read(folder / 'task.json')
            if meta['status'] != 'reported' or model.call_count != (5 if mode == 'research' else 1):
                raise RuntimeError((mode, meta.get('error'), model.call_count))
            state = common.read(folder / 'session.json')
            if mode == 'research' and (not session.mechanism_confirmed(state) or
                                       not state['path_confirmation']['endpoint_verified']):
                raise RuntimeError('Expected a confirmed path')
            print('Staged workbench OK', mode, model.call_count)
        separate = {'pyscf', 'geometric', 'polymer_mechanism_agent.calculations',
                    'disk_backend.src.mechanism_search', 'disk_backend.src.photochemical_event_rules',
                    'disk_backend.src.concerted_event_rules', 'disk_backend.src.generic_radical_rules'}
        loaded = separate.intersection(sys.modules)
        if loaded:
            raise RuntimeError(f'Unexpected dependencies of the agent loop: {sorted(loaded)}')


if __name__ == '__main__':
    check()
