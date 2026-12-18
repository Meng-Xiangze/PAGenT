"""Exercise the benchmark and public export without a provider, account, or solver."""
from decimal import Decimal
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import time
from unittest import TestCase
from unittest.mock import patch, Mock

from test_session import CHECK, CONFIRM, DECIDE, START, snapshot, quoted_target
from validate_dft import PROBES
from study import initial_snapshot, isolated, read, rows, write
from polymer_mechanism_agent import evidence, jobs
from benchmark import Budget, case, Exchange, Halt, rehearsal, RESERVE
from archive import export_case
from case_report import report
from verify_archive import replay


class Study(TestCase):
    def setUp(self):
        root=TemporaryDirectory()
        self.addCleanup(root.cleanup)
        self.work=Path(root.name)
        self.q='Consider an ether. Show a bond cleavage.'
        self.n='01'
        self.folder=self.work/self.n
        with isolated(self.work):
            self.config=dict(live=False,limit='10',initial='12',max_calls=64,language='en',
                             snapshot=initial_snapshot())
        self.budget=Budget(self.work,self.config)

    def run_case(self, actions):
        seq=iter(enumerate(actions))
        def response(messages):
            msg,meta=rehearsal(messages)
            item=next(seq,None)
            msg=dict(role='assistant',content='My first answer.',reasoning_content='Private placeholder')
            if item:
                number,(name,arguments)=item
                if name=='define_structure':
                    arguments=dict(arguments,endpoint=quoted_target(arguments['endpoint'],self.q))
                if name=='decide_rearrangement':
                    arguments=dict(arguments,check_id=snapshot(messages)['check_id'])
                if name=='confirm_path':
                    arguments=dict(arguments,path_id=snapshot(messages)['path']['path_id'])
                call=dict(id=f'item{number}',type='function',
                          function=dict(name=name,arguments=json.dumps(arguments)))
                msg.update(content='',tool_calls=[call])
            return msg,meta
        with patch('benchmark.rehearsal',side_effect=response):
            case(self.work,self.n,self.q,self.config,self.budget)

    def publish(self):
        dest=self.work/'public'/self.n
        record=export_case(self.folder,dest,self.q,rows(self.budget.log))
        text=(dest/'record.json').read_text(encoding='utf8')
        self.assertNotIn('Private placeholder',text)
        self.assertNotIn(str(self.work),text)
        replay(dest,read(dest/'record.json'),self.q,self.config)
        return record

    def test_first_answer_and_replay(self):
        self.run_case([START, CHECK, ('withdraw_steps',dict(k=1)), CHECK, DECIDE, CONFIRM])
        record=self.publish()
        self.assertEqual(record['path']['operations']['withdrawals'],1)
        self.assertEqual(len(record['path']['steps']),1)
        self.assertTrue(record['path']['confirmed'])
        self.assertEqual(record['answer'],'My first answer.')
        self.assertTrue(report(record,self.q,False)['path.svg'].startswith('<svg'))
        self.run_case([])
        self.assertEqual(self.budget.calls,7)

    def test_late_failure(self):
        with patch.object(jobs,'launch',return_value=Mock()):
            self.run_case([('evidence',dict(action='compute',question='Channel?',wait=False,**PROBES['doublet']))])
        with isolated(self.folder), evidence.inbox() as db:
            key=db.execute("SELECT id FROM evidence WHERE state='queued'").fetchone()[0]
            detail=json.dumps({'error':'candidate not connected'})
            now=time.time()+1
            db.execute('INSERT INTO attempts VALUES (?,?,?,?,?,?,NULL)',(key,1,now,now+1,'failed',detail))
            db.execute("UPDATE evidence SET state='failed',result=? WHERE id=?",(detail,key))
        record=self.publish()
        self.assertTrue(record['dft'][0]['late'])
        self.assertEqual(record['dft'][0]['state'],'failed')
        self.assertNotIn('records',record['turns'][0]['calls'][0]['receipt']['result'])

    def test_no_implicit_confirmation(self):
        self.run_case([START])
        record=self.publish()
        self.assertEqual(record['status'],'needs_attention')
        self.assertIsNone(record['answer'])
        self.assertEqual(record['unconfirmed_text'],'My first answer.')

    def test_recover_without_duplicate_payment(self):
        self.folder.mkdir()
        req=[dict(role='user',content=self.q)]
        transport=Exchange(self.folder,self.budget,self.config,self.q)
        with patch.object(self.budget,'account',side_effect=OSError()):
            with self.assertRaises(OSError):
                transport.invoke(req,[])
        again=Exchange(self.folder,self.budget,self.config,self.q)
        self.assertEqual(self.budget.calls,1)
        again.invoke(req,[])
        self.assertEqual([e['event'] for e in rows(self.budget.log)],['send','response'])
        # Missing private spool after a send must not silently reissue the request.
        write(self.folder/'last-reply.json',{})
        with self.assertRaises(Halt):
            Exchange(self.folder,self.budget,self.config,self.q)

    def test_budget(self):
        self.budget.cap=RESERVE
        self.budget.allow()
        self.budget.account('01',1,dict(tokens=dict(input=500,output=60,cached=200)))
        with self.assertRaises(Halt):
            self.budget.allow()
        self.budget.cap=Decimal('50')
        self.budget.balance=RESERVE
        with self.assertRaises(Halt):
            self.budget.allow()
        restored=Budget(self.work,self.config)
        self.assertEqual(restored.peak,self.budget.peak)
        self.assertEqual(restored.last,0)
