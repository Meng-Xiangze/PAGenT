"""Local neutral pericyclic graph candidates, not a PVC-specific pathway.

Each yielded edge is one possible concerted elementary event. The source
literature covers model structures, not a demonstration that an arbitrary
polymer conformation has the same accessible transition state. Bond changes
are separated from any resonance redrawing, and no photon is added.
"""

SOURCES={
    'six_pi':{
        'doi':['10.1021/jp984710r','10.1021/acs.joc.3c02103'],
        'method':'CASSCF potential surfaces and stationary structures for hexatriene/cyclohexadiene electrocyclization.',
        'reference_scope':'Neutral hexatriene models with an explicit Z central double bond. Unspecified or E stereochemistry is not emitted.',
    },
    'h_shift':{
        'doi':['10.1021/jo025917q','10.1039/b605100f'],
        'method':'Computed cyclic-diene transition structures and MP2 IRC / spin-coupled analysis of (Z)-1,3-pentadiene.',
        'reference_scope':'Explicit Z dienes and ring-locked s-cis dienes in rings of at most seven atoms. Unspecified acyclic stereochemistry is not emitted.',
    },
    'dehydrogenation':{
        'doi':['10.1039/TF9676300985','10.1039/A907979C'],
        'method':'1967 thermal 1,4-cyclohexadiene unimolecular H2-loss kinetics; 2000 photoexperiment and computed ground-state pathways.',
        'reference_scope':'Six-membered 1,4-cyclohexadiene aromatization only; acyclic H2 loss is not authorized by this template.',
    },
    'tautomer':{
        'doi':['10.1021/ja00017a015','10.1135/cccc19821897'],
        'method':'Ab initio unimolecular 1,3-hydrogen shift connecting vinyl alcohol and acetaldehyde.',
        'reference_scope':'Closed-shell 1,3-H shift between an enol and a ketone or aldehyde; the same bond change is used for an enamine and an imine. A cyclohexadienone is not rearomatized by this step. No barrier is asserted.',
    },
}


def _heavy_neighbors(rule, state):
    neighbors = [[] for _ in rule.elements]
    for (left, right), order in zip(rule.pairs, state):
        if order:
            neighbors[left].append(right)
            neighbors[right].append(left)
    return neighbors


def _six_carbon_rings(rule, state):
    """Simple 6-carbon rings in cyclic order, each ring once."""
    neighbors = _heavy_neighbors(rule, state)
    found, seen = [], set()

    def walk(start, path):
        if len(path) == 6:
            if start in neighbors[path[-1]]:
                key = tuple(sorted(path))
                if key not in seen:
                    seen.add(key)
                    found.append(list(path))
            return
        for nxt in neighbors[path[-1]]:
            if rule.elements[nxt] != 'C' or nxt in path or nxt < start:
                continue
            walk(start, path + [nxt])

    for start, element in enumerate(rule.elements):
        if element == 'C':
            walk(start, [start])
    return found


def _dienone_carbonyl(rule, state, ring):
    """Exocyclic C=O of a cyclohexadienone, or None.

    The ring has exactly two endocyclic double bonds and exactly one
    degree-1 exocyclic carbonyl oxygen.
    """
    ringset = set(ring)
    doubles = 0
    for index, atom in enumerate(ring):
        other = ring[(index + 1) % 6]
        if state[rule.ix(atom, other)] == 2:
            doubles += 1
    if doubles != 2:
        return None
    neighbors = _heavy_neighbors(rule, state)
    carbonyls = []
    for atom in ring:
        for other in neighbors[atom]:
            if other in ringset or rule.elements[other] != 'O':
                continue
            if state[rule.ix(atom, other)] == 2 and len(neighbors[other]) == 1:
                carbonyls.append((atom, other))
    if len(carbonyls) != 1:
        return None
    return carbonyls[0]


