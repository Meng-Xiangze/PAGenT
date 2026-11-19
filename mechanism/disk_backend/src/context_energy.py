"""Consistent formal bond potentials on verified open polymer contexts.

Continuation stubs carry unchanged external bonds, not material atoms. Their
unknown exterior contribution cancels between both sides of a chemical event.
Unparameterized real-bond terms remain symbolic and only cancel when their
coefficients are identical. Ionic and excited-surface energies stay pending.
"""
from collections import Counter, OrderedDict
import hashlib
import json

from rdkit import Chem, rdBase

from .bond_energy_model import TABLE
from .chemical_state import canonical_key, parse_molecule

_CACHE = OrderedDict()
_CACHE_LIMIT = 128
_CACHE_HITS = 0
_CACHE_MISSES = 0


def cache_statistics():
    return {'hits': _CACHE_HITS, 'misses': _CACHE_MISSES,
            'entries': len(_CACHE), 'maximum_entries': _CACHE_LIMIT}


def _model_key(mol, ports):
    atoms = [(a.GetAtomMapNum(), a.GetSymbol(), a.GetIsotope(), a.GetFormalCharge(),
              a.GetNumRadicalElectrons(), str(a.GetChiralTag()),
              a.GetProp('_PolymerBoundaryPort') if a.HasProp('_PolymerBoundaryPort') else None)
             for a in mol.GetAtoms()]
    bonds = sorted((min(b.GetBeginAtomIdx(), b.GetEndAtomIdx()),
                    max(b.GetBeginAtomIdx(), b.GetEndAtomIdx()), b.GetBondTypeAsDouble(),
                    str(b.GetStereo())) for b in mol.GetBonds())
    encoded = json.dumps([atoms, bonds, ports], sort_keys=True, separators=(',', ':'))
    return hashlib.sha256(encoded.encode()).hexdigest()


def _forms(mol, ports):
    if ports:
        from .context_event_bridge import context_resonance_forms
        data = context_resonance_forms(mol, ports)
        return data['forms'], data['truncated']
    data = canonical_key(mol)
    return [parse_molecule(s) for s in data['resonance_forms']], data['resonance_truncated']


def _terms(mol):
    real = [a for a in mol.GetAtoms() if a.GetAtomicNum()]
    counts = Counter(a.GetSymbol() for a in real)
    no_ports = len(real) == mol.GetNumAtoms()
    radicals = sum(a.GetNumRadicalElectrons() for a in real)
    if no_ports and counts == {'O': 2} and mol.GetNumBonds() == 1:
        return Counter({'O2_cohesion': 1})
    if no_ports and counts == {'H': 1, 'O': 2} and radicals == 1:
        return Counter({'O2_cohesion': 1, 'H-OO_effective': 1})
    if no_ports and counts == {'C': 1, 'O': 1} and mol.GetNumBonds() == 1 and mol.GetBondWithIdx(0).GetBondTypeAsDouble() == 3:
        return Counter({'CO_cohesion': 1})
    copy = Chem.Mol(mol)
    with rdBase.BlockLogs():
        Chem.Kekulize(copy, clearAromaticFlags=True)
    co2 = no_ports and counts == {'C': 1, 'O': 2} and not radicals
    result = Counter()
    for bond in copy.GetBonds():
        a, b = bond.GetBeginAtom(), bond.GetEndAtom()
        if not a.GetAtomicNum() or not b.GetAtomicNum():
            continue
        elements = sorted((a.GetSymbol(), b.GetSymbol()))
        order = int(bond.GetBondTypeAsDouble())
        key = None
        if elements == ['C', 'H']:
            key = 'C-H'
        elif elements == ['C', 'C']:
            key = {1: 'C-C', 2: 'C=C', 3: 'C#C'}.get(order)
        elif elements == ['C', 'O']:
            key = {1: 'C-O', 2: 'CO2_C=O' if co2 else 'C=O', 3: 'CO_cohesion'}.get(order)
        elif elements == ['O', 'O']:
            key = ('peroxy_O-O_effective' if any(x.GetNumRadicalElectrons() == 1
                    and x.GetDegree() == 1 for x in (a, b)) else 'O-O')
        elif elements == ['H', 'O']:
            key = 'O-H'
        elif elements == ['H', 'H']:
            key = 'H-H'
        elif elements == ['C', 'Cl']:
            key = 'C-Cl'
        elif elements == ['Cl', 'H']:
            key = 'H-Cl'
        elif elements == ['Cl', 'Cl']:
            key = 'Cl-Cl'
        elif elements == ['Cl', 'O']:
            key = 'O-Cl'
        result[key or ('unparameterized:'+str(order)+':'+','.join(elements))] += 1
    return result


