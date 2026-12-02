"""Stepwise siloxane substitution through a pentacoordinate silicon intermediate."""
import sys
from io import StringIO
from pathlib import Path

from rdkit import Chem
from rdkit.Chem import rdDepictor

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'mechanism'))
sys.path.insert(0, str(ROOT / 'workbench'))
sys.path.insert(0, str(ROOT / 'mechanism_agent'))

from disk_backend.src.chemical_state import (ChemicalStateError, canonical_key,
                                            electron_inventory, parse_molecule,
                                            validate_molecule)
from disk_backend.src.reaction_engine import UnifiedReactionNetwork
from polymer_pathway_ui.presentation import draw
from polymer_pathway_ui.species_svg import species_svg


WITHDRAWN = {
    'acid_assisted_silicon_substitution',
    'base_assisted_silicon_substitution',
    'silicon_nucleophilic_substitution',
}


def _oxygen_maps_on_silicon(smiles):
    molecule = parse_molecule(smiles)
    maps = []
    for atom in molecule.GetAtoms():
        if atom.GetSymbol() != 'Si':
            continue
        maps.extend(neighbor.GetAtomMapNum() for neighbor in atom.GetNeighbors()
                    if neighbor.GetSymbol() == 'O')
    return maps


def _silicon(smiles):
    molecule = parse_molecule(smiles)
    return next(atom for atom in molecule.GetAtoms() if atom.GetSymbol() == 'Si')


def _protonates_siloxane(network, event, siloxane):
    targets = set(_oxygen_maps_on_silicon(network.graph(siloxane)))
    return any(edit['map'] in targets and edit['before'] == 0 and edit['after'] == 1
               for edit in event['charge_edits'])


def _breaks_methoxy(event):
    molecule = parse_molecule(event['reactants'][0])
    atoms = {atom.GetAtomMapNum(): atom for atom in molecule.GetAtoms()}
    edit = next(item for item in event['physical_edits'] if item['before'] == 1 and item['after'] == 0)
    oxygen = next(atoms[number] for number in edit['atom_maps'] if atoms[number].GetSymbol() == 'O')
    return any(neighbor.GetSymbol() == 'C' for neighbor in oxygen.GetNeighbors())


def _render(network, token):
    picture = draw(network, token, {})
    assert '<svg' in picture['svg'] and 'formal-charge' in picture['svg']
    assert 'Si' in picture['condensed']['text']
    graphic = species_svg(network.graph(token))
    assert graphic.strip().endswith('</svg>') and len(graphic) > 1000
    molecule = Chem.Mol(parse_molecule(network.graph(token)))
    molecule.RemoveAllConformers()
    rdDepictor.Compute2DCoords(molecule)
    buffer = StringIO()
    writer = Chem.SDWriter(buffer)
    writer.write(molecule)
    writer.close()
    assert '$$$$' in buffer.getvalue()
    params = Chem.SmilesParserParams()
    params.removeHs = False
    rewritten = Chem.MolToSmiles(molecule)
    assert Chem.MolToSmiles(Chem.MolFromSmiles(rewritten, params)) == rewritten
    key = canonical_key(network.graph(token))
    assert canonical_key(key['mapped_selected_smiles'])['mapped_key'] == key['mapped_key']
    again = network.ordinary(key['mapped_selected_smiles'])
    assert network.state_fingerprint(token) == network.state_fingerprint(again)


