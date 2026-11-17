"""Regression checks for failure propagation and fresh assessment handling."""
import hashlib,json,os,sys,tempfile,unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

ROOT=Path(__file__).resolve().parents[2]
sys.path[:0]=[str(ROOT),str(ROOT/'validation')]
scratch=tempfile.TemporaryDirectory()
for key in ('MECHANISM_SWEEP_OUT','MECHANISM_ROS_OUT','MECHANISM_CONSTRAINT_OUT','MECHANISM_ACCEPTANCE_OUT'):
    os.environ[key]=str(Path(scratch.name)/key)
import run_frozen_current_sweep as baseline
import run_ros_academic as ros
import check_intermediate_constraints as constraints
from disk_backend.src import mechanism_search

class RunnerIntegrity(unittest.TestCase):
    def test_baseline_refuses_existing_assessment(self):
        with tempfile.TemporaryDirectory() as d:
            folder=Path(d);(folder/'old.assessment.json').write_text('{}',encoding='utf-8')
            with patch.object(baseline,'OUT',folder):
                with self.assertRaisesRegex(RuntimeError,'must be empty'):
                    baseline.prepare()

    def test_baseline_failed_worker_cannot_reuse_stale_assessment(self):
        with tempfile.TemporaryDirectory() as d:
            folder=Path(d);(folder/'x.assessment.json').write_text('{"status":"passed"}',encoding='utf-8')
            failed=SimpleNamespace(returncode=2,stdout='',stderr='simulated worker failure')
            def fake(*args,**kwargs):
                self.assertGreater(kwargs['timeout'],160)
                return failed
            with patch.object(baseline,'OUT',folder),patch.object(baseline,'prepare',return_value={'entries':[{'label':'x'}]}),patch.object(baseline.subprocess,'run',side_effect=fake):
                self.assertEqual(baseline.all_cases(),1)
            result=json.loads((folder/'summary.json').read_text(encoding='utf-8'))
            self.assertEqual(result[0]['status'],'error')

    def test_deep_nonpass_propagates_nonzero(self):
        with tempfile.TemporaryDirectory() as d:
            parent=Path(d);folder=parent/'deep';folder.mkdir();mf=parent/'manifest.json'
            mf.write_text(json.dumps({'entries':[{'id':f't{i}','group':5,'split':'development'} for i in range(19)]}),encoding='utf-8')
            def fake(args,**kwargs):
                self.assertGreater(kwargs['timeout'],160)
                name=args[-1];status='failed' if name=='t0' else 'passed'
                (folder/(name+'.assessment.json')).write_text(json.dumps({'id':name,'status':status}),encoding='utf-8')
                return SimpleNamespace(returncode=0,stdout='',stderr='')
            with patch.object(ros,'OUT',folder),patch.object(ros,'MANIFEST',mf),patch.object(ros,'setup'),patch.object(mechanism_search,'source_manifest',return_value={}),patch.object(ros.subprocess,'run',side_effect=fake):
                self.assertEqual(ros.run_all(),1)
            self.assertEqual(json.loads((folder/'summary.json').read_text(encoding='utf-8'))[0]['status'],'failed')

    def test_constraint_resume_replay_failure_is_not_pass(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d);folder=root/'out';folder.mkdir();raw=b'{}';(root/'job.json').write_bytes(raw)
            entry={'id':'ordered','path':'job.json','sha256':hashlib.sha256(raw).hexdigest(),
                   'evaluation':{'expected':'hit','resume_check':True}}
            result={'paths':[{'id':1}],'stop_reason':'path_limit','job':{'constraints':{'ordered':[]}}}
            partial={'stop_reason':'combination_slice'}
            with patch.object(constraints,'KERNEL',root),patch.object(constraints,'out',folder),patch.object(constraints,'run_task',side_effect=[result,partial]),patch.object(constraints,'resume_task',return_value=result),patch.object(constraints,'verify_result',side_effect=[{'status':'passed'},{'status':'failed'}]):
                row=constraints.worker(entry)
            self.assertFalse(row['passed']);self.assertEqual(row['resume']['verification']['status'],'failed')

if __name__=='__main__':unittest.main(verbosity=2)
