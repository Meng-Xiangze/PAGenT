"""Regressions from incorrect atom narratives and prepared-task summaries."""
import tempfile
import unittest
from pathlib import Path
from polymer_mechanism_agent import session
from polymer_mechanism_agent.reporting import bond_change_equation,bond_change_report,pathway_report,task_report
from polymer_pathway_ui.common import load_result
from polymer_pathway_ui.server import public_messages

class VerifiedReports(unittest.TestCase):
 def test_bond_equation_distinguishes_cleavage_from_increased_bond_order(self):
  event={'source_atom_maps':[1,7,28,2,8,29], 'physical_edits':[
   {'atoms':[0,1],'before':1,'after':0},
   {'atoms':[0,2],'before':1,'after':2},
   {'atoms':[3,4],'before':1,'after':0},
   {'atoms':[3,5],'before':0,'after':1},
   {'atoms':[1,4],'before':1,'after':2},
   {'atoms':[2,5],'before':2,'after':1},
  ]}
  atoms={1:'O',7:'C',28:'C',2:'H',8:'C',29:'O'}
  chinese=bond_change_equation(event,atoms,'zh')
  english=bond_change_equation(event,atoms,'en')
  self.assertIn(r'\{O_{1}-C_{7},\;O_{1}-C_{28},\;H_{2}-C_{8},\;C_{7}-C_{8},\;C_{28}=O_{29}\}',chinese)
  self.assertIn(r'\{O_{1}=C_{28},\;H_{2}-O_{29},\;C_{7}=C_{8},\;C_{28}-O_{29}\}',chinese)
  self.assertIn('断开 $O_{1}—C_{7}$ (1 → 0)',chinese)
  self.assertIn('$O_{1}—C_{28}$ 键级 1 → 2',chinese)
  self.assertNotIn('断开 $O_{1}—C_{28}$',chinese)
  self.assertIn('Break $O_{1}—C_{7}$ (1 → 0)',english)
  self.assertIn('$O_{1}—C_{28}$ bond order 1 → 2',english)
 def test_bond_equation_shows_aromatic_and_triple_bonds(self):
  event={'source_atom_maps':[1,2,3], 'physical_edits':[
   {'atoms':[0,1],'before':1.5,'after':1},
   {'atoms':[1,2],'before':3,'after':2},
  ]}
  equation=bond_change_equation(event,{1:'C',2:'C',3:'N'})
  self.assertIn(r'C_{1}:C_{2}',equation)
  self.assertIn(r'C_{2}\equiv N_{3}',equation)
  self.assertIn(r'C_{1}-C_{2}',equation)
  self.assertIn(r'C_{2}=N_{3}',equation)
 def test_network_bond_report_selects_the_recorded_event(self):
  result=load_result((Path(__file__).resolve().parents[1] / 'workbench')/'examples/PBAT_AA.json.gz')
  key,event=next(iter(result['network']['events'].items()))
  report=bond_change_report(result,event_id=key,language='en')
  self.assertIn('Event 1',report)
  self.assertIn('Break ',report)
  self.assertIn('Form ',report)
  self.assertNotIn('Event 2',report)
 def test_distinct_cleavage_and_double_bond_are_reported_from_events(self):
  session.load_kernel()
  result=load_result((Path(__file__).resolve().parents[1] / 'workbench')/'examples/PMMA.json.gz')
  report=pathway_report(result,[1],'en')
  self.assertIn('Break $C_{38}—C_{31}$',report)
  self.assertIn('$C_{16}—C_{38}$ bond order 1 → 2',report)
  self.assertNotIn('same repeat',report)
  self.assertNotIn('favourable',report)
 def test_prepared_summary_reports_actual_limits_and_inventory(self):
  job={'conditions':{'allow_thermal':True,'max_photons':0},'search':{'depth':12,'time_budget_seconds':120},'target':{'smiles':'O=C=O'},'constraints':{'ordered':['C=O','[C-]#[O+]']},'reactants':[{'smiles':'O=O','count':2,'oxygen_term':'a1Delta_g'},{'smiles':'[18OH2]','count':2}]}
  for language in ('zh','en'):
   text=task_report(job,language)
   self.assertIn('12',text);self.assertIn('120 s',text);self.assertIn('¹O₂ (a¹Δg)',text);self.assertIn('[18OH2]',text)
   self.assertNotIn('a1Delta_g',text);self.assertNotIn('task_digest',text)
  self.assertIn('allowed',task_report(job,'en'))
  job['reactants']=[{'smiles':'[O-][O]','count':1,'oxygen_term':'X3Sigma_g-'}]
  self.assertNotIn('³O₂',task_report(job,'zh'))
  self.assertIn('[O][O-]',task_report(job,'en'))
 def test_only_persisted_public_text_is_displayed(self):
  msg={'role':'assistant','content':'Wrong raw atom story','public_content':'Actual replayed event report','public_format':2}
  self.assertEqual(public_messages({'messages':[msg]})[0]['content'],'Actual replayed event report')
 def test_oxygen_branches_label_bond_endpoints_and_keep_separate_inputs(self):
  from polymer_mechanism_agent.oxygen_flow import oxygen_flow
  result=load_result(Path(__file__).resolve().parents[1]/'mechanism/reports/pe_oxygen_hydroperoxide.result.json.gz')
  inputs=oxygen_flow(result)['oxygen_inputs']
  self.assertEqual([row['atom_maps'] for row in inputs],[[7,8],[9,10]])
  self.assertEqual([row['initial'][0]['electronic_state'] for row in inputs],['X3Sigma_g-','X3Sigma_g-'])
  capture=next(group for group in inputs[0]['groups'] if group['family']=='triplet O2 radical capture')
  edits=capture['example_branch'][-1]['bond_changes']
  formed=next(edit for edit in edits if edit['before']==0 and edit['after']==1)
  self.assertEqual({(atom['map'],atom['element']) for atom in formed['atoms']},{(1,'C'),(8,'O')})
  self.assertEqual(inputs[0]['regenerated_free_oxygen']['recorded_transitions'],0)

