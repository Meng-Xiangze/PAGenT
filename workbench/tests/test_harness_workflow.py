import sys,json,tempfile,unittest
from pathlib import Path
from unittest.mock import patch
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/'mechanism_agent'))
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
   self.assertEqual(receipt['status'],'drawing_proposed');self.assertEqual(s['drawing_document'],old);self.assertEqual(len(s['drawing_proposal']['document']['connections']),1);self.assertEqual(sum(a['element']=='C' for a in s['drawing_proposal']['document']['atoms']),2)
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
 def test_explicit_inventory_reaches_real_normalizer_without_ros_downgrade(self):
  reactants=[{'smiles':'O=O','count':2,'role':'oxidant','oxygen_term':'a1Delta_g'},{'smiles':'[O-][O]','count':1,'role':'reactant'},{'smiles':'[18OH2]','count':3,'role':'solvent'},{'smiles':'CO','count':1,'role':'solvent'},{'smiles':'CN','count':1,'role':'reactant'}]
  args=dict(mode='paths',material='PE',target_smiles='O=C=O',target_scope='molecule',path_count=1,thermal=True,photons=0,depth=None,stop_mode='min_paths',timeout_enabled=True,timeout_seconds=120,via=[],ordered=[],assumptions=[],reactants=reactants)
  with tempfile.TemporaryDirectory() as tmp:
   s=initial();s['require_task_review']=True
   from jsonschema import validate
   spec=next(x['function'] for x in session.tool_definitions(s) if x['function']['name']=='build_search_task');validate(args,spec['parameters'])
   result=session.execute(tmp,s,'build_search_task',args,'build')
   job=read(s['job_path']);self.assertEqual(job['reactants'],reactants);self.assertEqual(result['reactants'],reactants);self.assertTrue(job['conditions']['enable_ionic']);self.assertEqual(job['conditions']['max_photons'],0)
   self.assertEqual(job['constraints']['via'],[]);self.assertEqual(job['constraints']['ordered'],[])
   self.assertNotIn('result_path',s)
if __name__=='__main__':unittest.main(verbosity=2)
