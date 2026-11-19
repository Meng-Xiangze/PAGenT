#!/usr/bin/env python3
"""Run the fixed scenario suite through the same agent loop as the GUI and CLI.

The runner adds no time limit. Search budgets are whatever the agent sets.
Scratch and checkpoints stay in the per-user PAGenT data directory.
"""
import argparse
import gzip
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time
import traceback
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCENARIOS = Path(__file__).resolve().parent / 'scenarios.json'
DEFAULT_OUT = Path(__file__).resolve().parent / 'scenario_results'
DONE = {'found', 'stopped-by-model'}


def load_scenarios(path=SCENARIOS):
    data = json.loads(Path(path).read_text(encoding='utf-8'))
    if not isinstance(data, list):
        raise ValueError('scenarios.json must be a list')
    return data


def folder_name(scenario):
    return f"{scenario['id']}_{scenario['slug']}"


def select_scenarios(scenarios, only):
    """Keep suite order. ``only`` is a comma-separated list of ids."""
    if not only:
        return list(scenarios)
    wanted = [item.strip() for item in only.split(',') if item.strip()]
    known = {item['id'] for item in scenarios}
    missing = [item for item in wanted if item not in known]
    if missing:
        raise SystemExit('Unknown scenario id: ' + ', '.join(missing))
    chosen = set(wanted)
    return [item for item in scenarios if item['id'] in chosen]


def is_done(directory):
    path = Path(directory) / 'status.json'
    if not path.is_file():
        return False
    try:
        status = json.loads(path.read_text(encoding='utf-8')).get('status')
    except (OSError, json.JSONDecodeError):
        return False
    return status in DONE


def redact(text, secret):
    if not text:
        return ''
    if secret:
        text = text.replace(secret, '[redacted]')
    return text


def classify(agent_result, path_count):
    """Report what the run did. This is not a chemical grade."""
    if not agent_result or agent_result.get('error') or agent_result.get('status') in {'needs_attention', 'api_limit_reached'}:
        return 'error'
    if path_count:
        return 'found'
    return 'stopped-by-model'


def answer_text(agent_result):
    if not agent_result:
        return ''
    report = agent_result.get('report')
    if isinstance(report, str) and report.strip():
        return report
    question = agent_result.get('question')
    if isinstance(question, dict):
        return question.get('question') or ''
    if isinstance(question, str):
        return question
    return ''


def format_seconds(seconds):
    if seconds is None:
        return '—'
    if seconds < 60:
        return f'{seconds:.1f} s'
    minutes, rest = divmod(int(round(seconds)), 60)
    return f'{minutes}m {rest:02d}s'


def git_commit(root=ROOT):
    try:
        sha = subprocess.check_output(['git', '-C', str(root), 'rev-parse', 'HEAD'], text=True).strip()
        porcelain = subprocess.check_output(['git', '-C', str(root), 'status', '--porcelain'], text=True)
    except (OSError, subprocess.CalledProcessError):
        return 'unknown'
    short = sha[:12]
    return short + ('-dirty' if porcelain.strip() else '')


def _clear_previous(directory):
    for name in ('error.txt', 'figure_error.txt', 'result.json.gz', 'result.json'):
        path = directory / name
        if path.exists():
            path.unlink()
    for path in directory.glob('path-*.svg'):
        path.unlink()


def _read_result(path):
    raw = Path(path).read_bytes()
    if raw[:2] == b'\x1f\x8b':
        raw = gzip.decompress(raw)
    return json.loads(raw.decode('utf-8'))


def _find_result(session_dir):
    session_path = Path(session_dir) / 'session.json'
    if not session_path.is_file():
        return None
    session = json.loads(session_path.read_text(encoding='utf-8'))
    raw = session.get('result_path')
    if raw and Path(raw).is_file():
        return Path(raw)
    search = session.get('search_directory')
    if not search:
        return None
    directory = Path(search)
    for name in ('result.json.gz', 'result.json'):
        candidate = directory / name
        if candidate.is_file():
            return candidate
    return None


def _copy_result(source, directory):
    """Copy the stored result. A plain JSON file is rewritten as the slim gzip."""
    target = directory / 'result.json.gz'
    if source.name.endswith('.gz'):
        shutil.copyfile(source, target)
        return target
    _ensure_source_path()
    from polymer_pathway_ui.common import load_result, save_search_result
    return Path(save_search_result(load_result(source), directory))


def _write_figures(directory, result):
    """Path figures only. The renderer does not draw energies."""
    _ensure_source_path()
    from polymer_pathway_ui.exporter import path_svg
    from polymer_pathway_ui.presentation import view
    rendered = view(result, settings={'compact': True, 'maps': False, 'mono': False})
    written = []
    for path in rendered.get('paths') or []:
        if not path.get('steps'):
            continue
        svg = path_svg(path, 'zh', {'width_mm': 180, 'font_size': 9, 'orientation': 'vertical', 'mono': False})
        name = f"path-{path['rank']}.svg"
        (directory / name).write_text(svg, encoding='utf-8')
        written.append(name)
    return written


