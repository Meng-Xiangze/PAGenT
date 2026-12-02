"""Stepwise singlet-oxygen ene and persulfoxide protic trapping."""
import sys
from pathlib import Path

from rdkit import Chem

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'mechanism'))

from disk_backend.src.chemical_state import (ChemicalStateError, connected_metadata,
                                            electron_inventory, normalize_ordinary_pairs,
                                            parse_molecule, validate_molecule)
from disk_backend.src.reaction_engine import UnifiedReactionNetwork


WITHDRAWN = {
    'singlet_oxygen.singlet_O2_ene_hydroperoxide_candidate',
    'ros.persulfoxide_protic_solvent_addition',
}


def _plain(smiles):
    molecule = parse_molecule(smiles)
    for atom in molecule.GetAtoms():
        atom.SetAtomMapNum(0)
    return Chem.MolToSmiles(Chem.RemoveHs(molecule))


def test_butene_singlet_oxygen_gives_a_perepoxide_then_the_hydroperoxide():
    network = UnifiedReactionNetwork(limit=64, atom_limit=80)
    alkene = network.initial('CC=CC')
    singlet = network.initial('O=O', oxygen_term='a1Delta_g')
    triplet = network.initial('O=O', oxygen_term='X3Sigma_g-')
    singlet_ids = {event['rule_id'] for event in network.candidates((alkene, singlet))}
    triplet_ids = {event['rule_id'] for event in network.candidates((alkene, triplet))}
    assert 'singlet_oxygen_perepoxide_addition' in singlet_ids
    assert not singlet_ids & WITHDRAWN
    assert 'singlet_oxygen_perepoxide_addition' not in triplet_ids

    addition = next(event for event in network.candidates((alkene, singlet))
                    if event['rule_id'] == 'singlet_oxygen_perepoxide_addition')
    network.validate_event(addition)
    assert addition['oxygen_required_term'] == 'a1Delta_g'
    assert addition['process_classification'] == 'elementary_candidate'
    assert electron_inventory(addition['reactants']) == electron_inventory(addition['products'])
    perepoxide = addition['product_tokens'][0]
    graph = network.graph(perepoxide)
    assert connected_metadata(graph)[0]['documented_charge_separation'] == 'perepoxide'
    validate_molecule(graph)
    molecule = parse_molecule(graph)
    assert Chem.GetFormalCharge(molecule) == 0
    assert sorted(atom.GetFormalCharge() for atom in molecule.GetAtoms() if atom.GetFormalCharge()) == [-1, 1]

    abstractions = [event for event in network.candidates((perepoxide,))
                    if event['rule_id'] == 'perepoxide_allylic_hydrogen_abstraction']
    assert abstractions
    assert not {event['rule_id'] for event in network.candidates((perepoxide,))} & WITHDRAWN
    network.validate_event(abstractions[0])
    assert electron_inventory(abstractions[0]['reactants']) == electron_inventory(abstractions[0]['products'])
    product = parse_molecule(abstractions[0]['products'][0])
    assert _plain(abstractions[0]['products'][0]) == 'C=CC(C)OO'
    assert product.HasSubstructMatch(Chem.MolFromSmarts('C=C[C][O][O]'))
    assert not any(atom.GetFormalCharge() for atom in product.GetAtoms())


def test_zwitterion_states_keep_charge():
    validate_molecule('CC1C(C)[O+]1[O-]')
    for smiles in ('[NH3+]CC(=O)[O-]', 'C[O+](C)[O-]'):
        mol = parse_molecule(smiles)
        charge = sum(atom.GetFormalCharge() for atom in mol.GetAtoms())
        try:
            validate_molecule(smiles)
        except ChemicalStateError:
            paired = normalize_ordinary_pairs(mol)
            assert charge == sum(atom.GetFormalCharge() for atom in paired['mol'].GetAtoms())
            validate_molecule(paired['mol'])


def test_persulfoxide_and_methanol_reach_the_sulfurane_in_two_steps():
    network = UnifiedReactionNetwork(limit=64, atom_limit=80)
    sulfide, oxygen = network.initial('CSC'), network.initial('O=O', oxygen_term='a1Delta_g')
    formed = next(event for event in network.candidates((sulfide, oxygen))
                  if 'persulfoxide addition' in event['family'])
    network.validate_event(formed)
    persulfoxide = formed['product_tokens'][0]
    methanol = network.initial('CO')
    first = network.candidates((persulfoxide, methanol))
    assert not {event['rule_id'] for event in first} & WITHDRAWN
    transfer = next(event for event in first if event['rule_id'] == 'proton_transfer_hetero'
                    and any('S+' in network.graph(token) or '[S+' in network.graph(token)
                            for token in event['product_tokens']))
    network.validate_event(transfer)
    sulfonium = next(token for token in transfer['product_tokens'] if 'S' in network.graph(token))
    alkoxide = next(token for token in transfer['product_tokens'] if token != sulfonium)
    assert 'O-' in network.graph(alkoxide) or '[O-]' in network.graph(alkoxide)
    additions = [event for event in network.candidates((sulfonium, alkoxide))
                 if event['rule_id'] == 'hydroperoxysulfonium_alkoxide_addition']
    assert len(additions) == 1
    assert not {event['rule_id'] for event in network.candidates((sulfonium, alkoxide))} & WITHDRAWN
    network.validate_event(additions[0])
    assert electron_inventory(additions[0]['reactants']) == electron_inventory(additions[0]['products'])
    sulfurane = additions[0]['products'][0]
    validate_molecule(sulfurane)
    molecule = parse_molecule(sulfurane)
    sulfur = next(atom for atom in molecule.GetAtoms() if atom.GetSymbol() == 'S')
    assert sulfur.GetFormalCharge() == 0 and sulfur.GetDegree() == 4
    assert Chem.GetFormalCharge(molecule) == 0
    assert molecule.HasSubstructMatch(Chem.MolFromSmarts('[S]([C])([C])([O][O])[O][C]'))
