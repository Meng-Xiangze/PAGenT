"""Vertical excitation and fate of one addressed electronic state.

Electronic events preserve the sigma graph. A pi excitation uses a localized
open Lewis representation so that subsequent chemistry can use the ordinary
primitives. That representation does not assign spin, a lifetime or a TS.
"""
from .chemical_state import VALENCE_ELECTRONS
from .material_pool import _is_neutral_o2

ABSORB = 'photo.absorb'
ISC = 'photo.isc'
RELAX = 'photo.relax'
EXCITE = 'radiation.excite'
OPEN = (ABSORB, EXCITE)
EVENTS = (*OPEN, ISC, RELAX)
LABELS = {'n_pi': 'n→π*', 'pi_pi': 'π→π*', 'n_sigma': 'n→σ*', 'sigma_sigma': 'σ→σ*',
          'ct': 'CT'}


class Invalid(ValueError):
    def __init__(self, code, message, field='atom_roles'):
        super().__init__(message)
        self.code, self.field = code, field


def _site(index, ref):
    if type(ref) is int and ref in index:
        return index[ref]
    if isinstance(ref, str) and ref.startswith('H@') and ref[2:].isdigit():
        host = int(ref[2:])
        if host in index:
            mol, atom = index[host]
            if atom['hydrogen']:
                return mol, dict(number=ref, element='H', unpaired_electrons=0, hydrogen=0, formal_charge=0)
    raise Invalid('optical_site', 'An orbital site must be a pool atom or a hydrogen on its named host.')


def host(ref):
    return ref if type(ref) is int else int(ref[2:])


def _order(mol, a, b):
    if any(isinstance(n, str) for n in (a, b)):
        return int(host(a) == host(b) and type(a) != type(b))
    return next((bond['order'] for bond in mol['bonds'] if set(bond['atoms']) == {a, b}), 0)


def _lone(mol, atom):
    n = atom['number']
    used = (atom['hydrogen'] + atom['formal_charge'] + atom['unpaired_electrons']
            + sum(b['order'] for b in mol['bonds'] if n in b['atoms'])
            + sum(p['atom'] == n for p in mol['open_sites']))
    return VALENCE_ELECTRONS.get(atom['element'], 0) - used >= 2


def _absorb(index, sites, mode, step, vuv):
    if not isinstance(mode, str) or mode not in LABELS:
        raise Invalid('optical_transition', 'Absorption needs a specified orbital transition.', 'transition')
    a, b = sites
    mol, x = _site(index, a)
    other, y = _site(index, b)
    if a == b:
        raise Invalid('optical_site', 'The two optical sites must be distinct.')
    if mode == 'ct':
        # The vertical CT state is a complex, not a pair of separated ions.
        if any(atom['element'] == 'H' for atom in (x, y)):
            raise Invalid('ct_sites', 'CT needs a donor and an acceptor heavy-atom site.')
        if not (_lone(mol, x) or x['unpaired_electrons'] or
                any(a in edge['atoms'] and edge['order'] > 1 for edge in mol['bonds'])):
            raise Invalid('ct_donor', 'The declared donor has no lone, unpaired or pi electron in this model.')
    else:
        order = _order(mol, a, b) if mol is other else 0
        if _is_neutral_o2(mol) or _is_neutral_o2(other):
            raise Invalid('oxygen_term', 'Local excitation cannot overwrite a molecular oxygen term.')
        if (mode.endswith('_pi') and order < 2) or (mode.endswith('_sigma') and order != 1):
            raise Invalid('orbital_bond', 'The requested transition needs an existing multiple (π) or single (σ) bond, respectively.')
        if x['unpaired_electrons'] or y['unpaired_electrons']:
            raise Invalid('open_shell_site', 'Local absorption here requires a paired site.')
        if mode.startswith('n_') and not (_lone(mol, x) or _lone(mol, y)):
            raise Invalid('no_lone_pair', 'Neither endpoint has the nonbonding pair required for n excitation.')
        if mode == 'sigma_sigma' and {x['element'], y['element']} <= {'C', 'H'} and not vuv:
            raise Invalid('shortwave_required', 'Direct hydrocarbon σ→σ* excitation requires explicit vacuum-UV exposure in this model.', 'transition')
    open_shell = any(t['unpaired_electrons'] for m in (mol, other) for t in m['atoms'])
    spin = 'unassigned' if open_shell or any(_is_neutral_o2(m) for m in (mol, other)) else 'singlet'
    return dict(sites=sites, transition=mode, spin=spin, origin=step)


