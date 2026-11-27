"""Photo-Fries coupling, dienone proton transfers, HF elimination, and ester beta cleavage."""
import json
import sys
from pathlib import Path

from rdkit import Chem

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "mechanism"))

from disk_backend.src.chemical_state import assign_global_maps, parse_molecule
from disk_backend.src.generic_radical_rules import generate as radical_generate
from disk_backend.src.reaction_engine import UnifiedReactionNetwork

ORTHO = "CC(=O)C1C=CC=CC1=O"
PARA = "CC(=O)C1C=CC(=O)C=C1"
ORTHO_PHENOL = "CC(=O)c1ccccc1O"
PARA_PHENOL = "CC(=O)c1ccc(O)cc1"
CUMULENE = {"CC(=O)C1C=CC=C=C1O", "CC(=O)C1C=C=C(O)C=C1"}


def _plain(network, token, *, keep_hydrogens=False):
    mol = parse_molecule(network.graph(token))
    for atom in mol.GetAtoms():
        atom.SetAtomMapNum(0)
    if not keep_hydrogens:
        mol = Chem.RemoveHs(mol)
    return Chem.MolToSmiles(mol)


def _products(network, event, **kwargs):
    return tuple(_plain(network, token, **kwargs) for token in event["product_tokens"])


def _phenol(smiles):
    return smiles in {ORTHO_PHENOL, PARA_PHENOL}


def test_dienone_alone_is_not_rearomatized_and_ring_h_shifts_are_absent():
    network = UnifiedReactionNetwork(limit=80, atom_limit=200, allow_thermal=True)
    for smiles in (ORTHO, PARA):
        events = network.candidates((network.initial(smiles),))
        products = {item for event in events for item in _products(network, event)}
        assert ORTHO_PHENOL not in products
        assert PARA_PHENOL not in products
        assert not (products & CUMULENE)
        assert not [event for event in events if event["rule_id"] == "proton_transfer_dienone_ch"]
    phenoxy = network.candidates((network.initial("[O]c1ccccc1"),))
    assert not [event for event in phenoxy
                if event["family"] in ("intramolecular H migration", "1,3-hydrogen tautomerization")]
    vinyl = network.candidates((network.initial("C=CO"),))
    assert any(event["family"] == "1,3-hydrogen tautomerization" and "CC=O" in _products(network, event)
               for event in vinyl)


def test_rearomatization_is_two_proton_transfers_with_an_external_partner():
    network = UnifiedReactionNetwork(limit=120, atom_limit=240, allow_thermal=True)
    water = network.initial("O")
    for smiles, phenol in ((ORTHO, ORTHO_PHENOL), (PARA, PARA_PHENOL)):
        events = network.candidates((network.initial(smiles), water))
        assert not any(_phenol(item) for event in events for item in _products(network, event))
        first = [event for event in events if event["rule_id"] in
                 ("proton_transfer_hetero", "proton_transfer_dienone_ch")]
        assert {event["rule_id"] for event in first} == {
            "proton_transfer_hetero", "proton_transfer_dienone_ch"}
        reached = []
        for event in first:
            for follow in network.candidates(tuple(event["product_tokens"])):
                if phenol in _products(network, follow):
                    reached.append(follow["rule_id"])
        assert "proton_transfer_hetero" in reached
        assert "proton_transfer_dienone_ch" in reached
    # Phenol and H3O+ are real partners. Neither rearomatizes the dienone in one step.
    for partner in ("Oc1ccccc1", "[OH3+]"):
        events = network.candidates((network.initial(ORTHO), network.initial(partner)))
        assert not any(ORTHO_PHENOL in _products(network, event) for event in events)
        assert any(ORTHO_PHENOL in _products(network, follow)
                   for event in events if event["rule_id"].startswith("proton_transfer")
                   for follow in network.candidates(tuple(event["product_tokens"])))


