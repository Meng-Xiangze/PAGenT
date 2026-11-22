"""Resume checking at an exact recorded complete mixture, never a guessed species."""
import json
from pathlib import Path

from .store import digest, read

_PREFIX_LIMIT = 64


def remember_prefix(state):
    """Preserve a verified chain by exact digest, not its mutable current position."""
    signature_chain = state.get('verified_signatures') or []
    stamp = state.get('task_digest')
    if not signature_chain or not stamp or state.get('verified_job_digest') != stamp:
        return None
    identifier = digest(signature_chain)
    prefixes = state.setdefault('saved_intermediate_prefixes', {})
    prefixes.pop(identifier, None)
    prefixes[identifier] = {'task_digest': stamp, 'signatures': list(signature_chain)}
    while len(prefixes) > _PREFIX_LIMIT:
        del prefixes[next(iter(prefixes))]
    return identifier


def _active_signatures(state):
    if not state.get('task_digest') or state.get('verified_job_digest') != state['task_digest']:
        return []
    return state.get('verified_signatures') or []


def available_intermediates(state, limit=8):
    """Recently checked positions, indexed by replay transition (not chemical step)."""
    chain = _active_signatures(state)
    if limit <= 0:
        return []
    rows = []
    for index in range(max(1, len(chain) - limit + 1), len(chain) + 1):
        identifier = digest(chain[:index])
        rows.append({'transition_index': index, 'prefix_digest': identifier,
                     'intermediate_id': 'prefix:' + identifier})
    return rows


def remember_result(state):
    """Keep pre-branch result files accessible without copying or modifying them."""
    path = state.get('result_path')
    if not path:
        return
    recent = state.setdefault('saved_intermediate_results', [])
    if path in recent:
        recent.remove(path)
    recent.append(path)
    del recent[:-16]


def load_path_result(state, identifier):
    """Resolve a recorded path against this conversation's current and preserved results."""
    known = [state.get('result_path'), *reversed(state.get('saved_intermediate_results') or [])]
    for value in dict.fromkeys(x for x in known if x):
        path = Path(value)
        if not path.is_file() and path.suffix == '.json':
            path = path.with_suffix('.json.gz')
        if not path.is_file():
            continue
        result = read(path)
        if any(digest(p) == identifier for p in result.get('paths', [])):
            return result
    raise ValueError('The specified path digest was not found in the conversation’s saved results.')


def _input_stamp(job):
    # A saved branch result can have different execution limits, but its
    # chemistry, full starting inventory, constraints and target must match.
    return digest({key: value for key, value in job.items() if key != 'search'})


def _path_prefix(result, identifier, step, job):
    if _input_stamp(result.get('job', {})) != _input_stamp(job):
        raise ValueError('The saved path belongs to different research inputs.')
    matches = [path for path in result.get('paths', []) if digest(path) == identifier]
    if len(matches) != 1:
        raise ValueError('The specified path digest does not identify one saved path.')
    edges = []
    number = 0
    for edge in matches[0]['steps']:
        # Slim results retain entire path edges. The stored engine applies a
        # deterministic activation annotation that some runtime boundary events
        # (e.g. oxygen supply) omit before registration.
        edges.append(edge)
        if edge.get('physical_event', True):
            number += 1
            if number == step:
                return edges
    raise ValueError('The selected path has no such chemical step.')


def _replay_path(ledger, edges):
    """Use only exact live events; tolerate the engine's own storage annotation."""
    from disk_backend.src.activation_reference import annotate_activation
    from disk_backend.src.mechanism_search import _digest
    from .step_check import _events_for, replay

    for edge in edges:
        identity = _digest(edge)
        options = _events_for(ledger)
        if identity not in options:
            # The distinction between raw and interned events is metadata only.
            # Recompute the annotation to prove the remaining event is exact.
            raw = {key: value for key, value in edge.items() if key != 'activation'}
            identity = _digest(raw)
            if identity not in options or _digest(annotate_activation(options[identity])) != _digest(edge):
                raise ValueError('Saved step has no exact corresponding live event.')
        replay(ledger, [json.dumps({'event_id': identity})])
    return ledger['saved_signatures']


