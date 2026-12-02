import sys,unittest
from pathlib import Path
from types import SimpleNamespace as NS
from unittest.mock import Mock,patch
import tempfile,json
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'mechanism_agent'))
from polymer_mechanism_agent.provider import invoke,progress_sink
from polymer_mechanism_agent.session import activity_result
class Stream:
 def __init__(self,chunks):self.chunks=chunks;self.closed=False
 def __iter__(self):return iter(self.chunks)
 def close(self):self.closed=True

def chunk(text=None,reasoning=None,name=None,finish=None):
 delta=NS(content=text,reasoning_content=reasoning,tool_calls=[NS(index=0,id='tool1',function=NS(name=name,arguments='{}'))] if name else [])
 return NS(id='response1',model='configured-test-model',usage=None,choices=[NS(delta=delta,finish_reason=finish)])

class ActivityTests(unittest.TestCase):
 def run_stream(self,chunks):
  stream=Stream(chunks);client=NS(chat=NS(completions=NS(create=Mock(return_value=stream))))
  config={'api_format':'chat','model':'configured-test-model','thinking':True,'reasoning_effort':'high'}
  records=[];token=progress_sink.set(records.append)
  try:message,metadata=invoke(client,config,[{'role':'user','content':'test','created_at':123}],[])
  finally:progress_sink.reset(token)
  return message,records,stream,client,metadata
 def test_reasoning_text_and_tool_events_are_real_and_ordered(self):
  message,events,stream,client,metadata=self.run_stream([chunk(reasoning='检查结构。'),chunk(reasoning='核对条件。'),chunk(name='catalog'),chunk(finish='tool_calls')])
  self.assertEqual(message['reasoning_content'],'检查结构。核对条件。')
  self.assertEqual(''.join(e['text'] for e in events if e['kind']=='model_reasoning'),message['reasoning_content'])
  kinds=[e['kind'] for e in events]
  self.assertLess(kinds.index('model_connected'),kinds.index('model_reasoning'))
  self.assertLess(kinds.index('model_reasoning'),kinds.index('model_tool_preparing'))
  self.assertEqual(kinds[-1],'model_end');self.assertTrue(stream.closed)
  self.assertNotIn('created_at',client.chat.completions.create.call_args.kwargs['messages'][0])
  self.assertEqual(metadata['model'],'configured-test-model')
  self.assertEqual(metadata['response_model'],'configured-test-model')
 def test_reasoning_is_flushed_before_response_text(self):
  message,events,_,_,_=self.run_stream([chunk(reasoning='正在分析'),chunk(text='结果'),chunk(text='已保存',finish='stop')])
  self.assertEqual(message['content'],'结果已保存')
  self.assertEqual(''.join(e['text'] for e in events if e['kind']=='model_text'),'结果已保存')
  self.assertLess([e['kind'] for e in events].index('model_reasoning'),[e['kind'] for e in events].index('model_text'))
 def test_tool_call_preamble_is_not_streamed_or_public(self):
  from polymer_pathway_ui.server import public_messages
  message,events,stream,_,_=self.run_stream([chunk(text='Internal retry guess.'),chunk(name='catalog'),chunk(finish='tool_calls')])
  self.assertEqual(message['content'],'Internal retry guess.')
  self.assertTrue(message.get('tool_calls'))
  self.assertIn('model_reply_preparing',[e['kind'] for e in events])
  self.assertNotIn('model_text',[e['kind'] for e in events])
  self.assertEqual(public_messages({'messages':[message]}),[])
  self.assertTrue(stream.closed)
 def test_incomplete_stream_is_not_reported_as_completed(self):
  stream=Stream([chunk(reasoning='partial')]);client=NS(chat=NS(completions=NS(create=Mock(return_value=stream))))
  records=[];token=progress_sink.set(records.append)
  try:
   with self.assertRaises(RuntimeError):invoke(client,{'api_format':'chat','model':'test','thinking':False,'reasoning_effort':'low'},[],[])
  finally:progress_sink.reset(token)
  self.assertEqual(records[-1]['kind'],'model_error');self.assertTrue(stream.closed)
  self.assertNotIn('model_end',[x['kind'] for x in records])
 def test_system_language_drives_the_model_even_for_other_language_input(self):
  from polymer_mechanism_agent import session
  messages=[]
  def fake_invoke(_client,_settings,payload,_tools):
   messages.append(payload)
   return {'role':'assistant','content':'Answer'},{}
  settings=({'api_format':'chat','base_url':'http://unused'},'test-key')
  with tempfile.TemporaryDirectory() as temp, patch('polymer_mechanism_agent.connection.api_settings',return_value=settings), patch('openai.OpenAI'), patch('polymer_mechanism_agent.provider.invoke',side_effect=fake_invoke):
   session.ask('How does PET break down?',temp,language='zh')
   session.ask('聚乙烯在阳光下怎么老化？',temp,language='en')
   session.ask('继续。',temp)
  self.assertIn('当前使用中文',messages[0][0]['content'])
  self.assertEqual(messages[0][1]['content'],'How does PET break down?')
  self.assertIn('Use English',messages[1][0]['content'])
  self.assertIn('Use English',messages[2][0]['content'])
 def test_saved_task_keeps_the_users_target_name_and_drops_unused_oxygen_count(self):
  from polymer_mechanism_agent.session import execute
  s={'language':'en','last_user_text':'Find MMA'}
  with tempfile.TemporaryDirectory() as temp:
   execute(temp,s,'define_material',{'name':'PMMA','repeat_smiles':'[*:1]CC(C)(C(=O)OC)[*:2]','topology':'linear','description':'','assumptions':[],'clarification':None},'define')
   execute(temp,s,'build_search_task',{'material':'PMMA','target_smiles':'CC(=C)C(=O)OC','target_name':'MMA','thermal':True,'photons':0,'reactants':[{'smiles':'O=O','count':1,'role':'oxidant','oxygen_term':'X3Sigma_g-'}],'oxygen_molecules':0,'assumptions':['The user asked for MMA.']},'build')
   job=json.loads(Path(s['job_path']).read_text(encoding='utf-8'))
  self.assertNotIn('oxygen_molecules',s['intent'])
  self.assertEqual(job['target']['name'],'MMA')
  self.assertEqual(job['search']['stop_after_paths'],1)
  self.assertIsNone(job['search']['time_budget_seconds'])
  self.assertTrue(job['target'].get('formula'))
  self.assertEqual(job['assumptions'],['The user asked for MMA.'])
  self.assertNotIn('gas_phase_pyrolysis', job['conditions'])
  self.assertEqual(job['reactants'][0]['smiles'],'O=O')
 def test_declared_pyrolysis_flag_is_stored_and_a_false_flag_is_omitted(self):
  from polymer_mechanism_agent.session import execute
  note='Heating without a stated temperature is taken as thermal pyrolysis, including four-centre HCl elimination.'
  with tempfile.TemporaryDirectory() as temp:
   on={'language':'en'}
   pvc={'name':'PVC','repeat_smiles':'[*:1]CC(Cl)[*:2]','topology':'linear','description':'','assumptions':[],'clarification':None}
   execute(temp,on,'define_material',pvc,'define')
   execute(temp,on,'build_search_task',{'material':'PVC','target_smiles':'Cl','target_name':'HCl','thermal':True,'photons':0,'reactants':[],'research_scope':'other','gas_phase_pyrolysis':True,'assumptions':[note]},'build')
   job=json.loads(Path(on['job_path']).read_text(encoding='utf-8'))
   off={'language':'en'}
   execute(temp,off,'define_material',pvc,'define-off')
   execute(temp,off,'build_search_task',{'material':'PVC','target_smiles':'Cl','target_name':'HCl','thermal':True,'photons':0,'reactants':[],'research_scope':'other','gas_phase_pyrolysis':False,'assumptions':[]},'off')
   quiet=json.loads(Path(off['job_path']).read_text(encoding='utf-8'))
   bare={'language':'en'}
   execute(temp,bare,'define_material',pvc,'define-bare')
   execute(temp,bare,'build_search_task',{'material':'PVC','target_smiles':'Cl','target_name':'HCl','thermal':True,'photons':0,'reactants':[],'research_scope':'other','gas_phase_pyrolysis':True},'bare')
   recorded=json.loads(Path(bare['job_path']).read_text(encoding='utf-8'))
  self.assertTrue(job['conditions']['gas_phase_pyrolysis'])
  self.assertEqual(job['assumptions'],[note])
  self.assertNotIn('gas_phase_pyrolysis', quiet['conditions'])
  self.assertTrue(recorded['conditions']['gas_phase_pyrolysis'])
  self.assertTrue(any('gas_phase_pyrolysis' in item for item in recorded['assumptions']))
 def test_public_tool_result_omits_internal_payload(self):
  result=activity_result('search_paths',{'path_count':2,'stop_reason':'depth_limit','result_path':'secret/path','api_key':'secret','candidates':[{'raw':'data'}]})
  self.assertEqual(result,{'path_count':2,'stop_reason':'depth_limit'})
 def test_new_run_resets_phase_timer_and_previous_tool(self):
  from polymer_pathway_ui import server
  from polymer_pathway_ui.common import write,read
  with tempfile.TemporaryDirectory() as temp:
   p=Path(temp);write(p/'task.json',{'id':'ac1700000001','status':'ready'});write(p/'phase.json',{'phase':'tool','since':1,'tool':'old_tool'})
   def started(*args,**kwargs):
    (p/'launch.pending').unlink()
    return NS(pid=1234,poll=lambda:None)
   with patch.object(server,'alive',return_value=False),patch.object(server.subprocess,'Popen',side_effect=started),patch('psutil.Process',return_value=NS(create_time=lambda:1)):
    server.launch(p,'ask',{'text':'test','language':'zh'})
   phase=read(p/'phase.json');self.assertEqual(phase['phase'],'model_waiting');self.assertEqual(phase['since'],read(p/'task.json')['started']);self.assertNotIn('tool',phase)
 def test_public_message_identity_survives_saved_text_revision(self):
  from polymer_pathway_ui.server import public_messages
  first={'role':'user','content':'Same question','created_at':1}
  hidden={'role':'assistant','content':'internal','internal':True}
  response={'role':'assistant','content':'Original','created_at':3,'activity_turn':'same-model-row'}
  raw={'messages':[first,hidden,response]}
  before=public_messages(raw)
  response['public_content']='Updated display'
  raw['messages'].append({**first,'created_at':4})
  after=public_messages(raw)
  self.assertEqual([m['id'] for m in before],[m['id'] for m in after[:2]])
  self.assertNotEqual(after[0]['id'],after[2]['id'])
  self.assertEqual(after[1]['activity_turn'],'same-model-row')
  self.assertEqual(after[1]['content'],'Updated display')
 def test_activity_turn_links_saved_model_reply_but_stays_local(self):
  from polymer_mechanism_agent import session
  from polymer_mechanism_agent.store import read
  from polymer_pathway_ui.server import public_messages
  settings=({'api_format':'chat','base_url':'http://unused'},'test-key')
  emitted=[]
  token=progress_sink.set(emitted.append)
  try:
   with tempfile.TemporaryDirectory() as temp, patch('polymer_mechanism_agent.connection.api_settings',return_value=settings), patch('openai.OpenAI'), patch('polymer_mechanism_agent.provider.invoke',return_value=({'role':'assistant','content':'Answer'},{'turn':'saved-turn'})):
    session.ask('Question',temp,language='en')
    state=read(Path(temp)/'session.json')
   self.assertEqual(public_messages(state)[-1]['activity_turn'],'saved-turn')
   self.assertEqual(next(e for e in emitted if e['kind']=='model_text')['turn'],'saved-turn')
   self.assertTrue(all('activity_turn' not in message for message in session.provider_messages(state)))
  finally:progress_sink.reset(token)
 def test_recorded_events_carry_start_and_end(self):
  from polymer_pathway_ui.worker import stamp_activity
  spans={}
  start=stamp_activity({'kind':'model_start','turn':'t','thinking':True}, 10, spans)
  stamp_activity({'kind':'model_reasoning','turn':'t','text':'look'}, 12, spans)
  stamp_activity({'kind':'model_reply_preparing','turn':'t'}, 18.4, spans)
  end=stamp_activity({'kind':'model_end','turn':'t','tools':[]}, 60.4, spans)
  self.assertEqual(start['kind'],'model_start')
  self.assertEqual(end['thinking_started'],10)
  self.assertEqual(end['thinking_ended'],18.4)
  self.assertEqual(end['reply_started'],18.4)
  self.assertEqual(end['reply_ended'],60.4)
  tool={}
  stamp_activity({'kind':'tool_start','tool':'catalog','call_id':'c'}, 60.4, tool)
  done=stamp_activity({'kind':'tool_end','tool':'catalog','call_id':'c'}, 252.4, tool)
  self.assertEqual(done['started_at'],60.4)
  self.assertEqual(done['ended_at'],252.4)
 def test_public_message_timestamps_are_preserved(self):
  from polymer_pathway_ui.server import public_messages
  messages=public_messages({'messages':[{'role':'user','content':'hello','created_at':12},{'role':'assistant','content':'answer','created_at':14,'public_format':2}]})
  self.assertEqual([m['created_at'] for m in messages],[12,14])

