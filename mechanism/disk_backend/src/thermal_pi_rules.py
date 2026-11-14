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
        'reference_scope':'Neutral hexatriene models; reactive geometry, E/Z configuration, polymer constraints, transition state and kinetics pending.',
    },
    'h_shift':{
        'doi':['10.1021/jo025917q'],
        'method':'Computed [1,5] hydrogen shift transition structures of cyclic 1,3-dienes.',
        'reference_scope':'Specified cyclic model dienes; extrapolation to acyclic/substituted polymer sites and geometry pending.',
    },
    'dehydrogenation':{
        'doi':['10.1039/TF9676300985','10.1039/A907979C'],
        'method':'1967 thermal 1,4-cyclohexadiene unimolecular H2-loss kinetics; 2000 photoexperiment and computed ground-state pathways.',
        'reference_scope':'1,4-cyclohexadiene reference; general H-C-C=C-C-H templates and polymer transition state require validation.',
    },
}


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
    """Enumerate thermal 6π, [1,5]-H, and 1,4 H2-elimination candidates."""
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

        # Three contiguous double bonds undergo a single bond-forming thermal
        # 6π electrocyclic event; no free ring fragment is invented.
        for atoms in _paths(rule,form,current,6,(2,1,2,1,2)):
            a,b,c,d,e,f=atoms
            if any(i in aromatic for i in atoms) or not _induced_six(rule,form,atoms):continue
            changes=[(a,b,-1),(b,c,1),(c,d,-1),(d,e,1),(e,f,-1),(a,f,1)]
            item=emit(changes,'thermal 6pi electrocyclic closure','six_pi',
                      reactive_atom_indices=list(atoms),thermal_stereochemistry='disrotatory model; geometry and E/Z eligibility pending',
                      new_ring_size=6)
            if item:yield item

        # Microscopic reverse: the closing sigma bond must actually exist.
        for atoms in _paths(rule,form,current,6,(1,2,1,2,1)):
            a,b,c,d,e,f=atoms
            if any(i in aromatic for i in atoms) or form[rule.ix(a,f)]!=1 or not _induced_six(rule,form,atoms,True):continue
            changes=[(a,b,1),(b,c,-1),(c,d,1),(d,e,-1),(e,f,1),(a,f,-1)]
            item=emit(changes,'thermal 6pi electrocyclic ring opening','six_pi',
                      reactive_atom_indices=list(atoms),thermal_stereochemistry='disrotatory model; geometry pending',
                      source_ring_size=6)
            if item:yield item

        # Closed-shell 1,5-H sigmatropic shift over a diene, keeping all
        # actual chain/frozen attachments and one transfer event.
        for atoms in _paths(rule,form,current,5,(2,1,2,1)):
            a,b,c,d,e=atoms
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

        # 1,4-H2 elimination: H-a-b=c-d-H -> H2 + a=b-c=d.
        # A 1,3-cyclohexadiene does NOT meet this positional template.
        for atoms in _paths(rule,form,current,4,(1,2,1)):
            a,b,c,d=atoms
            if any(i in aromatic for i in atoms):continue
            if any(form[rule.ix(x,y)]!=1 for x in (a,d) for y in nb[x]):continue
            for h in nb[a]:
                if rule.elements[h]!='H' or form[rule.ix(a,h)]!=1:continue
                for j in nb[d]:
                    if j==h or rule.elements[j]!='H' or form[rule.ix(d,j)]!=1 or form[rule.ix(h,j)]:continue
                    changes=[(a,h,-1),(d,j,-1),(h,j,1),(a,b,1),(b,c,-1),(c,d,1)]
                    item=emit(changes,'thermal 1,4 molecular H2 elimination','dehydrogenation',
                              reactive_atom_indices=list(atoms),hydrogen_atom_indices=[h,j],
                              geometry='concerted model; conformation and substituent effects pending')
                    if item:yield item
