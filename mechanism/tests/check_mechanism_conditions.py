"""Actual chemical feed participation and endpoint evidence regressions."""
from copy import deepcopy
from rdkit import Chem

from chemical_state import parse_molecule
from mechanism_conditions import assess_condition_participation, summarize_participation
from reaction_engine import UnifiedReactionNetwork


def maps(network,token):
    return [a.GetAtomMapNum() for a in parse_molecule(network.graph(token)).GetAtoms()]


def item(network,token,ident,role='explicit_reagent',smiles=None,occurrence=0):
    return {'token':token,'source_id':ident,'role':role,'smiles':smiles,
            'occurrence':occurrence,'atom_maps':maps(network,token)}


def rejected(action):
    try:action()
    except ValueError:return
    raise AssertionError('Malformed event indexes/maps were accepted')


def event_exclusions_and_selection():
    network=UnifiedReactionNetwork()
    hydroxide=network.initial('[O-:1][H:2]')
    water=network.initial('[O:3]([H:4])[H:5]')
    ledger=[item(network,hydroxide,'base',smiles='[OH-]'),
            item(network,water,'water',smiles='O')]
    s=[1,2,3,4,5]
    steps=[
        {'event_kind':'photon_absorption','physical_event':True,'source_atom_maps':s,
         'radical_edits':[{'atom':0,'map':1,'before':0,'after':1}]},
        {'event_kind':'electronic_transition','physical_event':True,'source_atom_maps':s,
         'radical_edits':[{'atom':0,'map':1,'before':1,'after':0}]},
        {'event_kind':'fragment_separation','physical_event':True,'source_atom_maps':s,
         'charge_edits':[{'atom':0,'map':1,'before':-1,'after':0}]},
        {'event_kind':'energy_transfer','physical_event':True,'source_atom_maps':s,
         'radical_edits':[{'atom':0,'map':1,'before':0,'after':1}]},
        {'event_kind':'context_expansion','physical_event':False,'source_atom_maps':s,
         'physical_edits':[{'atoms':[0,1],'before':1,'after':0}]},
        {'event_kind':'chemical_reaction','physical_event':True,'source_atom_maps':s,
         'resonance_edits':[{'atoms':[0,1],'before':1,'after':2}],
         'resonance_charge_edits':[{'atom':0,'map':1,'before':-1,'after':0}]},
        {'event_kind':'chemical_reaction','physical_event':True,'source_atom_maps':s,
         'physical_edits':[{'atoms':[2,3],'before':1,'after':0},
                           {'atoms':[0,3],'before':0,'after':1}],
         'charge_edits':[{'atom':0,'map':1,'before':-1,'after':0},
                         {'atom':2,'map':3,'before':0,'after':-1}]},
    ]
    not_chemical=summarize_participation(network,steps,ledger,[hydroxide,water],event_indices=list(range(6)))
    assert not any(x['participated_in_recorded_edits'] for x in not_chemical)
    assert assess_condition_participation(not_chemical)['status']=='not_satisfied'
    all_events=summarize_participation(network,steps,ledger,[hydroxide,water])
    assert all(x['participated_in_recorded_edits'] and x['participating_event_indices']==[6] for x in all_events)
    assert assess_condition_participation(all_events)['status']=='satisfied'
    base=all_events[0]
    assert base['condition_classes']==['anion_base_or_nucleophile']
    assert base['same_mapped_instance_present_at_end'] and base['same_species_form_present_at_end']
    rejected(lambda:summarize_participation(network,steps,ledger,[],event_indices=[6,6]))
    rejected(lambda:summarize_participation(network,steps,ledger,[],event_indices=[True]))
    bad=deepcopy(steps[6]);bad['charge_edits'][0]['map']=999
    rejected(lambda:summarize_participation(network,[bad],ledger,[]))
    unknown=summarize_participation(network,[{'event_kind':'unclassified',
                'physical_event':True,'source_atom_maps':s,'physical_edits':steps[6]['physical_edits']}],ledger,[])
    assert assess_condition_participation(unknown)['status']=='pending'
    unrelated=summarize_participation(network,[{'event_kind':'unclassified',
        'physical_event':True,'source_atom_maps':[20,21],
        'physical_edits':[{'atoms':[0,1],'before':1,'after':0}]}],ledger,[])
    assert assess_condition_participation(unrelated)['status']=='not_satisfied'
    legacy=summarize_participation(network,[{'event_kind':'chemical','physical_event':True,
        'source_atom_maps':s,'edits':[{'atoms':[0,1],'before':1,'after':0}]}],ledger,[])
    assert not legacy[0]['participated_in_recorded_edits']
    assert assess_condition_participation(legacy)['status']=='pending'
    print('PASS real chemical changes only, side-selection, no-op and unknown-event guards')


