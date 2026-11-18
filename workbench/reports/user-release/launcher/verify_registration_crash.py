"""Interrupt a disposable service exactly before its worker PID receipt."""
import argparse
import gzip
import json
import os
import shutil
import signal
import socket
import subprocess
import sys
import threading
import time
import urllib.error
import urllib.request
from pathlib import Path

import psutil

ROOT = Path(__file__).resolve().parents[4]

INJECTION = '''
import json, os, pathlib, subprocess, sys, time
marker = os.environ.get("PAGENT_REGISTRATION_FAULT")
if marker:
    original = subprocess.Popen.__init__
    def delayed(self, args, *positional, **options):
        if isinstance(args, (list, tuple)) and len(args) > 3 and args[1:3] == ["-m", "polymer_pathway_ui.worker"]:
            code = ("import os,pathlib,runpy,sys,time; "
                    "p=pathlib.Path(os.environ['PAGENT_REGISTRATION_FAULT']); "
                    "(p/'child.pid').write_text(str(os.getpid())); "
                    "exec(\\"while not (p/'allow').exists(): time.sleep(.05)\\"); "
                    "sys.argv=sys.argv[1:]; runpy.run_module('polymer_pathway_ui.worker',run_name='__main__')")
            original(self, [args[0], "-c", code, *args[2:]], *positional, **options)
            pathlib.Path(marker, "spawned.json").write_text(json.dumps({"server_pid":os.getpid(),"child_handle_pid":self.pid}))
            while True:
                time.sleep(.05)
        return original(self, args, *positional, **options)
    subprocess.Popen.__init__ = delayed
'''


def request(url, payload=None):
    body = json.dumps(payload).encode() if payload is not None else None
    headers = {'Content-Type': 'application/json'} if body is not None else {}
    with urllib.request.urlopen(urllib.request.Request(url, data=body, headers=headers), timeout=120) as response:
        return json.load(response)


def wait_for(fn, description, seconds=90):
    deadline = time.monotonic() + seconds
    while time.monotonic() < deadline:
        try:
            result = fn()
            if result:
                return result
        except (OSError, ValueError, urllib.error.URLError):
            pass
        time.sleep(.1)
    raise RuntimeError(f'Timed out waiting for {description}')


def write(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2), encoding='utf-8')


def start(python, data, port, environment):
    flags = {'creationflags': subprocess.CREATE_NEW_PROCESS_GROUP} if os.name == 'nt' else {'start_new_session': True}
    with (data / 'service.log').open('ab') as log:
        process = subprocess.Popen([str(python), str(ROOT / 'PAGenT.py'), '--data', str(data),
                                    '--port', str(port), '--no-browser'], cwd=ROOT, env=environment,
                                   stdout=log, stderr=log, **flags)
    try:
        wait_for(lambda: request(f'http://127.0.0.1:{port}/api/tasks?brief=true') is not None,
                 'service startup', 30)
    except BaseException:
        process.terminate();process.wait(timeout=10)
        raise
    return process


