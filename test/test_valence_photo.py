"""Photochemical rules exercised through the public reaction networks."""

import sys
from pathlib import Path

from rdkit import Chem

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "mechanism"))

from disk_backend.src.chemical_state import assign_global_maps, parse_molecule
from disk_backend.src.context_event_bridge import ContextEventBridge
from disk_backend.src.elementary_event_network import ElementaryBondNetwork
from disk_backend.src.mechanism_io import verify_result
from disk_backend.src.mechanism_search import run_job
from disk_backend.src.photochemical_event_rules import photo_absorption_specs
from disk_backend.src.polymer_context import context_from_repeat_smiles
from disk_backend.src.reaction_engine import UnifiedReactionNetwork


def _radical_maps(graphs):
    return {
        atom.GetAtomMapNum()
        for graph in graphs
        for atom in parse_molecule(graph).GetAtoms()
        if atom.GetNumRadicalElectrons()
    }


def test_only_carbonyl_or_peroxide_closed_shell_components_absorb():
    expected = {
        "CC(=O)OOC": {"photo.absorption.carbonyl", "photo.absorption.peroxide"},
        "C=C": set(),
        "c1ccccc1": set(),
        "C=N": set(),
        "[CH2]CC(=O)OC": set(),
        "[CH2]CCOOC": set(),
        "[O-][O]": set(),
        "O=O": set(),
    }
    for smiles, rule_ids in expected.items():
        molecule = parse_molecule(assign_global_maps([smiles])[0])
        assert {event["rule_id"] for event in photo_absorption_specs(molecule)} == rule_ids

    radical, closed_shell = [parse_molecule(s) for s in
                             assign_global_maps(["[CH3]", "CC=O"])]
    mixture = Chem.CombineMols(radical, closed_shell)
    events = photo_absorption_specs(mixture)
    assert [event["rule_id"] for event in events] == ["photo.absorption.carbonyl"]
    assert not set(events[0]["site_maps"]) & {a.GetAtomMapNum() for a in radical.GetAtoms()}


def test_three_ester_cleavages_preserve_the_oxygen_identities():
    network = UnifiedReactionNetwork(limit=128)
    parent = network.initial("CC(=[18O])[17O]C")
    original = parse_molecule(network.graph(parent))
    carbonyl_oxygen = next(a for a in original.GetAtoms() if a.GetIsotope() == 18)
    alkoxy_oxygen = next(a for a in original.GetAtoms() if a.GetIsotope() == 17)
    center = carbonyl_oxygen.GetNeighbors()[0]
    acyl_side = next(a for a in center.GetNeighbors() if a.GetSymbol() == "C")
    alkyl_side = next(a for a in alkoxy_oxygen.GetNeighbors() if a.GetIdx() != center.GetIdx())
    c = center.GetAtomMapNum()
    o1 = carbonyl_oxygen.GetAtomMapNum()
    o2 = alkoxy_oxygen.GetAtomMapNum()
    r = acyl_side.GetAtomMapNum()
    rp = alkyl_side.GetAtomMapNum()

    absorption, = network.excitation(parent)
    assert absorption["photons"] == 1
    assert network.validate_event(absorption)["valid"]
    excited, = absorption["product_tokens"]
    assert network.excitation(excited) == []
    candidates = network.candidates((excited,))

    for broken, radicals in [({c, r}, {c, r}), ({c, o2}, {c, o2})]:
        matching = []
        for event in candidates:
            maps = event["source_atom_maps"]
            cuts = [{maps[i] for i in edit["atoms"]} for edit in event["physical_edits"]
                    if edit["before"] == 1 and edit["after"] == 0]
            if broken in cuts and _radical_maps(event["products"]) == radicals:
                matching.append(event)
        assert matching, (broken, radicals)
        event = matching[0]
        assert event["photons"] == 0
        assert len(event["product_tokens"]) == 2
        assert all(token.startswith("G|") for token in event["product_tokens"])
        assert network.validate_event(event)["valid"]
        assert event["rule_id"] == "photo.excited_carbonyl_alpha_cleavage"


def test_formaldehyde_does_not_release_a_hydrogen_atom():
    network = UnifiedReactionNetwork(limit=128, allow_thermal=False)
    parent = network.initial("C=O")
    absorption, = network.excitation(parent)
    excited, = absorption["product_tokens"]
    release = [event for event in network.candidates((excited,))
               if event.get("documented_photo_atomic_channel")
               or event["family"] == "excited carbonyl alpha cleavage"]
    assert release == []


