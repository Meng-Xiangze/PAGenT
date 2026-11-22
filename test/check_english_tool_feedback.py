"""Offline checks for the English model-facing channel and localized user content."""
from pathlib import Path
import json
import sys
from tempfile import TemporaryDirectory
import unittest

ROOT=Path(__file__).resolve().parents[1]
for key in ('mechanism_agent','mechanism','workbench'):
    sys.path.insert(0,str(ROOT/key))

from polymer_mechanism_agent.session import execute,provider_messages

class EnglishReceiptTest(unittest.TestCase):
    def test_live_and_inspected_receipts_are_english_without_rewriting_data(self):
        authored='用户指定的名称'
        for lang in ('zh','en'):
            with self.subTest(lang=lang),TemporaryDirectory() as tmp:
                root=Path(tmp)
                state={'language':lang,'messages':[]}
                result=execute(root,state,'select_intermediate',{},'select')
                self.assertEqual(result['reason'],'invalid_intermediate_selector')
                result['step_summary']=authored
                state['journal']={'select':{'tool':'select_intermediate','status':'complete','result':result}}
                state['messages']=[
                    {'role':'assistant','tool_calls':[{'id':'select','function':{'name':'select_intermediate','arguments':'{}'}}]},
                    {'role':'tool','tool_call_id':'select','content':'{}'}]
                receipts=[json.loads(m['content']) for m in provider_messages(state) if m['role']=='tool']
                self.assertEqual(len(receipts),1)
                receipt=receipts[0]
                self.assertIn('Specify one exact prefix digest',receipt['next_action']['text'])
                self.assertNotIn('next_action',receipt['evidence'])
                self.assertEqual(receipt['evidence']['step_summary'],authored)
                self.assertEqual(execute(root,state,'inspect_tool_receipt',{'call_id':'select'},'read')['receipts'][0],receipt)

    def test_diagnostic_language_does_not_change_user_facing_caption(self):
        state={'language':'zh'}
        bad=execute(Path('/unused'),state,'draw_chemistry',{'reactants':['not_smiles']},'bad')
        self.assertEqual(bad['reason_code'],'structure_not_drawable')
        self.assertIn('cannot be drawn',bad['reason'])
        drawing=execute(Path('/unused'),state,'draw_chemistry',{'reactants':['CC'],'products':['CC'],'caption':'用户图注','basis':'illustration'},'ok')
        self.assertIn('用户图注',drawing['chemical_drawing']['caption'])
        self.assertIn('独立示意',drawing['chemical_drawing']['caption'])

if __name__=='__main__':unittest.main()
