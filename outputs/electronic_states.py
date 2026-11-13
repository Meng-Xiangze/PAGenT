"""Explicit radical-pair states; graph alone never identifies spin/energy."""
import json

def state_from_graph(r,s,*,kind,parent,spin='unresolved_S_or_T',photon_event=None):
    inf=r.info(tuple(s))
    if inf is None:raise ValueError('Unsupported electronic graph')
    forms=[]
    for v in inf['resonance_forms']:
        raw=r.raw(v)
        # Resonance does not change charge, unpaired-electron count, or sigma
        # connectivity. Preserve both radical sites, not a carbene rewrite.
        if raw['q']!=inf['q'] or sum(raw['r'])!=sum(inf['r']):continue
        if sorted(raw['r'])!=sorted(inf['r']):continue
        if any(bool(a)!=bool(b) for a,b in zip(s,v)):continue
        forms.append({'graph':raw['key'],'bond_orders':list(v),
                      'radical_atoms':[i for i,x in enumerate(raw['r']) if x],
                      'radical_atom_maps':[r.atom_maps[i] for i,x in enumerate(raw['r']) if x]})
    if not forms:raise ValueError('No permitted resonance representation')
    graph=min(f['graph'] for f in forms)
    identity=json.dumps([kind,spin,graph],separators=(',',':'))
    return {'state_key':identity,'kind':kind,'spin':spin,'graph':graph,
            'initial_representation':r.raw(tuple(s))['key'],'bond_orders':list(s),
            'resonance_forms':forms,'resonance_truncated':inf['resonance_truncated'],
            'unpaired_electrons':sum(inf['r']),'parent_ground_species':parent,
            'excitation_energy':None,'ground_thermo_allowed':False,
            'photon_event':photon_event,
            'meaning':'Explicit coarse electronic-state model; not a computed eigenstate or state energy'}

def electronic_energy(state):
    # Do not look up a ground-state graph library or assign a missing energy 0.
    return {'H':None,'source':'excited/electronic manifold energy pending',
            'state_key':state['state_key']}
