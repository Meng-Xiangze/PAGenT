"""Streaming visualization and unexecuted quantum-request data exports.

One saved path/event/state record is materialized at a time. Context/map
registries still form a live workset; this is not a constant-RSS guarantee.
Exporting data does not certify events; use verify_result independently.
"""
from contextlib import contextmanager
from copy import deepcopy
import gzip
import hashlib
import io
import json
import os
from pathlib import Path
import tempfile


@contextmanager
def _atomic_stream(db_path, output_path):
    from mechanism_api import guard_output_path
    output = Path(output_path)
    guard_output_path(output, (db_path,))
    output.parent.mkdir(parents=True, exist_ok=True)
    descriptor, name = tempfile.mkstemp(prefix=output.name+'.', suffix='.tmp', dir=output.parent)
    temporary = Path(name)
    try:
        with os.fdopen(descriptor, 'wb') as raw:
            if output.suffix == '.gz':
                with gzip.GzipFile(filename='', fileobj=raw, mode='wb', mtime=0) as packed:
                    with io.TextIOWrapper(packed, encoding='utf-8') as stream:
                        yield stream
                        stream.flush()
            else:
                stream = io.TextIOWrapper(raw, encoding='utf-8')
                try:
                    yield stream
                    stream.flush()
                finally:
                    stream.detach()
            raw.flush()
            os.fsync(raw.fileno())
        temporary.replace(output)
    finally:
        temporary.unlink(missing_ok=True)


class _Writer:
    def __init__(self, stream):
        self.stream = stream

    def value(self, value):
        json.dump(value, self.stream, ensure_ascii=False, separators=(',', ':'), allow_nan=False)

    def array(self, values):
        self.stream.write('[')
        for index, value in enumerate(values):
            if index:
                self.stream.write(',')
            self.value(value)
        self.stream.write(']')

    def mapping(self, items):
        self.stream.write('{')
        for index, (key, value) in enumerate(items):
            if index:
                self.stream.write(',')
            self.value(str(key)); self.stream.write(':'); self.value(value)
        self.stream.write('}')

    def object(self, fields):
        self.stream.write('{')
        for index, (key, write) in enumerate(fields):
            if index:
                self.stream.write(',')
            self.value(key); self.stream.write(':'); write()
        self.stream.write('}')


def _qm_request(network, event_id, edge, provenance):
    from disk_backend.src.mechanism_io import _state_record
    reactants = [_state_record(network, t) for t in edge['reactant_tokens']]
    products = [_state_record(network, t) for t in edge['product_tokens']]
    maps = sorted({a['map'] for state in reactants+products for a in state['atoms']})
    event_digest = hashlib.sha256(json.dumps(edge, sort_keys=True, separators=(',', ':'),
                                           ensure_ascii=True, allow_nan=False).encode()).hexdigest()
    return {'request_id': 'qm_'+event_id, 'source_event_id': event_id,
        'source_event_sha256': event_digest, 'source_event': deepcopy(edge),
        'atom_provenance': {str(mapping): deepcopy(provenance(mapping)) for mapping in maps},
        'rule_id': edge.get('rule_id'), 'task': 'validate_candidate_event',
        'execution_status': 'not_run',
        'reactants': reactants, 'products': products,
        'physical_edits': deepcopy(edge.get('physical_edits', [])),
        'electronic_representation_edits': deepcopy(edge.get('electronic_representation_edits', [])),
        'charge_edits': deepcopy(edge.get('charge_edits', [])),
        'formal_energy': deepcopy(edge.get('energy')), 'method': None, 'basis': None,
        'coordinates': None,
        'pending': ['choose actual electronic surface/method', 'generate and validate geometry',
                    'define QM fragment and artificial QM cap provenance if applicable'],
        'note': 'Formal diradical drawing is not a specified quantum eigenstate; QM caps are not real reaction products.'}


def export_memory_qm(result, event_ids=None):
    """The same v2 format for an already materialized result dictionary."""
    from disk_backend.src.mechanism_io import _network
    network = _network(result)
    events = result['network']['events']
    selected = events if event_ids is None else event_ids
    return {'schema_version': 'mechanism-qm-requests-v2',
        'source_sha256': deepcopy(result['source_sha256']),
        'source_input_sha256': result['input_sha256'],
        'input_ledger': deepcopy(result['input_ledger']),
        'requests': [_qm_request(network, event_id, events[event_id],
                                lambda m: result['atom_provenance'][str(m)])
                     for event_id in selected
                     if events[event_id].get('event_kind') != 'context_expansion'],
        'quantum_backend': 'unbound', 'no_calculation_performed': True}


def export_disk_data(db_path, output_path, *, kind, event_ids=None):
    if kind not in ('qm', 'visualization'):
        raise ValueError('Unknown export kind')
    if event_ids is not None and kind != 'qm':
        raise ValueError('Event selection is only supported for QM requests')
    from disk_backend.disk_search import open_result
    with open_result(db_path) as view, _atomic_stream(db_path, output_path) as stream:
        writer = _Writer(stream)
        meta = view.metadata()
        if kind == 'qm':
            from disk_validation import open_validation_network
            with open_validation_network(view) as network:
                def requests():
                    events = view.iter_events() if event_ids is None else (
                        (event_id, view.get_event(event_id)) for event_id in event_ids)
                    for event_id, edge in events:
                        if edge.get('event_kind') != 'context_expansion':
                            yield _qm_request(network, event_id, edge, view.get_provenance)
                writer.object([
                    ('schema_version', lambda: writer.value('mechanism-qm-requests-v2')),
                    ('source_sha256', lambda: writer.value(meta['source_sha256'])),
                    ('source_input_sha256', lambda: writer.value(meta['input_sha256'])),
                    ('input_ledger', lambda: writer.value(meta['input_ledger'])),
                    ('requests', lambda: writer.array(requests())),
                    ('quantum_backend', lambda: writer.value('unbound')),
                    ('no_calculation_performed', lambda: writer.value(True))])
        else:
            def network():
                writer.object([
                    ('species', lambda: writer.mapping((t, view.get_species(t)) for t in view.iter_species_tokens())),
                    ('events', lambda: writer.mapping(view.iter_events())),
                    ('mixtures', lambda: writer.mapping(view.iter_mixtures())),
                    ('transitions', lambda: writer.array(view.iter_transitions())),
                    ('chemical_state_groups', lambda: writer.mapping(view.iter_state_groups()))])
            writer.object([
                ('schema_version', lambda: writer.value('mechanism-visualization-v1')),
                ('job', lambda: writer.value(meta['job'])),
                ('network', network), ('paths', lambda: writer.array(view.iter_paths())),
                ('input_ledger', lambda: writer.value(meta['input_ledger'])),
                ('source_sha256', lambda: writer.value(meta['source_sha256'])),
                ('display_policy', lambda: writer.value({'keep_original_continuation_ports': True,
                    'preserve_coexisting_reactant_product_hyperedges': True,
                    'unknown_energy_label': 'pending', 'no_invented_caps': True}))])
    return {'storage': 'sqlite', 'kind': kind, 'output_path': str(Path(output_path).resolve()),
            'no_calculation_performed': True}