def test_peroxide_photon_breaks_the_single_bond_in_both_networks():
    smiles = "C[18O][17O]C"
    network = UnifiedReactionNetwork()
    parent = network.initial(smiles)
    absorption, = network.excitation(parent)
    oxygen_maps = {a.GetAtomMapNum() for a in parse_molecule(network.graph(parent)).GetAtoms()
                   if a.GetSymbol() == "O"}
    assert absorption["photons"] == 1
    assert absorption["physical_edits"][0]["before"] == 1
    assert absorption["physical_edits"][0]["after"] == 0
    assert len(absorption["product_tokens"]) == 2
    assert _radical_maps(absorption["products"]) == oxygen_maps
    assert network.validate_event(absorption)["valid"]

    legacy = ElementaryBondNetwork()
    token = legacy.initial(assign_global_maps([smiles])[0])
    old_event, = legacy.excitation(token)
    assert old_event["photons"] == 1 and old_event["physical_edits"][0]["after"] == 0
    assert _radical_maps(old_event["products"]) == oxygen_maps


def test_polymer_peroxide_photolysis_keeps_its_continuation():
    bridge = ContextEventBridge(UnifiedReactionNetwork(limit=128, atom_limit=200))
    context = context_from_repeat_smiles("[*:1]CC(OOC)CC[*:2]", minimum_repeats=1,
                                        atom_budget=200)
    context.active = set(context.graph)
    token = bridge.initial(context)
    event, = [event for event in bridge.excitation(token)
              if event.get("rule_id") == "photo.absorption.peroxide"]
    assert event["photons"] == 1 and event["physical_edits"][0]["after"] == 0
    assert bridge.validate_event(event)["valid"]
    products = event["product_tokens"]
    polymer, = [product for product in products if product.startswith("C|")]
    assert len(bridge.context(polymer).open_ports) == 2
    assert sum(atom.GetNumRadicalElectrons() for atom in bridge.graph(polymer).GetAtoms()) == 1
    assert bridge.inventory((token,)) == bridge.inventory(products)


def test_aromatic_polymer_photo_events_keep_other_rings_and_replay():
    bridge = ContextEventBridge(UnifiedReactionNetwork(limit=128, atom_limit=200))
    context = context_from_repeat_smiles(
        "[*:1]OCCOC(=O)c1ccc(C(=O)[*:2])cc1", minimum_repeats=2, atom_budget=200)
    context.active = set(context.graph)
    token = bridge.initial(context)
    absorption = next(event for event in bridge.excitation(token)
                      if event.get("rule_id") == "photo.absorption.carbonyl")
    assert bridge.validate_event(absorption)["valid"]
    excited, = absorption["product_tokens"]
    states = bridge.state_channels((excited,))
    assert any(event["family"] == "conditional electronic deactivation" and
               bridge.validate_event(event)["valid"] for event in states)
    addition = next(event for event in bridge.candidates((excited,))
                    if event.get("rule_id") == "photo.local_radical_addition_to_pi_bond" and
                    any(edit["before"] == 1.5 for edit in event.get("resonance_edits", ())))
    assert bridge.validate_event(addition)["valid"]


def test_polymer_norrish_biradical_fragments_then_tautomerizes():
    bridge = ContextEventBridge(UnifiedReactionNetwork(
        limit=400, atom_limit=300, allow_thermal=False, enable_ionic=False))
    context = context_from_repeat_smiles(
        "[*:1]CCCCCC(=O)CCCC[*:2]", minimum_repeats=1, atom_budget=300)
    context.active = set(context.graph)
    token = bridge.initial(context)
    absorption = next(event for event in bridge.excitation(token)
                      if event.get("rule_id") == "photo.absorption.carbonyl")
    excited, = absorption["product_tokens"]
    molecule = bridge.graph(excited)
    abstraction = None
    for event in bridge.candidates((excited,)):
        if event.get("rule_id") != "photo.local_H_atom_abstraction":
            continue
        donor = acceptor = None
        for edit in event["physical_edits"]:
            symbols = [molecule.GetAtomWithIdx(index).GetSymbol() for index in edit["atoms"]]
            if "H" not in symbols:
                continue
            hydrogen = next(index for index in edit["atoms"]
                            if molecule.GetAtomWithIdx(index).GetSymbol() == "H")
            other = next(index for index in edit["atoms"] if index != hydrogen)
            if edit["after"] == 0:
                donor = other
            elif edit["before"] == 0:
                acceptor = other
        if donor is None or molecule.GetAtomWithIdx(acceptor).GetSymbol() != "O":
            continue
        if len(Chem.GetShortestPath(molecule, acceptor, donor)) - 1 == 4:
            abstraction = event
            break
    assert abstraction is not None
    biradical, = abstraction["product_tokens"]
    assert bridge.descriptor(biradical)["kind"] == "separated_fragment_pending"
    scission = next(event for event in bridge.candidates((biradical,))
                    if event["family"] == "beta scission"
                    and "10.1021/ar50041a002" in (event.get("evidence") or {}).get("doi", []))
    assert bridge.validate_event(scission)["valid"]
    assert len(scission["product_tokens"]) == 2
    fragments = [bridge.graph(token) for token in scission["product_tokens"]]
    assert all(sum(atom.GetNumRadicalElectrons() for atom in mol.GetAtoms()) == 0 for mol in fragments)
    assert all(len(bridge.context(token).open_ports) == 1 for token in scission["product_tokens"])
    enol = next(mol for mol in fragments if any(atom.GetSymbol() == "O" for atom in mol.GetAtoms()))
    vinyl = next(mol for mol in fragments if mol is not enol)
    assert enol.GetSubstructMatch(Chem.MolFromSmarts("[C]([OH])=[C]"))
    assert vinyl.GetSubstructMatch(Chem.MolFromSmarts("[CH]=[CH2]"))
    thermal = ContextEventBridge(UnifiedReactionNetwork(
        limit=400, atom_limit=300, allow_thermal=True, enable_ionic=False))
    enol_token = next(token for token in scission["product_tokens"]
                      if any(atom.GetSymbol() == "O" for atom in bridge.graph(token).GetAtoms()))
    replay = thermal.initial(bridge.context(enol_token))
    tautomer = next(event for event in thermal.candidates((replay,))
                    if event["family"] == "1,3-hydrogen tautomerization")
    ketone, = tautomer["product_tokens"]
    assert thermal.graph(ketone).GetSubstructMatch(Chem.MolFromSmarts("[C](=[O])[CH3]"))