def exocyclic_carbonyl_gains_ring_hydrogen(rule, before, after):
    """True when one step moves a ring hydrogen onto a dienone carbonyl.

    That is the forbidden unimolecular rearomatization, and the same
    hydrogen move onto the ring carbonyl that leaves a cumulene enol.
    Two proton transfers do not match: the oxygen step does not remove a
    ring hydrogen, and the carbon step does not add a hydrogen to oxygen.
    """
    if any(order < 0 or order > 3 for order in after):
        return False
    before_neighbors = _heavy_neighbors(rule, before)
    for ring in _six_carbon_rings(rule, before):
        hit = _dienone_carbonyl(rule, before, ring)
        if hit is None:
            continue
        _carbon, oxygen = hit
        gained = any(rule.elements[hydrogen] == 'H'
                     and rule.ix(oxygen, hydrogen) < len(before)
                     and before[rule.ix(oxygen, hydrogen)] == 0
                     and after[rule.ix(oxygen, hydrogen)] == 1
                     for hydrogen in range(len(rule.elements)))
        if not gained:
            continue
        for atom in ring:
            for hydrogen in before_neighbors[atom]:
                if (rule.elements[hydrogen] == 'H'
                        and before[rule.ix(atom, hydrogen)] == 1
                        and after[rule.ix(atom, hydrogen)] == 0):
                    return True
    return False


def photo_fries_coupling(rule, state, info, left, right):
    """Acyl radical plus an ortho or para carbon of a phenoxy resonance form."""
    radicals = info['r']

    def acyl(atom):
        if rule.elements[atom] != 'C' or radicals[atom] != 1:
            return False
        neighbors = info['neighbors'][atom]
        oxygens = [other for other in neighbors
                   if rule.elements[other] == 'O' and state[rule.ix(atom, other)] == 2
                   and len(info['neighbors'][other]) == 1]
        if len(oxygens) != 1:
            return False
        return all(state[rule.ix(atom, other)] == 1 for other in neighbors if other != oxygens[0])

    def ring_site(atom):
        if rule.elements[atom] != 'C' or radicals[atom] != 1:
            return False
        if not any(rule.elements[other] == 'H' for other in info['neighbors'][atom]):
            return False
        for ring in _six_carbon_rings(rule, state):
            if atom not in ring:
                continue
            hit = _dienone_carbonyl(rule, state, ring)
            if hit is None:
                continue
            carbonyl_carbon, oxygen = hit
            if radicals[oxygen]:
                continue
            here = ring.index(atom)
            there = ring.index(carbonyl_carbon)
            distance = min((here - there) % 6, (there - here) % 6)
            if distance in (1, 3):
                return True
        return False

    return (acyl(left) and ring_site(right)) or (acyl(right) and ring_site(left))


def _edit_lookup(edits):
    found = {}
    for edit in edits or ():
        atoms = edit.get('atoms')
        if not atoms or len(atoms) != 2:
            continue
        found[tuple(sorted(atoms))] = (edit.get('before'), edit.get('after'))
    return found


def _dienone_sites(mol):
    """(ring atoms, carbonyl oxygen) for each cyclohexadienone drawing."""
    from rdkit import Chem
    info = mol.GetRingInfo()
    try:
        rings = list(info.AtomRings())
    except (ValueError, RuntimeError, AttributeError):
        rings = []
    if not rings:
        try:
            rings = [list(ring) for ring in Chem.GetSymmSSSR(mol)]
        except (ValueError, RuntimeError):
            rings = []
    sites = []
    for ring in rings:
        if len(ring) != 6 or any(mol.GetAtomWithIdx(atom).GetSymbol() != 'C' for atom in ring):
            continue
        doubles = 0
        for index, atom in enumerate(ring):
            bond = mol.GetBondBetweenAtoms(atom, ring[(index + 1) % 6])
            if bond is not None and bond.GetBondTypeAsDouble() == 2:
                doubles += 1
        if doubles != 2:
            continue
        ringset = set(ring)
        carbonyls = []
        for atom in ring:
            for neighbor in mol.GetAtomWithIdx(atom).GetNeighbors():
                if neighbor.GetIdx() in ringset or neighbor.GetSymbol() != 'O':
                    continue
                bond = mol.GetBondBetweenAtoms(atom, neighbor.GetIdx())
                if (bond is not None and bond.GetBondTypeAsDouble() == 2
                        and neighbor.GetDegree() == 1 and not neighbor.GetNumRadicalElectrons()):
                    carbonyls.append(neighbor.GetIdx())
        if len(carbonyls) == 1:
            sites.append((ringset, carbonyls[0]))
    return sites


def phenoxy_hydrogen_acceptors(mol):
    """(acceptor, ring carbon) pairs that would move a phenoxy ring hydrogen.

    The acceptor may be the phenolic oxygen or a carbon of the same ring, in
    any resonance drawing. A hydrogen on a side chain is not included.
    """
    blocked = set()
    drawn = _cached_drawings(mol, 16)
    for form in drawn['forms']:
        for ring, oxygen in _dienone_sites(form):
            for donor in ring:
                blocked.add((oxygen, donor))
                for site in ring:
                    blocked.add((site, donor))
    return blocked


