"""Exercise a real isolated service, search checkpoint, restart and export."""
import argparse
import csv
import gzip
import hashlib
import io
import json
import os
import shutil
import signal
import socket
import subprocess
import sys
import time
import urllib.error
import urllib.request
import uuid
import xml.etree.ElementTree as ET
import zipfile
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]


def write_json(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2), encoding='utf-8')


def request(url, body=None):
    data = json.dumps(body).encode() if body is not None else None
    headers = {'Content-Type': 'application/json'} if data is not None else {}
    with urllib.request.urlopen(urllib.request.Request(url, data=data, headers=headers), timeout=120) as response:
        return response.read()


def await_condition(function, description, timeout=120):
    end = time.monotonic() + timeout
    while time.monotonic() < end:
        try:
            result = function()
            if result:
                return result
        except (OSError, urllib.error.URLError, ValueError):
            pass
        time.sleep(.1)
    raise RuntimeError(f'Timed out waiting for {description}')


def free_port():
    with socket.socket() as sock:
        sock.bind(('127.0.0.1', 0))
        return sock.getsockname()[1]


def service(python, data, port):
    environment = os.environ.copy()
    environment['PYTHONIOENCODING'] = 'utf-8'
    environment['POLYMER_MECHANISM_CONNECTION'] = str(data / 'no-model-settings.json')
    environment.pop('DEEPSEEK_API_KEY', None)
    flags = {'creationflags': subprocess.CREATE_NEW_PROCESS_GROUP} if os.name == 'nt' else {}
    with (data / 'service.log').open('ab') as log:
        process = subprocess.Popen([str(python), str(ROOT / 'PAGenT.py'), '--data', str(data),
                                    '--port', str(port), '--no-browser'], cwd=ROOT,
                                   env=environment, stdout=log, stderr=log, **flags)
    try:
        def ready():
            if process.poll() is not None:
                raise RuntimeError('Service exited during startup; see service.log')
            return request(f'http://127.0.0.1:{port}/api/tasks?brief=true')
        await_condition(ready, 'service startup', timeout=30)
    except BaseException:
        process.terminate()
        process.wait(timeout=10)
        raise
    return process


def stop_service(process):
    if process.poll() is not None:
        return
    process.send_signal(signal.CTRL_BREAK_EVENT if os.name == 'nt' else signal.SIGINT)
    process.wait(timeout=60)


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(',', ':'),
                                     ensure_ascii=True, allow_nan=False).encode()).hexdigest()


