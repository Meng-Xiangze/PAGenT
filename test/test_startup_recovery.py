"""Local launch and recovery checks using isolated data and ports."""
import json
import contextlib
import io
import os
import shutil
import signal
import socket
import subprocess
import sys
import tempfile
import time
import unittest
import urllib.error
import urllib.request
from pathlib import Path
from unittest.mock import patch

from fastapi import HTTPException
from polymer_pathway_ui import server
from polymer_pathway_ui.common import ROOT, connection_path, write


def free_port():
    with socket.socket() as sock:
        sock.bind(('127.0.0.1', 0))
        return sock.getsockname()[1]


def get_json(url):
    with urllib.request.urlopen(url, timeout=10) as response:
        return json.load(response)


class StartupRecovery(unittest.TestCase):
    def test_port_8766_conflict_suggests_a_different_port(self):
        with tempfile.TemporaryDirectory() as tmp, \
             patch.object(server, 'DATA', Path(tmp)), \
             patch('polymer_pathway_ui.common.configure_data', side_effect=lambda path: Path(path)), \
             patch.object(sys, 'argv', ['PAGenT.py', '--port', '8766', '--no-browser']), \
             patch('polymer_pathway_ui.server.socket.socket') as make_socket, \
             patch.dict(os.environ), contextlib.redirect_stderr(io.StringIO()) as output:
            make_socket.return_value.bind.side_effect = OSError('occupied')
            with self.assertRaises(SystemExit):
                server.main()
        self.assertIn('PAGenT.py --port 8767', output.getvalue())

    def test_custom_data_falls_back_to_saved_default_model_settings(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            custom = root / 'custom' / 'workspace'
            default = root / 'work' / 'mechanism_agent_private' / 'connection.json'
            adjacent = custom.parent / 'mechanism_agent_private' / 'connection.json'
            write(default, {'model': 'default fixture'})
            self.assertEqual(connection_path(custom, root), default)
            write(adjacent, {'model': 'workspace fixture'})
            self.assertEqual(connection_path(custom, root), adjacent)

    def test_default_data_is_independent_of_working_directory(self):
        env = os.environ.copy()
        env.pop('POLYMER_UI_DATA', None)
        with tempfile.TemporaryDirectory() as tmp:
            other = Path(tmp) / 'another directory'
            other.mkdir()
            results = [subprocess.check_output(
                [sys.executable, '-c', 'from polymer_pathway_ui.common import DATA; print(DATA)'],
                cwd=cwd, env=env, text=True,
            ) for cwd in (tmp, other)]
        from polymer_pathway_ui.common import default_data_dir
        self.assertEqual([Path(value.strip()) for value in results], [default_data_dir(ROOT)] * 2)

    def test_printed_reopen_command_keeps_custom_data_across_directories(self):
        if os.name == 'nt':
            shell = shutil.which('pwsh') or shutil.which('powershell')
            if not shell:
                self.skipTest('PowerShell is required to execute the printed command on Windows')
        else:
            shell = '/bin/sh'
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            first, second = root / 'first directory', root / 'second directory'
            first.mkdir();second.mkdir()
            data = first / 'my research'
            write(data / 'tasks' / 'abcdef123456' / 'task.json',
                  {'id': 'abcdef123456', 'title': 'saved task', 'status': 'new'})
            port = free_port()
            env = {**os.environ, 'PYTHONIOENCODING': 'utf-8'}
            env.pop('POLYMER_UI_DATA', None)
            flags = {'creationflags': subprocess.CREATE_NEW_PROCESS_GROUP} if os.name == 'nt' else {'start_new_session': True}
            log_path = root / 'start.log'
            with log_path.open('wb') as log:
                process = subprocess.Popen([sys.executable, str(ROOT / 'PAGenT.py'), '--data', 'my research',
                                            '--port', str(port), '--no-browser'], cwd=first, env=env,
                                           stdout=log, stderr=log, **flags)
                try:
                    url = f'http://127.0.0.1:{port}/api/tasks?brief=true'
                    deadline = time.monotonic() + 20
                    while True:
                        try:tasks = get_json(url);break
                        except (OSError, urllib.error.URLError):
                            if process.poll() is not None or time.monotonic() > deadline:self.fail('Workbench did not start')
                            time.sleep(.1)
                    self.assertEqual([item['id'] for item in tasks], ['abcdef123456'])
                    label = '重新打开 / Reopen (PowerShell): ' if os.name == 'nt' else '重新打开 / Reopen: '
                    while label not in log_path.read_text(encoding='utf-8'):
                        if process.poll() is not None or time.monotonic() > deadline:self.fail('Restart command was not printed')
                        time.sleep(.05)
                finally:
                    if process.poll() is None:
                        process.send_signal(signal.CTRL_BREAK_EVENT if os.name == 'nt' else signal.SIGINT)
                        process.wait(timeout=20)
            line = next(line for line in log_path.read_text(encoding='utf-8').splitlines() if line.startswith(label))
            command = line[len(label):]
            self.assertIn('--no-browser', command)
            invocation = [shell, '-NoProfile', '-Command', command] if os.name == 'nt' else [shell, '-c', command]
            restarted = subprocess.Popen(invocation, cwd=second, env=env, stdout=subprocess.DEVNULL,
                                         stderr=subprocess.DEVNULL, **flags)
            try:
                deadline = time.monotonic() + 20
                while True:
                    try:tasks = get_json(url);break
                    except (OSError, urllib.error.URLError):
                        if restarted.poll() is not None or time.monotonic() > deadline:self.fail('Printed command did not reopen the service')
                        time.sleep(.1)
                self.assertEqual([item['id'] for item in tasks], ['abcdef123456'])
                self.assertFalse((second / 'my research').exists())
            finally:
                if restarted.poll() is None:
                    restarted.send_signal(signal.CTRL_BREAK_EVENT if os.name == 'nt' else signal.SIGINT)
                    try:restarted.wait(timeout=20)
                    except subprocess.TimeoutExpired:
                        import psutil
                        for child in psutil.Process(restarted.pid).children(recursive=True):child.kill()
                        restarted.kill();restarted.wait(timeout=10)

    def test_launcher_serves_the_selected_data_and_reports_port_conflict(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            data = root / 'data'
            write(data / 'tasks' / 'abcdef123456' / 'task.json',
                  {'id': 'abcdef123456', 'title': 'saved task', 'status': 'new'})
            write(data / 'rules' / 'user.test.json',
                  {'id': 'user.test', 'rule_id': 'user.test', 'version': 1,
                   'name': 'saved rule', 'references': []})
            write(root / 'mechanism_agent_private' / 'connection.json',
                  {'model': 'fixture-model'})
            port = free_port()
            command = [sys.executable, str(ROOT / 'PAGenT.py'), '--port', str(port),
                       '--data', str(data), '--no-browser']
            env = {**os.environ, 'PYTHONIOENCODING': 'utf-8'}
            env.pop('POLYMER_MECHANISM_CONNECTION', None)
            process = subprocess.Popen(command, cwd=root, env=env,
                                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            self.addCleanup(lambda: process.poll() is None and process.kill())
            url = f'http://127.0.0.1:{port}'
            deadline = time.monotonic() + 20
            while True:
                try:
                    tasks = get_json(url + '/api/tasks?brief=true')
                    break
                except (OSError, urllib.error.URLError):
                    if process.poll() is not None or time.monotonic() > deadline:
                        self.fail('Workbench did not start')
                    time.sleep(.1)
            self.assertEqual([item['id'] for item in tasks], ['abcdef123456'])
            self.assertTrue(any(item.get('id') == 'user.test' for item in get_json(url + '/api/rules')))
            self.assertEqual(get_json(url + '/api/settings')['model'], 'fixture-model')
            conflict = subprocess.run(command, cwd=root, env=env, capture_output=True,
                                      text=True, encoding='utf-8', timeout=20)
            self.assertNotEqual(conflict.returncode, 0)
            self.assertIn('already running', conflict.stdout + conflict.stderr)
            process.terminate()
            process.wait(timeout=10)
            restarted = subprocess.Popen(command, cwd=root, env=env,
                                         stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            self.addCleanup(lambda: restarted.poll() is None and restarted.kill())
            deadline = time.monotonic() + 20
            while True:
                try:
                    tasks = get_json(url + '/api/tasks?brief=true')
                    break
                except (OSError, urllib.error.URLError):
                    if restarted.poll() is not None or time.monotonic() > deadline:
                        self.fail('Workbench did not restart')
                    time.sleep(.1)
            self.assertEqual([item['id'] for item in tasks], ['abcdef123456'])
            restarted.terminate()
            restarted.wait(timeout=10)

    def test_worker_started_before_pid_receipt_cannot_be_duplicated(self):
        token = 'test-launch-gap-85d403c5'
        flags = {'creationflags': subprocess.CREATE_NO_WINDOW} if os.name == 'nt' else {}
        child = subprocess.Popen(
            [sys.executable, '-c', 'import time;time.sleep(30)',
             'polymer_pathway_ui.worker', token],
            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, **flags,
        )
        self.addCleanup(lambda: child.poll() is None and child.kill())
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp)
            write(path / 'task.json', {'id': 'abcdef123456', 'status': 'running'})
            write(path / 'launch.pending', {'owner_pid': 999999999,
                  'owner_created': 0, 'token': token})
            self.assertTrue(server.alive(path))
            with self.assertRaises(HTTPException) as error:
                server.launch(path, 'search', {})
            self.assertEqual(error.exception.status_code, 409)
            self.assertFalse((path / 'request.json').exists())
            child.terminate()
            child.wait(timeout=10)
            self.assertFalse(server.alive(path))

    def test_crash_before_first_checkpoint_can_restart_the_saved_job(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp)
            job = path / 'search' / 'job.json'
            write(job, {'saved': True})
            write(path / 'session.json', {'job_path': str(job), 'search_directory': str(job.parent)})
            write(path / 'task.json', {'status': 'running', 'stage': 'agent'})
            write(path / 'phase.json', {'stage': 'search'})
            with patch.object(server, 'directory', return_value=path), \
                 patch.object(server, 'alive', return_value=False), \
                 patch.object(server, 'launch', return_value={}) as launch:
                server.resume('abcdef123456', {})
            self.assertEqual(launch.call_args.args[1], 'search')

    def test_matching_completed_receipt_survives_server_crash(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp)
            write(path / 'task.json', {'status': 'running', 'run_id': 'current'})
            write(path / 'response.json', {'status': 'reported', '_run_id': 'current'})
            with patch.object(server, 'alive', return_value=False):
                self.assertEqual(server.state(path)['status'], 'reported')
                write(path / 'response.json', {'status': 'reported', '_run_id': 'older'})
                self.assertEqual(server.state(path)['status'], 'interrupted')


if __name__ == '__main__':
    unittest.main(verbosity=2)