def _drawing_fingerprint(mol):
    """Identity of one molecule for a repeated resonance lookup.

    Event enumeration asks the same reactant drawing once per candidate.
    """
    return (mol.GetNumAtoms(),
            tuple((bond.GetBeginAtomIdx(), bond.GetEndAtomIdx(), bond.GetBondTypeAsDouble())
                  for bond in mol.GetBonds()),
            tuple((atom.GetFormalCharge(), atom.GetNumRadicalElectrons(), atom.GetSymbol())
                  for atom in mol.GetAtoms()))


_DRAWING_CACHE = {}


def _cached_drawings(mol, max_forms):
    from .resonance import enumerate_resonance
    key = (_drawing_fingerprint(mol), max_forms)
    cached = _DRAWING_CACHE.get(key)
    if cached is None:
        cached = enumerate_resonance(mol, max_forms=max_forms, charge_separation=False)
        if len(_DRAWING_CACHE) > 32:
            _DRAWING_CACHE.clear()
        _DRAWING_CACHE[key] = cached
    return cached


def moves_dienone_ring_hydrogen_to_carbonyl(mol, edits):
    """True when one event moves a dienone ring H onto that ring's carbonyl O.

    The dienone is recognized in every resonance drawing. Two proton transfers
    do not match: one step does not both remove the ring H and add it to oxygen.
    """
    changes = _edit_lookup(edits)
    if not changes:
        return False
    drawn = _cached_drawings(mol, 24)
    for form in drawn['forms']:
        for ring, oxygen in _dienone_sites(form):
            gained = False
            lost = False
            for atom in form.GetAtoms():
                if atom.GetSymbol() != 'H':
                    continue
                change = changes.get(tuple(sorted((oxygen, atom.GetIdx()))))
                if change == (0, 1):
                    gained = True
            if not gained:
                continue
            for carbon in ring:
                for neighbor in form.GetAtomWithIdx(carbon).GetNeighbors():
                    if neighbor.GetSymbol() != 'H':
                        continue
                    if changes.get(tuple(sorted((carbon, neighbor.GetIdx())))) == (1, 0):
                        lost = True
            if lost:
                return True
    return False


def acyl_dienone_coupling(mol, left, right):
    """Acyl carbon radical plus an ortho or para C–H of a cyclohexadienone."""
    from rdkit import Chem
    def radical(atom):
        return mol.GetAtomWithIdx(atom).GetNumRadicalElectrons() == 1

    def order(a, b):
        bond = mol.GetBondBetweenAtoms(a, b)
        return int(bond.GetBondTypeAsDouble()) if bond else 0

    def acyl(atom):
        center = mol.GetAtomWithIdx(atom)
        if center.GetSymbol() != 'C' or not radical(atom):
            return False
        neighbors = [other.GetIdx() for other in center.GetNeighbors()]
        oxygens = [other for other in neighbors
                   if mol.GetAtomWithIdx(other).GetSymbol() == 'O' and order(atom, other) == 2
                   and mol.GetAtomWithIdx(other).GetDegree() == 1]
        if len(oxygens) != 1:
            return False
        return all(order(atom, other) == 1 for other in neighbors if other != oxygens[0])

    def ring_site(atom):
        center = mol.GetAtomWithIdx(atom)
        if center.GetSymbol() != 'C' or not radical(atom):
            return False
        if not any(other.GetSymbol() == 'H' for other in center.GetNeighbors()):
            return False
        for ring, oxygen in _dienone_sites(mol):
            if atom not in ring or radical(oxygen):
                continue
            cycles = []
            try:
                cycles = [list(cycle) for cycle in mol.GetRingInfo().AtomRings()]
            except (ValueError, RuntimeError, AttributeError):
                cycles = []
            if not cycles:
                try:
                    cycles = [list(cycle) for cycle in Chem.GetSymmSSSR(mol)]
                except (ValueError, RuntimeError):
                    cycles = []
            for cycle in cycles:
                if set(cycle) != ring or len(cycle) != 6:
                    continue
                carbonyl = next(site for site in cycle
                                if mol.GetBondBetweenAtoms(site, oxygen) is not None)
                here, there = cycle.index(atom), cycle.index(carbonyl)
                distance = min((here - there) % 6, (there - here) % 6)
                if distance in (1, 3):
                    return True
        return False

    return (acyl(left) and ring_site(right)) or (acyl(right) and ring_site(left))


