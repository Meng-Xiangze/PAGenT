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
        'reference_scope':'Closed-shell 1,3-H shift between an enol and a ketone or aldehyde; the same bond change is used for an enamine and an imine. No barrier is asserted.',
    },
}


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
    seen=set()
    for form in info['resonance_forms']:
        current=rule.raw(form)
        if current is None:continue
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
                            item = emit(changes, '1,3-hydrogen tautomerization', 'tautomer',
                                        reactive_atom_indices=[x, b, a, h], transferred_hydrogen=h)
                            if item:
                                yield item

        # 1,4-H2 elimination: H-a-b=c-d-H -> H2 + a=b-c=d.
        # A 1,3-cyclohexadiene does NOT meet this positional template.
        for atoms in _paths(rule,form,current,4,(1,2,1)):
            a,b,c,d=atoms
            if any(i in aromatic for i in atoms):continue
            if any(form[rule.ix(x,y)]!=1 for x in (a,d) for y in nb[x]):continue
            # Require the other side of the actual six-membered diene ring.
            # H-a-b=c-d-H alone does not establish an accessible H2-loss TS.
            rings=[]
            for e in nb[d]:
                if rule.elements[e]!='C' or e in atoms or form[rule.ix(d,e)]!=1:continue
                for f in nb[e]:
                    ring=(a,b,c,d,e,f)
                    if (rule.elements[f]!='C' or len(set(ring))!=6 or
                        form[rule.ix(e,f)]!=2 or form[rule.ix(f,a)]!=1):continue
                    if any(current['r'][x] or current['q'][x] for x in ring):continue
                    if _induced_six(rule,form,ring,True):rings.append(ring)
            if not rings:continue
            ring=rings[0]
            parent=all(rule.elements[y]=='H' or y in ring for x in ring for y in nb[x])
            for h in nb[a]:
                if rule.elements[h]!='H' or form[rule.ix(a,h)]!=1:continue
                for j in nb[d]:
                    if j==h or rule.elements[j]!='H' or form[rule.ix(d,j)]!=1 or form[rule.ix(h,j)]:continue
                    changes=[(a,h,-1),(d,j,-1),(h,j,1),(a,b,1),(b,c,-1),(c,d,1)]
                    item=emit(changes,'thermal 1,4 molecular H2 elimination','dehydrogenation',
                              reactive_atom_indices=list(atoms),hydrogen_atom_indices=[h,j],
                              activation_family='six_membered_diene_aromatizing_H2_loss',
                              activation_reference_match='parent' if parent else 'substituted',
                              source_ring_size=6,
                              geometry='concerted model; conformation and substituent effects pending')
                    if item:yield item