def inspect_zip(data, view, zip_path):
    path = view['paths'][0]
    event_ids = [step['event_id'] for step in path['steps']]
    with zipfile.ZipFile(zip_path) as archive:
        files = set(archive.namelist())
        assert not any(name.endswith('session.json') or 'model_events' in name for name in files)
        manifest = json.loads(archive.read('manifest.json'))
        assert manifest['path_ids'] == [path['id']]
        for name, expected in manifest['files'].items():
            assert hashlib.sha256(archive.read(name)).hexdigest() == expected, name
        selected = json.loads(archive.read('selected_paths.json'))
        assert len(selected) == 1 and digest(selected[0]) == path['id']
        rows = list(csv.DictReader(io.StringIO(archive.read('tables/steps.csv').decode('utf-8-sig'))))
        assert [row['event_id'] or None for row in rows] == event_ids
        handoff = json.loads(archive.read('handoff/requests.json'))
        assert handoff['path_inventory'][0]['path_id'] == path['id']
        assert [step['event_id'] for step in handoff['path_inventory'][0]['steps']] == event_ids
        physical_events = {step['event_id'] for step in path['steps'] if step['physical'] and step['event_id']}
        assert physical_events <= {item['source_event_id'] for item in handoff['requests']}
        for language in ('zh', 'en'):
            svg = ET.fromstring(archive.read(f'figures/path-1.{language}.svg'))
            metadata = svg.find("{http://www.w3.org/2000/svg}metadata[@id='pagent-path']")
            assert metadata is not None
            assert json.loads(metadata.text) == {'path_id': path['id'], 'event_ids': event_ids}
        for name in files:
            if name.endswith(('.json', '.csv', '.svg', '.md', '.html', '.txt')):
                content = archive.read(name).decode('utf-8-sig')
                for local in (str(data), str(ROOT)):
                    assert local not in content and json.dumps(local)[1:-1] not in content, name
                assert 'reasoning_content' not in content and 'api_key' not in content, name
    return {'path_id': path['id'], 'event_ids': event_ids, 'file_count': len(files)}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--python', default=sys.executable, help='Python interpreter with PAGenT installed')
    parser.add_argument('--data', required=True, help='New or empty isolated test directory')
    parser.add_argument('--port', type=int, default=0, help='Loopback port; default chooses a free port')
    args = parser.parse_args()
    data = Path(args.data).resolve()
    if data.exists() and any(data.iterdir()):
        parser.error('--data must be a new or empty directory')
    data.mkdir(parents=True, exist_ok=True)
    interpreter = shutil.which(args.python) or args.python
    python = Path(interpreter).resolve()
    if not python.is_file():
        parser.error('--python must identify an installed Python interpreter')
    port = args.port or free_port()
    task_id = uuid.uuid4().hex[:12]
    task = data / 'tasks' / task_id
    search = task / 'search'
    with gzip.open(ROOT / 'workbench' / 'examples' / 'PMMA.json.gz', 'rt', encoding='utf-8') as stream:
        job = json.load(stream)['job']
    # A bounded network search retains the MMA target for path tracking and has
    # no model-review stage. It runs the same chemistry and checkpoint engine.
    job['mode'] = 'network'
    job['search']['budget'] = 4
    write_json(search / 'job.json', job)
    write_json(task / 'task.json', {'id': task_id, 'title': 'PMMA → MMA', 'status': 'paused',
                                     'stage': 'search', 'language': 'zh', 'created': time.time()})
    write_json(task / 'session.json', {'search_directory': str(search), 'job_path': str(search / 'job.json'),
                                       'api_calls': 0, 'journal': {}, 'messages': [],
                                       'limits': {'max_api_calls': 1}})
    url = f'http://127.0.0.1:{port}/api/tasks/{task_id}'
    process = None
    try:
        process = service(python, data, port)
        request(url + '/resume', {})
        await_condition(lambda: (json.loads(request(url)).get('progress') or {}).get('expanded', 0) > 0,
                        'first search progress')
        request(url + '/stop', {})
        paused = await_condition(lambda: (state if (state := json.loads(request(url)))['status'] == 'paused'
                                          and not state['live'] else None), 'checkpointed stop')
        assert paused['checkpoint_exists']
        stop_service(process)
        process = service(python, data, port)
        restored = json.loads(request(url))
        assert restored['status'] == 'paused' and restored['checkpoint_exists']
        request(url + '/resume', {})
        complete = await_condition(lambda: (state if not (state := json.loads(request(url)))['live']
                                            and state['status'] == 'network_explored' else None),
                                   'completed resumed search')
        assert complete['has_result']
        assert json.loads((task / 'verification.json').read_text(encoding='utf-8'))['status'] == 'passed'
        view = json.loads(request(url + '/result'))
        assert view['paths'], 'MMA path was not found within the fixed search budget'
        zip_path = data / 'result.zip'
        zip_path.write_bytes(request(url + '/export', {'ranks': [1], 'language': 'both', 'width_mm': 180}))
        checks = inspect_zip(data, view, zip_path)
        trace = [json.loads(line) for line in (task / 'trace.jsonl').read_text(encoding='utf-8').splitlines()]
        assert sum(item.get('kind') == 'search' for item in trace) == 1
        assert sum(item.get('kind') == 'resume' for item in trace) == 1
        receipt = {'status': 'passed', 'task_id': task_id, 'mode': 'bounded network with MMA target',
                   'paused_expanded': paused['progress']['expanded'], 'stop_reason': view['stop_reason'],
                   'model_requests': 0, 'checkpoint_restored': True, **checks}
        write_json(data / 'acceptance.json', receipt)
        print(json.dumps(receipt, ensure_ascii=False, indent=2))
    finally:
        if process is not None and process.poll() is None:
            try:
                stop_service(process)
            except Exception:
                process.terminate()
                process.wait(timeout=10)


if __name__ == '__main__':
    main()