def phenoxy_ring_hydrogen_transfer(rule, state, info, radical, donor):
    """Intramolecular H move inside a phenoxy ring or its dienone resonance form."""
    if rule.elements[donor] != 'C':
        return False
    if not any(radical in component and donor in component for component in info['components']):
        return False
    for ring in _six_carbon_rings(rule, state):
        if donor not in ring:
            continue
        ringset = set(ring)
        for atom in ring:
            for oxygen in info['neighbors'][atom]:
                if oxygen in ringset or rule.elements[oxygen] != 'O' or len(info['neighbors'][oxygen]) != 1:
                    continue
                order = state[rule.ix(atom, oxygen)]
                phenoxy = ((order == 1 and info['r'][oxygen] == 1)
                           or (order == 2 and not info['r'][oxygen]
                               and any(info['r'][site] for site in ring)))
                if phenoxy and (radical == oxygen or radical in ringset):
                    return True
    return False


def _chain_configuration(rule, left, a, b, right):
    """Return 'Z' or 'E' for an explicit double-bond configuration, else None."""
    from rdkit import Chem
    source = getattr(rule, 'source', None)
    if source is None:
        source = getattr(rule, 'source_mol', None)
    if source is None:
        return None
    bond = source.GetBondBetweenAtoms(a, b)
    if bond is None or bond.GetStereo() not in (Chem.BondStereo.STEREOE, Chem.BondStereo.STEREOZ,
                                                 Chem.BondStereo.STEREOCIS, Chem.BondStereo.STEREOTRANS):
        return None
    refs = list(bond.GetStereoAtoms())
    if len(refs) != 2:
        return None
    if bond.GetBeginAtomIdx() != a:
        refs.reverse()
    trans = bond.GetStereo() in (Chem.BondStereo.STEREOE, Chem.BondStereo.STEREOTRANS)
    is_trans = trans ^ (left != refs[0]) ^ (right != refs[1])
    return 'E' if is_trans else 'Z'


def _ring_locked_scis(rule, form, info, a, b, c, d):
    """True when a-b-c-d is a consecutive arc of a ring of at most seven atoms.

    Indices are the rule's atom indices. The return arc from d to a may add
    at most four bonds, so the ring holds four to seven atoms.
    """
    from collections import deque
    neighbors = info['neighbors']
    seen_limit = {b, c}
    queue = deque([(d, 0)])
    seen = {d}
    while queue:
        atom, distance = queue.popleft()
        if distance and atom == a and distance <= 4:
            return True
        if distance == 4:
            continue
        for nxt in neighbors[atom]:
            if nxt in seen_limit or not form[rule.ix(atom, nxt)]:
                continue
            if nxt != a and nxt in seen:
                continue
            seen.add(nxt)
            queue.append((nxt, distance + 1))
    return False


def _paths(rule,form,info,length,orders):
    """Enumerate distinct atom-index carbon paths with specified bond orders."""
    nb=info['neighbors']
    def descend(path):
        if len(path)==length:
            yield tuple(path);return
        for nxt in nb[path[-1]]:
            if (nxt in path or rule.elements[nxt]!='C' or info['r'][nxt] or info['q'][nxt]
                or form[rule.ix(path[-1],nxt)]!=orders[len(path)-1]):continue
            yield from descend(path+[nxt])
    for atom,element in enumerate(rule.elements):
        if element=='C' and not info['r'][atom] and not info['q'][atom]:
            yield from descend([atom])


def _induced_six(rule,form,atoms,ring=False):
    """The listed six-atom path must not hide a smaller-ring chord."""
    for i in range(6):
        for j in range(i+2,6):
            if i==0 and j==5:
                if bool(form[rule.ix(atoms[i],atoms[j])])!=ring:return False
            elif form[rule.ix(atoms[i],atoms[j])]:return False
    return True


