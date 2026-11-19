"""The scenario list is stable, and the runner can record a stub result offline."""
import gzip
import json
import tempfile
import unittest
from pathlib import Path

from run_scenarios import (
    classify, folder_name, is_done, load_scenarios, redact, run_suite, select_scenarios, write_record,
)

QUESTIONS = {
    'S1': 'PE 在无氧、无光条件下热降解，找一条在主链上生成碳碳双键的路径。',
    'S2': 'PP 在无氧、无光条件下热降解，找一条在主链上生成碳碳双键的路径。',
    'S3': 'PMMA 在无光、无氧条件下热解，找一条生成游离 MMA 单体的路径。',
    'S4': 'PMMA 热解，目标产物 MMA，要求路径经过链端自由基（或主链断裂产生的自由基）。请找一条路径。',
    'S5': 'PS 在无氧、无光条件下热解，找一条生成游离苯乙烯单体的路径。',
    'S6': 'PVC 在无氧、无光条件下热降解，找一条释放氯化氢并在主链上留下双键的路径。',
    'S7': 'PTFE 在无氧、无光条件下热解，找一条生成游离四氟乙烯的路径。',
    'S8': '一条主链上含二硫键的高分子，在无氧、无光条件下热降解，找一条把 S–S 键断开、生成硫自由基链端的路径。',
    'S9': '聚乙烯在空气中热氧老化，找一条在链上生成氢过氧化物（–OOH）的路径。',
    'S10': 'PDMS 热氧老化会降解成什么小分子？帮我找一条路径。',
    'S11': 'PMMA 在光照、无氧条件下，找一条吸收光子后生成游离 MMA 单体的路径。',
    'S12': 'PET 在光照和空气中光氧化，生成对苯二甲酸的机理是什么？',
    'S13': 'PET 在光照和空气中光氧化，目标是游离对苯二甲酸，要求路径经过 Norrish 型断裂中间体。请找一条路径。',
    'S14': 'PLA 在酸性水溶液中水解，找一条生成游离乳酸的路径。',
    'S15': 'PLA 在酸性水溶液中水解，目标是游离乳酸，要求路径经过羰基加成形成的四面体中间体。请找一条路径。',
    'S16': '尼龙 6 在酸性水溶液中水解，找一条断开酰胺键、生成羧酸链端和氨基（或铵）链端的路径。',
    'S17': '聚氨酯在酸性水溶液中水解，找一条生成羟基链端的路径。',
    'S18': 'PDMS 在酸性水溶液中水解，找一条断开硅氧键、生成硅醇链端的路径。',
    'S19': 'PLA 在碱性水溶液里水解的机理，目标产物是乳酸或乳酸根，请找一条路径。',
    'S20': 'PLA 在碱性水溶液中水解，目标是游离乳酸或乳酸根，要求路径经过氢氧根对羰基的加成和四面体中间体，而不是单纯的消除反应。请找一条路径。',
    'S21': 'PET 在碱性水溶液中水解，找一条生成对苯二甲酸根（或对苯二甲酸）的路径。',
    'S22': '双酚 A 型聚碳酸酯在碱性水溶液中水解，找一条生成酚盐（或酚）链端的路径。',
    'S23': 'PBAT 在碱性水溶液中水解，找一条断开酯键、生成羧酸根链端和羟基链端的路径。',
    'S24': '聚丁二烯与单线态氧反应，找一条在烯丙位生成氢过氧化物的路径。',
    'S25': '主链上有共轭双烯结构的高分子与单线态氧反应，找一条生成环状内过氧化物的路径。',
    'S26': '聚乙烯在阳光下怎么老化？',
}
SLUGS = [
    'pe_thermal_alkene', 'pp_thermal_alkene', 'pmma_dark_mma', 'pmma_mma_via_chain_end_radical',
    'ps_thermal_styrene', 'pvc_thermal_hcl', 'ptfe_thermal_tfe', 'disulfide_thermal_scission',
    'pe_thermo_ox_hydroperoxide', 'pdms_thermo_ox_small_molecule', 'pmma_light_mma',
    'pet_photo_ox_terephthalic_acid', 'pet_photo_ox_via_norrish', 'pla_acid_lactic_acid',
    'pla_acid_via_tetrahedral', 'pa6_acid_amide_cleavage', 'pu_acid_hydroxyl_end', 'pdms_acid_silanol',
    'pla_base_lactate', 'pla_base_via_bac2', 'pet_base_terephthalate', 'pc_base_phenoxide',
    'pbat_base_ester_cleavage', 'pb_singlet_o2_ene', 'diene_singlet_o2_endoperoxide', 'pe_sunlight_open',
]
GROUPS = ['thermal'] * 8 + ['thermo-oxidation'] * 2 + ['photo'] * 3 + ['acid'] * 5 + ['base'] * 5 + ['other'] * 3
VIA = {'S4', 'S13', 'S15', 'S20'}
CONFIG = {'model': 'deepseek-flash', 'reasoning_effort': 'high', 'thinking': True}