def event(index, rule, roles, mode, active, step, vuv=False):
    """Return state history and the optional reversible Lewis projection."""
    if set(roles) != {'a', 'b'}:
        raise Invalid('optical_site', 'Electronic events specify exactly two sites a and b.')
    sites = [roles['a'], roles['b']]
    if rule in OPEN:
        if active:
            raise Invalid('excitation_active', 'An electronic excitation is already active.', 'rule_id')
        after = _absorb(index, sites, mode, step, vuv or rule == EXCITE)
    else:
        if not active or sites != active['sites']:
            raise Invalid('optical_site', 'The event must address the active sites in their original order.')
        if rule == ISC:
            if active['spin'] == 'unassigned':
                raise Invalid('spin_unassigned', 'No S/T crossing can be assigned for this open-shell complex.')
            after = dict(active, spin='triplet' if active['spin'] == 'singlet' else 'singlet')
        else:
            after = None
    state = active or after
    record = dict(event=rule, before=active, after=after)
    if not state['transition'].endswith('_pi') or rule == ISC:
        return record, [], []
    order = _order(index[sites[0]][0], *sites)
    opening = rule in OPEN
    if not opening and any(index[n][1]['unpaired_electrons'] != 1 for n in sites):
        raise Invalid('optical_site', 'The open Lewis pair is no longer present.')
    bonds = [dict(atoms=sites, order=order + (-1 if opening else 1))]
    atoms = [dict(atom=n, unpaired_electrons=int(opening)) for n in sites]
    return record, bonds, atoms


def primary(active, index, rule, roles, direction, edits):
    """Link the first chemical event to the selected orbitals, before resonance edits."""
    sites = active['sites']
    mode = active['transition']
    pair = set(sites)
    if mode == 'ct':
        # The optical complex carries no free charges until the SET is drawn.
        linked = (rule == 'primitive.single_electron_transfer' and
                  [roles['donor'], roles['acceptor']] == sites and direction == 'forward')
    elif mode.endswith('_sigma'):
        linked = any(set(b['atoms']) == pair and not b['order'] for b in edits['bond_changes'])
        if any(isinstance(n, str) for n in sites):
            linked = pair <= set(roles.values()) and any(
                a.get('hydrogen', index[a['atom']][1]['hydrogen']) < index[a['atom']][1]['hydrogen']
                for a in edits['atom_changes'] if a['atom'] in pair)
    else:
        # A site merely adjacent to a cleavage is insufficient. At least one
        # open electron must participate. Re-pairing alone is relaxation.
        paired = {p['atom'] for p in edits['atom_changes'] if p.get('unpaired_electrons') == 0}
        linked = bool(pair & paired)
        if rule == 'primitive.homolysis_recombination' and pair == set(roles.values()):
            linked = False
        if rule == 'primitive.energy_transfer':
            linked = linked and pair == {roles['d1'], roles['d2']}
    if not linked:
        raise Invalid('excitation_not_used', 'The primary reaction does not use the active electronic state.')
    after = None
    if rule == 'primitive.energy_transfer':
        acceptor = [roles['a1'], roles['a2']]
        molecule = index[acceptor[0]][0]
        if _is_neutral_o2(molecule):
            if molecule.get('electronic_state') in ('triplet', 'X3Sigma_g-') and active['spin'] != 'triplet':
                raise Invalid('spin_mismatch', 'This sensitization channel pairs a triplet donor with triplet oxygen.')
        elif all(index[n][1]['unpaired_electrons'] == 0 for n in acceptor):
            after = dict(active, sites=acceptor, transition='pi_pi')
    return dict(event='reaction', before=active, after=after)