def endpoint_evidence_and_isotopes():
    network=UnifiedReactionNetwork()
    original=network.ordinary('[O+:10]([H:11])([H:12])[H:13]')
    exchanged=network.ordinary('[O+:10]([H:11])([H:12])[H:14]')
    other=network.ordinary('[O+:20]([H:21])([H:22])[H:23]')
    deuterated=network.ordinary('[O+:10]([H:11])([H:12])[2H:14]')
    ledger=[item(network,original,'acid',smiles='[OH3+]')]
    def record(final):return summarize_participation(network,[],ledger,final)[0]
    x=record([exchanged])
    assert not x['same_mapped_instance_present_at_end']
    assert x['same_heavy_atoms_and_form_present_at_end'] and x['same_species_form_present_at_end']
    assert x['condition_classes']==['acid']
    x=record([other])
    assert not x['same_mapped_instance_present_at_end']
    assert not x['same_heavy_atoms_and_form_present_at_end'] and x['same_species_form_present_at_end']
    x=record([deuterated])
    assert not x['same_heavy_atoms_and_form_present_at_end'] and not x['same_species_form_present_at_end']
    triplet=network.ordinary('[O:30]=[O:31]',oxygen_term='X3Sigma_g-')
    singlet=network.ordinary('[O:30]=[O:31]',oxygen_term='a1Delta_g')
    oxygen=[item(network,triplet,'oxygen',role='oxygen',smiles='O=O')]
    x=summarize_participation(network,[],oxygen,[singlet])[0]
    assert not x['same_mapped_instance_present_at_end']
    assert not x['same_heavy_atoms_and_form_present_at_end'] and not x['same_species_form_present_at_end']
    x=summarize_participation(network,[],oxygen,[triplet])[0]
    assert x['same_mapped_instance_present_at_end'] and x['same_species_form_present_at_end']
    print('PASS same token vs same heavy/form vs same species; isotope and O2 term distinctions')


def reagent_policy():
    network=UnifiedReactionNetwork()
    acid=network.initial('[H+:1]')
    base=network.initial('[C-:2]([H:6])([H:7])[H:8]')
    water=network.initial('[O:3]([H:4])[H:5]')
    ledger=[item(network,acid,'acid',smiles='[H+]'),item(network,base,'base',smiles='[CH3-]'),
            item(network,water,'water',smiles='O')]
    # Water chemistry alone cannot satisfy the supplied acid/base requirement.
    water_only={'event_kind':'chemical_reaction','physical_event':True,
                'source_atom_maps':[3,4], 'physical_edits':[{'atoms':[0,1],'before':1,'after':0}]}
    r=summarize_participation(network,[water_only],ledger,[acid,base,water])
    check=assess_condition_participation(r)
    assert check['requirement']=='acid_or_anionic_base' and check['status']=='not_satisfied'
    assert {c for x in check['required_feed_sources'] for c in x['classes']}=={'acid','anion_base_or_nucleophile'}
    # One member of the acid/base union suffices; do not require every cofeed.
    acid_event={'event_kind':'hydrogen_transfer','physical_event':True,
                'source_atom_maps':[1,3], 'physical_edits':[{'atoms':[0,1],'before':0,'after':1}]}
    r=summarize_participation(network,[acid_event],ledger,[acid,base,water])
    assert assess_condition_participation(r)['status']=='satisfied'
    # Explicit spectator/counterion never becomes a requirement.
    masked=[{**ledger[0],'role':'counterion'},{**ledger[1],'role':'spectator'}]
    assert assess_condition_participation(summarize_participation(network,[],masked,[]))['status']=='not_required'
    only_water=[ledger[2]]
    assert assess_condition_participation(summarize_participation(network,[],only_water,[]))['status']=='not_satisfied'
    assert assess_condition_participation(summarize_participation(network,[water_only],only_water,[]))['status']=='satisfied'
    print('PASS acid/base union, explicit reagent fallback and spectator/counterion exclusions')