def stop(process):
    if process is not None and process.poll() is None:
        process.send_signal(signal.CTRL_BREAK_EVENT if os.name == 'nt' else signal.SIGINT)
        process.wait(timeout=60)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--python', default=sys.executable)
    parser.add_argument('--data', required=True, help='New or empty isolated test directory')
    args = parser.parse_args()
    python = Path(shutil.which(args.python) or args.python).resolve()
    data = Path(args.data).resolve()
    if not python.is_file():parser.error('--python must identify an installed interpreter')
    if data.exists() and any(data.iterdir()):parser.error('--data must be a new or empty directory')
    data.mkdir(parents=True, exist_ok=True)
    injected = data / 'injection';injected.mkdir()
    (injected / 'sitecustomize.py').write_text(INJECTION, encoding='utf-8')
    task = data / 'tasks' / 'abcdef123456';search = task / 'search'
    with gzip.open(ROOT / 'workbench/examples/PMMA.json.gz', 'rt', encoding='utf-8') as file:
        job = json.load(file)['job']
    job['mode'] = 'network';job['search']['budget'] = 4
    write(search / 'job.json', job)
    write(task / 'task.json', {'id':task.name,'title':'PMMA test','status':'paused','stage':'search','language':'zh','created':time.time()})
    write(task / 'session.json', {'search_directory':str(search),'job_path':str(search/'job.json'),
                                  'api_calls':0,'journal':{},'messages':[],'limits':{'max_api_calls':1}})
    with socket.socket() as listener:
        listener.bind(('127.0.0.1', 0));port = listener.getsockname()[1]
    env = {**os.environ, 'PYTHONIOENCODING':'utf-8',
           'POLYMER_MECHANISM_CONNECTION':str(data/'no-model.json'),
           'PAGENT_REGISTRATION_FAULT':str(injected),
           'PYTHONPATH':str(injected)+os.pathsep+os.environ.get('PYTHONPATH','')}
    env.pop('DEEPSEEK_API_KEY', None)
    url = f'http://127.0.0.1:{port}/api/tasks/{task.name}'
    server = None;child_pid = None
    try:
        server = start(python, data, port, env)
        def dispatch():
            try:request(url+'/resume', {})
            except Exception:pass  # the test deliberately kills this service
        threading.Thread(target=dispatch, daemon=True).start()
        wait_for(lambda: (injected/'spawned.json').exists() and (injected/'child.pid').exists(),
                 'worker created before registration', 30)
        launch = json.loads((injected/'spawned.json').read_text())
        child_pid = int((injected/'child.pid').read_text())
        assert not (task/'worker.json').exists() and (task/'launch.pending').exists()
        psutil.Process(launch['server_pid']).kill()
        server.wait(timeout=20)
        assert psutil.pid_exists(child_pid)
        env.pop('PAGENT_REGISTRATION_FAULT', None)
        server = start(python, data, port, env)
        waiting = request(url)
        assert waiting['live'] and waiting['status']=='running'
        try:request(url+'/resume', {})
        except urllib.error.HTTPError as error:
            if error.code != 409:raise
        else:raise AssertionError('A second search was allowed')
        (injected/'allow').touch()
        registered = wait_for(lambda: json.loads((task/'worker.json').read_text()) if (task/'worker.json').exists() else None,
                              'worker self-registration')
        assert registered['pid']==child_pid
        wait_for(lambda: (request(url).get('progress') or {}).get('expanded',0)>0, 'search progress')
        request(url+'/stop', {})
        paused = wait_for(lambda: (s if (s:=request(url))['status']=='paused' and not s['live'] else None),
                          'checkpointed stop')
        assert paused['checkpoint_exists']
        request(url+'/resume', {})
        done = wait_for(lambda: (s if not (s:=request(url))['live'] and s['status']=='network_explored' else None),
                        'completed search')
        assert done['has_result'] and json.loads((task/'verification.json').read_text(encoding='utf-8'))['status']=='passed'
        view = request(url+'/result')
        result = json.loads((search/'result.json').read_text(encoding='utf-8'))
        assert view['paths'] and result['paths']
        trace = [json.loads(line) for line in (task/'trace.jsonl').read_text(encoding='utf-8').splitlines()]
        assert sum(x.get('kind')=='search' for x in trace)==1
        assert sum(x.get('kind')=='resume' for x in trace)==1
        receipt={'status':'passed','injection':'parent Popen paused after real child creation; child delayed before worker module registration',
                 'worker_pid_preserved':True,'duplicate_resume_http':409,'checkpoint_restored':True,
                 'search_executions':1,'resume_executions':1,'result_paths':len(result['paths']),'verification':'passed'}
        write(data/'receipt.json', receipt);print(json.dumps(receipt,indent=2))
    finally:
        (injected/'allow').touch()
        try:stop(server)
        except Exception:
            if server is not None and server.poll() is None:server.terminate();server.wait(timeout=10)
        if child_pid and psutil.pid_exists(child_pid):
            try:psutil.Process(child_pid).terminate()
            except psutil.Error:pass


if __name__=='__main__':main()
