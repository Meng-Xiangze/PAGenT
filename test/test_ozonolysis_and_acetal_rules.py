"""Criegee ozonolysis and protonated-acetal heterolysis on small molecules."""
import sys
from pathlib import Path

from rdkit import Chem

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'mechanism'))

from disk_backend.src.chemical_state import (connected_metadata, electron_inventory,
                                            parse_molecule, validate_molecule)
from disk_backend.src.context_event_bridge import ContextEventBridge
from disk_backend.src.polymer_context import context_from_repeat_smiles
from disk_backend.src.reaction_engine import UnifiedReactionNetwork


def _plain(smiles):
    molecule = parse_molecule(smiles)
    for atom in molecule.GetAtoms():
        atom.SetAtomMapNum(0)
    return Chem.MolToSmiles(Chem.RemoveHs(molecule))


def _ids(events):
    return {event['rule_id'] for event in events}


def test_ozone_and_carbonyl_oxide_are_representable():
    for smiles, kind in (('[O-][O+]=O', 'ozone'), ('CC=[O+][O-]', 'carbonyl_oxide')):
        validate_molecule(smiles)
        assert connected_metadata(smiles)[0]['documented_charge_separation'] == kind
    network = UnifiedReactionNetwork()
    ozone = network.initial('[O-][O+]=O')
    assert connected_metadata(network.graph(ozone))[0]['documented_charge_separation'] == 'ozone'


def _oxygen_run(network, smiles):
    alkene = network.initial(smiles)
    ozone = network.initial('[O-][O+]=O')
    additions = [event for event in network.candidates((alkene, ozone))
                 if event['rule_id'] == 'dipolar_3_2_cycloaddition']
    assert additions
    assert not any(item.get('rule_id') == 'dipolar_3_2_cycloaddition'
                   for item in network.deferred)
    network.validate_event(additions[0])
    assert electron_inventory(additions[0]['reactants']) == electron_inventory(additions[0]['products'])
    return additions


def test_2_butene_and_a_triene_give_a_primary_ozonide_without_the_oxygen_flag():
    for smiles, product in (('CC=CC', 'CC1OOOC1C'), ('CC=CCCC=CCCC=CCC', None)):
        network = UnifiedReactionNetwork(limit=64, atom_limit=80, allow_thermal=True, enable_ionic=True)
        additions = _oxygen_run(network, smiles)
        if product is not None:
            assert _plain(additions[0]['products'][0]) == product
        else:
            # The triene still forms one 1,2,3-trioxolane. Alder ene O–O–O products stay deferred.
            molecule = parse_molecule(additions[0]['products'][0])
            oxygens = [atom.GetIdx() for atom in molecule.GetAtoms() if atom.GetSymbol() == 'O']
            linked = [atom for atom in oxygens
                      if sum(neighbor.GetIdx() in oxygens
                             for neighbor in molecule.GetAtomWithIdx(atom).GetNeighbors()) == 2]
            assert len(linked) == 1
            assert any(item.get('rule_id') == 'concerted.alder_ene'
                       and item.get('status') == 'deferred_oxygen_component'
                       for item in network.deferred)


def test_polybutadiene_window_enumerates_ozone_cycloaddition_once_supported():
    network = UnifiedReactionNetwork(limit=80, atom_limit=180, allow_thermal=True, enable_ionic=True)
    bridge = ContextEventBridge(network)
    ozone = bridge.initial('[O-][O+]=O')
    polymer = bridge.initial(context_from_repeat_smiles(
        '[*:1]CC=CC[*:2]', minimum_repeats=1, atom_budget=180,
        reserved_maps=network.initial_maps))
    initial = bridge.candidates((polymer, ozone))
    assert initial
    assert all(event.get('rule_id') != 'dipolar_3_2_cycloaddition'
               or event.get('event_kind') == 'context_expansion' for event in initial)
    expansion = next(event for event in initial if event.get('event_kind') == 'context_expansion')
    expanded = next(token for token in expansion['product_tokens'] if token.startswith('C|'))
    additions = [event for event in bridge.candidates((expanded, ozone))
                 if event.get('rule_id') == 'dipolar_3_2_cycloaddition'
                 and event.get('event_kind') == 'chemical_reaction']
    assert additions
    bridge.validate_event(additions[0])
    assert bridge.inventory(additions[0]['reactant_tokens']) == bridge.inventory(additions[0]['product_tokens'])
    from disk_backend.src.polymer_context import graph_to_mol
    product = next(token for token in additions[0]['product_tokens'] if token.startswith('C|'))
    molecule = graph_to_mol(bridge.context(product), include_boundary_stubs=True)
    oxygens = [atom.GetIdx() for atom in molecule.GetAtoms() if atom.GetSymbol() == 'O']
    linked = 0
    for oxygen in oxygens:
        partners = [neighbor.GetIdx() for neighbor in molecule.GetAtomWithIdx(oxygen).GetNeighbors()
                    if neighbor.GetSymbol() == 'O']
        if len(partners) == 2 and all(partner in oxygens for partner in partners):
            linked += 1
    assert linked == 1


def test_small_alkene_ozone_cycloaddition_with_ionic_off():
    network = UnifiedReactionNetwork(limit=64, atom_limit=80, allow_thermal=True, enable_ionic=False)
    additions = _oxygen_run(network, 'CC=CC')
    assert _plain(additions[0]['products'][0]) == 'CC1OOOC1C'


