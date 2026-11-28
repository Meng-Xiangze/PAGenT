"""Root-cause checks for resonance recording, coupling, ring size, and the search bound."""
import sys
from pathlib import Path

from rdkit import Chem

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "mechanism"))

from disk_backend.src.reaction_engine import UnifiedReactionNetwork
from search_observer import observe


def _plain(network, token):
    mol = Chem.MolFromSmiles(network.graph(token))
    for atom in mol.GetAtoms():
        atom.SetAtomMapNum(0)
    return Chem.MolToSmiles(Chem.RemoveHs(mol))


def _products(network, event):
    return tuple(_plain(network, token) for token in event["product_tokens"])


def test_charged_resonance_edits_are_derived_for_bond_only_records():
    network = UnifiedReactionNetwork(limit=40, atom_limit=160, allow_thermal=True, enable_ionic=True)
    protonated = network.initial("[OH+]=C1C=CCC=C1")
    alone = network.candidates((protonated,))
    homolysis = next(event for event in alone if event["rule_id"] == "radical.sigma_homolysis"
                     and event.get("resonance_edits"))
    assert homolysis.get("resonance_charge_edits")
    acetate = network.initial("CC(=O)[O-]")
    paired = network.candidates((protonated, acetate))
    rearomatized = [event for event in paired if event["rule_id"] == "proton_transfer_dienone_ch"]
    assert rearomatized
    assert any("Oc1ccccc1" in _products(network, event) for event in rearomatized)
    # The dienone does not move its own ring hydrogen onto the carbonyl.
    neutral = network.candidates((network.initial("O=C1C=CCC=C1"),))
    assert not any("Oc1ccccc1" in _products(network, event) for event in neutral)


def test_carbonate_aryloxy_coupling_uses_the_current_recombination_rule():
    network = UnifiedReactionNetwork(limit=40, atom_limit=240, allow_thermal=True)
    events = network.candidates((
        network.initial("CCO[C](=O)"),
        network.initial("CC(C)(c1ccc([O])cc1)c1ccccc1")))
    fries = [event for event in events if event["rule_id"] == "radical.photo_fries_recombination"]
    assert {item for event in fries for item in _products(network, event)} == {
        "CCOC(=O)C1C=C(C(C)(C)c2ccccc2)C=CC1=O"}
    assert any(event["rule_id"] == "radical.radical_recombination"
               and "CCOC(=O)Oc1ccc(C(C)(C)c2ccccc2)cc1" in _products(network, event)
               for event in events)
    acyl = network.candidates((network.initial("CCO[C](=O)"),))
    assert any(event["rule_id"] == "radical.acyl_radical_decarbonylation" for event in acyl)
    assert not any(event["rule_id"] == "legacy.radical_recombination" for event in events)


def test_nitrile_cyclization_prefers_five_and_six_membered_rings():
    network = UnifiedReactionNetwork(limit=30, atom_limit=160, allow_thermal=True, enable_ionic=True)
    strained = network.candidates((network.initial("N#CC(C#N)C(=O)O"),))
    assert not [event for event in strained if event["rule_id"] == "concerted.pi_xy_cyclization"]
    six = [event for event in network.candidates((network.initial("N#CCCCC(=O)O"),))
           if event["rule_id"] == "concerted.pi_xy_cyclization"]
    five = [event for event in network.candidates((network.initial("N#CCCC(=O)O"),))
            if event["rule_id"] == "concerted.pi_xy_cyclization"]
    assert {_products(network, event) for event in six} == {("N=C1CCCC(=O)O1",)}
    assert {_products(network, event) for event in five} == {("N=C1CCC(=O)O1",)}


def test_alkoxy_beta_scission_and_acyloxy_decarboxylation():
    network = UnifiedReactionNetwork(limit=30, atom_limit=80, allow_thermal=True)
    alkoxy = network.candidates((network.initial("CC(C)(C)[O]"),))
    scission = [event for event in alkoxy if event["rule_id"] == "radical.alkoxy_beta_scission"]
    assert scission
    assert any(set(_products(network, event)) == {"CC(C)=O", "[CH3]"} for event in scission)
    assert event_evidence(scission[0])
    acyloxy = network.candidates((network.initial("CC(=O)[O]"),))
    lost = [event for event in acyloxy if event["rule_id"] == "radical.acyloxy_decarboxylation"]
    assert lost
    assert any(set(_products(network, event)) == {"[CH3]", "O=C=O"} for event in lost)
    assert event_evidence(lost[0])