def test_polymer_excited_carbonyl_gamma_hydrogen_stays_without_thermal_flag():
    """Norrish II 1,5-H abstraction is photochemical, including next to a chain end."""
    bridge = ContextEventBridge(UnifiedReactionNetwork(
        limit=128, atom_limit=200, allow_thermal=False, enable_ionic=False))
    context = context_from_repeat_smiles(
        "[*:1]CCCCCC(=O)CCCC[*:2]", minimum_repeats=1, atom_budget=200)
    context.active = set(context.graph)
    token = bridge.initial(context)
    absorption = next(event for event in bridge.excitation(token)
                      if event.get("rule_id") == "photo.absorption.carbonyl")
    excited, = absorption["product_tokens"]
    molecule = bridge.graph(excited)
    carbonyl = next(atom for atom in molecule.GetAtoms()
                    if atom.GetSymbol() == "C" and atom.GetNumRadicalElectrons())
    gammas = []
    for alpha in carbonyl.GetNeighbors():
        if alpha.GetSymbol() != "C":
            continue
        previous, current = carbonyl, alpha
        for _ in range(2):
            nxt = next((neighbor for neighbor in current.GetNeighbors()
                        if neighbor.GetIdx() != previous.GetIdx() and neighbor.GetSymbol() == "C"), None)
            if nxt is None:
                current = None
                break
            previous, current = current, nxt
        if current is not None:
            gammas.append(current.GetAtomMapNum())
    assert len(gammas) == 2
    donors = set()
    for event in bridge.candidates((excited,)):
        if event.get("rule_id") != "photo.local_H_atom_abstraction":
            continue
        assert bridge.validate_event(event)["valid"]
        donor = acceptor = None
        for edit in event["physical_edits"]:
            symbols = [molecule.GetAtomWithIdx(index).GetSymbol() for index in edit["atoms"]]
            if "H" not in symbols:
                continue
            hydrogen = next(index for index in edit["atoms"]
                            if molecule.GetAtomWithIdx(index).GetSymbol() == "H")
            other = next(index for index in edit["atoms"] if index != hydrogen)
            if edit["after"] == 0:
                donor = other
            elif edit["before"] == 0:
                acceptor = other
        if donor is None or acceptor is None:
            continue
        if molecule.GetAtomWithIdx(acceptor).GetSymbol() != "O":
            continue
        if len(Chem.GetShortestPath(molecule, acceptor, donor)) - 1 == 4:
            donors.add(molecule.GetAtomWithIdx(donor).GetAtomMapNum())
    assert set(gammas) <= donors


def test_search_finds_a_photo_ester_cleavage():
    job = {
        "reactants": ["CC(=[18O])[17O]C"], "target": {"smiles": "[CH3]"},
        "conditions": {"allow_thermal": False, "enable_ionic": False, "max_photons": 1},
        "search": {"depth": 2, "budget": 12, "beam": 16, "local": 64,
                   "stop_after_paths": 1, "time_budget_seconds": 120, "min_photons": 1},
    }
    result = run_job(job, include_checkpoint=False)
    assert result["paths"]
    path = result["paths"][0]
    assert sum(step["photons"] for step in path["steps"]) == 1
    assert path["steps"][0]["rule_id"] == "photo.absorption.carbonyl"
    assert verify_result(result)["status"] == "passed"
