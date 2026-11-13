"""Excited carbonyl alpha scission in the explicit C/O diradical model.

One sigma bond is cleaved; C=O depiction is restored within that same event.
The resulting acyl center has one unpaired electron, never three. This is
not another absorption, nor proof of a particular PBAT excited-state path.
"""

def generate(rule,initial,info,guard_maps=()):
    emitted=set();guard_maps=set(guard_maps)
    for form in info['resonance_forms']:
        raw=rule.raw(form)
        if raw is None:continue
        for c in range(rule.n):
            if rule.elements[c]!='C' or raw['r'][c]!=1:continue
            for o in raw['neighbors'][c]:
                if (rule.elements[o]!='O' or raw['r'][o]!=1 or
                    raw['neighbors'][o]!=[c] or form[rule.ix(c,o)]!=1):continue
                for leaving in raw['neighbors'][c]:
                    if leaving==o or form[rule.ix(c,leaving)]!=1:continue
                    if any(rule.atom_maps[i] in guard_maps for i in (c,o,leaving)):continue
                    target=list(form);target[rule.ix(c,o)]=2;target[rule.ix(c,leaving)]=0;target=tuple(target)
                    product=rule.info(target)
                    if product is None:continue
                    final=rule.raw(target)
                    if final['r'][c]!=1 or final['r'][o]!=0:continue
                    key=(product['key'],c,o,leaving)
                    if key in emitted:continue
                    emitted.add(key)
                    net=[{'atoms':list(rule.pairs[k]),'before':initial[k],'after':target[k]}
                         for k in range(len(initial)) if initial[k]!=target[k]]
                    resonance=[{'atoms':list(rule.pairs[k]),'before':initial[k],'after':form[k]}
                               for k in range(len(initial)) if initial[k]!=form[k]]
                    physical=[{'atoms':[c,leaving],'before':1,'after':0}]
                    electronic=[{'atoms':[c,o],'before':1,'after':2}]
                    kind=rule.elements[leaving]
                    yield target,product,{
                        'family':'excited carbonyl alpha cleavage','event_kind':'bond_reaction',
                        'event_operations':['bond_cleavage','electronic_representation_change'],
                        'photons':0,'edits':net,'physical_edits':physical,
                        'resonance_edits':resonance,'electronic_representation_edits':electronic,
                        'H_transfers':[],'acyl_radical_atom_map':rule.atom_maps[c],
                        'carbonyl_oxygen_atom_map':rule.atom_maps[o],
                        'leaving_atom_map':rule.atom_maps[leaving],
                        'elementary_status':('computed model-compound alpha C-C scission family; PBAT surface pending'
                                             if kind=='C' else 'alpha C-'+kind+' scission extrapolation; computational connection pending'),
                        'substrate_validation':'pending','spin_validated':False,
                        'evidence':{'url':['https://authors.library.caltech.edu/records/zm8m4-p1d02'],
                            'method':'Published acetone/ketone S0/S1/T1 potential surfaces and acyl/alkyl product analysis.',
                            'scope':'C-C alpha scission supported in ketone models; C-O/C-H and PBAT ester surfaces pending.'},
                        'meaning':'C=O restoration closes the formal excited depiction during alpha scission; not a separate photon or physical C-O formation.'}
