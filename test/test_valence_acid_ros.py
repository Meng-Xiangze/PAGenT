"""Local acid-base and reactive oxygen behaviour through the public network."""
import sys
from pathlib import Path

from rdkit import Chem

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'mechanism'))
from disk_backend.src.reaction_engine import UnifiedReactionNetwork
from disk_backend.src.ionic_event_rules import _proton_transfers
from disk_backend.src.acid_base_reference import acidity_site


def transfers(network, *tokens):
    return [event for event in network.candidates(tokens)
            if event['family'] == 'proton transfer']


def test_aqueous_reference_keeps_hydrogen_transfer_direction_distinct_from_barrier():
    network = UnifiedReactionNetwork(limit=512)
    water, ammonia = network.initial('O'), network.initial('N')
    events = transfers(network, water, ammonia)
    assert events
    for event in events:
        network.validate_event(event)
        assert event['proton_transfer_assessment']['direction'] == 'disfavored'
        assert event['proton_transfer_assessment']['acceptor_conjugate_acid']['source']
        assert event['activation']['value_kJ_mol'] is None
        assert sorted(edit['after'] - edit['before'] for edit in event['charge_edits']) == [-1, 1]
        assert not event['radical_edits']

    acid, amine = network.initial('CC(=O)O'), network.initial('CN')
    favorable = transfers(network, acid, amine)
    assert any(e['proton_transfer_assessment']['direction'] == 'favored' for e in favorable)
    for event in favorable:
        network.validate_event(event)


def test_amine_acidity_prior_excludes_hetero_substituted_amine():
    for smiles in ('NCC(F)(F)F', 'NC(=O)C', 'Nc1ccccc1'):
        molecule = Chem.AddHs(Chem.MolFromSmiles(smiles))
        nitrogen = next(atom for atom in molecule.GetAtoms() if atom.GetSymbol() == 'N')
        assert acidity_site(nitrogen, base=True) is None


def test_unknown_neutral_pairs_do_not_gain_a_spontaneous_ion_channel():
    network = UnifiedReactionNetwork(limit=512)
    # Carbonyl oxygen has no applicable conjugate-acid reference in this
    # model, so water alone does not make an arbitrary separated ion pair.
    water, ester = network.initial('O'), network.initial('CC(=O)OC')
    assert not transfers(network, water, ester)


def test_intramolecular_proton_transfer_has_no_ring_size_cutoff():
    five = Chem.AddHs(Chem.MolFromSmiles('[O-]CCO'))
    six = Chem.AddHs(Chem.MolFromSmiles('[O-]CCCO'))
    seven = Chem.AddHs(Chem.MolFromSmiles('[O-]CCCCO'))
    assert list(_proton_transfers(five, set()))
    assert list(_proton_transfers(six, set()))
    assert list(_proton_transfers(seven, set()))


def test_superoxide_explicit_deuteron_and_oxygen_isotopes_are_preserved():
    network = UnifiedReactionNetwork(limit=512)
    superoxide = network.initial('[18O-][16O]')
    donor = network.initial('[2H][OH2+]')
    assert not transfers(network, superoxide)
    events = transfers(network, superoxide, donor)
    assert events
    deuterated = []
    for event in events:
        network.validate_event(event)
        assert event['reactive_oxygen_identity'] == 'superoxide'
        assert not event['radical_edits']
        for token in event['product_tokens']:
            descriptor = network.descriptor(token)
            if any(oxygen['identity'] == 'hydroperoxyl'
                   for oxygen in descriptor.get('reactive_oxygen', [])):
                molecule = Chem.MolFromSmiles(network.graph(token))
                isotope_set = {atom.GetIsotope() for atom in molecule.GetAtoms()}
                assert {16, 18} <= isotope_set
                if 2 in isotope_set:
                    deuterated.append(token)
    assert deuterated