class InteractionTests(unittest.TestCase):
 def test_saved_event_can_be_inspected_and_followed_up_in_one_conversation(self):
  from polymer_mechanism_agent import session
  from polymer_mechanism_agent.store import write,read,digest
  from polymer_pathway_ui.common import load_result
  result=load_result((Path(__file__).resolve().parents[1] / 'workbench')/'examples/PBAT_AA.json.gz')
  event_id=next(iter(result['network']['events']))
  with tempfile.TemporaryDirectory() as tmp:
   root=Path(tmp);source=root/'saved_result.json';write(source,result)
   state={'api_calls':0,'journal':{},'messages':[],'question':None,'status':'ready',
          'limits':{'max_api_calls':4},'language':'zh','result_path':str(source),
          'inspection':{'result_sha256':digest(result),'verification':{'status':'passed'}},
          'search_summary':{'path_count':1},'intent':{'path_count':1}}
   write(root/'session.json',state)
   seen=[]
   def invoke(_client,_config,messages,_tools):
    index=len(seen);seen.append(messages)
    if index in (0,2):
     args=({'view':'local_structure','path_rank':1,'step_number':1} if index==0 else
           {'view':'local_structure','event_id':event_id,'atom_maps':[47]})
     return ({'role':'assistant','content':'','tool_calls':[{'id':f'read{index}',
              'type':'function','function':{'name':'inspect_paths','arguments':json.dumps(args)}}]}, {})
    return ({'role':'assistant','content':'已查看该步骤的局部结构。'}, {})
   with patch('polymer_mechanism_agent.connection.api_settings',return_value=({'api_format':'chat','base_url':'http://unused'},'test-key')),patch('openai.OpenAI'),patch('polymer_mechanism_agent.provider.invoke',side_effect=invoke):
    first=session.ask('第一条路径第一步的改键是什么？',root,language='zh')
    second=session.ask('质子 47 之前和之后分别连着谁？',root,language='zh')
   self.assertEqual(first['status'],'reported');self.assertEqual(second['status'],'reported')
   self.assertEqual(len(seen),4)
   for i in (1,3):
    tool=next(m for m in reversed(seen[i]) if m['role']=='tool')
    payload=json.loads(tool['content'])['evidence']
    self.assertIn('center',payload['local_structure'])
   detail=json.loads(next(m for m in reversed(seen[3]) if m['role']=='tool')['content'])['evidence']['local_structure']
   proton=next(a for a in detail['atoms'] if a['map']==47)
   self.assertIn(48,{n['map'] for n in proton['before']['neighbors']})
   self.assertIn(1,{n['map'] for n in proton['after']['neighbors']})
   saved=read(root/'session.json')
   self.assertEqual([item['tool'] for item in saved['journal'].values()],['inspect_paths','inspect_paths'])
   self.assertEqual(read(source),result)

 def test_native_structure_inspection_returns_one_model_reply_without_mutation(self):
  from polymer_mechanism_agent import session
  from polymer_mechanism_agent.drawing import stage_assistance
  from polymer_mechanism_agent.store import write,read
  from polymer_pathway_ui.server import public_messages
  doc={'version':'pagent-drawing-v1','name':'ethane','mode':'finite','notes':'',
       'atoms':[{'id':'a1','element':'C','x':100,'y':100,'charge':0,'radical':0,'isotope':0,'hydrogens':0,'hydrogen_mode':'auto'},
                {'id':'a2','element':'C','x':140,'y':100,'charge':0,'radical':0,'isotope':0,'hydrogens':0,'hydrogen_mode':'auto'}],
       'bonds':[{'a':'a1','b':'a2','order':1}],'connections':[]}
  state={'api_calls':0,'journal':{},'messages':[],'limits':{'max_api_calls':1},'language':'zh'}
  stage_assistance(state,doc)
  call={'role':'assistant','content':'hidden preamble','tool_calls':[{'id':'read','type':'function',
        'function':{'name':'inspect_structure','arguments':json.dumps({'focus':'atoms','atom_ids':['a1','a2'],'source':'drawing'})}}]}
  follow={'role':'assistant','content':'每个碳连接氢 3。'}
  with tempfile.TemporaryDirectory() as tmp:
   path=Path(tmp)/'session.json';write(path,state)
   with patch('polymer_mechanism_agent.connection.api_settings',return_value=({'api_format':'chat','base_url':'http://unused'},'test-key')),patch('openai.OpenAI'),patch('polymer_mechanism_agent.provider.invoke',side_effect=[(call,{}),(follow,{})]) as invoke:
    result=session.ask('每个碳有几个氢？',tmp,language='zh')
   saved=read(path);self.assertEqual(invoke.call_count,2)
   self.assertEqual(result['status'],'reported');self.assertEqual(result['report'],follow['content'])
   self.assertEqual(saved['drawing_working_document'],doc)
   self.assertNotIn('drawing_document',saved);self.assertNotIn('material_draft',saved)
   receipt=saved['journal']['read']['result']
   self.assertTrue(receipt['read_only']);self.assertIn('连接氢 3',receipt['reply'])
   messages=public_messages(saved)
   self.assertIn(receipt['reply'],[m['content'] for m in messages])
   self.assertIn(result['report'],[m['content'] for m in messages])
   self.assertNotIn('hidden preamble',[m['content'] for m in messages])
 def test_running_session_rejects_followup_without_queue(self):
  from polymer_pathway_ui import server
  from fastapi import HTTPException
  with patch.object(server,'alive',return_value=True):
   with self.assertRaises(HTTPException) as error:server.editable(Path('unused'))
  self.assertEqual(error.exception.status_code,409)
 def test_localization_preserves_tool_contracts(self):
  from polymer_mechanism_agent.session import tool_definitions
  from polymer_mechanism_agent.prompts import system_prompt,instruction
  cn=tool_definitions({'language':'zh'});en=tool_definitions({'language':'en'})
  self.assertEqual(len(cn),len(en))
  for a,b in zip(cn,en):
   self.assertEqual(a['function']['name'],b['function']['name'])
   for tool in (a,b):
    for field in tool['function']['parameters']['properties'].values():
     if 'description' in field:
      self.assertTrue(field['description'].strip())
      field['description']='<localized text>'
   self.assertEqual(a['function']['parameters'],b['function']['parameters'])
   self.assertNotEqual(a['function']['description'],b['function']['description'])
  self.assertIn('中文',system_prompt('zh'));self.assertIn('English',system_prompt('en'))
  self.assertIn('标准回执',instruction('tool_result','zh'))

