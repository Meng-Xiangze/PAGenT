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
def invalid_sketch():
 # Carbon with five hydrogens: a sketch the editor cannot turn into a structure.
 return dict(version='pagent-drawing-v1',name='',mode='finite',notes='',
  atoms=[atom('c','C',100)]+[atom('h'+str(i),'H',140+i*40) for i in range(5)],
  bonds=[dict(a='c',b='h'+str(i),order=1) for i in range(5)],connections=[])
def initial():return dict(api_calls=0,journal={},messages=[],limits={'max_api_calls':3},language='zh',question=None)
class HarnessWorkflow(unittest.TestCase):
 def ask_with(self,root,state,result,text):
  write(root/'session.json',state)
  # After a tool call the model reads its receipt and answers in a second request.
  replies=[result,response()] if result[0].get('tool_calls') else [result]
  with patch('polymer_mechanism_agent.connection.api_settings',return_value=({'api_format':'chat','base_url':'http://unused'},'test')),patch('openai.OpenAI'),patch('polymer_mechanism_agent.provider.invoke',side_effect=replies) as invoke:
   receipt=session.ask(text,root)
  self.assertEqual(invoke.call_count,len(replies))
  return receipt,read(root/'session.json')
 def test_plain_question_one_model_request_no_tool_side_effect(self):
  with tempfile.TemporaryDirectory() as tmp:
   state=initial();state['semantic_intent']={'action':'model_material'};state['drawing_proposal']={'document':drawing()}
   receipt,s=self.ask_with(Path(tmp),state,response(),'为什么还没完成？')
   self.assertEqual(receipt['status'],'reported');self.assertEqual(s['journal'],{});self.assertEqual(s['drawing_proposal'],state['drawing_proposal'])
 def test_methyl_start_direct_drawing_tool_without_parser_round(self):
  with tempfile.TemporaryDirectory() as tmp:
   state=initial();old=dict(version='pagent-drawing-v1',name='',mode='finite',notes='',atoms=[atom('old','C',200,1)],bonds=[],connections=[]);save_drawing(state,old)
   receipt,s=self.ask_with(Path(tmp),state,response('draw',dict(action='canvas',kind='replace',mapped_smiles='[*:1]CC[*:2]',mode='periodic',connections=[{'a':'a1','b':'a2','offset':[1,0,0]}],explanation='生成带续链的结构草稿。')),'重新画一段线性聚合物')
   self.assertEqual(receipt['status'],'reported');self.assertEqual(s['drawing_document'],old);self.assertNotIn('drawing_proposal',s);self.assertEqual(len(s['drawing_working_document']['connections']),1);self.assertEqual(sum(a['element']=='C' for a in s['drawing_working_document']['atoms']),2)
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
 def test_saving_a_drawing_never_launches_worker_or_records_structure(self):
  from polymer_pathway_ui import server
  with tempfile.TemporaryDirectory() as tmp:
   root=Path(tmp);state=initial();write(root/'session.json',state);write(root/'task.json',{'id':'test','status':'ready'})
   with patch.object(server,'directory',return_value=root),patch.object(server,'alive',return_value=False),patch.object(server,'launch') as launch:
    result=server.save_structure_drawing('test',{'document':drawing(),'language':'zh'})
    self.assertEqual(result['status'],'drawing_saved');launch.assert_not_called()
   s=read(root/'session.json');self.assertEqual(s['drawing_document'],drawing());self.assertNotIn('material_draft',s)
   self.assertEqual(s['api_calls'],0);self.assertFalse(s['messages'])
 def test_mapped_polymer_drawing_can_be_prepared_and_saved(self):
  from fastapi import HTTPException
  from polymer_pathway_ui import server
  from polymer_mechanism_agent.drawing import stage_assistance,propose_edit_request
  empty=dict(version='pagent-drawing-v1',name='',mode='unspecified',notes='',atoms=[],bonds=[],connections=[])
  state=initial();stage_assistance(state,empty)
  result=propose_edit_request(state,dict(kind='assemble',units=[{'repeat_smiles':'[*:1]CC(c1ccccc1)[*:2]'},{'repeat_smiles':'[*:1]CC(C)(C(=O)OC)[*:2]'}],explanation='交替链段'))
  proposal=result['proposal'];doc=proposal['document']
  self.assertEqual(sum(a['element']=='*' for a in doc['atoms']),2)
  # Unpaired * marks stay as drawn; the program no longer pairs them on its own.
  self.assertEqual(doc['connections'],[])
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
    self.assertEqual(receipt['status'],'drawing_saved')
    launch.assert_not_called();invoke.assert_not_called()
    bad=deepcopy(doc);next(a for a in bad['atoms'] if a['element']=='*')['element']='R'
    with self.assertRaises(HTTPException) as exc:server.preview_structure(bad)
    self.assertEqual((exc.exception.status_code,exc.exception.detail),(422,'Unsupported element: R'))
   restored=read(root/'session.json')
   self.assertEqual(restored['api_calls'],0);self.assertNotIn('material_draft',restored)
   self.assertEqual(restored['drawing_document']['connections'],doc['connections'])
 def test_unfinished_or_invalid_sketch_is_saved_for_conversation(self):
  from polymer_pathway_ui import server
  from polymer_mechanism_agent.session import model_state
  invalid=invalid_sketch()
  editor_problem=deepcopy(drawing());editor_problem['editor_issue']='The editor needs a defined bond.'
  for sketch in (invalid,editor_problem):
   with self.subTest(sketch=sketch.get('editor_issue',sketch['mode'])),tempfile.TemporaryDirectory() as tmp:
    root=Path(tmp);state=initial();save_drawing(state,drawing())
    state['result_path']='existing-result.json';state['job_path']='existing-job.json'
    before=deepcopy(state);write(root/'session.json',state);write(root/'task.json',{'id':'test','status':'complete'})
    with patch.object(server,'directory',return_value=root),patch.object(server,'alive',return_value=False),patch.object(server,'launch') as launch,patch('polymer_mechanism_agent.provider.invoke') as invoke:
     receipt=server.save_structure_drawing('test',{'document':sketch})
     self.assertEqual(receipt['status'],'drawing_saved');self.assertTrue(receipt['receipt']['issues'])
     launch.assert_not_called();invoke.assert_not_called()
    restored=read(root/'session.json')
    self.assertEqual(restored['drawing_document'],before['drawing_document'])
    self.assertEqual(restored['job_path'],before['job_path']);self.assertEqual(restored['result_path'],before['result_path'])
    self.assertEqual(restored['drawing_assistance_document'],sketch)
    self.assertTrue(model_state(restored)['当前可见画布']['saved_draft_issues'])
    self.assertEqual(restored['api_calls'],0)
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
 def test_invalid_older_sketch_does_not_block_model_repair(self):
  state=initial();stage=__import__('polymer_mechanism_agent.drawing',fromlist=['stage_assistance']).stage_assistance;stage(state,invalid_sketch())
  with tempfile.TemporaryDirectory() as tmp:
   receipt=session.execute(tmp,state,'propose_drawing_edit',dict(kind='replace',mapped_smiles='[*:1]CC[*:2]',mode='periodic',connections=None,explanation='Repair the sketch.'),'edit')
   self.assertEqual(receipt['status'],'drawing_working');self.assertNotIn('drawing_proposal',state)
   receipt=session.execute(tmp,state,'define_structure',dict(name='new',mapped_smiles='[*:1][CH2:3][CH2:4][*:2]',assumptions=[]),'define')
   self.assertEqual(receipt['status'],'structure_ready')
 def test_new_invalid_sketch_keeps_explicit_message_for_agent(self):
  from polymer_pathway_ui import server
  incomplete=invalid_sketch()
  with tempfile.TemporaryDirectory() as tmp,patch.object(server,'DATA',Path(tmp)),patch.object(server,'model_connection_issue',return_value=None),patch.object(server,'launch',return_value={'status':'running'}) as launch:
   receipt=server.create({'drawing_document':incomplete})
   self.assertEqual(receipt['status'],'drawing_saved');launch.assert_not_called()
   receipt=server.create({'text':'请解释这个绘图。','drawing_document':incomplete})
   self.assertEqual(receipt['status'],'running');launch.assert_called_once()
   launched=launch.call_args.args[0]
   self.assertTrue(read(launched/'session.json')['drawing_assistance_issues'])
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
