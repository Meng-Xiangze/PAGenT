"""Resonance drawings, dienone rearomatization, and nitrile cyclization."""
import time
import sys
from pathlib import Path

from rdkit import Chem

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "mechanism"))

from disk_backend.src.chemical_state import canonical_key, parse_molecule
from disk_backend.src.reaction_engine import UnifiedReactionNetwork
from disk_backend.src.resonance import enumerate_resonance, matching_forms


def _radicals(form):
    return tuple(sorted(atom.GetSymbol() for atom in form.GetAtoms()
                        if atom.GetNumRadicalElectrons()))


def _charges(form):
    return tuple(sorted((atom.GetSymbol(), atom.GetFormalCharge())
                        for atom in form.GetAtoms() if atom.GetFormalCharge()))


def _plain(network, token):
    mol = parse_molecule(network.graph(token))
    for atom in mol.GetAtoms():
        atom.SetAtomMapNum(0)
    return Chem.MolToSmiles(Chem.RemoveHs(mol))


def test_resonance_counts_for_common_drawings():
    expected = {
        "[O]c1ccccc1": (4, ("O",), ("C",), ("C",), ("C",)),
        "C=C[CH2]": (2, ("C",), ("C",)),
        "CC=C[CH2]": (2, ("C",), ("C",)),
        "[CH2]c1ccccc1": (4, ("C",), ("C",), ("C",), ("C",)),
        "C=C[O-]": (2, (), ()),
        "CC(=O)[O-]": (2, (), ()),
        "[O]C=C": (2, ("O",), ("C",)),
        "C[C](=O)": (2, ("C",), ("O",)),
        "C=CC=C[CH2]": (3, ("C",), ("C",), ("C",)),
    }
    for smiles, (count, *radicals) in expected.items():
        data = matching_forms(parse_molecule(smiles), max_forms=16)
        assert data["count"] == count
        assert not data["truncated"]
        assert tuple(sorted(_radicals(form) for form in data["forms"])) == tuple(sorted(radicals))
    enolate = matching_forms(parse_molecule("C=C[O-]"))
    assert {_charges(form) for form in enolate["forms"]} == {(("O", -1),), (("C", -1),)}
    carboxylate = matching_forms(parse_molecule("CC(=O)[O-]"))
    assert all(_charges(form) == (("O", -1),) for form in carboxylate["forms"])
    amide = enumerate_resonance(parse_molecule("CC(=O)N"))
    assert any(_charges(form) == (("N", 1), ("O", -1)) for form in amide["forms"])
    phenoxy = canonical_key("[O]c1ccccc1")
    dienone = canonical_key("O=C1C=CC=C[CH]1")
    assert phenoxy["key"] == dienone["key"]
    assert not phenoxy["resonance_truncated"]


def test_polymer_fragment_enumeration_is_fast():
    smiles = ("[O]c1ccc(C(C)(C)c2ccc(OC(=O)Oc3ccc(C(C)(C)c4ccc(OC(=O)"
              "Oc5ccc(C(C)(C)c6ccccc6)cc5)cc4)cc3)cc2)cc1")
    mol = parse_molecule(smiles)
    started = time.perf_counter()
    data = matching_forms(mol, max_forms=16)
    elapsed = time.perf_counter() - started
    assert data["count"] == 4
    assert not data["truncated"]
    assert elapsed < 1.0


def test_carbonate_acyl_couples_ortho_on_a_chain_aryloxy():
    network = UnifiedReactionNetwork(limit=80, atom_limit=400, allow_thermal=True)
    events = network.candidates((
        network.initial("CCO[C](=O)"),
        network.initial("CC(C)(c1ccc([O])cc1)c1ccccc1")))
    fries = [event for event in events if event["rule_id"] == "radical.photo_fries_recombination"]
    products = {item for event in fries for item in _plain_products(network, event)}
    assert products == {"CCOC(=O)C1C=C(C(C)(C)c2ccccc2)C=CC1=O"}
    assert all(event.get("photons", 0) == 0 for event in fries)
    assert not any("C1=CC(=O)" in item or "C1=CC(=C" in item for item in products)


def _plain_products(network, event):
    return tuple(_plain(network, token) for token in event["product_tokens"])


def test_dienone_ring_hydrogen_does_not_reach_its_carbonyl_in_one_step():
    network = UnifiedReactionNetwork(limit=60, atom_limit=160, allow_thermal=True)
    events = network.candidates((network.initial("O=C1C=CC=C[CH]1"),))
    assert not any(_plain(network, token) == "Oc1ccccc1"
                   for event in events for token in event["product_tokens"])
    kept = network.candidates((network.initial("[O]c1ccc(C[CH2])cc1"),))
    assert any("C=Cc1ccc(O)cc1" in _plain_products(network, event) for event in kept)


def test_pan_itaconate_fragment_closes_a_six_membered_ring():
    network = UnifiedReactionNetwork(limit=40, atom_limit=200, allow_thermal=True, enable_ionic=True)
    strained = [event for event in network.candidates((network.initial("N#CC(C#N)C(=O)O"),))
                if event["rule_id"] == "concerted.pi_xy_cyclization"]
    assert not strained
    first = [event for event in network.candidates((network.initial("N#CCCCC(=O)O"),))
             if event["rule_id"] == "concerted.pi_xy_cyclization"]
    assert {_plain(network, token) for event in first for token in event["product_tokens"]} == {
        "N=C1CCCC(=O)O1"}
    five = [event for event in network.candidates((network.initial("N#CCCC(=O)O"),))
            if event["rule_id"] == "concerted.pi_xy_cyclization"]
    assert {_plain(network, token) for event in five for token in event["product_tokens"]} == {
        "N=C1CCC(=O)O1"}