class LocalStructureTests(unittest.TestCase):
 def setUp(self):
  from polymer_mechanism_agent.store import write
  self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup)
  self.root=Path(self.tmp.name)
  self.result=load_result((Path(__file__).resolve().parents[1] / 'workbench')/'examples/PBAT_AA.json.gz')
  self.result_path=self.root/'result.json';write(self.result_path,self.result)
  self.state={'result_path':str(self.result_path),'language':'zh',
              'inspection':{'result_sha256':session.digest(self.result),
                            'verification':{'status':'passed'}}}

 def inspect(self,**selector):
  return session.execute(self.root,self.state,'inspect_paths',{'view':'local_structure',**selector},'read')

 def test_recorded_event_reports_actual_bonds_and_proton_neighbors(self):
  event_id=next(iter(self.result['network']['events']))
  local=self.inspect(event_id=event_id,atom_maps=[1,47,48])['local_structure']
  self.assertEqual(local['event_id'],event_id)
  edits={(tuple(a['map'] for a in change['atoms']),change['before'],change['after'])
         for change in local['center']}
  self.assertTrue(any(set(pair)=={47,48} and before==1 and after==0 for pair,before,after in edits))
  self.assertTrue(any(set(pair)=={1,47} and before==0 and after==1 for pair,before,after in edits))
  atoms={atom['map']:atom for atom in local['atoms']}
  self.assertEqual(atoms[1]['element'],'O');self.assertEqual(atoms[47]['element'],'H')
  self.assertEqual(atoms[48]['element'],'O')
  self.assertIn(48,{n['map'] for n in atoms[47]['before']['neighbors']})
  self.assertIn(1,{n['map'] for n in atoms[47]['after']['neighbors']})
  self.assertEqual(atoms[1]['before']['charge'],-1)
  self.assertEqual(atoms[1]['after']['charge'],0)

 def test_path_step_uses_path_order_and_full_event_key(self):
  local=self.inspect(path_rank=1,step_number=1)['local_structure']
  event=self.result['network']['events'][local['event_id']]
  self.assertEqual(event['family'],'nucleophilic carbonyl addition')
  edits={(frozenset(a['map'] for a in change['atoms']),change['before'],change['after'])
         for change in local['center']}
  self.assertIn((frozenset((28,29)),2,1),edits)
  self.assertIn((frozenset((28,48)),0,1),edits)

 def test_missing_event_and_atom_return_errors(self):
  with self.assertRaises(ValueError):self.inspect(event_id='no-such-event')
  with self.assertRaises(ValueError):self.inspect(event_id=1,atom_maps=[99999])

 def test_continuation_remains_a_port_and_not_a_neighbor_atom(self):
  detail=self.inspect(event_id=1,atom_maps=[44])['local_structure']['atoms'][0]
  self.assertTrue(detail['before']['polymer_bound'])
  self.assertEqual(detail['before']['continuation'][0]['id'],'polymer:2:right')
  self.assertNotIn(0,{neighbor['map'] for neighbor in detail['before']['neighbors']})

 def test_radical_change_is_taken_from_the_recorded_structure(self):
  from polymer_mechanism_agent.local_structure import LocalStructure
  result=load_result((Path(__file__).resolve().parents[1] / 'workbench')/'examples/PMMA.json.gz')
  event=result['network']['events']['6dc3a7993ba1dac0737e58ef3d390c15d1c3539232ec44401eea03a0972b20d8']
  atoms=LocalStructure(result).event(event,atom_maps=[12,13],details=True)['atoms']
  self.assertEqual([(a['element'],a['before']['radical'],a['after']['radical']) for a in atoms],
                   [('O',0,1),('C',0,1)])

if __name__=='__main__':unittest.main()