def _ensure_source_path():
    for item in (ROOT / 'mechanism', ROOT / 'mechanism_agent', ROOT / 'workbench'):
        text = str(item)
        if item.is_dir() and text not in sys.path:
            sys.path.insert(0, text)


def write_record(directory, scenario, *, answer, status, agent_status, steps, path_count, seconds, error, config, commit):
    directory = Path(directory)
    directory.mkdir(parents=True, exist_ok=True)
    (directory / 'question.txt').write_text(scenario['question'] + '\n', encoding='utf-8')
    if answer:
        (directory / 'answer.md').write_text(answer.rstrip() + '\n', encoding='utf-8')
    elif (directory / 'answer.md').exists():
        (directory / 'answer.md').unlink()
    if error:
        (directory / 'error.txt').write_text(error.rstrip() + '\n', encoding='utf-8')
    record = {
        'id': scenario['id'],
        'slug': scenario['slug'],
        'status': status,
        'agent_status': agent_status,
        'steps': steps,
        'path_count': path_count,
        'seconds': None if seconds is None else round(seconds, 3),
        'model': config.get('model'),
        'reasoning_effort': config.get('reasoning_effort'),
        'thinking': config.get('thinking'),
        'commit': commit,
        'error': error or None,
    }
    (directory / 'status.json').write_text(json.dumps(record, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    return record


def run_one(scenario, out, ask, config, commit, scratch):
    """Run one scenario. Exceptions become an error record and are not re-raised."""
    directory = Path(out) / folder_name(scenario)
    directory.mkdir(parents=True, exist_ok=True)
    _clear_previous(directory)
    (directory / 'question.txt').write_text(scenario['question'] + '\n', encoding='utf-8')
    started = time.perf_counter()
    try:
        agent_result = ask(scenario, Path(scratch))
        if not isinstance(agent_result, dict):
            agent_result = {'status': 'needs_attention', 'error': 'The agent returned no result.'}
    except KeyboardInterrupt:
        seconds = time.perf_counter() - started
        write_record(directory, scenario, answer='', status='error', agent_status=None, steps=None, path_count=0, seconds=seconds, error='interrupted', config=config, commit=commit)
        raise
    except Exception:
        seconds = time.perf_counter() - started
        detail = redact(traceback.format_exc(), os.environ.get('DEEPSEEK_API_KEY'))
        return write_record(directory, scenario, answer='', status='error', agent_status=None, steps=None, path_count=0, seconds=seconds, error=detail, config=config, commit=commit)
    seconds = time.perf_counter() - started
    source = _find_result(scratch)
    stored = None
    figure_error = ''
    if source is not None:
        try:
            copied = _copy_result(source, directory)
            stored = _read_result(copied)
            if stored.get('schema_version') and stored.get('paths'):
                _write_figures(directory, stored)
        except Exception:
            figure_error = redact(traceback.format_exc(), os.environ.get('DEEPSEEK_API_KEY'))
            (directory / 'figure_error.txt').write_text(figure_error.rstrip() + '\n', encoding='utf-8')
    paths = (stored or {}).get('paths') or []
    steps = len(paths[0].get('steps') or []) if paths else 0
    status = classify(agent_result, len(paths))
    error = ''
    if status == 'error':
        error = redact(str(agent_result.get('error') or agent_result.get('status') or 'error'), os.environ.get('DEEPSEEK_API_KEY'))
    record = write_record(
        directory, scenario,
        answer=answer_text(agent_result),
        status=status,
        agent_status=agent_result.get('status'),
        steps=steps,
        path_count=len(paths),
        seconds=seconds,
        error=error,
        config=config,
        commit=commit)
    if figure_error and not error:
        record['figure_error'] = True
    return record


def _cell(value):
    return str(value).replace('|', '\\|').replace('\n', ' ')


def write_summary(scenarios, out, config, commit):
    """One plain table. Status is the recorded run status, not a score."""
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    thinking = 'on' if config.get('thinking') else 'off'
    lines = [
        '# Scenario results',
        '',
        f"- Rebuilt: {date.today().isoformat()}",
        f"- Commit: `{commit}`",
        f"- Model: `{config.get('model') or '—'}`",
        f"- Reasoning effort: `{config.get('reasoning_effort') or '—'}`",
        f"- Thinking: {thinking}",
        '',
        'Each row is the status recorded in that folder. `found` means the run saved at least one path. `stopped-by-model` means the agent finished without a path. `error` means the run failed. Nothing here grades the chemistry.',
        '',
        '| Id | Question | Status | Steps | Wall time | Folder |',
        '| --- | --- | --- | --- | --- | --- |',
    ]
    for scenario in scenarios:
        directory = out / folder_name(scenario)
        record = {}
        status_path = directory / 'status.json'
        if status_path.is_file():
            try:
                record = json.loads(status_path.read_text(encoding='utf-8'))
            except json.JSONDecodeError:
                record = {'status': 'error', 'error': 'status.json is not valid JSON'}
        status = record.get('status') or 'not run'
        steps = '—' if record.get('steps') is None else record.get('steps')
        wall = format_seconds(record.get('seconds')) if record else '—'
        link = f"[{folder_name(scenario)}]({folder_name(scenario)}/)" if status_path.is_file() else '—'
        lines.append('| ' + ' | '.join([
            scenario['id'],
            _cell(scenario['question']),
            status,
            _cell(steps),
            wall,
            link,
        ]) + ' |')
    lines.append('')
    text = '\n'.join(lines)
    (out / 'README.md').write_text(text, encoding='utf-8')
    return text


def run_suite(scenarios, out, ask, config, commit, scratch_root, skip_done=False):
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    scratch_root = Path(scratch_root)
    scratch_root.mkdir(parents=True, exist_ok=True)
    records = []
    try:
        for scenario in scenarios:
            directory = out / folder_name(scenario)
            if skip_done and is_done(directory):
                print(f"{scenario['id']} already done, skipping", file=sys.stderr)
                records.append(json.loads((directory / 'status.json').read_text(encoding='utf-8')))
                continue
            print(f"{scenario['id']} {scenario['slug']}", file=sys.stderr, flush=True)
            with tempfile.TemporaryDirectory(prefix=scenario['id'] + '-', dir=scratch_root) as scratch:
                records.append(run_one(scenario, out, ask, config, commit, scratch))
            last = records[-1]
            print(f"{scenario['id']} {last.get('status')} {format_seconds(last.get('seconds'))}", file=sys.stderr, flush=True)
    finally:
        write_summary(load_scenarios(), out, config, commit)
    return records


def _scratch_root():
    _ensure_source_path()
    from data_home import user_data_dir
    path = user_data_dir() / 'scenario-scratch'
    path.mkdir(parents=True, exist_ok=True)
    return path


def _model_config(effort, model, directory):
    """Same connection the GUI uses. ``--effort`` and ``--model`` override that copy."""
    _ensure_source_path()
    from polymer_mechanism_agent.connection import DEFAULTS, public_settings, validate
    current = public_settings()
    if model:
        current['model'] = model
    if effort:
        current['reasoning_effort'] = effort
    public = {key: current[key] for key in DEFAULTS}
    validate(public)
    path = Path(directory) / 'connection.json'
    path.write_text(json.dumps(public, indent=2) + '\n', encoding='utf-8')
    os.environ['POLYMER_MECHANISM_CONNECTION'] = str(path)
    return public


def _live_ask(scenario, session_dir):
    _ensure_source_path()
    from polymer_mechanism_agent.session import ask
    return ask(scenario['question'], session_dir)


def main(argv=None):
    parser = argparse.ArgumentParser(description='Run the fixed PAGenT scenario suite through the agent loop.')
    parser.add_argument('--only', help='Comma-separated ids, for example S3,S12. Suite order is kept.')
    parser.add_argument('--skip-done', action='store_true', help='Skip a scenario whose folder already records found or stopped-by-model.')
    parser.add_argument('--out', type=Path, default=DEFAULT_OUT, help='Result directory. Default: test/scenario_results')
    parser.add_argument('--effort', choices=('low', 'high', 'max'), help='Override reasoning effort for this run. The saved default is left unchanged when this is omitted.')
    parser.add_argument('--model', help='Override the model name for this run.')
    args = parser.parse_args(argv)
    secret = os.environ.get('DEEPSEEK_API_KEY')
    if not secret:
        raise SystemExit('Set DEEPSEEK_API_KEY. This runner reads the key only from that environment variable.')
    scratch = _scratch_root()
    config = _model_config(args.effort, args.model, scratch)
    thinking = 'on' if config.get('thinking') else 'off'
    print(f"model={config['model']}  reasoning_effort={config['reasoning_effort']}  thinking={thinking}", file=sys.stderr)
    print(f"scratch={scratch}", file=sys.stderr)
    print('No scenario time limit.', file=sys.stderr)
    chosen = select_scenarios(load_scenarios(), args.only)
    run_suite(chosen, args.out, _live_ask, config, git_commit(), scratch, skip_done=args.skip_done)


if __name__ == '__main__':
    main()
