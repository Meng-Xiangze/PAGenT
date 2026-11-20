"""Evidence for actual explicit-feed participation in a recorded path.

Only real chemical edits are counted.  Absorption, state assignment,
fragment release, representation expansion and resonance redraw are excluded.
The endpoint checks are observations, not proof of a catalytic cycle or PES.
This module neither changes a search nor invents a required intermediate.
"""
from rdkit import Chem, rdBase

from .chemical_state import parse_molecule
from .oxygen_reservoir import KIND as OXYGEN_SUPPLY

CHEMICAL_KINDS = frozenset(('chemical_reaction', 'bond_reaction',
                            'hydrogen_transfer', 'chemical'))
NONCHEMICAL_KINDS = frozenset(('photon_absorption', 'electronic_transition',
    'fragment_separation', 'energy_transfer', 'context_expansion',
    'representation_change', 'resonance_redraw'))
EXCLUDED_ROLES = frozenset(('polymer', 'counterion', 'spectator'))
EXPLICIT_ROLES = frozenset(('explicit_reagent', 'reactive_solvent', 'solvent', 'catalyst'))


def _role(value):
    return str(value or '').strip().lower().replace('-', '_').replace(' ', '_')


def _graph(network, token):
    value = network.graph(token)
    return Chem.Mol(value) if isinstance(value, Chem.Mol) else parse_molecule(value)


def _form(network, token):
    """Small ordinary-species form, original heavy maps, and oxygen term.

    G/O states are free species; C polymer contexts and excited E states are
    deliberately not equated with a free ordinary ground-state reagent.
    Isotopes, charge, radical state and (for dioxygen) term remain part of
    identity. Explicit ordinary H maps may change in proton exchange.
    """
    if not isinstance(token, str) or not token.startswith(('G|','O|')):
        return None
    try:
        mol = _graph(network, token)
        if any(a.GetAtomicNum() == 0 for a in mol.GetAtoms()):
            return None
        heavy = sorted(a.GetAtomMapNum() for a in mol.GetAtoms() if a.GetAtomicNum()!=1)
        if not heavy:
            heavy = sorted(a.GetAtomMapNum() for a in mol.GetAtoms())
        if not heavy or any(m <= 0 for m in heavy):
            return None
        for atom in mol.GetAtoms():
            atom.SetAtomMapNum(0)
        with rdBase.BlockLogs():
            form = Chem.MolToSmiles(Chem.RemoveHs(mol), canonical=True, isomericSmiles=True)
        descriptor = network.descriptor(token)
        term = descriptor.get('term') if token.startswith('O|') else None
        if token.startswith('O|') and not term:
            return None
        return {'form':form, 'heavy_maps':tuple(heavy), 'term':term}
    except (ValueError, TypeError, KeyError, AttributeError, RuntimeError):
        return None


def _classes(network, token):
    """Classify explicit proton/cationic X-H acids and C/N/O/S anions.

    This intentionally limited classifier is not a pKa or general acidity
    model.  A neutral acid that falls outside it remains an explicit reagent.
    """
    if not isinstance(token, str) or not token.startswith(('G|','O|')):
        return None
    try:
        mol = _graph(network, token)
    except (ValueError, TypeError, KeyError, AttributeError, RuntimeError):
        return None
    acid = any((a.GetSymbol()=='H' and a.GetFormalCharge()>0) or
        (a.GetSymbol() in {'O','N','S'} and a.GetFormalCharge()>0 and
         any(n.GetSymbol()=='H' for n in a.GetNeighbors())) for a in mol.GetAtoms())
    base = any(a.GetSymbol() in {'C','N','O','S'} and a.GetFormalCharge()<0
               for a in mol.GetAtoms())
    return (['acid'] if acid else []) + (['anion_base_or_nucleophile'] if base else [])


def _edit_maps(edge):
    """Real changed mapped atoms; validate indexes and declared map IDs."""
    source = edge.get('source_atom_maps', ())
    result = set()
    def indexed(index):
        if isinstance(index, bool) or not isinstance(index, int) or not 0 <= index < len(source):
            raise ValueError('Chemical edit references an invalid source atom index')
        mapping = source[index]
        if isinstance(mapping, bool) or not isinstance(mapping, int) or mapping < 1:
            raise ValueError('Chemical edit references an unmapped or boundary atom')
        return mapping
    for edit in edge.get('physical_edits', ()):
        if edit.get('before') == edit.get('after'):
            continue
        atoms = edit.get('atoms')
        if not isinstance(atoms, (tuple,list)) or len(atoms)!=2:
            raise ValueError('Chemical bond edit must name two source atoms')
        result.update(indexed(index) for index in atoms)
    for field in ('charge_edits','radical_edits'):
        for edit in edge.get(field, ()):
            if edit.get('before') == edit.get('after'):
                continue
            idx=edit.get('atom',edit.get('source_index'))
            claimed=edit.get('map')
            actual=indexed(idx) if idx is not None else claimed
            if (isinstance(actual,bool) or not isinstance(actual,int) or actual<1 or
                    (claimed is not None and claimed != actual)):
                raise ValueError('Chemical atom edit has an inconsistent atom map')
            result.add(actual)
    return result


