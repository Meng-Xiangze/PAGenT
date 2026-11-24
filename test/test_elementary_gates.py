"""Focused gates for the elementary-step revision."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "mechanism"))

from disk_backend.src.chemical_state import assign_global_maps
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

    assert "thermal 6pi electrocyclic closure" in families("C=C/C=C\\C=C")
    assert "thermal 6pi electrocyclic closure" not in families("C=CC=CC=C")
    assert "thermal 6pi electrocyclic closure" not in families("C=C/C=C/C=C")
    assert "thermal 1,5 hydrogen sigmatropic shift" in families("C=C/C=C\\C")
    assert "thermal 1,5 hydrogen sigmatropic shift" not in families("C=C/C=C/C")
    assert "thermal 1,5 hydrogen sigmatropic shift" in families("CC1=CC=CC1")


def test_allylic_tertiary_heterolysis_and_not_primary_fluoride():
    def families(smiles):
        return {event["family"] for event in ionic_generate(assign_global_maps([smiles]))}

    assert "allylic or tertiary carbon–halogen heterolysis" in families("CC(C)(C)Cl")
    assert "allylic or tertiary carbon–halogen heterolysis" in families("C=CCCl")
    assert "allylic or tertiary carbon–halogen heterolysis" not in families("CCCCl")
    assert "allylic or tertiary carbon–halogen heterolysis" not in families("CC(C)(C)F")
    pair = ionic_generate(assign_global_maps(["[Cl-]", "C[CH+]C"]))
    assert any(event["family"] == "halide beta-hydrogen abstraction" for event in pair)


def test_isolated_alkene_does_not_absorb_and_butadiene_does():
    network = UnifiedReactionNetwork(limit=32)
    assert network.excitation(network.initial("C=C")) == []
    butadiene = network.excitation(network.initial("C=CC=C"))
    assert butadiene
    assert all(event["rule_id"] == "photo.absorption.alkene" for event in butadiene)
    assert network.descriptor(butadiene[0]["product_tokens"][0])["spin"] == "S1/T1"
