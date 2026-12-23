"""One-electron boundary for ionizing radiation. No particle tracks or dose model."""
from .photophysics import Invalid, _order, _site, host
from .material_pool import _is_neutral_o2

IONIZE = 'radiation.ionize'
CAPTURE = 'radiation.capture'
EVENTS = (IONIZE, CAPTURE)


def inventory(log):
    """Free electrons are exchangeable. Pair a capture with the oldest retained emission."""
    free, incoming = [], 0
    for op in log:
        event = op.get('electron')
        if event:
            if event['delta'] == 1:
                free.append(op['step'])
            elif event['source'] == 'beam':
                incoming += 1
            else:
                free.remove(event['source'])
    return dict(free=free, incoming=incoming)


def exchange(index, rule, roles, source, log):
    """One site changes occupancy. Two sites lose one bond order with charge on a."""
    if set(roles) not in ({'a'}, {'a', 'b'}):
        raise Invalid('electron_site', 'Use one site a or two bonded sites a,b.')
    a = roles['a']
    mol, x = _site(index, a)
    delta = 1 if rule == IONIZE else -1
    entry = dict(delta=delta)
    if delta < 0:
        free = inventory(log)['free']
        if not free and source != 'electron_beam':
            raise Invalid('electron_unavailable', 'No emitted electron remains and no incident electron beam was specified.')
        entry['source'] = free[0] if free else 'beam'
    charge = x['formal_charge'] + delta
    rad = x['unpaired_electrons']
    if 'b' not in roles:
        if isinstance(a, str):
            raise Invalid('electron_site', 'A hydrogen still bonded to its host requires both bond sites.')
        if _is_neutral_o2(mol):
            raise Invalid('electron_site', 'Address the O2 bond with both oxygen sites.')
        return entry, [], [dict(atom=a, formal_charge=charge, unpaired_electrons=rad-1 if rad else 1)], []
    b = roles['b']
    other, y = _site(index, b)
    order = _order(mol, a, b) if a != b and mol is other else 0
    if not order or rad or y['unpaired_electrons']:
        raise Invalid('electron_bond', 'Use an existing bond between paired sites.')
    # Reducing a single bond gives separated fragments. No stable sigma radical ion is implied.
    edits = {a: dict(formal_charge=charge), b: dict(unpaired_electrons=1)}
    if isinstance(a, str) or isinstance(b, str):
        # A counted H becomes a numbered product only when it leaves its host.
        ref = a if isinstance(a, str) else b
        n = host(ref)
        atom = dict(atom=n, hydrogen=index[n][1]['hydrogen'] - 1, **edits[n])
        hydrogen = dict(element='H', origin=dict(hydrogen_on=n), free=True, **edits[ref])
        return entry, [], [atom], [hydrogen]
    return entry, [dict(atoms=[a,b], order=order-1)], [dict(atom=n, **v) for n,v in edits.items()], []