def _token_maps(network, token):
    try:
        mol = _graph(network, token)
        return {a.GetAtomMapNum() for a in mol.GetAtoms()
                if a.GetAtomicNum() and a.GetAtomMapNum()>0}
    except (ValueError, TypeError, KeyError, AttributeError, RuntimeError):
        return None


def _nonchemical_sites(edge):
    """Return explicitly localized source maps, never all of a polymer by default."""
    maps=edge.get('source_atom_maps', ())
    sites=set(edge.get('site_maps') or ())
    if edge.get('event_kind')=='context_expansion':
        sites.update(edge.get('activation_required_maps') or ())
        sites.update(edge.get('required_maps') or ())
    if not sites:
        for edit in edge.get('electronic_representation_edits', ()):
            for i in edit.get('atoms', ()):
                if isinstance(i,int) and not isinstance(i,bool) and 0<=i<len(maps) and maps[i]>0:
                    sites.add(maps[i])
        for field in ('charge_edits','radical_edits'):
            for edit in edge.get(field, ()):
                m=edit.get('map')
                idx=edit.get('atom',edit.get('source_index'))
                if m is None and isinstance(idx,int) and not isinstance(idx,bool) and 0<=idx<len(maps):
                    m=maps[idx]
                if isinstance(m,int) and not isinstance(m,bool) and m>0:
                    sites.add(m)
    if any(isinstance(m,bool) or not isinstance(m,int) or m<1 for m in sites):
        raise ValueError('Nonchemical site contains an invalid atom map')
    return sites


def _phase_kind(edge):
    """Normalize the legacy state-service label for the same transfer event."""
    kind=edge.get('event_kind')
    if (kind=='electronic_transition' and
            edge.get('family')=='conditional triplet energy transfer'):
        return 'energy_transfer'
    return kind


def _phase_attributions(network, index, edge):
    """Identify the actual event reactant and local site, not its original label."""
    kind=_phase_kind(edge)
    site=_nonchemical_sites(edge)
    result=[]
    for token in edge.get('reactant_tokens', ()):
        atom_maps=_token_maps(network,token)
        if atom_maps is None:
            continue
        localized=atom_maps & site
        if kind in ('photon_absorption','context_expansion','representation_change','resonance_redraw'):
            if site and not localized:continue
            relevant=localized if site else atom_maps
        elif kind in ('electronic_transition','energy_transfer','fragment_separation'):
            # A localized donor is attributed only at its site; a separate
            # acceptor component (for example O2) is an event reactant even
            # when the donor's site_maps do not contain its atom maps.
            relevant=localized if localized else (atom_maps if kind=='energy_transfer' or not site else set())
        else:
            continue
        if relevant:
            result.append({'event_index':index,'event_kind':kind,'family':edge.get('family'),
                'source_event_kind':edge.get('event_kind'),
                'reactant_token':token,'site_maps':sorted(site),
                'involved_atom_maps':sorted(relevant),
                'origin_scope':'localized_site' if localized else 'event_reactant_component'})
    return result