def event_evidence(event):
    evidence = event.get("evidence") or {}
    return evidence.get("grade") == "literature" and evidence.get("doi")


def test_legacy_radical_recombination_is_not_emitted():
    network = UnifiedReactionNetwork(limit=20, atom_limit=80, allow_thermal=True)
    events = network.candidates((network.initial("[CH3]"), network.initial("[OH]")))
    assert any(event["rule_id"] == "radical.radical_recombination" for event in events)
    assert not any(str(event.get("rule_id", "")).startswith("legacy.radical_recombination") for event in events)


def test_nitro_keeps_the_n_plus_o_minus_drawings():
    from disk_backend.src.resonance import matching_forms
    from disk_backend.src.chemical_state import parse_molecule
    drawn = matching_forms(parse_molecule("CC[N+](=O)[O-]"), max_forms=8)
    charges = []
    for form in drawn["forms"]:
        heavy = [(atom.GetSymbol(), atom.GetFormalCharge()) for atom in form.GetAtoms()
                 if atom.GetSymbol() != "H" and atom.GetFormalCharge()]
        charges.append(tuple(sorted(heavy)))
        assert not any(atom.GetSymbol() == "N" and atom.GetFormalCharge() == 0
                       and sum(other.GetFormalCharge() != 0 for other in atom.GetNeighbors()) == 2
                       for atom in form.GetAtoms())
    assert drawn["count"] == 2
    assert charges == [(("N", 1), ("O", -1)), (("N", 1), ("O", -1))]
    network = UnifiedReactionNetwork(limit=20, atom_limit=80, allow_thermal=True, enable_ionic=True)
    events = network.candidates((network.initial("CC[N+](=O)[O-]"),))
    assert any(event.get("resonance_charge_edits") for event in events)


def test_acyl_decarbonylation_yields_standard_carbon_monoxide():
    from disk_backend.src.resonance import matching_forms
    from disk_backend.src.chemical_state import parse_molecule
    drawn = matching_forms(parse_molecule("C[C](=O)"), max_forms=8)
    for form in drawn["forms"]:
        for atom in form.GetAtoms():
            if atom.GetSymbol() != "O" or not atom.GetNumRadicalElectrons():
                continue
            bond = atom.GetBonds()[0]
            assert bond.GetBondTypeAsDouble() != 3
    network = UnifiedReactionNetwork(limit=20, atom_limit=80, allow_thermal=True)
    events = [event for event in network.candidates((network.initial("C[C](=O)"),))
              if event["rule_id"] == "radical.acyl_radical_decarbonylation"]
    assert events
    assert any(set(_products(network, event)) == {"[CH3]", "[C-]#[O+]"} for event in events)
    network.validate_event(events[0])


def test_urethane_elimination_and_addition_use_the_xy_family():
    pyro = UnifiedReactionNetwork(limit=40, atom_limit=80, allow_thermal=True, gas_phase_pyrolysis=True)
    eliminated = [event for event in pyro.candidates((pyro.initial("CNC(=O)OC"),))
                  if event["rule_id"] == "concerted.pi_xy_elimination"]
    assert any(set(_products(pyro, event)) == {"CN=C=O", "CO"} for event in eliminated)
    cold = UnifiedReactionNetwork(limit=20, atom_limit=80, allow_thermal=True, gas_phase_pyrolysis=False)
    assert not [event for event in cold.candidates((cold.initial("CNC(=O)OC"),))
                if event["rule_id"] == "concerted.pi_xy_elimination"]
    added = [event for event in pyro.candidates((pyro.initial("CN=C=O"), pyro.initial("CO")))
             if event["rule_id"] == "concerted.pi_xy_addition"]
    assert any("CNC(=O)OC" in _products(pyro, event) or "COC(=O)NC" in _products(pyro, event)
               for event in added)


def test_search_enumeration_stops_at_the_time_bound():
    network = UnifiedReactionNetwork(limit=20, atom_limit=80, allow_thermal=True)
    token = network.initial("CCC")
    with observe(time_budget=0):
        events = network.candidates((token,))
    assert events == [] or isinstance(events, list)
    assert any(item.get("status") == "enumeration_time_bound" for item in network.deferred)
    from mechanism_api import run_task
    result = run_task({
        "reactants": ["CC"],
        "mode": "network",
        "conditions": {"max_photons": 0, "allow_thermal": True, "enable_ionic": False},
        "search": {"depth": 2, "budget": 20, "beam": 4, "time_budget_seconds": 0.001},
    })
    assert result["stop_reason"] == "wall_time_budget"
    assert "paths" in result or "network" in result
