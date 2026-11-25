"""Focused gates for the elementary-step revision."""
import sys
from pathlib import Path

from rdkit import Chem

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "mechanism"))

from disk_backend.src.chemical_state import assign_global_maps, parse_molecule
from disk_backend.src.ester_rules import EsterRules
from disk_backend.src.ionic_event_rules import generate as ionic_generate
from disk_backend.src.reaction_engine import UnifiedReactionNetwork
from disk_backend.src.thermal_pi_rules import generate as thermal_generate


def _families(smiles):
    network = UnifiedReactionNetwork(limit=64, allow_thermal=False)
    parent = network.initial(smiles)
    excited = next(event["product_tokens"][0] for event in network.excitation(parent)
                   if event["rule_id"] == "photo.absorption.carbonyl")
    return {event["rule_id"] for event in network.candidates((excited,))}


def test_beta_cleavage_requires_the_excited_carbonyl_and_a_stabilised_leaving_group():
    chloride = _families("CC(=O)CCl")
    assert "photo.excited_carbonyl_beta_cleavage" in chloride
    assert "photo.excited_carbonyl_alpha_cleavage" in chloride
    assert "photo.local_beta_scission" not in chloride
    assert "photo.excited_carbonyl_beta_cleavage" in _families("CC(=O)CCc1ccccc1")
    assert "photo.excited_carbonyl_beta_cleavage" in _families("CC(=O)CCC=C")
    assert "photo.excited_carbonyl_beta_cleavage" in _families("CC(=O)CCC(=O)C")
    for smiles in ("CC(=O)CF", "CC(=O)CC", "CC(=O)CC=C", "C=O"):
        assert "photo.excited_carbonyl_beta_cleavage" not in _families(smiles)
    network = UnifiedReactionNetwork(limit=64)
    ground = network.initial("CC(=O)CCl")
    assert not [event for event in network.candidates((ground,))
                if "excited_carbonyl" in event["rule_id"]]


def test_explicit_z_and_ring_locked_pericyclic_gates():
    def families(smiles):
        rule = EsterRules(smiles)
        return {edge["family"] for _, _, edge in thermal_generate(rule, rule.initial, rule.info(rule.initial))}

    assert "thermal 6pi electrocyclic" in families("C=C/C=C\\C=C")
    assert "thermal 6pi electrocyclic" not in families("C=CC=CC=C")
    assert "thermal 6pi electrocyclic" not in families("C=C/C=C/C=C")
    ring = EsterRules("C1C=CC=CC1")
    opening = [edge for _, _, edge in thermal_generate(ring, ring.initial, ring.info(ring.initial))
               if edge["family"] == "thermal 6pi electrocyclic"]
    assert opening and all(edge.get("source_ring_size") == 6 for edge in opening)
    assert "thermal 1,5 hydrogen sigmatropic shift" in families("C=C/C=C\\C")
    assert "thermal 1,5 hydrogen sigmatropic shift" not in families("C=C/C=C/C")
    assert "thermal 1,5 hydrogen sigmatropic shift" in families("CC1=CC=CC1")


def test_allylic_tertiary_heterolysis_and_not_primary_fluoride():
    def families(smiles, polar_medium):
        return {event["family"] for event in ionic_generate(
            assign_global_maps([smiles]), polar_medium=polar_medium)}

    family = "allylic or tertiary carbon–halogen heterolysis"
    assert family not in families("CC(C)(C)Cl", False)
    assert family not in families("C=CCCl", False)
    assert family in families("CC(C)(C)Cl", True)
    assert family in families("C=CCCl", True)
    assert family not in families("CCCCl", True)
    assert family not in families("CC(C)(C)F", True)
    pair = ionic_generate(assign_global_maps(["[Cl-]", "C[CH+]C"]))
    assert any(event["family"] == "halide beta-hydrogen abstraction" for event in pair)