def summarize_participation(network, steps, ledger, final_tokens, event_indices=None):
    """Return one auditable record per nonpolymer input fragment/occurrence.

    ``event_indices=None`` checks the full recorded history; an explicit list
    selects original step indexes, e.g. the target dependency slice. Indexes
    refer to the same full list and never imply a shortened replayable path.
    """
    steps=list(steps);final_tokens=list(final_tokens)
    selected=list(range(len(steps))) if event_indices is None else list(event_indices)
    if (any(isinstance(i,bool) or not isinstance(i,int) or i<0 or i>=len(steps) for i in selected)
            or len(set(selected))!=len(selected)):
        raise ValueError('Participation event indexes must be distinct valid integers')
    touched_by_event={}
    unknown_by_event={}
    phase_attributions=[]
    for index in selected:
        edge=steps[index]
        if edge.get('event_kind') in NONCHEMICAL_KINDS:
            phase_attributions.extend(_phase_attributions(network,index,edge))
            continue
        if edge.get('physical_event') is False:
            continue
        kind=edge.get('event_kind')
        if kind not in CHEMICAL_KINDS:
            # Do not reinterpret an unclassified event as a chemical reaction.
            maps=_edit_maps(edge)
            if maps:unknown_by_event[index]=maps
            continue
        maps=_edit_maps(edge)
        if maps:touched_by_event[index]=maps
        if 'physical_edits' not in edge and edge.get('edits'):
            # Some historical records only have a composite ``edits`` field;
            # it may mix real chemistry and notation, so it is not positive
            # evidence of feed participation without an explicit distinction.
            ambiguous=_edit_maps({**edge,'physical_edits':edge['edits'],
                                  'charge_edits':[],'radical_edits':[]})
            if ambiguous:unknown_by_event[index]=ambiguous
    final_forms=[]
    unresolved_final=False
    for token in final_tokens:
        if isinstance(token,str) and token.startswith(('C|','E|')):
            continue
        form=_form(network,token)
        if form is None:unresolved_final=True
        else:final_forms.append(form)
    records=[]
    supplied=[{**edge['reservoir'], 'token':edge['product_tokens'][0], 'smiles':'O=O',
               'supply_event_index':i}
              for i,edge in enumerate(steps) if edge.get('event_kind')==OXYGEN_SUPPLY]
    for item in [*ledger,*supplied]:
        role=_role(item.get('role'))
        if role=='polymer':continue
        token=item.get('token')
        atom_maps=set(item.get('atom_maps', ()))
        if any(isinstance(m,bool) or not isinstance(m,int) or m<1 for m in atom_maps):
            raise ValueError('Feed ledger contains an invalid mapped atom')
        original=_form(network,token)
        classes=_classes(network,token)
        event_hits=[index for index,maps in touched_by_event.items() if maps & atom_maps]
        uncertain_hits=[index for index,maps in unknown_by_event.items() if maps & atom_maps]
        phase_hits=[]
        for detail in phase_attributions:
            overlap=atom_maps & set(detail['involved_atom_maps'])
            if overlap:
                phase_hits.append({**detail,'input_source_atom_maps':sorted(overlap)})
        if original is None:
            same_heavy=same_species=None
        else:
            same_heavy=any(x==original for x in final_forms)
            same_species=any(x['form']==original['form'] and x['term']==original['term']
                             for x in final_forms)
            if unresolved_final:
                if not same_heavy:same_heavy=None
                if not same_species:same_species=None
        records.append({**({'supply_event_index':item['supply_event_index'],
                             'oxygen_term':item['oxygen_term']} if 'supply_event_index' in item else {}),
            'source_id':item.get('source_id'),'role':item.get('role'),
            'initial_smiles':item.get('smiles'),'occurrence':item.get('occurrence'),
            'input_token':token,'input_atom_maps':sorted(atom_maps),
            'participated_in_recorded_edits':bool(event_hits),
            'participated_in_chemical_edits':bool(event_hits),
            'participating_event_indices':event_hits,
            'photon_absorption_event_indices':sorted({x['event_index'] for x in phase_hits
                                                        if x['event_kind']=='photon_absorption'}),
            'state_event_indices':sorted({x['event_index'] for x in phase_hits
                                          if x['event_kind'] in ('electronic_transition','fragment_separation')}),
            'energy_transfer_event_indices':sorted({x['event_index'] for x in phase_hits
                                                    if x['event_kind']=='energy_transfer'}),
            'nonchemical_involvement':phase_hits,
            'same_mapped_instance_present_at_end':token in final_tokens,
            'same_heavy_atoms_and_form_present_at_end':same_heavy,
            'same_species_form_present_at_end':same_species,
            'condition_classes':classes,
            'condition_classification_status':'known' if classes is not None else 'pending',
            'unclassified_event_indices':uncertain_hits})
    return records


def assess_condition_participation(records):
    """Check limited acid/base or explicit-reagent evidence, never a rate.

    If any explicit H+ / positive O,N,S-H acid or C,N,O,S anion is supplied,
    at least one such non-spectator feed must participate in a real chemical
    edit. Otherwise at least one non-spectator explicit reagent/solvent/catalyst
    must participate when one is supplied. Other cofeeds remain observations.
    """
    eligible=[r for r in records if _role(r.get('role')) not in EXCLUDED_ROLES]
    active=[r for r in eligible if r.get('condition_classes')]
    unknown=[r for r in eligible if r.get('condition_classification_status')!='known']
    explicit=[r for r in eligible if _role(r.get('role')) in EXPLICIT_ROLES]
    scope=('acid_or_anionic_base' if active else 'explicit_reagent' if explicit else 'none')
    required=active if active else explicit
    hit=[r for r in required if r.get('participated_in_recorded_edits')]
    if hit:status='satisfied'
    elif unknown or any(r.get('unclassified_event_indices') for r in required):status='pending'
    elif required:status='not_satisfied'
    else:status='not_required'
    return {'status':status,'requirement':scope,
        'required_feed_sources':[{'source_id':r.get('source_id'),'occurrence':r.get('occurrence'),
                                  'atom_maps':r.get('input_atom_maps'),
                                  'classes':r.get('condition_classes')} for r in required],
        'participating_feed_sources':[{'source_id':r.get('source_id'),'occurrence':r.get('occurrence'),
                                       'atom_maps':r.get('input_atom_maps'),
                                       'classes':r.get('condition_classes')} for r in hit],
        'classification_scope':'H+ or positive O/N/S-H acid; negative C/N/O/S base or nucleophile; not a pKa model',
        'interpretation':'Chemical graph participation only; does not establish catalysis, solvation, PES or rate.'}