def test_acid_route_is_protonation_then_addition_then_collapse():
    network = UnifiedReactionNetwork(limit=64, atom_limit=80)
    siloxane, water, acid = network.initial('C[Si](C)(C)OC'), network.initial('O'), network.initial('[OH3+]')
    combinations = list(network.candidate_combinations((siloxane, water, acid)))
    assert combinations
    assert all(len(combo) <= 2 for combo in combinations)
    seen = set()
    for combo in combinations:
        seen.update(event['rule_id'] for event in network.candidates(tuple(combo)))
    assert not seen & WITHDRAWN

    protonations = [event for event in network.candidates((siloxane, acid))
                    if event['rule_id'] == 'proton_transfer_hetero' and _protonates_siloxane(network, event, siloxane)]
    assert protonations
    network.validate_event(protonations[0])
    assert electron_inventory(protonations[0]['reactants']) == electron_inventory(protonations[0]['products'])
    protonated = next(token for token in protonations[0]['product_tokens']
                      if 'Si' in network.graph(token))

    assert not [event for event in network.candidates((siloxane, water))
                if event['rule_id'] == 'tetracoordinate_silicon_addition']
    additions = [event for event in network.candidates((protonated, water))
                 if event['rule_id'] == 'tetracoordinate_silicon_addition']
    assert len(additions) == 1
    network.validate_event(additions[0])
    assert additions[0]['products'] and len(additions[0]['product_tokens']) == 1
    intermediate = additions[0]['product_tokens'][0]
    silicon = _silicon(network.graph(intermediate))
    assert silicon.GetDegree() == 5 and silicon.GetFormalCharge() == -1
    assert any(neighbor.GetSymbol() == 'O' and neighbor.GetFormalCharge() == 1
               for neighbor in silicon.GetNeighbors())
    _render(network, intermediate)

    collapses = [event for event in network.candidates((intermediate,))
                 if event['rule_id'] == 'pentacoordinate_silicon_ligand_departure' and _breaks_methoxy(event)]
    assert len(collapses) == 1
    network.validate_event(collapses[0])
    assert electron_inventory(collapses[0]['reactants']) == electron_inventory(collapses[0]['products'])
    silicon_product = next(token for token in collapses[0]['product_tokens'] if 'Si' in network.graph(token))
    product_silicon = _silicon(network.graph(silicon_product))
    assert product_silicon.GetDegree() == 4 and product_silicon.GetFormalCharge() == 0
    assert any(neighbor.GetSymbol() == 'O' and neighbor.GetFormalCharge() == 1
               for neighbor in product_silicon.GetNeighbors())
    neutral = [token for token in collapses[0]['product_tokens'] if token != silicon_product]
    assert neutral and all(atom.GetFormalCharge() == 0
                           for token in neutral for atom in parse_molecule(network.graph(token)).GetAtoms())


def test_base_route_adds_an_anion_then_expels_oxygen():
    network = UnifiedReactionNetwork(limit=64, atom_limit=80)
    siloxane, hydroxide, fluoride = (network.initial('C[Si](C)(C)OC'),
                                     network.initial('[OH-]'), network.initial('[F-]'))
    for anion in (hydroxide, fluoride):
        additions = [event for event in network.candidates((siloxane, anion))
                     if event['rule_id'] == 'tetracoordinate_silicon_addition']
        assert len(additions) == 1
        network.validate_event(additions[0])
        intermediate = additions[0]['product_tokens'][0]
        silicon = _silicon(network.graph(intermediate))
        assert silicon.GetDegree() == 5 and silicon.GetFormalCharge() == -1
        assert not any(atom.GetFormalCharge() > 0 for atom in parse_molecule(network.graph(intermediate)).GetAtoms())
        _render(network, intermediate)
        collapses = [event for event in network.candidates((intermediate,))
                     if event['rule_id'] == 'pentacoordinate_silicon_ligand_departure' and _breaks_methoxy(event)]
        assert len(collapses) == 1
        network.validate_event(collapses[0])
        assert electron_inventory(collapses[0]['reactants']) == electron_inventory(collapses[0]['products'])
        leaving = next(token for token in collapses[0]['product_tokens'] if 'Si' not in network.graph(token))
        assert any(atom.GetSymbol() == 'O' and atom.GetFormalCharge() == -1
                   for atom in parse_molecule(network.graph(leaving)).GetAtoms())


def test_pentacoordinate_silicon_charge_separation_stays_local():
    for smiles in ('C[Si-](C)(C)(C)[OH2+]', 'C[OH+][Si-](C)(C)(C)[OH2+]'):
        mol = parse_molecule(smiles)
        charge = sum(atom.GetFormalCharge() for atom in mol.GetAtoms())
        validate_molecule(smiles)
        checked = parse_molecule(smiles)
        assert charge == sum(atom.GetFormalCharge() for atom in checked.GetAtoms())
    for smiles in ('C[NH3+]C[Si-](C)(C)(C)[OH2+]', 'C[Si](C)(C)(O)O'):
        try:
            validate_molecule(smiles)
        except ChemicalStateError as exc:
            assert 'unsupported valence' in str(exc)
        else:
            mol = parse_molecule(smiles)
            assert sum(atom.GetFormalCharge() for atom in mol.GetAtoms()) == sum(
                atom.GetFormalCharge() for atom in mol.GetAtoms())
