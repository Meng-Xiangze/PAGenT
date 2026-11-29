"""Typed-context adapters for existing local concerted event families.

Real atoms retain their maps and electron attributes. Continuation metadata
only supplies the already-existing external bond valence; edits on a stub
are never emitted. No capping atoms or polymer-specific pathways are added.
"""
import itertools

from rdkit import Chem, rdBase

from .chemical_state import VALENCE_ELECTRONS, validate_molecule, validate_context_molecule
from .hydrogen_exchange_rules import generate as hydrogen_exchange_candidates
from .pi_xy_rules import generate as pi_xy_candidates, nitrile_cyclization_candidates
from .quantum_elementary_rules import generate as quantum_candidates
from .thermal_pi_rules import generate as thermal_candidates


class _TypedRules:
    def __init__(self, mol):
        self.source = Chem.Mol(mol)
        self.alignment = []
        kekule = Chem.Mol(mol)
        Chem.Kekulize(kekule, clearAromaticFlags=True)
        self.n = kekule.GetNumAtoms()
        self.elements = [a.GetSymbol() for a in kekule.GetAtoms()]
        self.atom_maps = [a.GetAtomMapNum() for a in kekule.GetAtoms()]
        self.pairs = list(itertools.combinations(range(self.n), 2))
        self.indices = {pair: i for i, pair in enumerate(self.pairs)}
        self.initial = tuple(int(kekule.GetBondBetweenAtoms(a, b).GetBondTypeAsDouble())
                             if kekule.GetBondBetweenAtoms(a, b) else 0 for a, b in self.pairs)
        for k, (a, b) in enumerate(self.pairs):
            bond = mol.GetBondBetweenAtoms(a, b)
            before = bond.GetBondTypeAsDouble() if bond else 0
            if before != self.initial[k]:
                self.alignment.append({'atoms': [a, b], 'before': before, 'after': self.initial[k]})
        self.kekule = kekule
        self.original_sums = [sum(self.initial[self.ix(i, j)] for j in range(self.n) if i != j)
                              for i in range(self.n)]
        self.cache = {}

    def ix(self, a, b):
        return self.indices[tuple(sorted((a, b)))]

    def graph_mol(self, state, info=None):
        rw = Chem.RWMol(self.kekule)
        for bond in list(rw.GetBonds()):
            rw.RemoveBond(bond.GetBeginAtomIdx(), bond.GetEndAtomIdx())
        for k, (a, b) in enumerate(self.pairs):
            if state[k]:
                rw.AddBond(a, b, {1: Chem.BondType.SINGLE, 2: Chem.BondType.DOUBLE,
                                  3: Chem.BondType.TRIPLE}[state[k]])
        for atom in rw.GetAtoms():
            i = atom.GetIdx()
            if not atom.GetAtomicNum():
                continue
            valence = sum(state[self.ix(i, j)] for j in range(self.n) if i != j)
            radical = self.kekule.GetAtomWithIdx(i).GetNumRadicalElectrons()+self.original_sums[i]-valence
            if radical < 0 or radical > 2:
                raise ValueError('Concerted candidate has inconsistent atomic electron count')
            atom.SetNumRadicalElectrons(radical)
            atom.SetNoImplicit(True)
        result = rw.GetMol()
        with rdBase.BlockLogs():
            Chem.SanitizeMol(result)
        return result

    def raw(self, state):
        if state in self.cache:
            return self.cache[state]
        if any(value < 0 or value > 3 for value in state):
            return None
        # The caller checks full typed valence; no template may change a port.
        if any(state[k] != self.initial[k] and
               (self.elements[a] == '*' or self.elements[b] == '*')
               for k, (a, b) in enumerate(self.pairs)):
            return None
        try:
            mol = self.graph_mol(state)
            components = Chem.GetMolFrags(mol, asMols=False)
            if any(sum(mol.GetAtomWithIdx(i).GetNumRadicalElectrons() for i in part
                       if mol.GetAtomWithIdx(i).GetAtomicNum()) > 2 for part in components):
                return None
            neighbors = [[a.GetIdx() for a in atom.GetNeighbors()] for atom in mol.GetAtoms()]
            q = [a.GetFormalCharge() for a in mol.GetAtoms()]
            radicals = [a.GetNumRadicalElectrons() for a in mol.GetAtoms()]
            lone = []
            for atom in mol.GetAtoms():
                if not atom.GetAtomicNum():
                    lone.append(0)
                    continue
                i = atom.GetIdx()
                remaining = (VALENCE_ELECTRONS[atom.GetSymbol()] - q[i] - radicals[i]
                             - sum(state[self.ix(i, j)] for j in neighbors[i]))
                if remaining < 0 or remaining % 2:
                    return None
                lone.append(remaining//2)
            result = {'key': Chem.MolToSmiles(mol), 'r': radicals, 'q': q,
                      'lone': lone, 'neighbors': neighbors, 'components': components,
                      'open_pi': [], 'resonance_forms': (state,), 'resonance_truncated': False}
        except (ValueError, RuntimeError):
            result = None
        self.cache[state] = result
        return result

    info = raw


def _ester_eliminations(rule, state, info):
    nb = info['neighbors']
    for (a, b), order in zip(rule.pairs, state):
        if order != 2:
            continue
        for accept, center in ((a, b), (b, a)):
            if (rule.elements[accept] != 'O' or rule.elements[center] != 'C'
                    or not info['lone'][accept]):
                continue
            for x in nb[center]:
                if (x == accept or rule.elements[x] != 'O'
                        or state[rule.ix(center, x)] != 1 or not info['lone'][x]):
                    continue
                for ca in nb[x]:
                    if ca in (accept, center) or rule.elements[ca] != 'C' or state[rule.ix(x, ca)] != 1:
                        continue
                    for cb in nb[ca]:
                        if cb in (accept, center, x) or rule.elements[cb] != 'C' or state[rule.ix(ca, cb)] != 1:
                            continue
                        for h in nb[cb]:
                            sites = (accept, center, x, ca, cb, h)
                            if rule.elements[h] != 'H' or len(set(sites)) != 6:
                                continue
                            if any(info['r'][i] or info['q'][i] for i in sites) or state[rule.ix(accept, h)]:
                                continue
                            target = list(state)
                            for i, j, delta in ((accept, center, -1), (center, x, 1), (x, ca, -1),
                                                (ca, cb, 1), (cb, h, -1), (accept, h, 1)):
                                target[rule.ix(i, j)] += delta
                            target = tuple(target)
                            new = rule.info(target)
                            if new is None or any(new['r']):
                                continue
                            edits = [{'atoms': list(rule.pairs[k]), 'before': state[k], 'after': target[k]}
                                     for k in range(len(state)) if state[k] != target[k]]
                            yield target, new, {'family': 'closed-shell six-center elimination',
                                'physical_edits': edits, 'event_kind': 'chemical_reaction',
                                'event_operations': ['hydrogen_transfer', 'bond_cleavage', 'bond_order_change'],
                                'evidence': {'grade': 'model_quantum_chemistry_partial',
                                    'doi':['10.1016/j.cherd.2020.03.001'],
                                    'scope': 'Ethyl acetate six-centre pyrolysis model; substituted ester geometry and barrier remain separate.'}}


def _co_peroxy_addition(reactant_mols):
    """ROO radical addition to neutral CO; O-O cleavage is a later beta scission."""
    if len(reactant_mols) != 2:
        return []
    source = Chem.CombineMols(reactant_mols[0], reactant_mols[1])
    maps = [a.GetAtomMapNum() for a in source.GetAtoms()]
    specs = []
    parts = Chem.GetMolFrags(source, asMols=False)
    for part in parts:
        if len(part) != 2 or {source.GetAtomWithIdx(i).GetSymbol() for i in part} != {'C', 'O'}:
            continue
        c = next(i for i in part if source.GetAtomWithIdx(i).GetSymbol() == 'C')
        o = next(i for i in part if source.GetAtomWithIdx(i).GetSymbol() == 'O')
        bond = source.GetBondBetweenAtoms(c, o)
        if not bond or bond.GetBondTypeAsDouble() != 3:
            continue
        if source.GetAtomWithIdx(c).GetFormalCharge() != -1 or source.GetAtomWithIdx(o).GetFormalCharge() != 1:
            continue
        if any(source.GetAtomWithIdx(i).GetNumRadicalElectrons() for i in part):
            continue
        for terminal in source.GetAtoms():
            if terminal.GetSymbol() != 'O' or terminal.GetNumRadicalElectrons() != 1 or terminal.GetDegree() != 1:
                continue
            y = terminal.GetIdx()
            inner = terminal.GetNeighbors()[0]
            x = inner.GetIdx()
            if x in part or inner.GetSymbol() != 'O' or inner.GetFormalCharge() or inner.GetNumRadicalElectrons():
                continue
            if source.GetBondBetweenAtoms(x, y).GetBondTypeAsDouble() != 1:
                continue
            neighbors = [a for a in inner.GetNeighbors() if a.GetIdx() != y]
            if not neighbors or any(a.GetSymbol() not in ('H', 'C') for a in neighbors):
                continue
            specs.append({'family': 'peroxy radical addition to CO',
                'rule_id': 'radical.CO_peroxy_addition', 'rule_version': 2,
                'event_kind': 'chemical_reaction', 'photons': 0,
                'source_atom_maps': maps, 'physical_edits': [
                    {'atoms': [c, o], 'before': 3, 'after': 2},
                    {'atoms': [c, y], 'before': 0, 'after': 1}],
                'charge_edits': [{'atom': c, 'source_index': c, 'map': maps[c], 'before': -1, 'after': 0},
                                 {'atom': o, 'source_index': o, 'map': maps[o], 'before': 1, 'after': 0}],
                'radical_edits': [{'atom': y, 'source_index': y, 'map': maps[y], 'before': 1, 'after': 0},
                                  {'atom': c, 'source_index': c, 'map': maps[c], 'before': 0, 'after': 1}],
                'resonance_edits': [], 'electronic_representation_edits': [],
                'requires_ionic': False, 'charge_edit_semantics': 'neutral_CO_Lewis_reencoding',
                'event_operations': ['radical_addition', 'bond_formation', 'bond_order_change'],
                'elementary_status': 'radical addition; subsequent O-O beta scission is a separate event',
                'evidence': {'grade': 'model_quantum_chemistry',
                    'doi': ['10.1134/S0023158408010011', '10.1021/jp067597a'],
                    'scope': 'Peroxy radical addition to neutral CO forms RO-O-C(radical)=O; later fragmentation is enumerated by the common beta-scission rule.'}})
    return specs


def _pack_concerted(source, rule, candidates):
    result, seen = [], set()
    for state, new, edge in candidates:
        physical = edge.get('physical_edits', edge.get('edits', []))
        touched = {i for edit in physical for i in edit['atoms']}
        if any(not source.GetAtomWithIdx(i).GetAtomicNum() for i in touched):
            continue
        product = rule.graph_mol(state)
        radicals = [{'atom': i, 'source_index': i, 'map': rule.atom_maps[i],
                     'before': source.GetAtomWithIdx(i).GetNumRadicalElectrons(),
                     'after': product.GetAtomWithIdx(i).GetNumRadicalElectrons()}
                    for i in range(rule.n) if source.GetAtomWithIdx(i).GetAtomicNum()
                    and source.GetAtomWithIdx(i).GetNumRadicalElectrons() != product.GetAtomWithIdx(i).GetNumRadicalElectrons()]
        signature = (edge['family'], tuple((tuple(e['atoms']), e['before'], e['after']) for e in physical))
        if signature in seen:
            continue
        seen.add(signature)
        derived = 'concerted.' + edge['family'].replace(' ', '_')
        rule_id = edge.get('rule_id') or derived
        aliases = []
        for name in (*(edge.get('rule_aliases') or ()), derived):
            if name and name != rule_id and name not in aliases:
                aliases.append(name)
        packed = {**edge, 'rule_id': rule_id, 'rule_version': 1, 'event_kind': 'chemical_reaction', 'photons': 0,
            'source_atom_maps': rule.atom_maps,
            'initial_representation_edits': [],
            'physical_edits': physical, 'resonance_edits': rule.alignment,
            'electronic_representation_edits': [], 'charge_edits': [], 'radical_edits': radicals,
            'stereo_center_indices': [i for i in touched if source.GetAtomWithIdx(i).GetChiralTag() != Chem.ChiralType.CHI_UNSPECIFIED],
            'elementary_status': edge.get('elementary_status', 'local concerted candidate; surface and geometry pending')}
        if aliases:
            packed['rule_aliases'] = aliases
        else:
            packed.pop('rule_aliases', None)
        result.append(packed)
    return result


def _partner_context_specs(reactant_mols, *, gas_phase_pyrolysis=False):
    """A double hydrogen shift, or X–Y addition, with one partner molecule."""
    if len(reactant_mols) != 2:
        return []
    try:
        source = Chem.CombineMols(reactant_mols[0], reactant_mols[1])
        rule = _TypedRules(source)
        rule.gas_phase_pyrolysis = bool(gas_phase_pyrolysis)
        info = rule.info(rule.initial)
    except (ValueError, RuntimeError):
        return []
    if info is None:
        return []
    return _pack_concerted(source, rule, itertools.chain(
        hydrogen_exchange_candidates(rule, rule.initial, info),
        pi_xy_candidates(rule, rule.initial, info)))


def generate_context_specs(reactant_mols, *, policy='restricted_ions', gas_phase_pyrolysis=False):
    from .site_focus import generator_relevant
    if not generator_relevant('chemistry'):
        return []
    if len(reactant_mols) != 1:
        return (_co_peroxy_addition(reactant_mols)
                + _partner_context_specs(reactant_mols, gas_phase_pyrolysis=gas_phase_pyrolysis))
    source = Chem.Mol(reactant_mols[0])
    if any(a.GetFormalCharge() for a in source.GetAtoms() if a.GetAtomicNum()):
        return []
    rule = _TypedRules(source)
    rule.gas_phase_pyrolysis = bool(gas_phase_pyrolysis)
    info = rule.info(rule.initial)
    if info is None:
        return []
    candidates = itertools.chain(pi_xy_candidates(rule, rule.initial, info),
        nitrile_cyclization_candidates(rule, rule.initial, info),
        thermal_candidates(rule, rule.initial, info), quantum_candidates(rule, rule.initial, info),
        hydrogen_exchange_candidates(rule, rule.initial, info),
        _ester_eliminations(rule, rule.initial, info))
    return _pack_concerted(source, rule, candidates)
