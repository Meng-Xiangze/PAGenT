"""Conversation metadata must preserve scientific session files."""
import tempfile,unittest,sys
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
 def test_delete_removes_the_task_and_refuses_a_running_one(self):
  with patch.object(server,'alive',return_value=True):
   with self.assertRaises(HTTPException) as e:server.delete_task('abcdef123456')
   self.assertEqual(e.exception.status_code,409)
  self.assertTrue((self.p/'task.json').exists())
  with patch.object(server,'alive',return_value=False):
   self.assertEqual(server.delete_task('abcdef123456'),{'deleted':'abcdef123456'})
  self.assertFalse(self.p.exists())

if __name__=='__main__':unittest.main()
