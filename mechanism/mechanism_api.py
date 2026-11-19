"""Lazy public facade for the mechanism kernel and its disk execution backend.

Importing this facade does not import the chemistry runtime. Disk execution
returns a small receipt; full standard results are exported explicitly.
The memory backend retains the result-dictionary API with the current rules.
"""
from importlib import import_module
import io
import json
import os
from pathlib import Path
import tempfile
import uuid
import sys

# Allow the source checkout and the bundled sibling-package layout.
_runtime_root = Path(__file__).resolve().parent
if not (_runtime_root / "disk_backend").is_dir():
    _runtime_root = _runtime_root.parent
if (_runtime_root / "disk_backend").is_dir():
    sys.path.insert(0, str(_runtime_root))


def _backend(storage):
    if storage not in ('memory', 'sqlite'):
        raise ValueError('storage must be memory or sqlite')
    return import_module('disk_backend.disk_search' if storage == 'sqlite'
                         else 'disk_backend.src.mechanism_search')


def _is_sqlite(path):
    with Path(path).open('rb') as stream:
        return stream.read(16) == b'SQLite format 3\x00'


def _storage_for(checkpoint, storage):
    if storage == 'auto':
        return 'memory' if isinstance(checkpoint, dict) else (
            'sqlite' if _is_sqlite(checkpoint) else 'memory')
    if storage not in ('memory', 'sqlite'):
        raise ValueError('storage must be auto, memory or sqlite')
    return storage


def _validate_slice(stop_after, stop_after_combinations):
    if stop_after is not None and (type(stop_after) is not int or stop_after < 1):
        raise ValueError('stop_after must be a positive integer')
    if stop_after_combinations is not None and (
            type(stop_after_combinations) is not int or stop_after_combinations < 1):
        raise ValueError('stop_after_combinations must be a positive integer')


def guard_output_path(output_path, protected_paths=()):
    """Reject input/checkpoint aliases before an operation can mutate data."""
    if output_path is None:
        return
    from mechanism_leases import canonical_path, database_family, family_identities
    output = Path(output_path)
    for protected in protected_paths:
        if protected is None or isinstance(protected, dict):
            continue
        if (canonical_path(output) in database_family(protected) or
                family_identities(output) & family_identities(protected)):
            raise ValueError('Output aliases a protected input/checkpoint or its SQLite sidecar')
    # Protect unrelated databases too, including live/recoverable sidecars.
    for name in (str(output), os.path.realpath(output)):
        for suffix in ('-wal', '-shm', '-journal'):
            if name.endswith(suffix):
                parent = Path(name[:-len(suffix)])
                if parent.is_file() and _is_sqlite(parent):
                    raise ValueError('JSON output cannot replace a SQLite sidecar')
    if output.is_file():
        with output.open('rb') as stream:
            header = stream.read(16)
        if (header.startswith(b'SQLite format 3\x00') or
                header[:4] in (b'7\x7f\x06\x82', b'7\x7f\x06\x83') or
                header.startswith(b'\xd9\xd5\x05\xf9\x20\xa1\x63\xd7')):
            raise ValueError('JSON output cannot replace a SQLite database or recovery log')


def _write_atomic_json(output_path, value, *, indent=None):
    """Stream to a sibling file; publish only a complete, flushed document."""
    output = Path(output_path)
    guard_output_path(output)
    output.parent.mkdir(parents=True, exist_ok=True)
    temporary = output.with_name(output.name + '.' + uuid.uuid4().hex + '.tmp')
    with temporary.open('wb') as raw:
        if output.suffix == '.gz':
            import gzip
            with gzip.GzipFile(filename='', fileobj=raw, mode='wb', mtime=0) as packed:
                with io.TextIOWrapper(packed, encoding='utf-8') as stream:
                    json.dump(value, stream, ensure_ascii=False, indent=indent,
                              separators=None if indent else (',', ':'), allow_nan=False)
        else:
            stream = io.TextIOWrapper(raw, encoding='utf-8')
            try:
                json.dump(value, stream, ensure_ascii=False, indent=indent,
                          separators=None if indent else (',', ':'), allow_nan=False)
                stream.flush()
            finally:
                stream.detach()
        raw.flush()
        os.fsync(raw.fileno())
    temporary.replace(output)
    return output


def _saved_branch_selector():
    # A resumed checkpoint carries its own strategy. Load the optional agent
    # only if that strategy actually asks for a branch decision.
    selector = None

    def choose(goal, candidates):
        nonlocal selector
        if selector is None:
            from polymer_mechanism_agent.goal_selector import make_branch_selector
            selector = make_branch_selector()
            choose.selections = selector.selections
        return selector(goal, candidates)
    return choose