def test_photo_fries_couples_at_ortho_and_para_without_a_photon():
    network = UnifiedReactionNetwork(limit=80, atom_limit=200, allow_thermal=True)
    events = network.candidates((network.initial("[O]c1ccccc1"), network.initial("C[C](=O)")))
    fries = [event for event in events if event["rule_id"] == "radical.photo_fries_recombination"]
    assert {item for event in fries for item in _products(network, event)} == {ORTHO, PARA}
    assert all(event.get("photons", 0) == 0 for event in fries)
    assert any(event["rule_id"] == "legacy.radical_recombination"
               and "CC(=O)Oc1ccccc1" in _products(network, event) for event in events)
    same = network.candidates((network.initial("[C](=O)CCCc1ccc([O])cc1"),))
    coupled = [event for event in same if event["rule_id"] == "radical.photo_fries_recombination"]
    assert coupled
    assert all(event.get("photons", 0) == 0 for event in coupled)
    assert not any(_phenol(item) for event in coupled for item in _products(network, event))


def test_phenoxy_does_not_abstract_its_own_ring_hydrogen():
    bare = radical_generate(assign_global_maps("[O]c1ccccc1"))
    assert not [event for event in bare if event["family"] == "H atom abstraction"]
    mixed = radical_generate(assign_global_maps(["[O]c1ccccc1", "C"]))
    assert any(event["family"] == "H atom abstraction" for event in mixed)


def test_pvdf_repeat_unit_eliminates_hf_only_when_pyrolysis_is_declared():
    smiles = "CC(F)(F)CC(F)(F)C"
    pyro = UnifiedReactionNetwork(limit=40, atom_limit=180, gas_phase_pyrolysis=True)
    events = pyro.candidates((pyro.initial(smiles),))
    hf = [event for event in events if event["family"] == "neutral beta-HF elimination"]
    assert hf
    assert all(event["rule_id"] == "concerted.neutral_beta-HF_elimination" for event in hf)
    assert any("C=C(F)" in "".join(_products(pyro, event)) for event in hf)

    def symbols(token):
        return sorted(atom.GetSymbol() for atom in parse_molecule(pyro.graph(token)).GetAtoms())

    assert any(symbols(token) == ["F", "H"] for event in hf for token in event["product_tokens"])
    cold = UnifiedReactionNetwork(limit=40, atom_limit=180, gas_phase_pyrolysis=False)
    assert not [event for event in cold.candidates((cold.initial(smiles),))
                if event["family"] == "neutral beta-HF elimination"]
    wet = UnifiedReactionNetwork(limit=40, atom_limit=160)
    fluoride = wet.candidates((wet.initial("CC(C)(C)F"), wet.initial("O")))
    assert not [event for event in fluoride if "heterolysis" in event["family"]]


def test_excited_ester_and_carbonate_enumerate_alpha_and_beta_together():
    network = UnifiedReactionNetwork(limit=80, allow_thermal=False)
    for smiles in ("CC(=O)Oc1ccccc1", "c1ccccc1OC(=O)Oc2ccccc2"):
        parent = network.initial(smiles)
        excited = next(event["product_tokens"][0] for event in network.excitation(parent)
                       if event["rule_id"] == "photo.absorption.carbonyl")
        events = network.candidates((excited,))
        ids = {event["rule_id"] for event in events}
        assert "photo.excited_carbonyl_alpha_cleavage" in ids
        assert "photo.excited_carbonyl_beta_cleavage" in ids
        beta = [event for event in events if event["rule_id"] == "photo.excited_carbonyl_beta_cleavage"]
        assert any("[c]1ccccc1" in _products(network, event) for event in beta)
        ground = network.candidates((parent,))
        assert not [event for event in ground if "excited_carbonyl" in event["rule_id"]]
    library = json.loads((Path(__file__).resolve().parents[1]
                          / "workbench/polymer_pathway_ui/rule_library.json").read_text())
    for entry in library["entries"]:
        if {"excited carbonyl alpha cleavage", "excited carbonyl beta cleavage"} & set(entry["aliases"]):
            text = json.dumps(entry["human"], ensure_ascii=False) + json.dumps(entry["model_prompt"], ensure_ascii=False)
            assert "favour" not in text.lower()
            assert "有利" not in text