def _event(rule,initial,form,info,changes,family,source,**details):
    from .resonance import misses_event_focus
    if misses_event_focus(rule, (atom for left, right, _delta in changes for atom in (left, right))):
        return None
    from .site_focus import admit_indexed
    atoms = [atom for left, right, _delta in changes for atom in (left, right)]
    if not admit_indexed(rule, atoms, info.get('neighbors'), names=(family, details.get('rule_id'))):
        return None
    product=list(form)
    for a,b,delta in changes:product[rule.ix(a,b)]+=delta
    if any(order<0 or order>3 for order in product):return None
    product=tuple(product);new=rule.info(product)
    if new is None or new['key']==info['key']:return None
    physical=[{'atoms':list(pair),'before':form[k],'after':product[k]}
              for k,pair in enumerate(rule.pairs) if form[k]!=product[k]]
    resonance=[{'atoms':list(pair),'before':initial[k],'after':form[k]}
               for k,pair in enumerate(rule.pairs) if initial[k]!=form[k]]
    net=[{'atoms':list(pair),'before':initial[k],'after':product[k]}
         for k,pair in enumerate(rule.pairs) if initial[k]!=product[k]]
    operations=[]
    if any(e['before'] and not e['after'] for e in physical):operations.append('bond_cleavage')
    if any(not e['before'] and e['after'] for e in physical):operations.append('bond_formation')
    if any(e['before'] and e['after'] for e in physical):operations.append('bond_order_change')
    removed_h={a for e in physical if e['before'] and not e['after'] for a in e['atoms'] if rule.elements[a]=='H'}
    added_h={a for e in physical if not e['before'] and e['after'] for a in e['atoms'] if rule.elements[a]=='H'}
    if removed_h & added_h:operations.append('hydrogen_transfer')
    edge={'family':family,'channel':'elementary_candidate','event_kind':'chemical',
          'event_operations':operations,'photons':0,'spin_validated':False,
          'geometry_unverified':True,'substrate_validation':'pending',
          'elementary_status':'model-compound support; local polymer transition state pending',
          'evidence':SOURCES[source], 'physical_edits':physical,'resonance_edits':resonance,
          'reactant_resonance_graph':rule.raw(form)['key'],
          'reactant_resonance_expanded':form!=initial,'edits':net,**details}
    return product,new,edge


def generate(rule,state,info):
    """Enumerate thermal 6π, [1,5]-H, 1,3-H tautomer, and 1,4 H2-elimination candidates."""
    from .resonance import alternate_drawing_focus
    from search_observer import enumeration_expired
    if enumeration_expired():
        return
    foci=alternate_drawing_focus(rule,state,info['resonance_forms'])
    seen=set()
    for form in info['resonance_forms']:
        if enumeration_expired():
            break
        rule.event_focus=foci.get(form)
        try:
            yield from _thermal_form(rule,state,info,form,seen)
        finally:
            rule.event_focus=None