def split_salt_occurrences():
    from collections import Counter
    from mechanism_search import normalize_job, _make_network, _source_roles
    job=normalize_job({'mode':'network','reactants':[
        {'id':'salt','smiles':'[OH3+].[Cl-]','count':2,'role':'explicit_reagent'},
        {'id':'counter','smiles':'[OH-]','role':'counterion'},
        {'id':'spectator','smiles':'[CH3-]','role':'spectator'},
        {'id':'water','smiles':'O','role':'explicit_reagent'}],
        'search':{'local':96,'atom_limit':120}})
    network=_make_network(job)
    state,ledger=_source_roles(job,network)
    records=summarize_participation(network,[],ledger,state)
    salt=[x for x in records if x['source_id']=='salt']
    # Each ledger row is already one occurrence and one disconnected
    # fragment; the source's original count must never be multiplied again.
    assert len(ledger)==len(records)==7 and len(salt)==4
    assert [x['occurrence'] for x in salt]==[0,0,1,1]
    assert all(x['initial_smiles']=='[OH3+].[Cl-]' for x in salt)
    assert sum(x['condition_classes']==['acid'] for x in salt)==2
    assert sum(x['condition_classes']==[] for x in salt)==2
    assert len({tuple(x['input_atom_maps']) for x in salt})==4
    check=assess_condition_participation(records)
    assert check['status']=='not_satisfied' and len(check['required_feed_sources'])==2
    assert all(x['source_id']=='salt' and x['classes']==['acid'] for x in check['required_feed_sources'])

    acid=next(x for x in salt if x['condition_classes']==['acid'])
    counter=next(x for x in records if x['source_id']=='counter')
    edge=next(e for e in network.candidates((acid['input_token'],counter['input_token']))
              if e['family']=='proton transfer')
    final=Counter(state)-Counter(edge['reactant_tokens'])
    final.update(edge['product_tokens'])
    after=summarize_participation(network,[edge],ledger,list(final.elements()))
    check=assess_condition_participation(after)
    assert check['status']=='satisfied' and len(check['participating_feed_sources'])==1
    assert check['participating_feed_sources'][0]['source_id']=='salt'
    assert network.validate_event(edge)['valid']
    print('PASS salt fragments classified from their own tokens; occurrences are not multiplied')