def test_dioxygen_states_remain_distinct_for_ene_reaction():
    for drawing in ('[18O]=[16O]', '[18O][16O]'):
        network = UnifiedReactionNetwork(limit=512)
        alkene = network.initial('CC=CC')
        singlet = network.initial(drawing, oxygen_term='a1Delta_g')
        triplet = network.initial(drawing, oxygen_term='X3Sigma_g-')
        assert network.descriptor(singlet)['term'] == 'a1Delta_g'
        assert network.descriptor(triplet)['term'] == 'X3Sigma_g-'
        singlet_events = network.candidates((alkene, singlet))
        triplet_events = network.candidates((alkene, triplet))
        ene = [event for event in singlet_events if event['rule_id'] == 'singlet_oxygen_perepoxide_addition']
        assert ene
        for event in ene:
            network.validate_event(event)
            assert event['oxygen_required_term'] == 'a1Delta_g'
            product = Chem.MolFromSmiles(event['products'][0])
            assert {atom.GetIsotope() for atom in product.GetAtoms() if atom.GetSymbol() == 'O'} == {16, 18}
        assert not any(event['rule_id'] == 'singlet_oxygen_perepoxide_addition' for event in triplet_events)


def test_radical_capture_keeps_oxygen_term_and_isotopes():
    for term, family in [('X3Sigma_g-', 'triplet O2 radical capture'),
                         ('a1Delta_g', 'singlet O2 radical capture')]:
        _check_capture_drawings(term, family)


def _check_capture_drawings(term, family):
    for drawing in ('[18O]=[16O]', '[18O][16O]'):
        network = UnifiedReactionNetwork(limit=512)
        radical = network.initial('[CH3]')
        oxygen = network.initial(drawing, oxygen_term=term)
        assert network.descriptor(oxygen)['term'] == term
        oxygen_maps = {atom.GetAtomMapNum() for atom in
                       Chem.MolFromSmiles(network.graph(oxygen)).GetAtoms()}
        events = network.candidates((radical, oxygen))
        assert events
        assert all(event['family'] == family for event in events)
        for event in events:
            network.validate_event(event)
            assert event['oxygen_required_term'] == term
            if term == 'a1Delta_g':
                assert event['photons'] == 0
                assert event['energy']['dH_state_aware_kJ_mol'] is None
            product = Chem.MolFromSmiles(event['products'][0])
            oxygen_atoms = [atom for atom in product.GetAtoms() if atom.GetSymbol() == 'O']
            assert {atom.GetIsotope() for atom in oxygen_atoms} == {16, 18}
            assert {atom.GetAtomMapNum() for atom in oxygen_atoms} == oxygen_maps
            assert sum(atom.GetNumRadicalElectrons() for atom in product.GetAtoms()) == 1
        if drawing == '[18O][16O]':
            assert network.descriptor(oxygen)['input_oxygen_representation']['change'] == 'oxygen_Lewis_drawing'


def test_triplet_h_abstraction_and_oxygen_state_gates():
    for drawing in ('[18O]=[16O]', '[18O][16O]'):
        network = UnifiedReactionNetwork(limit=512)
        methane = network.initial('C')
        triplet = network.initial(drawing, oxygen_term='X3Sigma_g-')
        events = network.candidates((methane, triplet))
        assert any(event['family'] == 'triplet O2 H abstraction' for event in events)
        assert all(event['oxygen_required_term'] == 'X3Sigma_g-' for event in events)
        for event in events:
            network.validate_event(event)
        radical = network.initial('[CH3]')
        singlet = network.initial(drawing, oxygen_term='a1Delta_g')
        assert not network.candidates((methane, singlet))
        for term in ('unknown', 'b1Sigma_g+'):
            oxygen = network.initial(drawing, oxygen_term=term)
            assert network.descriptor(oxygen)['term'] == term
            assert not network.candidates((radical, oxygen))


def test_new_oxygen_keeps_replayed_graph_and_unknown_term():
    network = UnifiedReactionNetwork(limit=512)
    silicon_radical = network.initial('[SiH3]')
    hydroperoxyl = network.initial('[O]O')
    events = [event for event in network.candidates((silicon_radical, hydroperoxyl))
              if event['family'] == 'H atom abstraction']
    assert events
    event = events[0]
    network.validate_event(event)
    oxygen = next(token for token in event['product_tokens'] if token.startswith('O|'))
    assert network.descriptor(oxygen)['term'] == 'unknown'
    product = Chem.MolFromSmiles(network.graph(oxygen))
    assert product.GetBondWithIdx(0).GetBondTypeAsDouble() == 1
    assert sum(atom.GetNumRadicalElectrons() for atom in product.GetAtoms()) == 2