def _run_task(job, *, storage='memory', db_path=None, cache_bytes=8 * 1024**2,
             stop_after=None, stop_after_combinations=None, branch_selector=None):
    """Run a task, using disk storage or the explicit memory compatibility API."""
    _validate_slice(stop_after, stop_after_combinations)
    if type(cache_bytes) is not int or cache_bytes < 0:
        raise ValueError('cache_bytes must be a nonnegative integer')
    module = _backend(storage)
    if storage == 'memory':
        if branch_selector is None and job.get('search', {}).get('strategy') == 'goal_directed':
            branch_selector = _saved_branch_selector()
        return module.run_job(job, checkpoint_path=db_path, stop_after=stop_after,
                              stop_after_combinations=stop_after_combinations,
                              branch_selector=branch_selector)
    if branch_selector is not None or job.get('search', {}).get('strategy') == 'goal_directed':
        raise ValueError('Goal-directed search requires memory storage')
    if db_path is None:
        from data_home import default_data_dir
        scratch = Path(os.environ['POLYMER_UI_DATA']) if os.environ.get('POLYMER_UI_DATA') else default_data_dir(Path(__file__).resolve().parents[1])
        scratch = scratch / 'scratch'
        scratch.mkdir(parents=True, exist_ok=True)
        db_path = Path(tempfile.mkdtemp(prefix='mechanism-', dir=scratch)) / 'search.sqlite'
    return module.run_disk_job(job, db_path, cache_bytes=cache_bytes,
                               stop_after=stop_after,
                               stop_after_combinations=stop_after_combinations)


def _resume_task(checkpoint, *, storage='auto', expected_job=None, budget=None,
                depth=None, beam=None, family_cap=None, stop_after_paths=None, cache_bytes=None, stop_after=None,
                stop_after_combinations=None, branch_selector=None):
    """Resume a stored frontier; width changes only reuse actually saved states."""
    _validate_slice(stop_after, stop_after_combinations)
    chosen = _storage_for(checkpoint, storage)
    module = _backend(chosen)
    resume_path = None if isinstance(checkpoint, dict) else checkpoint
    options = {'stop_after': stop_after,
               'stop_after_combinations': stop_after_combinations}
    for key, value in (('budget', budget), ('depth', depth), ('beam', beam),
                       ('family_cap', family_cap)):
        if value is not None:
            options[key] = value
    if chosen == 'sqlite':
        if branch_selector is not None:
            raise ValueError('Goal-directed search requires memory storage')
        if stop_after_paths is not None:
            raise ValueError('stop_after_paths is supported for memory checkpoints')
        if cache_bytes is not None:
            if type(cache_bytes) is not int or cache_bytes < 0:
                raise ValueError('cache_bytes must be a nonnegative integer')
            options['cache_bytes'] = cache_bytes
        return module.resume_disk_job(checkpoint, expected_job=expected_job, **options)
    if cache_bytes is not None:
        raise ValueError('cache_bytes is a SQLite execution option')
    if expected_job is not None:
        # The compatibility API owns/copies its input. This explicit check
        # retains that behavior; scalable restoration uses the disk backend.
        state = module._restore(checkpoint)
        if module._digest(module.normalize_job(expected_job)) != module._digest(state['job']):
            raise ValueError('Checkpoint job differs from the expected task')
        checkpoint = state
    if stop_after_paths is not None:
        state = module._restore(checkpoint)
        previous = state['job']['search']['stop_after_paths']
        if type(stop_after_paths) is not int or stop_after_paths < previous:
            raise ValueError('stop_after_paths must be an integer at least the saved limit')
        state['job']['search']['stop_after_paths'] = stop_after_paths
        state['search_sha256'] = module._digest(state['job']['search'])
        state['history'].append({'resume_stop_after_paths': {'before': previous, 'after': stop_after_paths}})
        checkpoint = state
    if resume_path is not None:
        options['checkpoint_path'] = resume_path
    return module.resume_job(checkpoint, branch_selector=(
        branch_selector if branch_selector is not None else _saved_branch_selector()), **options)


def run_task(job, *, storage='memory', db_path=None, cache_bytes=8*1024**2,
             stop_after=None, stop_after_combinations=None, progress_callback=None, stop_requested=None,
             branch_selector=None):
    """Run with optional observational progress and cooperative stop hooks."""
    from search_observer import observe
    with observe(progress_callback, stop_requested):
        return _run_task(job, storage=storage, db_path=db_path, cache_bytes=cache_bytes,
                         stop_after=stop_after, stop_after_combinations=stop_after_combinations,
                         branch_selector=branch_selector)