def _component_model(mol, ports):
    if sum(a.GetFormalCharge() for a in mol.GetAtoms() if a.GetAtomicNum()):
        return {'terms': Counter(), 'pending': 'ionic thermochemistry not parameterized'}
    forms, truncated = _forms(mol, ports)
    if truncated:
        return {'terms': Counter(), 'pending': 'resonance class truncated; potential not resolved'}
    choices = []
    for form in forms:
        real = [a for a in form.GetAtoms() if a.GetAtomicNum()]
        co = (len(real) == 2 and len(real) == form.GetNumAtoms()
              and {a.GetSymbol() for a in real} == {'C', 'O'}
              and form.GetNumBonds() == 1 and form.GetBondWithIdx(0).GetBondTypeAsDouble() == 3)
        if any(a.GetFormalCharge() for a in real) and not co:
            continue
        terms = _terms(form)
        symbolic = {k: v for k, v in terms.items() if k not in TABLE}
        known = -sum(TABLE[k]*v for k, v in terms.items() if k in TABLE)
        choices.append((symbolic, known, Chem.MolToSmiles(form), terms))
    if not choices:
        return {'terms': Counter(), 'pending': 'no parameterizable covalent resonance drawing'}
    # Known CHOCl classes use the legacy minimum-bond-potential convention.
    # If unknown terms vary between drawings, a deterministic class reference
    # is used; it is not a claim that unknown values were energetically ranked.
    same_symbols = all(c[0] == choices[0][0] for c in choices)
    chosen = min(choices, key=lambda c: (c[1], c[2])) if same_symbols else min(choices, key=lambda c: c[2])
    return {'terms': chosen[3], 'pending': None, 'selected_form': chosen[2],
            'symbolic_reference': not same_symbols}


def _model(mol, ports):
    global _CACHE_HITS, _CACHE_MISSES
    key = _model_key(mol, ports)
    if key in _CACHE:
        _CACHE_HITS += 1
        _CACHE.move_to_end(key)
        return _CACHE[key]
    _CACHE_MISSES += 1
    terms, models = Counter(), []
    for component in Chem.GetMolFrags(mol, asMols=True):
        ids = {a.GetProp('_PolymerBoundaryPort') for a in component.GetAtoms()
               if a.GetAtomicNum() == 0 and a.HasProp('_PolymerBoundaryPort')}
        local = [p for p in ports if p['id'] in ids]
        model = _component_model(component, local)
        terms.update(model['terms'])
        models.append(model)
    result = (terms, models)
    _CACHE[key] = result
    if len(_CACHE) > _CACHE_LIMIT:
        _CACHE.popitem(last=False)
    return result


def reaction(source_typed_mol, product_typed_mol, *, reactant_tokens,
             product_tokens, bridge, photons=0, source_ports=None, product_ports=None,
             product_surface_pending=None):
    def ports(tokens):
        return [p for token in tokens if token.startswith('C|')
                for p in bridge.context(token).open_ports.values()]
    before, bm = _model(source_typed_mol, ports(reactant_tokens) if source_ports is None else source_ports)
    after, am = _model(product_typed_mol, ports(product_tokens) if product_ports is None else product_ports)
    reasons = [m['pending'] for m in bm+am if m['pending']]
    delta = after.copy()
    delta.subtract(before)
    delta = {k: v for k, v in delta.items() if v}
    unknown = {k: v for k, v in delta.items() if k not in TABLE}
    if unknown:
        reasons.append('uncancelled unknown real-bond terms: '+str(unknown))
    formal = None if reasons else -sum(TABLE[k]*v for k, v in delta.items())
    offsets, state_pending = 0.0, []
    if product_surface_pending:
        state_pending.append({'side': 'product', 'reason': product_surface_pending})
    for side, tokens, sign in [('reactant', reactant_tokens, -1), ('product', product_tokens, 1)]:
        for token in tokens:
            state = bridge.descriptor(token)
            kind = state.get('kind')
            if kind == 'oxygen_electronic_state':
                offset = state.get('state_offset_kJ_mol')
            elif kind in ('ordinary_graph', 'ordinary_polymer'):
                offset = 0.0
            else:
                offset = None
            if offset is None:
                state_pending.append({'side': side, 'token': token,
                                      'reason': 'electronic-state correction unavailable'})
            else:
                offsets += sign*offset
    state_aware = None if formal is None or state_pending else formal+offsets
    tolerance = None if formal is None else 40.0+25.0*sum(abs(v) for v in delta.values())
    return {'dH_bond_kJ_mol': formal, 'dH_state_aware_kJ_mol': state_aware,
        'bond_term_change': delta, 'engineering_tolerance_kJ_mol': tolerance,
        'interval_kJ_mol': None if formal is None else [formal-tolerance, formal+tolerance],
        'state_energy_status': 'pending' if state_aware is None else 'estimated',
        'state_energy_pending': state_pending+[{'reason': r} for r in reasons],
        'state_offset_known_contribution_kJ_mol': offsets,
        'symbolically_cancelled_unknown_terms': sorted(k for k in before if k not in TABLE and before[k] == after[k]),
        'state_energy_interpretation': 'Consistent formal real-bond potential; unedited external continuation constants cancel.',
        'interpretation': 'Formal bond estimate, not a barrier, photon energy or solvation free energy.',
        'source': 'context_formal_bond_potential_v1', 'no_DFT': True}