def test_polybutadiene_window_ozone_cycloaddition_with_ionic_off():
    network = UnifiedReactionNetwork(limit=80, atom_limit=180, allow_thermal=True, enable_ionic=False)
    assert network.enable_ionic is False
    bridge = ContextEventBridge(network)
    ozone = bridge.initial('[O-][O+]=O')
    polymer = bridge.initial(context_from_repeat_smiles(
        '[*:1]CC=CC[*:2]', minimum_repeats=1, atom_budget=180,
        reserved_maps=network.initial_maps))
    initial = bridge.candidates((polymer, ozone))
    expansion = next(event for event in initial if event.get('event_kind') == 'context_expansion')
    expanded = next(token for token in expansion['product_tokens'] if token.startswith('C|'))
    additions = [event for event in bridge.candidates((expanded, ozone))
                 if event.get('rule_id') == 'dipolar_3_2_cycloaddition'
                 and event.get('event_kind') == 'chemical_reaction']
    assert additions
    bridge.validate_event(additions[0])


def test_2_butene_and_ozone_give_a_primary_ozonide():
    network = UnifiedReactionNetwork(limit=64, atom_limit=80, allow_extended_oxygen=True)
    alkene = network.initial('CC=CC')
    ozone = network.initial('[O-][O+]=O')
    additions = [event for event in network.candidates((alkene, ozone))
                 if event['rule_id'] == 'dipolar_3_2_cycloaddition']
    assert additions
    network.validate_event(additions[0])
    assert electron_inventory(additions[0]['reactants']) == electron_inventory(additions[0]['products'])
    assert _plain(additions[0]['products'][0]) == 'CC1OOOC1C'
    assert '10.1021/jp710104d' in additions[0]['evidence']['doi']
    assert '10.1002/anie.197507451' in additions[0]['evidence']['doi']


def test_propene_primary_ozonide_opens_with_either_regiochemistry():
    network = UnifiedReactionNetwork(limit=64, atom_limit=80)
    ozonide = network.initial('CC1OOOC1')
    events = [event for event in network.candidates((ozonide,))
              if event['rule_id'] == 'primary_ozonide_cycloreversion']
    pairs = {tuple(sorted(_plain(product) for product in event['products'])) for event in events}
    assert ('C=[O+][O-]', 'CC=O') in pairs
    assert ('C=O', 'CC=[O+][O-]') in pairs
    for event in events:
        network.validate_event(event)
        assert electron_inventory(event['reactants']) == electron_inventory(event['products'])


def test_carbonyl_oxide_forms_a_secondary_ozonide_or_a_dioxirane():
    network = UnifiedReactionNetwork(limit=64, atom_limit=80)
    oxide = network.initial('C=[O+][O-]')
    formaldehyde = network.initial('C=O')
    additions = [event for event in network.candidates((oxide, formaldehyde))
                 if event['rule_id'] == 'dipolar_3_2_cycloaddition']
    assert additions
    network.validate_event(additions[0])
    assert _plain(additions[0]['products'][0]) == 'C1OCOO1'
    assert '10.1039/c3cp52598h' in additions[0]['evidence']['doi']
    closures = [event for event in network.candidates((oxide,))
                if event['rule_id'] == 'carbonyl_oxide_dioxirane_closure']
    assert closures
    network.validate_event(closures[0])
    assert _plain(closures[0]['products'][0]) == 'C1OO1'
    assert '10.1002/anie.198804271' in closures[0]['evidence']['doi']
    ester = network.initial('CC(=O)OC')
    assert not [event for event in network.candidates((oxide, ester))
                if event['rule_id'] == 'dipolar_3_2_cycloaddition']


def test_protonated_hemiacetal_and_pom_end_cleave_and_reform():
    network = UnifiedReactionNetwork(limit=64, atom_limit=80)
    methoxy_protonated = network.initial('C[OH+]CO')
    cleavages = [event for event in network.candidates((methoxy_protonated,))
                 if event['rule_id'] == 'carbonyl_forming_elimination']
    assert cleavages
    network.validate_event(cleavages[0])
    assert {_plain(product) for product in cleavages[0]['products']} == {'C=[OH+]', 'CO'}
    assert '10.1021/jp304495f' in cleavages[0]['evidence']['doi']
    assert '10.1021/cr60291a004' in cleavages[0]['evidence']['doi']

    chain = network.initial('COC[OH+]CO')
    unzip = [event for event in network.candidates((chain,))
             if event['rule_id'] == 'carbonyl_forming_elimination'
             and {_plain(product) for product in event['products']} == {'C=[OH+]', 'COCO'}]
    assert unzip
    network.validate_event(unzip[0])

    oxocarbenium = network.initial('C=[OH+]')
    water = network.initial('O')
    additions = [event for event in network.candidates((oxocarbenium, water))
                 if event['rule_id'] == 'nucleophilic_carbonyl_addition']
    assert additions
    network.validate_event(additions[0])
    assert _plain(additions[0]['products'][0]) == 'OC[OH2+]'

    acid = network.initial('[OH3+]')
    hemiacetal = network.initial('COCO')
    protonated = [event for event in network.candidates((acid, hemiacetal))
                  if event['rule_id'] == 'proton_transfer_hetero'
                  and any(_plain(product) == 'C[OH+]CO' for product in event['products'])]
    assert protonated
    longer = network.initial('COCOCO')
    protonated_end = [event for event in network.candidates((acid, longer))
                      if event['rule_id'] == 'proton_transfer_hetero'
                      and any(_plain(product) == 'COC[OH+]CO' for product in event['products'])]
    assert protonated_end