def resume_task(checkpoint, *, storage='auto', expected_job=None, budget=None,
                depth=None, beam=None, family_cap=None, stop_after_paths=None, cache_bytes=None,
                stop_after=None, stop_after_combinations=None, progress_callback=None, stop_requested=None,
                branch_selector=None):
    """Continue the saved search; observation never changes chemical ranking."""
    from search_observer import observe
    with observe(progress_callback, stop_requested):
        return _resume_task(checkpoint, storage=storage, expected_job=expected_job, budget=budget,
            depth=depth, beam=beam, family_cap=family_cap, stop_after_paths=stop_after_paths,
            cache_bytes=cache_bytes, stop_after=stop_after, stop_after_combinations=stop_after_combinations,
            branch_selector=branch_selector)


def inspect_checkpoint(checkpoint, *, storage='auto'):
    """Inspect a checkpoint; SQLite inspection does not load its full network."""
    chosen = _storage_for(checkpoint, storage)
    module = _backend(chosen)
    if chosen == 'sqlite':
        return module.inspect_checkpoint(checkpoint)
    state = module._restore(checkpoint)
    return {'storage': 'memory', 'expanded': state['expanded'],
            'stop_reason': state.get('stop_reason'),
            'source_sha256': state['source_sha256'], 'runtime': state['runtime'],
            'counts': {'nodes': len(state['nodes']), 'events': len(state['events']),
                       'paths': len(state['paths'])},
            'pending': {'frontier': len(state['frontier']) - state['cursor'],
                        'next_candidates': len(state['next_candidates']),
                        'backlog': len(state['backlog'])}}


def open_result(db_path):
    """Open an explicitly closed, read-only fixed-snapshot disk result view."""
    return _backend('sqlite').open_result(db_path)


def verify_result(source, *, storage='auto'):
    """Independently verify all saved events, mixtures and paths."""
    chosen = _storage_for(source, storage)
    if chosen == 'sqlite':
        return import_module('disk_validation').verify_disk_result(source)
    if not isinstance(source, dict):
        path = Path(source)
        if path.suffix == '.gz':
            import gzip
            with gzip.open(path, 'rt', encoding='utf-8') as stream:
                source = json.load(stream)
        else:
            with path.open('r', encoding='utf-8') as stream:
                source = json.load(stream)
    return import_module('disk_backend.src.mechanism_io').verify_result(source)


def verify_event(event, *, network=None, policy='restricted_ions'):
    """Check a local replay, or registered-rule eligibility with its network."""
    if network is not None:
        return {'scope': 'registered_rule_and_local_replay',
                'validation': network.validate_event(event)}
    return {'scope': 'local_replay_only',
            'validation': import_module('disk_backend.src.event_policy').validate_event(event, policy=policy)}


def query_capabilities():
    result = import_module('disk_backend.src.mechanism_io').capabilities()
    parallel = import_module('mechanism_batch').batch_capabilities()
    return {**result, 'execution': {
        'storage_backends': ['memory', 'sqlite'],
        'default_storage': 'memory',
        'independent_task_parallelism': 'process',
        'intra_task_parallelism': False,
        'parallel_execution': parallel,
        'disk_result': 'light receipt, fixed-snapshot view and streaming export',
        'memory_compatibility': 'result dictionary with current rules; no silent checkpoint migration',
        'legacy_cli': {'neutral': '--legacy', 'archived_unified': '--legacy-engine'},
        'cache_budget_scope': 'encoded row cache, not total process memory'}}


def export_result(source, output_path, *, storage='auto', kind='result', event_ids=None):
    """Stream standard results, visualization data or unexecuted QM requests."""
    if kind not in ('result', 'qm', 'visualization'):
        raise ValueError('Export kind must be result, qm or visualization')
    if event_ids is not None and kind != 'qm':
        raise ValueError('Event selection is only supported for QM requests')
    guard_output_path(output_path, (source,))
    chosen = _storage_for(source, storage)
    if chosen == 'sqlite':
        if kind == 'result':
            return _backend('sqlite').export_result(source, output_path)
        return import_module('mechanism_exports').export_disk_data(
            source, output_path, kind=kind, event_ids=event_ids)
    if not isinstance(source, dict):
        path = Path(source)
        if path.suffix == '.gz':
            import gzip
            with gzip.open(path, 'rt', encoding='utf-8') as stream:
                source = json.load(stream)
        else:
            with path.open('r', encoding='utf-8') as stream:
                source = json.load(stream)
    if kind != 'result':
        interfaces = import_module('disk_backend.src.mechanism_io')
        source = (import_module('mechanism_exports').export_memory_qm(source, event_ids) if kind == 'qm'
                  else interfaces.export_visualization_data(source))
    output = _write_atomic_json(output_path, source)
    return {'storage': 'memory', 'kind': kind, 'output_path': str(output.resolve())}
