"""One X–Y family: pyrolysis addition/elimination, and acid-catalysed E1."""
import sys
from pathlib import Path

from rdkit import Chem, RDLogger

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "mechanism"))
RDLogger.DisableLog("rdApp.*")

from disk_backend.src.chemical_state import parse_molecule
from disk_backend.src.reaction_engine import UnifiedReactionNetwork

FAMILY = "X-Y pi addition/elimination"
ELIMINATION = "concerted.pi_xy_elimination"
ADDITION = "concerted.pi_xy_addition"


def _plain(network, token):
    molecule = Chem.RemoveHs(parse_molecule(network.graph(token)))
    for atom in molecule.GetAtoms():
        atom.SetAtomMapNum(0)
    return Chem.MolToSmiles(molecule)


def _symbols(network, token):
    return sorted(atom.GetSymbol() for atom in parse_molecule(network.graph(token)).GetAtoms())


def _has_pi_xy(events, prefix="concerted.pi_xy"):
    return [event for event in events if str(event.get("rule_id", "")).startswith(prefix)]


def test_pvdf_segment_eliminates_hf_only_under_pyrolysis():
    smiles = "CC(F)(F)CC(F)(F)C"
    pyro = UnifiedReactionNetwork(limit=40, atom_limit=180, gas_phase_pyrolysis=True, enable_ionic=False)
    events = pyro.candidates((pyro.initial(smiles),))
    hf = [event for event in events if event["rule_id"] == ELIMINATION]
    assert hf
    assert all(event["family"] == FAMILY for event in hf)
    assert any("C=C(F)" in _plain(pyro, token) for event in hf for token in event["product_tokens"])
    assert any(_symbols(pyro, token) == ["F", "H"] for event in hf for token in event["product_tokens"])
    for event in hf[:2]:
        pyro.validate_event(event)
    cold = UnifiedReactionNetwork(limit=40, atom_limit=180, gas_phase_pyrolysis=False, enable_ionic=False)
    assert not _has_pi_xy(cold.candidates((cold.initial(smiles),)))


def test_pvc_segment_eliminates_hcl_under_pyrolysis():
    smiles = "CC(Cl)CC(Cl)C"
    pyro = UnifiedReactionNetwork(limit=40, atom_limit=160, gas_phase_pyrolysis=True, enable_ionic=False)
    events = pyro.candidates((pyro.initial(smiles),))
    hcl = [event for event in events if event["rule_id"] == ELIMINATION]
    assert hcl
    assert all(event["family"] == FAMILY for event in hcl)
    assert any("C=C" in _plain(pyro, token) for event in hcl for token in event["product_tokens"])
    assert any(_symbols(pyro, token) == ["Cl", "H"] for event in hcl for token in event["product_tokens"])
    pyro.validate_event(hcl[0])


def test_tert_butanol_dehydrates_under_acid_without_pyrolysis():
    network = UnifiedReactionNetwork(limit=80, atom_limit=160, gas_phase_pyrolysis=False, enable_ionic=True)
    alcohol, hydronium = network.initial("CC(C)(C)O"), network.initial("[OH3+]")
    opened = network.candidates((alcohol, hydronium))
    assert not _has_pi_xy(opened)
    transfer = next(event for event in opened if event["rule_id"] == "proton_transfer_hetero")
    oxonium = next(token for token in transfer["product_tokens"]
                   if any(atom.GetSymbol() == "O" and atom.GetFormalCharge() == 1
                          for atom in parse_molecule(network.graph(token)).GetAtoms()))
    departure = next(event for event in network.candidates((oxonium,))
                     if event["rule_id"] == "ionic.pi_xy_departure")
    network.validate_event(departure)
    assert {tuple(_symbols(network, token)) for token in departure["product_tokens"]} == {
        ("C", "C", "C", "C", "H", "H", "H", "H", "H", "H", "H", "H", "H"),
        ("H", "H", "O"),
    }
    follow = network.candidates(tuple(departure["product_tokens"]))
    alkene = [event for event in follow if event["rule_id"] == "ionic.pi_xy_deprotonation"]
    assert alkene
    assert any("C=C" in _plain(network, token) and _symbols(network, token)[0] == "C"
               for event in alkene for token in event["product_tokens"])
    assert any(_symbols(network, token) == ["H", "H", "H", "O"]
               for event in alkene for token in event["product_tokens"])
    network.validate_event(alkene[0])


def test_addition_consumes_xy_only_when_it_is_present():
    pyro = UnifiedReactionNetwork(limit=40, atom_limit=80, gas_phase_pyrolysis=True, enable_ionic=False)
    alkene = pyro.initial("C=C")
    alone = pyro.candidates((alkene,))
    assert not _has_pi_xy(alone)
    assert not any("Cl" in _plain(pyro, token) or _symbols(pyro, token) == ["F", "H"]
                   for event in alone for token in event["product_tokens"])
    added = [event for event in pyro.candidates((alkene, pyro.initial("Cl"))) if event["rule_id"] == ADDITION]
    assert added
    assert all(event["family"] == FAMILY for event in added)
    assert any(_plain(pyro, token) == _plain(pyro, pyro.initial("CCCl"))
               for event in added for token in event["product_tokens"])
    pyro.validate_event(added[0])


def test_concerted_variant_requires_declared_pyrolysis():
    for ionic in (False, True):
        network = UnifiedReactionNetwork(
            limit=40, atom_limit=120, gas_phase_pyrolysis=False, enable_ionic=ionic)
        mixtures = (
            (network.initial("CC(F)(F)CC(F)(F)C"),),
            (network.initial("CC(Cl)C"),),
            (network.initial("C=C"), network.initial("Cl")),
            (network.initial("CC(C)(C)O"),),
        )
        for tokens in mixtures:
            events = network.candidates(tokens)
            assert not _has_pi_xy(events), (ionic, [_plain(network, token) for token in tokens])
