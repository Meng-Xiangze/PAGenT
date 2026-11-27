"""Follow-up gates for the unified hydrogen-shift rules."""
import sys
from pathlib import Path

from rdkit import Chem
from rdkit import RDLogger

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "mechanism"))
RDLogger.DisableLog("rdApp.*")

from disk_backend.src.chemical_state import parse_molecule
from disk_backend.src.context_event_bridge import ContextEventBridge
from disk_backend.src.halogen_rules import mixture_is_polar_or_protic, molecule_is_protic_medium
from disk_backend.src.mechanism_search import _set_polar_or_protic_medium
from disk_backend.src.polymer_context import context_from_repeat_smiles
from disk_backend.src.reaction_engine import UnifiedReactionNetwork


def _explicit(smiles):
    molecule = Chem.AddHs(Chem.MolFromSmiles(smiles))
    for atom in molecule.GetAtoms():
        atom.SetAtomMapNum(0)
    return Chem.MolToSmiles(molecule)


def _plain(smiles):
    molecule = parse_molecule(smiles)
    for atom in molecule.GetAtoms():
        atom.SetAtomMapNum(0)
    return Chem.MolToSmiles(molecule)


def _events(rule_id, *smiles, ionic=False, pyrolysis=False):
    network = UnifiedReactionNetwork(
        limit=128, atom_limit=180, allow_thermal=True, enable_ionic=ionic,
        gas_phase_pyrolysis=pyrolysis)
    tokens = tuple(network.initial(value) for value in smiles)
    events = [event for event in network.candidates(tokens) if event.get("rule_id") == rule_id]

    def graph(value):
        if isinstance(value, str) and value.startswith(("G|", "O|", "E|", "C|")):
            value = network.graph(value)
        return _plain(value)

    bags = {tuple(sorted(graph(value) for value in event["products"])) for event in events}
    return network, events, bags


def _double(smiles):
    return _events("concerted.double_hydrogen_shift", *smiles)


def _migrating_hydrogens(event, source):
    lost, gained = set(), set()
    for edit in event["physical_edits"]:
        left, right = edit["atoms"]
        symbols = (source.GetAtomWithIdx(left).GetSymbol(), source.GetAtomWithIdx(right).GetSymbol())
        if "H" not in symbols:
            continue
        hydrogen = left if symbols[0] == "H" else right
        if edit["before"] and not edit["after"]:
            lost.add(hydrogen)
        if edit["after"] and not edit["before"]:
            gained.add(hydrogen)
    return lost & gained


def test_tetrahedral_collapse_is_one_hydrogen_shift():
    network, events, bags = _events(
        "concerted.pi_xy_elimination", "CNC(O)(O)OC", pyrolysis=True)
    assert events
    _, cold, _ = _events("concerted.pi_xy_elimination", "CNC(O)(O)OC", pyrolysis=False)
    assert not cold
    amine, carbonate = _explicit("CN"), _explicit("COC(=O)O")
    assert (amine, carbonate) in bags or (carbonate, amine) in bags
    collapse = next(event for event in events
                    if {_plain(network.graph(token)) for token in event["product_tokens"]} == {amine, carbonate})
    source = parse_molecule(network.graph(collapse["reactant_tokens"][0]))
    assert len(_migrating_hydrogens(collapse, source)) == 1
    assert collapse["hydrogen_shift"] == "single"
    network.validate_event(collapse)
    _, _, double_bags = _double(("CNC(O)(O)OC",))
    assert (amine, carbonate) not in double_bags and (carbonate, amine) not in double_bags


def test_double_shift_does_not_make_ketene():
    _, events, bags = _double(("CC(=O)N", "O"))
    flat = {value for bag in bags for value in bag}
    assert _explicit("C=C=O") not in flat
    assert all("=C=" not in value and "#" not in value for value in flat)
    assert all(event["hydrogen_shift"] == "double" for event in events)