def _thermal_form(rule,state,info,form,seen):
        current=rule.raw(form)
        if current is None:
            return
        nb=current['neighbors']
        # Aromatic Kekule redrawing is never an unaromatized triene event.
        molecule=rule.graph_mol(form,current)
        aromatic={a.GetIdx() for a in molecule.GetAtoms() if a.GetIsAromatic()}

        def emit(changes,family,source,**details):
            result=_event(rule,state,form,info,changes,family,source,**details)
            if result is None:return None
            _,product,edge=result
            signature=(family,product['key'],tuple((tuple(e['atoms']),e['before'],e['after'])
                                                   for e in edge['physical_edits']))
            if signature in seen:return None
            seen.add(signature);return result

        # One thermal 6π electrocyclic step, in either direction. Closure needs
        # an explicit Z central double bond and no existing ring chord. Opening
        # needs the closing sigma bond of that six-membered ring. Neither
        # direction invents a free fragment or drops its own gate.
        for atoms in _paths(rule,form,current,6,(2,1,2,1,2)):
            a,b,c,d,e,f=atoms
            if _chain_configuration(rule, b, c, d, e) != 'Z':
                continue
            if any(i in aromatic for i in atoms) or not _induced_six(rule,form,atoms):continue
            changes=[(a,b,-1),(b,c,1),(c,d,-1),(d,e,1),(e,f,-1),(a,f,1)]
            item=emit(changes,'thermal 6pi electrocyclic','six_pi',
                      reactive_atom_indices=list(atoms),thermal_stereochemistry='disrotatory model; geometry and E/Z eligibility pending',
                      new_ring_size=6)
            if item:yield item

        for atoms in _paths(rule,form,current,6,(1,2,1,2,1)):
            a,b,c,d,e,f=atoms
            if any(i in aromatic for i in atoms) or form[rule.ix(a,f)]!=1 or not _induced_six(rule,form,atoms,True):continue
            changes=[(a,b,1),(b,c,-1),(c,d,1),(d,e,-1),(e,f,1),(a,f,-1)]
            item=emit(changes,'thermal 6pi electrocyclic','six_pi',
                      reactive_atom_indices=list(atoms),thermal_stereochemistry='disrotatory model; geometry pending',
                      source_ring_size=6)
            if item:yield item

        # Closed-shell 1,5-H sigmatropic shift over a diene, keeping all
        # actual chain/frozen attachments and one transfer event.
        for atoms in _paths(rule,form,current,5,(2,1,2,1)):
            a,b,c,d,e=atoms
            config = _chain_configuration(rule, b, c, d, e)
            if config == 'E' or (config != 'Z' and not _ring_locked_scis(rule, form, current, a, b, c, d)):
                continue
            if any(i in aromatic for i in atoms):continue
            # Tested family uses an sp3 hydrogen donor. Exocyclic cumulene
            # formation from a vinylic donor is outside this evidence scope.
            if any(form[rule.ix(e,x)]!=1 for x in nb[e]):continue
            for h in nb[e]:
                if rule.elements[h]!='H' or form[rule.ix(e,h)]!=1 or form[rule.ix(a,h)]:continue
                changes=[(a,b,-1),(b,c,1),(c,d,-1),(d,e,1),(e,h,-1),(a,h,1)]
                item=emit(changes,'thermal 1,5 hydrogen sigmatropic shift','h_shift',
                          reactive_atom_indices=list(atoms),transferred_hydrogen=h,
                          thermal_stereochemistry='suprafacial model; geometry pending')
                if item:yield item

        # Closed-shell 1,3-H tautomerization. H moves between O or N and the
        # carbon beta to it, and the pi bond swaps between C=C and C=X.
        # One elementary step; radicals and charges are not created.
        def site_ok(index, element):
            return (rule.elements[index] == element and index not in aromatic
                    and not current['r'][index] and not current['q'][index])

        for x, element in enumerate(rule.elements):
            if element not in ('O', 'N') or not site_ok(x, element):
                continue
            for b in nb[x]:
                if not site_ok(b, 'C'):
                    continue
                xb = form[rule.ix(x, b)]
                # Ketone, aldehyde, imine, or their enol/enamine. An extra
                # heteroatom on this carbon is an ester, acid, or amide.
                if any(rule.elements[n] not in ('C', 'H') for n in nb[b] if n != x):
                    continue
                if xb == 1:
                    for h in nb[x]:
                        if (rule.elements[h] != 'H' or form[rule.ix(x, h)] != 1
                                or current['r'][h] or current['q'][h]):
                            continue
                        for a in nb[b]:
                            if (a == x or not site_ok(a, 'C') or form[rule.ix(b, a)] != 2
                                    or form[rule.ix(a, h)]):
                                continue
                            changes = [(x, h, -1), (a, h, 1), (b, a, -1), (x, b, 1)]
                            projected = list(form)
                            for atom_i, atom_j, delta in changes:
                                projected[rule.ix(atom_i, atom_j)] += delta
                            if exocyclic_carbonyl_gains_ring_hydrogen(rule, form, tuple(projected)):
                                continue
                            item = emit(changes, '1,3-hydrogen tautomerization', 'tautomer',
                                        reactive_atom_indices=[x, b, a, h], transferred_hydrogen=h)
                            if item:
                                yield item
                elif xb == 2:
                    for a in nb[b]:
                        if a == x or not site_ok(a, 'C') or form[rule.ix(b, a)] != 1:
                            continue
                        for h in nb[a]:
                            if (rule.elements[h] != 'H' or form[rule.ix(a, h)] != 1
                                    or current['r'][h] or current['q'][h] or form[rule.ix(x, h)]):
                                continue
                            changes = [(a, h, -1), (x, h, 1), (b, a, 1), (x, b, -1)]
                            projected = list(form)
                            for atom_i, atom_j, delta in changes:
                                projected[rule.ix(atom_i, atom_j)] += delta
                            if exocyclic_carbonyl_gains_ring_hydrogen(rule, form, tuple(projected)):
                                continue
                            item = emit(changes, '1,3-hydrogen tautomerization', 'tautomer',
                                        reactive_atom_indices=[x, b, a, h], transferred_hydrogen=h)
                            if item:
                                yield item

        # 1,4-Cyclohexadiene H2 loss is the intramolecular double hydrogen
        # shift on that ring. hydrogen_exchange emits it once and keeps this
        # family's legacy identifier as an alias. It is not yielded again here.