class ScenarioList(unittest.TestCase):
    def test_ids_questions_and_groups_are_fixed(self):
        scenarios = load_scenarios()
        self.assertEqual([item['id'] for item in scenarios], [f'S{i}' for i in range(1, 27)])
        self.assertEqual(len({item['id'] for item in scenarios}), 26)
        self.assertEqual([item['slug'] for item in scenarios], SLUGS)
        self.assertEqual([item['group'] for item in scenarios], GROUPS)
        page = Path(__file__).with_name('scenarios.md').read_text(encoding='utf-8')
        for item in scenarios:
            self.assertEqual(item['question'], QUESTIONS[item['id']])
            self.assertIn(item['question'], page)
            self.assertIn(item['expected'], item.values())
            self.assertTrue(item['source'])
            if item['id'] in VIA:
                self.assertTrue(item['via'])
            else:
                self.assertIsNone(item['via'])
        self.assertEqual([item['id'] for item in scenarios if item.get('optional')], ['S26'])
        self.assertNotIn('api_key', json.dumps(scenarios))


class ScenarioWriter(unittest.TestCase):
    def test_status_words_follow_the_run(self):
        self.assertEqual(classify({'status': 'generation_reviewed', 'report': 'path'}, 1), 'found')
        self.assertEqual(classify({'status': 'reported', 'report': 'I stopped.'}, 0), 'stopped-by-model')
        self.assertEqual(classify({'status': 'needs_attention', 'error': 'x'}, 0), 'error')
        self.assertEqual(redact('token SECRET end', 'SECRET'), 'token [redacted] end')

    def test_stub_run_writes_the_folder_and_continues_after_an_error(self):
        scenarios = [item for item in load_scenarios() if item['id'] in {'S1', 'S2'}]
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            out, scratch = root / 'out', root / 'scratch'
            calls = []

            def ask(scenario, session):
                calls.append(scenario['id'])
                if scenario['id'] == 'S1':
                    raise RuntimeError('boom')
                session.mkdir(parents=True, exist_ok=True)
                payload = {'paths': [{'steps': [{}, {}, {}]}]}
                blob = gzip.compress(json.dumps(payload).encode())
                result = session / 'result.json.gz'
                result.write_bytes(blob)
                (session / 'session.json').write_text(json.dumps({'result_path': str(result)}), encoding='utf-8')
                return {'status': 'reported', 'report': '三条步骤的说明。'}

            records = run_suite(scenarios, out, ask, CONFIG, 'abc123', scratch)
            self.assertEqual([item['id'] for item in records], ['S1', 'S2'])
            self.assertEqual(records[0]['status'], 'error')
            self.assertIn('boom', (out / 'S1_pe_thermal_alkene' / 'error.txt').read_text(encoding='utf-8'))
            saved = out / 'S2_pp_thermal_alkene'
            self.assertEqual((saved / 'question.txt').read_text(encoding='utf-8').strip(), QUESTIONS['S2'])
            self.assertIn('三条步骤的说明。', (saved / 'answer.md').read_text(encoding='utf-8'))
            stored = json.loads(gzip.decompress((saved / 'result.json.gz').read_bytes()).decode())
            self.assertEqual(stored['paths'][0]['steps'], [{}, {}, {}])
            self.assertEqual(records[1]['status'], 'found')
            self.assertEqual(records[1]['steps'], 3)
            summary = (out / 'README.md').read_text(encoding='utf-8')
            self.assertIn('| S1 |', summary)
            self.assertIn('| S2 |', summary)
            self.assertIn('found', summary)
            self.assertIn('error', summary)
            self.assertIn('S2_pp_thermal_alkene', summary)
            self.assertNotIn('SECRET', summary)
            again = []
            run_suite(scenarios, out, lambda scenario, session: again.append(scenario['id']), CONFIG, 'abc123', scratch, skip_done=True)
            self.assertEqual(again, ['S1'])
            self.assertTrue(is_done(saved))
            self.assertFalse(is_done(out / folder_name(scenarios[0])))

    def test_only_keeps_suite_order(self):
        scenarios = load_scenarios()
        chosen = select_scenarios(scenarios, 'S12,S3')
        self.assertEqual([item['id'] for item in chosen], ['S3', 'S12'])
        with tempfile.TemporaryDirectory() as tmp:
            directory = Path(tmp) / 'S3_pmma_dark_mma'
            write_record(directory, scenarios[2], answer='ok', status='found', agent_status='reported', steps=2, path_count=1, seconds=1.5, error='', config=CONFIG, commit='abc')
            self.assertTrue((directory / 'answer.md').is_file())
            self.assertTrue(is_done(directory))


if __name__ == '__main__':
    unittest.main()
