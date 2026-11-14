"""Explicit radical-pair states; graph alone never identifies spin/energy."""
import json
from copy import deepcopy
from rdkit import Chem

# NIST electronic term energies (T_e), cm^-1 relative to X; gas-phase values,
# with no medium or vibrational-zero-point correction. This is a reference,
# not a calculated barrier, photon wavelength, or rate.
CM_INVERSE_TO_KJ_MOL=0.0119626565638697
OXYGEN_TERMS={
    'X3Sigma_g-':{'spin':'triplet','multiplicity':3,'term_energy_cm-1':0.0},
    'a1Delta_g':{'spin':'singlet','multiplicity':1,'term_energy_cm-1':7918.1},
    'b1Sigma_g+':{'spin':'singlet','multiplicity':1,'term_energy_cm-1':13195.1},
    'unknown':{'spin':'unknown','multiplicity':None,'term_energy_cm-1':None},
}
OXYGEN_ENERGY_SOURCE='https://webbook.nist.gov/cgi/cbook.cgi?ID=C7782447&Mask=1004'


def oxygen_state(graph='O=O',term='X3Sigma_g-'):
    """Independent identity for identical O2 graphs on distinct electronic terms."""
    if term not in OXYGEN_TERMS:raise ValueError('Unknown oxygen electronic term: '+str(term))
    params=Chem.SmilesParserParams();params.removeHs=False
    m=Chem.MolFromSmiles(graph,params)
    if (m is None or m.GetNumAtoms()!=2 or m.GetNumBonds()!=1 or
        any(a.GetSymbol()!='O' or a.GetFormalCharge() or a.GetTotalNumHs(includeNeighbors=True)
            for a in m.GetAtoms()) or
        m.GetBondWithIdx(0).GetBondTypeAsDouble() not in (1,2)):
        raise ValueError('Oxygen state requires an isolated neutral O2 graph')
    canonical=Chem.MolToSmiles(m)
    data=OXYGEN_TERMS[term];wavenumber=data['term_energy_cm-1']
    offset=None if wavenumber is None else wavenumber*CM_INVERSE_TO_KJ_MOL
    key=json.dumps(['oxygen_electronic_state',term,canonical],separators=(',',':'))
    return {'state_key':key,'kind':'oxygen_electronic_state','graph':canonical,
            'term':term,'spin':data['spin'],'multiplicity':data['multiplicity'],
            'state_offset_kJ_mol':offset,'term_energy_cm-1':wavenumber,
            'energy_source':OXYGEN_ENERGY_SOURCE if offset is not None else None,
            'energy_reference':'gas-phase electronic term energy, T_e; zero-point and environmental effects omitted',
            'resonance_forms':[{'graph':canonical}],
            'meaning':'O2 electronic term is part of state identity; its O=O/[O][O] drawing alone does not establish the term'}

def state_from_graph(r,s,*,kind,parent,spin='unresolved_S_or_T',photon_event=None,manifold=None):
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
    identity_parts=[kind,spin,graph]
    if manifold is not None:identity_parts.append(manifold)
    identity=json.dumps(identity_parts,separators=(',',':'))
    return {'state_key':identity,'kind':kind,'spin':spin,'graph':graph,
            'manifold':manifold,
            'initial_representation':r.raw(tuple(s))['key'],'bond_orders':list(s),
            'resonance_forms':forms,'resonance_truncated':inf['resonance_truncated'],
            'unpaired_electrons':sum(inf['r']),
            'formal_graph_unpaired_by_component':[sum(inf['r'][i] for i in component)
                                                  for component in inf['components']],
            'formal_graph_unpaired_note':'Graph bookkeeping per component; electronic spin/multiplicity is an independent descriptor',
            'parent_ground_species':parent,
            'excitation_energy':None,'ground_thermo_allowed':False,
            'photon_event':photon_event,
            'meaning':'Explicit coarse electronic-state model; not a computed eigenstate or state energy'}


def sigma_excited_state(r,s,*,parent,excited_bond,spin='singlet',manifold='Sn_unresolved'):
    """Excited closed-shell peroxide before O-O cleavage; occupation unresolved."""
    s=tuple(s);i,j=excited_bond;info=r.info(s)
    if (info is None or len(info['components'])!=1 or any(info['r']) or any(info['q']) or info['open_pi'] or
        {r.elements[i],r.elements[j]}!={'O'} or s[r.ix(i,j)]!=1):
        raise ValueError('Peroxide excitation requires an ordinary closed-shell O-O bond')
    state=state_from_graph(r,s,kind='peroxide_excited',parent=parent,spin=spin,
                           manifold=manifold,photon_event={'absorber':parent,'photons':1})
    # The serialized state is canonicalized and may reorder every atom. Map
    # source indices onto that exact graph before storing the cleavage site;
    # atom-map 0 is common for O atoms, so atom maps alone cannot identify it.
    m=r.graph_mol(s,r.raw(s));canonical=Chem.MolToSmiles(m)
    if canonical!=state['graph']:
        raise ValueError('Cannot align peroxide excitation site to state graph')
    order=json.loads(m.GetProp('_smilesAtomOutputOrder'))
    paired=sorted((order.index(k),k) for k in (i,j))
    site={'atom_indices':[p[0] for p in paired],
          'atom_maps':[r.atom_maps[p[1]] for p in paired]}
    state.update({'excitation_site':site,
                  'excitation_source_site':{'atom_indices':[i,j],'atom_maps':[r.atom_maps[i],r.atom_maps[j]]},
                  'unpaired_electrons':None,'graph_unpaired_electrons':0,
                  'electronic_occupation':'unknown',
                  'meaning':'Coarse excited peroxide precursor; O-O sigma bond retained, state energy and occupation pending'})
    state['state_key']=json.dumps([state['kind'],spin,state['graph'],manifold,site],separators=(',',':'),sort_keys=True)
    return state


def clone_electronic_state(state,*,spin=None,manifold=None):
    """Create a distinct conditional electronic state, without adding photons."""
    if state.get('kind')=='oxygen_electronic_state':
        raise ValueError('Use oxygen_state() to select an explicit oxygen term')
    new=deepcopy(state)
    if spin is not None:new['spin']=spin
    if manifold is not None:new['manifold']=manifold
    parts=[new['kind'],new['spin'],new['graph']]
    if new.get('manifold') is not None:parts.append(new['manifold'])
    if new.get('excitation_site') is not None:parts.append(new['excitation_site'])
    new['state_key']=json.dumps(parts,separators=(',',':'),sort_keys=True)
    new['derived_from_state_key']=state['state_key']
    new['photon_event']=None
    new['excitation_energy']=None
    new['electronic_assignment_status']='candidate; electronic surface and minimum unvalidated'
    return new

def electronic_energy(state):
    # Do not look up a ground-state graph library or assign a missing energy 0.
    if state.get('kind')=='oxygen_electronic_state':
        return {'H':None,'state_offset_kJ_mol':state['state_offset_kJ_mol'],
                'source':state['energy_source'],'state_key':state['state_key']}
    return {'H':None,'state_offset_kJ_mol':None,'source':'excited/electronic manifold energy pending',
            'state_key':state['state_key']}