def test_isolated_alkene_does_not_absorb_and_butadiene_does():
    network = UnifiedReactionNetwork(limit=32)
    assert network.excitation(network.initial("C=C")) == []
    butadiene = network.excitation(network.initial("C=CC=C"))
    assert butadiene
    assert all(event["rule_id"] == "photo.absorption.alkene" for event in butadiene)
    assert network.descriptor(butadiene[0]["product_tokens"][0])["spin"] == "S1/T1"


def _plain(smiles):
    molecule = parse_molecule(smiles)
    for atom in molecule.GetAtoms():
        atom.SetAtomMapNum(0)
    return Chem.MolToSmiles(molecule)


def _double_shifts(*smiles):
    network = UnifiedReactionNetwork(limit=128, atom_limit=180, allow_thermal=True, enable_ionic=False)
    tokens = tuple(network.initial(value) for value in smiles)
    events = [event for event in network.candidates(tokens)
              if event.get("rule_id") == "concerted.double_hydrogen_shift"]

    def graph(value):
        if isinstance(value, str) and value.startswith(("G|", "O|", "E|", "C|")):
            value = network.graph(value)
        return _plain(value)

    bags = {tuple(sorted(graph(value) for value in event["products"])) for event in events}
    return events, bags


def test_water_regenerates_in_carbonic_acid_decomposition():
    _, bags = _double_shifts("O=C(O)O", "O")
    assert ("O=C=O", "[H]O[H]", "[H]O[H]") in bags


def test_hcl_assists_allylic_chloride_and_is_regenerated():
    _, bags = _double_shifts("C=CC(C)Cl", "Cl")
    assert ("[H]C([H])=C([H])C([H])=C([H])[H]", "[H]Cl", "[H]Cl") in bags


def test_water_assisted_1_3_tautomer_and_a_side_branch():
    _, enol = _double_shifts("C=CO", "O")
    assert ("[H]C(=O)C([H])([H])[H]", "[H]O[H]") in enol
    # The ketone's second methyl is a side branch and is not on the six-atom path.
    _, acetone = _double_shifts("CC(=O)C", "O")
    assert ("[H]OC(=C([H])[H])C([H])([H])[H]", "[H]O[H]") in acetone


def test_cyclohexadiene_loses_h2_through_its_existing_ring():
    _, parent = _double_shifts("C1=CCC=CC1")
    assert ("[H][H]", "[H]c1c([H])c([H])c([H])c([H])c1[H]") in parent
    _, substituted = _double_shifts("CC1=CCC=CC1")
    assert ("[H][H]", "[H]c1c([H])c([H])c(C([H])([H])[H])c([H])c1[H]") in substituted


def test_seven_and_eight_atom_relays_are_not_double_shifts():
    # Neopentyl chloride has no beta hydrogen. Losing HCl would be a seven-atom relay.
    _, seven = _double_shifts("CC(C)(C)CCl", "Cl")
    assert seven == set()
    # The next saturated centre is eight atoms away from the chloride with one H–Cl partner.
    _, eight = _double_shifts("CC(C)(C)C(C)(C)CCl", "Cl")
    assert eight == set()
    _, chloromethane = _double_shifts("CCl", "Cl")
    assert chloromethane == set()


def test_declared_medium_offers_heterolysis_of_the_halide_by_itself():
    from disk_backend.src.mechanism_search import _set_polar_or_protic_medium

    network = UnifiedReactionNetwork(limit=32)
    halide = network.initial("C=CCCl")
    assert not any(event["rule_id"] == "c_halogen_heterolysis"
                   for event in network.candidates((halide,)))
    water = network.initial("O")
    _set_polar_or_protic_medium(network, {"conditions": {}}, (halide, water))
    wet = [event for event in network.candidates((halide,))
           if event["rule_id"] == "c_halogen_heterolysis"]
    assert wet
    network.validate_event(wet[0])
    declared = UnifiedReactionNetwork(limit=32)
    alone = declared.initial("CC(C)(C)Cl")
    _set_polar_or_protic_medium(declared, {"conditions": {"high_dielectric_solvent": True}}, (alone,))
    assert any(event["rule_id"] == "c_halogen_heterolysis" for event in declared.candidates((alone,)))