class ToolRegistryTests(unittest.TestCase):
 def test_current_tools_never_expose_retired_classifier(self):
  from polymer_mechanism_agent.session import tool_definitions
  for state in ({},{'interpretation_needed':True},{'semantic_intent':{'action':'discuss'}}):
   names=[x['function']['name'] for x in tool_definitions(state)]
   self.assertNotIn('interpret_request',names);self.assertIn('propose_drawing_edit',names)

class PersistedStatusTests(unittest.TestCase):
 def test_path_inspection_reply_survives_refresh_without_exposing_payload(self):
  from polymer_pathway_ui.server import public_messages
  saved={'messages':[{'role':'tool','tool_call_id':'read','content':'{}','created_at':42},
                     {'role':'tool','tool_call_id':'internal','content':'{}','created_at':43}],
         'journal':{'read':{'tool':'inspect_paths','result':{'reply':'C₁–O₂：1 → 2','network_summary':{'internal':'hidden'}}},
                    'internal':{'tool':'inspect_paths','result':{'network_summary':{'internal':'hidden'}}}}}
  messages=public_messages(saved)
  self.assertEqual(len(messages),1)
  self.assertEqual(messages[0]['content'],'C₁–O₂：1 → 2')
  self.assertEqual(messages[0]['created_at'],42)
  self.assertFalse(messages[0]['legacy'])
 def test_drawing_reply_survives_proposal_adoption(self):
  from polymer_pathway_ui.server import public_messages
  saved={'messages':[{'role':'tool','tool_call_id':'draw','content':'{}'}],
         'journal':{'draw':{'tool':'propose_drawing_edit','result':{'proposal':{'explanation':'结构草稿已显示在画布中，原结构保持保留。'}}}}}
  self.assertEqual(public_messages(saved)[0]['content'],'结构草稿已显示在画布中，原结构保持保留。')
 def test_old_draft_does_not_hide_interruption_or_error(self):
  from polymer_pathway_ui import server
  from polymer_pathway_ui.common import write
  with tempfile.TemporaryDirectory() as tmp:
   p=Path(tmp)
   write(p/'session.json',{'structure_pending':True,'drawing_document':{'atoms':[]},'messages':[]})
   for status in ('paused','error','interrupted','needs_attention','api_limit_reached','waiting_user'):
    write(p/'task.json',{'id':'test','status':status})
    with patch.object(server,'alive',return_value=False):result=server.state(p)
    self.assertEqual(result['status'],status)

if __name__=='__main__':unittest.main(verbosity=2)
