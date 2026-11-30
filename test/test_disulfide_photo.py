"""Organic disulfide S–S photohomolysis, not thioether or thiol absorption."""
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parents[1]
for folder in ("mechanism", "mechanism_agent", "workbench"):
    sys.path.insert(0, str(ROOT / folder))

from disk_backend.src.chemical_state import assign_global_maps, parse_molecule
from disk_backend.src.context_event_bridge import ContextEventBridge
from disk_backend.src.mechanism_io import verify_result
from disk_backend.src.mechanism_search import normalize_job
from disk_backend.src.photochemical_event_rules import photo_absorption_specs
from disk_backend.src.polymer_context import context_from_repeat_smiles
from disk_backend.src.reaction_engine import UnifiedReactionNetwork
from polymer_mechanism_agent import session


def _sulfur_maps(graphs):
    return {
        atom.GetAtomMapNum()
        for graph in graphs
        for atom in parse_molecule(graph).GetAtoms()
        if atom.GetSymbol() == "S" and atom.GetNumRadicalElectrons()
    }


def _disulfide_events(smiles):
    molecule = parse_molecule(assign_global_maps([smiles])[0])
    return [event for event in photo_absorption_specs(molecule)
            if event.get("rule_id") == "photo.absorption.disulfide"]


def test_dialkyl_disulfide_absorbs_one_photon_and_cleaves_ss():
    network = UnifiedReactionNetwork()
    parent = network.initial("C[34S][32S]C")
    molecule = parse_molecule(network.graph(parent))
    sulfur_maps = {atom.GetAtomMapNum() for atom in molecule.GetAtoms() if atom.GetSymbol() == "S"}
    absorption, = [event for event in network.excitation(parent)
                   if event["rule_id"] == "photo.absorption.disulfide"]
    assert absorption["photons"] == 1
    assert absorption["event_kind"] == "photon_absorption"
    assert absorption["family"] == "disulfide photohomolysis"
    assert absorption["physical_edits"][0]["before"] == 1
    assert absorption["physical_edits"][0]["after"] == 0
    assert set(absorption["site_maps"]) == sulfur_maps
    assert len(absorption["product_tokens"]) == 2
    assert _sulfur_maps(absorption["products"]) == sulfur_maps
    assert network.validate_event(absorption)["valid"]
    assert network.excitation(absorption["product_tokens"][0]) == []


def _disulfide_absorption(bridge, token):
    events = list(bridge.excitation(token))
    photo = [item for item in events if item.get("rule_id") == "photo.absorption.disulfide"]
    if photo:
        return photo[0]
    expansion = next(item for item in events if item.get("event_kind") == "context_expansion")
    widened, = [token for token in expansion["product_tokens"] if token.startswith("C|")]
    return next(item for item in bridge.excitation(widened)
                if item.get("rule_id") == "photo.absorption.disulfide")


def test_polymer_disulfide_photolysis_keeps_the_chain_ends():
    for smiles in ("[*:1]CCSSCC[*:2]", "[*:1]SS[*:2]"):
        bridge = ContextEventBridge(UnifiedReactionNetwork(limit=128, atom_limit=200))
        context = context_from_repeat_smiles(smiles, minimum_repeats=1, atom_budget=200)
        context.active = set(context.graph)
        token = bridge.initial(context)
        event = _disulfide_absorption(bridge, token)
        assert event["photons"] == 1
        assert event["event_kind"] == "photon_absorption"
        assert event["physical_edits"][0]["before"] == 1
        assert event["physical_edits"][0]["after"] == 0
        assert bridge.validate_event(event)["valid"]
        products = [product for product in event["product_tokens"] if product.startswith("C|")]
        assert products
        assert all(bridge.context(product).open_ports for product in products)
        assert sum(atom.GetSymbol() == "S" and atom.GetNumRadicalElectrons()
                   for product in products for atom in bridge.graph(product).GetAtoms()) == 2
        assert bridge.inventory(event["reactant_tokens"]) == bridge.inventory(event["product_tokens"])


def test_thioether_and_thiol_do_not_match_disulfide_absorption():
    for smiles in ("CSC", "CCSCC", "CS", "CCS", "c1ccccc1SC"):
        assert _disulfide_events(smiles) == [], smiles
    bridge = ContextEventBridge(UnifiedReactionNetwork(limit=64, atom_limit=120))
    context = context_from_repeat_smiles("[*:1]CCSCC[*:2]", minimum_repeats=1, atom_budget=120)
    context.active = set(context.graph)
    token = bridge.initial(context)
    assert [event for event in bridge.excitation(token)
            if event.get("rule_id") == "photo.absorption.disulfide"] == []


def test_submitted_disulfide_cleavage_satisfies_the_photon_gate():
    from polymer_mechanism_agent.step_check import open_ledger
    job = normalize_job({
        "mode": "paths",
        "reactants": ["CSSC"],
        "target": {"smiles": "[S]C", "scope": "molecule"},
        "conditions": {"allow_thermal": True, "enable_ionic": False, "max_photons": 1},
        "search": {"depth": 2, "budget": 8},
    })
    ledger = open_ledger(job)
    node = ledger["session"]["nodes"][ledger["node_id"]]
    molecule = parse_molecule(ledger["network"].graph(node["tokens"][0]))
    sulfurs = [atom.GetAtomMapNum() for atom in molecule.GetAtoms() if atom.GetSymbol() == "S"]
    assert len(sulfurs) == 2
    step = {"bond_changes": [{"atom_maps": sulfurs, "before": 1, "after": 0}],
            "photons": 1, "family": "photo.absorption.disulfide"}
    with TemporaryDirectory() as tmp:
        root = Path(tmp)
        state = {"language": "en", "job_path": str(root / "task-job.json"),
                 "task_digest": session.digest(job)}
        session.write(Path(state["job_path"]), job)
        accepted = session.execute(root, state, "submit_mechanism",
                                   {"task_digest": session.digest(job), "steps": [step]}, "ss")
        assert accepted.get("reason_code") != "light_required_no_photon_absorption"
        assert accepted["status"] == "accepted", accepted
        result = session.read(state["result_path"])
    path, = result["paths"]
    assert path["steps"][0]["rule_id"] == "photo.absorption.disulfide"
    assert path["steps"][0]["event_kind"] == "photon_absorption"
    assert path["steps"][0]["photons"] == 1
    assert sum(item["photons"] for item in path["steps"]) == 1
    assert verify_result(result)["status"] == "passed"