def test_double_shift_keeps_only_the_local_rearrangement():
    _, events, bags = _double(("C=CC(C)Cl", "Cl"))
    assert (_explicit("C=CC=C"), _explicit("Cl"), _explicit("Cl")) in bags
    assert _explicit("C=C=CC") not in {value for bag in bags for value in bag}
    assert _explicit("CC(Cl)=CC") not in {value for bag in bags for value in bag}
    assert (_explicit("C=C"), _explicit("C=CCl"), _explicit("Cl")) not in bags
    assert all("#" not in value and "=C=" not in value for bag in bags for value in bag)

    _, polyene_events, polyene = _double(("CC=CC=CC(C)Cl", "Cl"))
    assert (_explicit("C=CC=CC=CC"), _explicit("Cl"), _explicit("Cl")) in polyene
    assert all("#" not in value and "=C=" not in value for bag in polyene for value in bag)
    assert _explicit("CC=CCC=C(C)Cl") not in {value for bag in polyene for value in bag}

    _, enol_events, enol = _double(("C=CO", "O"))
    assert (_explicit("CC=O"), _explicit("O")) in enol
    assert all("#" not in value and "=C=" not in value for bag in enol for value in bag)
    assert all(len(bag) < 3 for bag in enol)

    for group in (events, polyene_events, enol_events):
        assert group
        for event in group:
            assert event["hydrogen_shift"] == "double"
            assert event["family"] == "double hydrogen shift"


def test_hydrogen_halide_is_not_a_polar_or_protic_medium():
    network = UnifiedReactionNetwork(limit=32)
    halide = network.initial("C=CCCl")
    hcl = network.initial("Cl")
    hbr = network.initial("Br")
    water = network.initial("O")
    acid = network.initial("CC(=O)O")
    hydronium = Chem.AddHs(Chem.MolFromSmiles("[OH3+]"))
    assert not molecule_is_protic_medium(network.graph(hcl))
    assert not molecule_is_protic_medium(network.graph(hbr))
    assert molecule_is_protic_medium(network.graph(water))
    assert molecule_is_protic_medium(network.graph(acid))
    assert molecule_is_protic_medium(hydronium)
    assert not mixture_is_polar_or_protic((halide, hcl), (network.graph(halide), network.graph(hcl)))

    _set_polar_or_protic_medium(network, {"conditions": {}}, (halide, hcl))
    assert not network.polar_or_protic_medium
    assert not any(event["rule_id"] == "c_halogen_heterolysis" for event in network.candidates((halide,)))
    _set_polar_or_protic_medium(network, {"conditions": {}}, (halide, hbr))
    assert not network.polar_or_protic_medium
    _set_polar_or_protic_medium(network, {"conditions": {}}, (halide, water))
    assert network.polar_or_protic_medium
    assert any(event["rule_id"] == "c_halogen_heterolysis" for event in network.candidates((halide,)))
    declared = UnifiedReactionNetwork(limit=32)
    alone = declared.initial("C=CCCl")
    _set_polar_or_protic_medium(declared, {"conditions": {"high_dielectric_solvent": True}}, (alone,))
    assert any(event["rule_id"] == "c_halogen_heterolysis" for event in declared.candidates((alone,)))


def test_alder_ene_is_one_hydrogen_shift_and_one_new_bond():
    _, events, bags = _events("concerted.alder_ene", "C=CC", "C=C")
    assert events
    assert any(_explicit("C=CCCC") in bag for bag in bags)
    assert all(event["hydrogen_shift"] == "single" for event in events)
    assert all("10.1021/ja00257a008" in event["evidence"]["doi"] for event in events)
    _, carbonyl_events, carbonyl = _events("concerted.alder_ene", "C=CC", "C=O")
    assert carbonyl_events
    assert any(_explicit("C=CCCO") in bag for bag in carbonyl)
    _, oxygen_events, _ = _events("concerted.alder_ene", "C=CC", "O=O")
    assert oxygen_events == []


def test_hydride_transfer_is_tertiary_carbon_to_carbenium():
    network, events, _ = _events("hydride_transfer", "CC(C)C", "C[C+](C)C", ionic=True)
    assert events
    event = events[0]
    network.validate_event(event)
    changes = {(edit["before"], edit["after"]) for edit in event["charge_edits"]}
    assert (0, 1) in changes and (1, 0) in changes
    assert event["family"] == "hydride transfer"
    assert "10.1016/j.apcata.2007.07.043" in event["evidence"]["doi"]
    _, mpv, _ = _events("hydride_transfer", "CC(=O)C", "CC(C)[O-]", ionic=True)
    assert mpv == []


