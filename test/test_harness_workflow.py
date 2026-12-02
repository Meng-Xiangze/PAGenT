import sys,json,tempfile,unittest
from copy import deepcopy
from pathlib import Path
from unittest.mock import patch
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'mechanism_agent'))
from polymer_mechanism_agent import session
from polymer_mechanism_agent.store import write,read
from polymer_mechanism_agent.drawing import save_drawing

def atom(i,e,x,radical=0):
 return dict(id=i,element=e,x=x,y=200,charge=0,radical=radical,isotope=0,hydrogens=0,hydrogen_mode='auto')
def drawing():
 return dict(version='pagent-drawing-v1',name='chain',mode='periodic',notes='',atoms=[atom('p','*',100),atom('a','C',140),atom('b','C',180),atom('q','*',220)],bonds=[dict(a='p',b='a',order=1),dict(a='a',b='b',order=1),dict(a='b',b='q',order=1)],connections=[dict(a='p',b='q',offset=[1,0,0])])
def response(name=None,args=None):
 m={'role':'assistant','content':'' if name else '当前绘图尚未改变。'}
 if name:m['tool_calls']=[{'id':'call1','type':'function','function':{'name':name,'arguments':json.dumps(args)}}]
 return m,{}
def initial():return dict(api_calls=0,journal={},messages=[],limits={'max_api_calls':3},language='zh',question=None)
class HarnessWorkflow(unittest.TestCase):
 def ask_with(self,root,state,result,text):
  write(root/'session.json',state)
  with patch('polymer_mechanism_agent.connection.api_settings',return_value=({'api_format':'chat','base_url':'http://unused'},'test')),patch('openai.OpenAI'),patch('polymer_mechanism_agent.provider.invoke',return_value=result) as invoke:
   receipt=session.ask(text,root)
  self.assertEqual(invoke.call_count,1)
  return receipt,read(root/'session.json')
 def test_plain_question_one_model_request_no_tool_side_effect(self):
  with tempfile.TemporaryDirectory() as tmp:
   state=initial();state['semantic_intent']={'action':'model_material'};state['drawing_proposal']={'document':drawing()}
   receipt,s=self.ask_with(Path(tmp),state,response(),'为什么还没完成？')
   self.assertEqual(receipt['status'],'reported');self.assertEqual(s['journal'],{});self.assertEqual(s['drawing_proposal'],state['drawing_proposal'])
 def test_methyl_start_direct_drawing_tool_without_parser_round(self):
  with tempfile.TemporaryDirectory() as tmp:
   state=initial();old=dict(version='pagent-drawing-v1',name='',mode='finite',notes='',atoms=[atom('old','C',200,1)],bonds=[],connections=[]);save_drawing(state,old)
   receipt,s=self.ask_with(Path(tmp),state,response('propose_drawing_edit',dict(kind='replace',mapped_smiles='[*:1]CC[*:2]',mode='periodic',connections=[{'a':'a1','b':'a2','offset':[1,0,0]}],explanation='生成带续链的结构草稿。')),'重新画一段线性聚合物')
   self.assertEqual(receipt['status'],'drawing_working');self.assertEqual(s['drawing_document'],old);self.assertNotIn('drawing_proposal',s);self.assertEqual(len(s['drawing_working_document']['connections']),1);self.assertEqual(sum(a['element']=='C' for a in s['drawing_working_document']['atoms']),2)
 def test_resume_after_applied_drawing_does_not_call_model_or_apply_twice(self):
  from polymer_mechanism_agent.drawing import stage_assistance
  with tempfile.TemporaryDirectory() as tmp:
   root=Path(tmp);state=initial();stage_assistance(state,drawing())
   requested=response('propose_drawing_edit',dict(kind='replace',mapped_smiles='[*:1]CCC[*:2]',mode='periodic',connections=None,explanation='已更新链段。'))
   receipt,s=self.ask_with(root,state,requested,'画一个新链段')
   self.assertEqual(receipt['status'],'drawing_working');self.assertEqual(len(s['drawing_edit_history']),1)
   s['status']='paused';write(root/'session.json',s)
   with patch('polymer_mechanism_agent.provider.invoke') as invoke:
    resumed=session.ask('',root)
    invoke.assert_not_called()
   self.assertEqual(resumed['status'],'drawing_working');self.assertTrue(resumed['reused'])
   self.assertEqual(len(read(root/'session.json')['drawing_edit_history']),1)
 def test_ai_drawing_undo_restores_previous_canvas_without_model(self):
  from fastapi import HTTPException
  from polymer_pathway_ui import server
  from polymer_mechanism_agent.drawing import stage_assistance
  with tempfile.TemporaryDirectory() as tmp:
   root=Path(tmp);state=initial();original=drawing();stage_assistance(state,original)
   session.execute(root,state,'propose_drawing_edit',dict(kind='replace',mapped_smiles='[*:1]CCC[*:2]',mode='periodic',connections=None,explanation='已更新链段。'),'edit')
   updated=state['drawing_working_document'];write(root/'session.json',state);write(root/'task.json',{'id':'test','status':'drawing_working'})
   with patch.object(server,'directory',return_value=root),patch.object(server,'alive',return_value=False),patch.object(server,'launch') as launch,patch('polymer_mechanism_agent.provider.invoke') as invoke:
    self.assertTrue(server.state(root)['can_undo_drawing'])
    changed=deepcopy(updated);changed['name']='newer manual edit'
    with self.assertRaises(HTTPException) as exc:server.undo_drawing('test',{'document':changed})
    self.assertEqual(exc.exception.status_code,409)
    restored=server.undo_drawing('test',{'document':updated})
    self.assertEqual(restored['document'],original);self.assertFalse(server.state(root)['can_undo_drawing'])
    launch.assert_not_called();invoke.assert_not_called()
   self.assertEqual(read(root/'session.json')['drawing_working_document'],original)
 def test_tools_do_not_disappear_with_phase_or_existing_graph(self):
  baseline=session.tool_definitions({'language':'zh'})
  for state in ({'interpretation_needed':True},{'drawing_document':drawing(),'semantic_intent':{'action':'model_material'}},{'question':{'question':'x'}},{'semantic_intent':{'action':'discuss'}}):
   self.assertEqual(session.tool_definitions(state),baseline)
 def test_confirm_and_use_structure_never_launch_worker(self):
  from polymer_pathway_ui import server
  with tempfile.TemporaryDirectory() as tmp:
   root=Path(tmp);state=initial();save_drawing(state,drawing());write(root/'session.json',state);write(root/'task.json',{'id':'test','status':'structure_ready'})
   with patch.object(server,'directory',return_value=root),patch.object(server,'alive',return_value=False),patch.object(server,'launch') as launch:
    result=server.confirm_structure('test',{'structure_sha256':state['material_draft']['structure_sha256']})
    self.assertEqual(result['status'],'structure_confirmed');launch.assert_not_called()
    result=server.save_structure_drawing('test',{'document':drawing(),'language':'zh'})
    self.assertEqual(result['status'],'structure_confirmed');launch.assert_not_called()
   s=read(root/'session.json');self.assertTrue(s['material_draft']['confirmed']);self.assertEqual(s['api_calls'],0);self.assertFalse(s['messages'])
 def test_mapped_polymer_drawing_can_be_prepared_saved_and_confirmed(self):
  from fastapi import HTTPException
  from polymer_pathway_ui import server
  from polymer_mechanism_agent.drawing import stage_assistance,propose_edit_request
  empty=dict(version='pagent-drawing-v1',name='',mode='unspecified',notes='',atoms=[],bonds=[],connections=[])
  state=initial();stage_assistance(state,empty)
  result=propose_edit_request(state,dict(kind='assemble',units=[{'repeat_smiles':'[*:1]CC(c1ccccc1)[*:2]'},{'repeat_smiles':'[*:1]CC(C)(C(=O)OC)[*:2]'}],explanation='交替链段'))
  proposal=result['proposal'];doc=proposal['document']
  self.assertEqual(sum(a['element']=='*' for a in doc['atoms']),2)
  self.assertEqual(len(doc['connections']),1)
  self.assertTrue(doc['molfile'])
  with tempfile.TemporaryDirectory() as tmp:
   root=Path(tmp);write(root/'session.json',state);write(root/'task.json',{'id':'test','status':'drawing_proposed','error':'stale error'})
   write(root/'response.json',{'status':'drawing_proposed'})
   with patch.object(server,'directory',return_value=root),patch.object(server,'alive',return_value=False),patch.object(server,'launch') as launch,patch('polymer_mechanism_agent.provider.invoke') as invoke:
    adopted=server.adopt_drawing('test',{'proposal_sha256':proposal['proposal_sha256'],'document':empty})
    self.assertEqual(adopted['document'],doc)
    self.assertEqual(read(root/'response.json')['status'],'drawing_working')
    self.assertIsNone(read(root/'task.json')['error'])
    preview=server.preview_structure(doc);self.assertFalse(preview['pending'])
    receipt=server.save_structure_drawing('test',{'document':doc,'language':'zh'})
    self.assertEqual(receipt['status'],'structure_confirmed')
    launch.assert_not_called();invoke.assert_not_called()
    bad=deepcopy(doc);next(a for a in bad['atoms'] if a['element']=='*')['element']='R'
    with self.assertRaises(HTTPException) as exc:server.preview_structure(bad)
    self.assertEqual((exc.exception.status_code,exc.exception.detail),(422,'Unsupported element: R'))
   restored=read(root/'session.json')
   self.assertEqual(restored['api_calls'],0);self.assertTrue(restored['material_draft']['confirmed'])
   self.assertEqual(restored['drawing_document']['connections'],doc['connections'])
 def test_unfinished_or_invalid_sketch_is_saved_for_conversation(self):
  from polymer_pathway_ui import server
  from polymer_mechanism_agent.session import model_state
  incomplete=drawing();incomplete['connections']=[]
  invalid=dict(version='pagent-drawing-v1',name='',mode='finite',notes='',
   atoms=[atom('c','C',100)]+[atom('h'+str(i),'H',140+i*40) for i in range(5)],
   bonds=[dict(a='c',b='h'+str(i),order=1) for i in range(5)],connections=[])
  editor_problem=deepcopy(drawing());editor_problem['editor_issue']='The editor needs a defined bond.'
  for sketch in (incomplete,invalid,editor_problem):
   with self.subTest(sketch=sketch.get('editor_issue',sketch['mode'])),tempfile.TemporaryDirectory() as tmp:
    root=Path(tmp);state=initial();save_drawing(state,drawing())
    session.confirm_material(state,state['material_draft']['structure_sha256'],source='test')
    state['result_path']='existing-result.json';state['job_path']='existing-job.json'
    before=deepcopy(state);write(root/'session.json',state);write(root/'task.json',{'id':'test','status':'complete'})
    with patch.object(server,'directory',return_value=root),patch.object(server,'alive',return_value=False),patch.object(server,'launch') as launch,patch('polymer_mechanism_agent.provider.invoke') as invoke:
     receipt=server.save_structure_drawing('test',{'document':sketch})
     self.assertEqual(receipt['status'],'drawing_saved');self.assertTrue(receipt['receipt']['issues'])
     launch.assert_not_called();invoke.assert_not_called()
    restored=read(root/'session.json')
    self.assertEqual(restored['drawing_document'],before['drawing_document'])
    self.assertEqual(restored['material_draft'],before['material_draft'])
    self.assertEqual(restored['job_path'],before['job_path']);self.assertEqual(restored['result_path'],before['result_path'])
    self.assertEqual(restored['drawing_assistance_document'],sketch)
    self.assertTrue(model_state(restored)['当前可见画布']['saved_draft_issues'])
    self.assertEqual(restored['api_calls'],0)
    args=dict(mode='paths',material='current',target_smiles='C=C',target_scope='molecule',path_count=1,thermal=True,photons=0,depth=1,stop_mode='fixed_depth',timeout_enabled=True,timeout_seconds=120,via=[],ordered=[],assumptions=[],reactants=[])
    receipt=session.execute(root,restored,'build_search_task',args,'bad-current')
    self.assertEqual(receipt['structure_source'],'current_drawing')
    self.assertEqual(restored['drawing_document'],before['drawing_document'])
    self.assertEqual(restored['drawing_assistance_document'],sketch)
    self.assertEqual(restored['task_history'][-1]['result_path'],before['result_path'])
    self.assertNotIn('result_path',restored)
 def test_malformed_sketch_is_not_saved(self):
  from fastapi import HTTPException
  from polymer_pathway_ui import server
  malformed=drawing();malformed['atoms'][0]['x']=None
  with tempfile.TemporaryDirectory() as tmp:
   root=Path(tmp);state=initial();write(root/'session.json',state);write(root/'task.json',{'id':'test','status':'ready'})
   with patch.object(server,'directory',return_value=root),patch.object(server,'alive',return_value=False):
    with self.assertRaises(HTTPException) as exc:server.save_structure_drawing('test',{'document':malformed})
    self.assertEqual(exc.exception.status_code,422)
   self.assertEqual(read(root/'session.json'),state)
 def test_incomplete_older_drawing_does_not_block_model_repair(self):
  incomplete=drawing();incomplete['connections']=[];state=initial();save_drawing(state,incomplete)
  with tempfile.TemporaryDirectory() as tmp:
   receipt=session.execute(tmp,state,'propose_drawing_edit',dict(kind='replace',mapped_smiles='[*:1]CC[*:2]',mode='periodic',connections=None,explanation='Repair the continuation.'),'edit')
   self.assertEqual(receipt['status'],'drawing_working');self.assertNotIn('drawing_proposal',state)
   receipt=session.execute(tmp,state,'define_material',dict(name='new',repeat_smiles='[*:1]CC[*:2]',topology='linear',description='',assumptions=[],clarification=None),'define')
   self.assertEqual(receipt['status'],'structure_ready');self.assertTrue(state['drawing_pending'])
 def test_defined_repeat_search_is_independent_of_unfinished_sketch(self):
  state=initial();incomplete=drawing();incomplete['connections']=[];save_drawing(state,incomplete)
  state['drawing_assistance_issues']=[{'kind':'incomplete','detail':'continuation_connections'}]
  args=dict(mode='paths',material='PE',target_smiles='C=C',target_scope='molecule',path_count=1,thermal=True,photons=0,depth=1,stop_mode='fixed_depth',timeout_enabled=True,timeout_seconds=120,via=[],ordered=[],assumptions=[],reactants=[])
  with tempfile.TemporaryDirectory() as tmp:
   session.execute(tmp,state,'define_material',dict(name='PE',repeat_smiles='[*:1]CCC[*:2]',topology='linear',description='',assumptions=[],clarification=None),'define')
   receipt=session.execute(tmp,state,'build_search_task',args,'defined')
   self.assertEqual(receipt['structure_source'],'described_repeat')
   self.assertEqual(read(state['job_path'])['polymer_definition']['repeat_smiles'],state['material_draft']['repeat_smiles'])
   session.confirm_task(state,receipt['task_digest'],source='test')
   with self.assertRaisesRegex(ValueError,'connectivity|clarification|repair|structure|drawing'):
    session.execute(tmp,state,'build_search_task',{**args,'material':'current'},'drawing')
   self.assertTrue(state['drawing_pending'])
   self.assertTrue(read(state['job_path']))
 def test_confirmed_drawing_is_the_defined_structure(self):
  from polymer_mechanism_agent.drawing import prepare_document
  state=initial();document=drawing();save_drawing(state,document);session.confirm_material(state,state['material_draft']['structure_sha256'],source='test')
  args=dict(mode='paths',material='PE',target_smiles='C=C',target_scope='molecule',path_count=1,thermal=True,photons=0,depth=1,stop_mode='fixed_depth',timeout_enabled=True,timeout_seconds=120,via=[],ordered=[],assumptions=[],reactants=[])
  with tempfile.TemporaryDirectory() as tmp:
   receipt=session.execute(tmp,state,'build_search_task',args,'drawing')
   self.assertEqual(receipt['structure_source'],'saved_drawing')
   expected=prepare_document(document)
   self.assertEqual(read(state['job_path'])['contexts'][0]['provider']['sha256'],expected['model_inputs']['contexts'][0]['provider']['sha256'])
 def test_explicit_current_search_uses_visible_valid_canvas_without_confirmation(self):
  from polymer_mechanism_agent.drawing import stage_assistance,prepare_document
  state=initial();original=drawing();save_drawing(state,original)
  session.confirm_material(state,state['material_draft']['structure_sha256'],source='test')
  state.update(job_path='old-job.json',result_path='old-result.json')
  with tempfile.TemporaryDirectory() as tmp:
   session.execute(tmp,state,'propose_drawing_edit',dict(kind='replace',mapped_smiles='[*:1]CCC[*:2]',mode='periodic',connections=None,explanation='更新链段'),'edit')
   edited=deepcopy(state['drawing_working_document']);expected=prepare_document(original)
   args=dict(mode='paths',material='current',target_smiles='C=C',target_scope='molecule',path_count=1,thermal=True,photons=0,depth=1,stop_mode='fixed_depth',timeout_enabled=True,timeout_seconds=120,via=[],ordered=[],assumptions=[],reactants=[])
   receipt=session.execute(tmp,state,'build_search_task',args,'current')
   self.assertEqual(receipt['structure_source'],'current_drawing')
   self.assertEqual(read(state['job_path'])['contexts'][0]['provider']['sha256'],expected['model_inputs']['contexts'][0]['provider']['sha256'])
   self.assertEqual(state['search_structure']['drawing_document'],original)
   self.assertEqual(state['drawing_working_document'],edited)
   self.assertEqual(state['drawing_document'],original)
   self.assertEqual(state['task_history'][-1]['result_path'],'old-result.json')
   session.confirm_task(state,receipt['task_digest'],source='test')
 def test_new_unfinished_sketch_keeps_explicit_message_for_agent(self):
  from polymer_pathway_ui import server
  incomplete=drawing();incomplete['connections']=[]
  with tempfile.TemporaryDirectory() as tmp,patch.object(server,'DATA',Path(tmp)),patch.object(server,'model_connection_issue',return_value=None),patch.object(server,'launch',return_value={'status':'running'}) as launch:
   receipt=server.create({'drawing_document':incomplete})
   self.assertEqual(receipt['status'],'drawing_saved');launch.assert_not_called()
   receipt=server.create({'text':'请解释这个绘图。','drawing_document':incomplete})
   self.assertEqual(receipt['status'],'running');launch.assert_called_once()
   launched=launch.call_args.args[0]
   self.assertTrue(read(launched/'session.json')['drawing_assistance_issues'])
 def test_explicit_inventory_reaches_real_normalizer_without_ros_downgrade(self):
  reactants=[{'smiles':'O=O','count':2,'role':'oxidant','oxygen_term':'a1Delta_g'},{'smiles':'[O-][O]','count':1,'role':'reactant'},{'smiles':'[18OH2]','count':3,'role':'solvent'},{'smiles':'CO','count':1,'role':'solvent'},{'smiles':'CN','count':1,'role':'reactant'}]
  args=dict(mode='paths',material='PE',target_smiles='O=C=O',target_scope='molecule',path_count=1,thermal=True,photons=0,depth=None,stop_mode='min_paths',timeout_enabled=True,timeout_seconds=120,via=[],ordered=[],assumptions=[],reactants=reactants)
  with tempfile.TemporaryDirectory() as tmp:
   s=initial();s['require_task_review']=True
   session.execute(tmp,s,'define_material',{'name':'PE','repeat_smiles':'[*:1]CC[*:2]','topology':'linear','description':'','assumptions':[],'clarification':None},'define')
   from jsonschema import validate
   spec=next(x['function'] for x in session.tool_definitions(s) if x['function']['name']=='build_search_task');validate({**args,'research_scope':'other'},spec['parameters'])
   result=session.execute(tmp,s,'build_search_task',args,'build')
   job=read(s['job_path']);self.assertEqual(job['reactants'],reactants);self.assertEqual(result['reactants'],reactants);self.assertTrue(job['conditions']['enable_ionic']);self.assertEqual(job['conditions']['max_photons'],0)
   self.assertEqual(job['constraints']['via'],[]);self.assertEqual(job['constraints']['ordered'],[])
   self.assertNotIn('result_path',s)
 def test_opt_in_strategy_is_saved_with_actual_request(self):
  request='用目标导向搜索 PE 热解生成乙烯。'
  args=dict(mode='paths',material='PE',target_smiles='C=C',thermal=True,photons=0,reactants=[],search_strategy='goal_directed')
  with tempfile.TemporaryDirectory() as tmp:
   s=initial();s['last_user_text']=request
   session.execute(tmp,s,'define_material',{'name':'PE','repeat_smiles':'[*:1]CC[*:2]','topology':'linear','description':'','assumptions':[],'clarification':None},'define')
   session.execute(tmp,s,'build_search_task',args,'build')
   self.assertEqual(read(s['job_path'])['search']['strategy'],'goal_directed')
   self.assertEqual(s['search_goal_text'],request)
if __name__=='__main__':unittest.main(verbosity=2)