def select_intermediate(state, selection, call_id):
    """Select the complete mixture *after* one recorded step/prefix. No search."""
    from .step_check import available_oxygen_supply, cache_ledger, open_ledger, replay, species_view

    zh = state.get('language', 'zh') == 'zh'

    def defer(reason, en, cn):
        return {'status': 'deferred', 'reason': reason, 'next_action': cn if zh else en,
                'task_changed': False, 'executed_search': False}

    prefix = selection.get('prefix_digest')
    path = selection.get('path_digest')
    step = selection.get('step_number')
    if not ((prefix and not path and step is None) or (path and not prefix and type(step) is int and step > 0)):
        return defer('invalid_intermediate_selector',
                     'Specify one exact prefix digest, or a saved path digest with its chemical step number.',
                     '请选择一个确切的已核对前缀标识，或同时指定已保存的路径标识和化学步骤编号。')
    if not state.get('job_path') or not Path(state['job_path']).is_file():
        return defer('task_not_available', 'There is no prepared search task.',
                     '没有可用的已准备研究任务。')
    job = read(state['job_path'])
    stamp = state.get('task_digest')
    if digest(job) != stamp:
        return defer('intermediate_task_mismatch', 'Read the current task again before selecting an intermediate.',
                     '任务记录已变，请重新读取当前任务再选中间体。')

    if prefix:
        record = state.get('saved_intermediate_prefixes', {}).get(prefix) or {}
        signatures = record.get('signatures') or []
        if not (signatures and record.get('task_digest') == stamp and digest(signatures) == prefix):
            # Older sessions already store the exact linear prefix without a
            # registry; derive every eligible earlier position from those IDs.
            current = _active_signatures(state)
            signatures = next((current[:index] for index in range(len(current), 0, -1)
                               if digest(current[:index]) == prefix), [])
        if not signatures:
            return defer('unknown_intermediate_prefix', 'Choose an exact checked prefix from this task.',
                         '请选择当前任务中已核对的确切前缀。')
    else:
        try:
            edges = _path_prefix(load_path_result(state, path), path, step, job)
        except (ValueError, KeyError, TypeError) as exc:
            receipt = defer('invalid_saved_path_step', 'Read the saved path and select one of its listed chemical steps.',
                            '请查看已保存路径，并选择其中列出的化学步骤。')
            return {**receipt, 'detail': str(exc)}

    # Use an isolated ledger so that a failed selection cannot rewind the
    # currently active chain in the shared process cache.
    try:
        ledger = open_ledger(job)
        if path:
            signatures = _replay_path(ledger, edges)
        else:
            replay(ledger, signatures)
    except (ValueError, KeyError, TypeError):
        return defer('intermediate_replay_failed',
                     'The recorded prefix cannot be replayed with the current rules. The active mixture is unchanged.',
                     '这段记录无法在当前规则下重放。原来的混合物没有改变。')
    node = ledger['session']['nodes'][ledger['node_id']]
    identifier = digest(signatures)
    species = species_view(ledger['network'], node['tokens'])
    supply = available_oxygen_supply(ledger)
    tab = {'prefix_digest': identifier, 'task_digest': stamp,
           'verified_transition_count': len(signatures)}
    if path:
        tab.update(path_digest=path, step_number=step)
    remember_prefix(state)
    remember_result(state)
    state.update(verified_signatures=list(signatures), verified_job_digest=stamp,
                 selected_intermediate=tab.copy(),
                 current_mixture={**tab, 'species': species, 'photons_used': node['photons'],
                                  'source_call_id': call_id, 'available_oxygen_supply': supply})
    remember_prefix(state)
    state.pop('route_check', None)
    cache_ledger(state.get('search_directory') or str(Path(state['job_path']).parent), ledger)
    sample = []
    for row in species:
        if len(sample) == 6 or sum(len(item['mapped_smiles']) for item in sample) + len(row['mapped_smiles']) > 5000:
            break
        sample.append(row)
    from .step_check import verified_mechanism
    return {**tab, 'status': 'selected', 'task_changed': False, 'executed_search': False,
            'verified_mechanism': verified_mechanism(ledger),
            'state_id': 'current', 'complete_mixture': True, 'species_count': len(species),
            'photons_used': node['photons'], 'species': sample,
            'next_species_offset': len(sample) if len(sample) < len(species) else None,
            **({'available_oxygen_supply': supply} if supply else {}),
            'next_action': ('从当前完整混合物核对后续一步，不要重建任务。结构未列全时用 inspect_current_mixture。' if zh else
                            'Verify the next step from the current complete mixture without rebuilding the task. Use inspect_current_mixture for any species not shown here.')}