def test_cyclohexadiene_h2_loss_is_emitted_once():
    network = UnifiedReactionNetwork(limit=128, atom_limit=180, allow_thermal=True)
    token = network.initial("C1=CCC=CC1")
    benzene = _explicit("c1ccccc1")
    hydrogen = Chem.MolToSmiles(Chem.MolFromSmiles("[H][H]"))
    losses = [event for event in network.candidates((token,))
              if {_plain(network.graph(value)) for value in event["product_tokens"]} == {benzene, hydrogen}]
    assert losses
    assert {event["rule_id"] for event in losses} == {"concerted.double_hydrogen_shift"}
    assert "legacy.thermal_1,4_molecular_H2_elimination" not in {event["rule_id"] for event in network.candidates((token,))}
    for event in losses:
        assert event["family"] == "thermal 1,4 molecular H2 elimination"
        assert "legacy.thermal_1,4_molecular_H2_elimination" in event["rule_aliases"]
        assert "concerted.thermal_1,4_molecular_H2_elimination" in event["rule_aliases"]
        assert event["activation"]["status"] == "reference"
        network.validate_event(event)


def _follow(bridge, polymer, partner, predicate, hops=4):
    frontier = [polymer]
    seen = set()
    for _ in range(hops + 1):
        following = []
        found = []
        for current in frontier:
            if current in seen:
                continue
            seen.add(current)
            reactants = (current, partner) if partner is not None else (current,)
            events = bridge.candidates(reactants)
            found.extend(event for event in events if predicate(event))
            for edge in events:
                if edge.get("event_kind") != "context_expansion":
                    continue
                for token in edge["product_tokens"]:
                    if token.startswith("C|"):
                        following.append(token)
        if found:
            return found
        frontier = following
        if not frontier:
            break
    return []


def _combined(bridge, event):
    parts = []
    for token in event["reactant_tokens"]:
        if token.startswith("C|"):
            from disk_backend.src.polymer_context import graph_to_mol
            parts.append(graph_to_mol(bridge.context(token), include_boundary_stubs=True))
        else:
            parts.append(parse_molecule(bridge.network.graph(token)))
    combined = Chem.Mol(parts[0])
    for part in parts[1:]:
        combined = Chem.CombineMols(combined, part)
    return combined


def _change_kinds(bridge, event):
    combined = _combined(bridge, event)
    kinds = []
    for edit in event["physical_edits"]:
        left, right = edit["atoms"]
        symbols = tuple(sorted((combined.GetAtomWithIdx(left).GetSymbol(),
                                 combined.GetAtomWithIdx(right).GetSymbol())))
        kinds.append((symbols, int(edit["before"]), int(edit["after"])))
    return kinds


def test_polymer_window_enumerates_hcl_loss_and_halide_abstraction():
    bridge = ContextEventBridge(UnifiedReactionNetwork(limit=160, atom_limit=260, enable_ionic=True))
    hcl = bridge.initial("Cl")
    polymer = bridge.initial(context_from_repeat_smiles(
        "[*:1]CC(Cl)C=CC=CC(Cl)[*:2]", minimum_repeats=1, atom_budget=260,
        reserved_maps=bridge.network.initial_maps))
    found = _follow(bridge, polymer, hcl, lambda event: event.get("rule_id") == "concerted.double_hydrogen_shift"
                    and event.get("family") == "double hydrogen shift")
    assert found, "six-centre dehydrochlorination was not reached through the continuation window"
    expected = sorted([
        (("C", "H"), 1, 0), (("C", "C"), 1, 2), (("Cl", "H"), 0, 1),
        (("C", "Cl"), 1, 0), (("Cl", "H"), 0, 1), (("Cl", "H"), 1, 0)])
    losses = [event for event in found if sorted(_change_kinds(bridge, event)) == expected]
    assert losses, "the continuation window did not emit the six-centre C–Cl loss"
    bridge.validate_event(losses[0])
    assert sum(token.startswith("G|") for token in losses[0]["product_tokens"]) == 2

    cation_bridge = ContextEventBridge(UnifiedReactionNetwork(limit=160, atom_limit=260, enable_ionic=True))
    chloride = cation_bridge.initial("[Cl-]")
    cation = cation_bridge.initial(context_from_repeat_smiles(
        "[*:1]C=CC=C[CH+]CC(Cl)[*:2]", minimum_repeats=1, atom_budget=260,
        reserved_maps=cation_bridge.network.initial_maps))
    abstracted = _follow(cation_bridge, cation, chloride,
                         lambda event: event.get("rule_id") == "halide_beta_h_abstraction")
    assert abstracted, "halide beta-hydrogen abstraction was not reached on the allylic-cation window"
    kinds = _change_kinds(cation_bridge, abstracted[0])
    assert (("C", "H"), 1, 0) in kinds and (("Cl", "H"), 0, 1) in kinds
    cation_bridge.validate_event(abstracted[0])
