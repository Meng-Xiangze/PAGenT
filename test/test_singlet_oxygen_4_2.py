"""Concerted [4+2] of explicit a¹Δg O2 with an s-cis-capable 1,3-diene."""
import sys
from pathlib import Path

from rdkit import Chem

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'mechanism'))

from disk_backend.src.chemical_state import electron_inventory, parse_molecule
from disk_backend.src.context_event_bridge import ContextEventBridge
from disk_backend.src.polymer_context import context_from_repeat_smiles
from disk_backend.src.reaction_engine import UnifiedReactionNetwork


RULE = 'singlet_oxygen_diene_4_2_cycloaddition'
DIOXINE = Chem.MolFromSmarts('[O]1-[O]-[C]-[C]=[C]-[C]-1')
EDIT_ORDERS = [(0, 1), (0, 1), (1, 2), (2, 1), (2, 1), (2, 1)]


def _events(smiles, term='a1Delta_g'):
    network = UnifiedReactionNetwork(limit=64, atom_limit=80)
    diene = network.initial(smiles)
    oxygen = network.initial('O=O', oxygen_term=term)
    events = [event for event in network.candidates((diene, oxygen)) if event['rule_id'] == RULE]
    return network, events


def _assert_endoperoxide(network, event, carbons):
    network.validate_event(event)
    assert event['oxygen_required_term'] == 'a1Delta_g'
    assert event['process_classification'] == 'elementary_candidate'
    assert event['family'] == 'singlet O2 diene [4+2] cycloaddition'
    assert event['evidence']['doi'] == [
        '10.1016/S0040-4020(01)86413-9', '10.1039/b111251c', '10.1021/ja010138x']
    assert sorted((edit['before'], edit['after']) for edit in event['physical_edits']) == EDIT_ORDERS
    assert not event['charge_edits'] and not event['radical_edits']
    assert electron_inventory(event['reactants']) == electron_inventory(event['products'])
    assert len(event['product_tokens']) == 1
    assert not event['product_tokens'][0].startswith('O|')
    product = parse_molecule(event['products'][0])
    assert Chem.GetFormalCharge(product) == 0
    assert not any(atom.GetNumRadicalElectrons() for atom in product.GetAtoms())
    assert sum(atom.GetSymbol() == 'C' for atom in product.GetAtoms()) == carbons
    assert sum(atom.GetSymbol() == 'O' for atom in product.GetAtoms()) == 2
    assert product.HasSubstructMatch(DIOXINE)


def test_cyclohexadiene_and_cyclopentadiene_give_the_endoperoxide():
    for smiles, carbons in (('C1=CC=CCC1', 6), ('C1=CCC=C1', 5)):
        network, events = _events(smiles)
        assert events, smiles
        for event in events:
            _assert_endoperoxide(network, event, carbons)


def test_butadiene_and_a_chain_diene_give_the_endoperoxide():
    network, events = _events('C=CC=C')
    assert events
    for event in events:
        _assert_endoperoxide(network, event, 4)
    network, events = _events('CCCC=CC=CCCC')
    assert events
    for event in events:
        _assert_endoperoxide(network, event, 10)
    # An explicit E,E label is not an s-trans lock of the central single bond.
    network, events = _events(r'C/C=C/C=C/C')
    assert events
    for event in events:
        _assert_endoperoxide(network, event, 6)


def test_explicit_s_trans_label_blocks_the_step():
    from disk_backend.src.singlet_oxygen_rules import singlet_oxygen_specs

    diene = Chem.AddHs(Chem.MolFromSmiles('C=CC=C'))
    bond = diene.GetBondBetweenAtoms(1, 2)
    bond.SetStereoAtoms(0, 3)
    bond.SetStereo(Chem.BondStereo.STEREOTRANS)
    oxygen = Chem.MolFromSmiles('O=O')
    offset = 1
    for molecule in (diene, oxygen):
        for atom in molecule.GetAtoms():
            atom.SetAtomMapNum(offset)
            offset += 1
    specs = singlet_oxygen_specs([diene, oxygen], oxygen_term='a1Delta_g')
    assert not any(spec['rule_id'] == RULE for spec in specs)
    assert any(spec['rule_id'] == 'singlet_oxygen_perepoxide_addition' for spec in specs)


def test_triplet_oxygen_does_not_add():
    for smiles in ('C1=CC=CCC1', 'C=CC=C', 'CCCC=CC=CCCC'):
        _, events = _events(smiles, 'X3Sigma_g-')
        assert events == [], smiles


def test_s_trans_ring_locks_and_non_dienes_are_rejected():
    for smiles in ('C=C1C=CCCC1', 'C1=C2CCCC=C2CCC1', 'CC=CCC=CC', 'c1ccccc1', 'C=CC=C[CH2]'):
        _, events = _events(smiles)
        assert events == [], smiles
    # Both termini outside a small ring: 1,2-dimethylenecyclohexane stays s-cis.
    network, events = _events('C=C1CCCCC1=C')
    assert events
    for event in events:
        _assert_endoperoxide(network, event, 8)


def test_chain_repeat_uses_the_same_local_rule():
    bridge = ContextEventBridge(UnifiedReactionNetwork(limit=64, atom_limit=180))
    oxygen = bridge.initial('O=O', oxygen_term='a1Delta_g')
    polymer = bridge.initial(context_from_repeat_smiles(
        '[*:1]CC=CC=CC[*:2]', minimum_repeats=1, atom_budget=180,
        reserved_maps=bridge.network.initial_maps))
    found = [event for event in bridge.candidates((polymer, oxygen)) if event['rule_id'] == RULE]
    frontier = [polymer]
    for _ in range(2):
        if found:
            break
        following = []
        for current in frontier:
            for edge in bridge.candidates((current, oxygen)):
                if edge.get('event_kind') != 'context_expansion':
                    continue
                for token in edge['product_tokens']:
                    if token.startswith('C|'):
                        following.append(token)
                        found.extend(event for event in bridge.candidates((token, oxygen))
                                     if event['rule_id'] == RULE)
        frontier = following
    assert found
    bridge.validate_event(found[0])
    assert found[0]['oxygen_required_term'] == 'a1Delta_g'
