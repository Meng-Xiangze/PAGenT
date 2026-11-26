"""Conversation metadata must preserve scientific session files."""
import json,tempfile,unittest,sys
from pathlib import Path
from unittest.mock import patch
sys.path.insert(0,str((Path(__file__).resolve().parents[1] / 'workbench')))
from fastapi import HTTPException
from polymer_pathway_ui import server
from polymer_pathway_ui.common import write,read

class Archive(unittest.TestCase):
 def setUp(self):
  self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup)
  self.base=Path(self.tmp.name);self.p=self.base/'tasks'/'abcdef123456'
  write(self.p/'task.json',{'id':'abcdef123456','title':'Original','status':'paused','created':1})
  write(self.p/'session.json',{'messages':[{'role':'user','content':'Original request'}]})
  self.original=(self.p/'session.json').read_bytes()
  self.patch=patch.object(server,'DATA',self.base);self.patch.start();self.addCleanup(self.patch.stop)
 def test_archive_restore_preserves_session(self):
  a=server.archive_task('abcdef123456',{'archived':True,'title':'Named study'})
  self.assertTrue(a['archived']);self.assertEqual(a['title'],'Named study')
  self.assertEqual(server.tasks()[0]['messages'][0]['content'],'Original request')
  with self.assertRaises(HTTPException):server.launch(self.p,'ask',{})
  b=server.archive_task('abcdef123456',{'archived':False})
  self.assertFalse(b['archived']);self.assertIsNone(b['archived_at'])
  self.assertEqual(self.original,(self.p/'session.json').read_bytes())
  self.assertEqual(read(self.p/'task.json')['title'],'Original')
 def test_running_archive_and_invalid_metadata_rejected(self):
  with patch.object(server,'alive',return_value=True):
   with self.assertRaises(HTTPException) as e:server.archive_task('abcdef123456',{'archived':True})
   self.assertEqual(e.exception.status_code,409)
  for body in ({'title':' '},{'title':'x'*201},{'archived':'true'}):
   with self.assertRaises(HTTPException):server.archive_task('abcdef123456',body)
  self.assertFalse((self.p/'archive.json').exists())
 def test_model_titles_use_same_metadata_in_header_and_history(self):
  path=self.p/'conversation_title.json'
  def views(title):
   self.assertEqual(server.get_task('abcdef123456')['title'],title)
   self.assertEqual(server.tasks(brief=True)[0]['title'],title)
   self.assertEqual(server.tasks()[0]['title'],title)
  write(path,{'title':'Concise study','source':'auto','turn_started':2})
  views('Concise study')
  server.archive_task('abcdef123456',{'title':'Manual title'})
  stamp=read(self.p/'archive.json')['title_updated_at']
  views('Manual title')
  write(path,{'title':'Slow previous turn','source':'request','turn_started':stamp-1})
  views('Manual title')
  write(path,{'title':'Explicit rename in a new turn','source':'request','turn_started':stamp+1})
  views('Explicit rename in a new turn')
  server.archive_task('abcdef123456',{'archived':True})
  self.assertTrue(server.get_task('abcdef123456')['archived'])
  views('Explicit rename in a new turn')
  self.assertEqual(self.original,(self.p/'session.json').read_bytes())
 def test_worker_updates_chat_title_without_adding_tool_card(self):
  from polymer_pathway_ui import worker
  from polymer_mechanism_agent.provider import emit
  def run(text,action,title,quote):
   request={'text':text,'language':'zh'}
   if quote:
    request.update(_before_ask={'status':'paused','stage':'search','elapsed_seconds':10},
                   _before_ask_phase={'phase':'search','stage':'search'})
    session=read(self.p/'session.json')
    session.update(status='paused',search_directory=str(self.p/'checkpoint'),
                   job_path=str(self.p/'checkpoint'/'job.json'))
    write(self.p/'session.json',session)
    write(self.p/'checkpoint'/'job.json',{'mode':'paths'})
   write(self.p/'request.json',request)
   normal=({'role':'assistant','content':'这两个概念不一样。'},{})
   def invoke(_client,_config,_messages,tools):
    if getattr(invoke,'called',False):return normal
    invoke.called=True
    available={row['function']['name'] for row in tools}
    self.assertIn('set_conversation_title',available)
    emit('model_tool_preparing',tool='set_conversation_title',turn='title')
    emit('model_end',tools=['set_conversation_title'],turn='title')
    payload={'title':title,'request_quote':quote,'rename_only':bool(quote)}
    if quote:payload['rename_requested']=True
    arguments=json.dumps(payload)
    return ({'role':'assistant','content':'','tool_calls':[{'id':action,'type':'function','function':{'name':'set_conversation_title','arguments':arguments}}]}, {})
   with patch('polymer_mechanism_agent.connection.api_settings',return_value=({'api_format':'chat','base_url':'http://unused'},'test')),patch('openai.OpenAI'),patch('polymer_mechanism_agent.provider.invoke',side_effect=invoke):
    worker.run(self.p,action)
   snapshot=server.get_task('abcdef123456')
   self.assertEqual(snapshot['title'],title)
   self.assertEqual(server.tasks(brief=True)[0]['title'],title)
   for event in snapshot['model_events']:
    self.assertNotEqual(event.get('tool'),'set_conversation_title')
    self.assertNotIn('set_conversation_title',event.get('tools',[]))
  write(self.p/'task.json',{'id':'abcdef123456','title':'原始问题','status':'new','created':1,'model_title_eligible':True})
  write(self.p/'session.json',{'messages':[],'api_calls':0,'journal':{}})
  run('请简单讲解分子和原子的区别。','prepare','分子和原子的区别',None)
  server.archive_task('abcdef123456',{'title':'手动命名'})
  request='这串聊天叫「化学基础笔记」吧。'
  run(request,'ask','化学基础笔记',request)
  self.assertIn('化学基础笔记',server.get_task('abcdef123456')['messages'][-1]['content'])
  saved=server.get_task('abcdef123456')
  self.assertEqual((saved['status'],saved['stage'],saved['recovery_action']),('paused','search','search'))
  self.assertEqual(saved['elapsed_seconds'],10)
  self.assertFalse((self.p/'searches').exists())
 def test_delete_removes_the_task_and_refuses_a_running_one(self):
  with patch.object(server,'alive',return_value=True):
   with self.assertRaises(HTTPException) as e:server.delete_task('abcdef123456')
   self.assertEqual(e.exception.status_code,409)
  self.assertTrue((self.p/'task.json').exists())
  with patch.object(server,'alive',return_value=False):
   self.assertEqual(server.delete_task('abcdef123456'),{'deleted':'abcdef123456'})
  self.assertFalse(self.p.exists())

if __name__=='__main__':unittest.main()
