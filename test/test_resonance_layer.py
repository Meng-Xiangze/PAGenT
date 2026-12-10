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
        "C[C](=O)": (1, ("C",)),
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


def _plain_products(network, event):
    return tuple(_plain(network, token) for token in event["product_tokens"])


def test_dienone_ring_hydrogen_does_not_reach_its_carbonyl_in_one_step():
    network = UnifiedReactionNetwork(limit=60, atom_limit=160, allow_thermal=True)
    events = network.candidates((network.initial("O=C1C=CC=C[CH]1"),))
    assert not any(_plain(network, token) == "Oc1ccccc1"
                   for event in events for token in event["product_tokens"])
    kept = network.candidates((network.initial("[O]c1ccc(C[CH2])cc1"),))
    assert any("C=Cc1ccc(O)cc1" in _plain_products(network, event) for event in kept)