def optical_and_state_attribution():
    network=UnifiedReactionNetwork(limit=100,atom_limit=28)
    donor=network.initial('[CH2:1]=[O:2]')
    oxygen=network.initial('[O:50]=[O:51]')
    photon=next(x for x in network.excitation(donor) if x.get('photons'))
    excited=photon['product_tokens'][0]
    ic=next(x for x in network.state_channels((excited,))
            if x['family']=='conditional internal conversion')
    isc=next(x for x in network.state_channels((ic['product_tokens'][0],))
             if x['family']=='conditional intersystem crossing')
    transfer=next(x for x in network.state_channels((isc['product_tokens'][0],oxygen))
                  if x['family']=='conditional triplet energy transfer')
    ledger=[item(network,donor,'sensitizer',smiles='C=O'),
            item(network,oxygen,'oxygen',role='oxygen',smiles='O=O')]
    records=summarize_participation(network,[photon,ic,isc,transfer],ledger,transfer['product_tokens'])
    first,second=records
    assert not first['participated_in_chemical_edits'] and not first['participated_in_recorded_edits']
    assert first['photon_absorption_event_indices']==[0]
    assert first['state_event_indices']==[1,2] and first['energy_transfer_event_indices']==[3]
    assert second['photon_absorption_event_indices']==[] and second['energy_transfer_event_indices']==[3]
    assert not second['participated_in_chemical_edits']
    absorption=next(x for x in first['nonchemical_involvement'] if x['event_kind']=='photon_absorption')
    assert absorption['reactant_token']==donor and set(absorption['site_maps'])=={1,2}
    assert all(network.validate_event(edge)['valid'] for edge in (photon,ic,isc,transfer))
    dep=summarize_participation(network,[photon,ic,isc,transfer],ledger,
                                transfer['product_tokens'],event_indices=[3])
    assert dep[0]['photon_absorption_event_indices']==[] and dep[0]['energy_transfer_event_indices']==[3]
    print('PASS actual absorber, state conversion and triplet-to-O2 energy-transfer provenance')


def incorporated_source_not_original_absorber():
    network=UnifiedReactionNetwork(limit=100,atom_limit=40)
    # Unit-level provenance fixture: this oxygen began in hydronium but is
    # now in a different neutral carbonyl. No synthetic pathway is asserted.
    acid=network.ordinary('[O+:2]([H:90])([H:91])[H:92]')
    derived=network.initial('[CH2:1]=[O:2]')
    photon=next(x for x in network.excitation(derived) if x.get('photons'))
    ledger=[item(network,acid,'original-acid',smiles='[OH3+]')]
    record=summarize_participation(network,[photon],ledger,photon['product_tokens'])[0]
    assert record['condition_classes']==['acid'] and not record['participated_in_chemical_edits']
    assert record['photon_absorption_event_indices']==[0]
    absorption=record['nonchemical_involvement'][0]
    assert absorption['reactant_token']==derived and absorption['reactant_token']!=acid
    assert absorption['input_source_atom_maps']==[2] and 2 in absorption['site_maps']
    assert assess_condition_participation([record])['status']=='not_satisfied'

    # A different oxygen from that feed can be present elsewhere in the
    # actual absorbing molecule without belonging to its carbonyl site.
    other=network.ordinary('[O:20]([H:90])[H:91]')
    acetate=network.initial('[C:30](=[O:31])([OH:20])[CH3:32]')
    photon=next(x for x in network.excitation(acetate) if x.get('photons'))
    record=summarize_participation(network,[photon],
        [item(network,other,'other-water',smiles='O')],photon['product_tokens'])[0]
    assert not record['photon_absorption_event_indices']
    print('PASS incorporated feed atoms attributed to the actual absorber and localized site')


def real_rule_event():
    network=UnifiedReactionNetwork(limit=96)
    alkyl=network.initial('CBr')
    methoxide=network.initial('C[O-]')
    reactions=network.candidates((alkyl,methoxide))
    edge=next(e for e in reactions if e['family']=='nucleophilic substitution')
    ledger=[item(network,alkyl,'substrate',role='reactant',smiles='CBr'),
            item(network,methoxide,'base',smiles='C[O-]')]
    records=summarize_participation(network,[edge],ledger,edge['product_tokens'])
    assert records[1]['participated_in_recorded_edits'] and records[1]['participating_event_indices']==[0]
    assert assess_condition_participation(records)['status']=='satisfied'
    assert network.validate_event(edge)['valid']
    print('PASS mapped explicit methoxide participation in a replayable real substitution')


if __name__=='__main__':
    event_exclusions_and_selection()
    endpoint_evidence_and_isotopes()
    reagent_policy()
    split_salt_occurrences()
    optical_and_state_attribution()
    incorporated_source_not_original_absorber()
    real_rule_event()
