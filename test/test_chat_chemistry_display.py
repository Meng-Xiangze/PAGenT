from unittest import TestCase

from polymer_pathway_ui.server import attach_tool_io


class ChatChemistryDisplay(TestCase):
    def setUp(self):
        self.diagram = {
            'kind': 'reaction',
            'reactants': ['CC(=O)OCC'],
            'products': ['CC(=O)O[CH2]', '[CH3]'],
            'caption': '酯侧碳链断裂成两个自由基',
        }
        self.entry = {
            'tool': 'draw_chemistry',
            'status': 'complete',
            'completed_at': 103,
            'result': {'chemical_drawing': self.diagram},
        }
        self.start = dict(tool='draw_chemistry', call_id='chem', time=101, kind='tool_start')
        self.clarification = dict(kind='model_text', time=104, text='你希望看这一根键吗？')

    def test_saved_artifact_attach_survives_each_reload_without_duplicates(self):
        end = {**self.start, 'kind': 'tool_end', 'time': 103}
        for _ in range(2):
            events = attach_tool_io([self.start, end, self.clarification], {'chem': self.entry})
            self.assertEqual(len(events), 3)
            self.assertEqual(events[1]['result']['chemical_drawing'], self.diagram)
            self.assertEqual(events[2]['text'], self.clarification['text'])

    def test_recover_committed_artifact_if_end_event_did_not_flush(self):
        events = attach_tool_io([self.start, self.clarification], {'chem': self.entry})
        self.assertEqual([event['kind'] for event in events], ['tool_start', 'tool_end', 'model_text'])
        self.assertEqual(events[1]['result']['chemical_drawing'], self.diagram)

    def test_pending_artifact_is_not_fabricated(self):
        events = attach_tool_io([self.start], {'chem': {**self.entry, 'status': 'started'}})
        self.assertEqual(len(events), 1)
        self.assertNotIn('result', events[0])
