"""Helpers shared by the kernel checks. No files are written."""

import importlib
import sys
from collections import Counter
from pathlib import Path

ROOT = (Path(__file__).resolve().parents[1] / 'mechanism')
sys.path.insert(0, str(ROOT))


def setup():
    for path in (ROOT / "disk_backend" / "src").glob("*.py"):
        if path.stem != "__init__":
            sys.modules[path.stem] = importlib.import_module("disk_backend.src." + path.stem)


def verify_path(result, path, network):
    state = Counter(result["initial_tokens"])
    for edge in path["steps"]:
        network.validate_event(edge)
        consumed = Counter(edge["reactant_tokens"])
        assert not consumed - state
        state.subtract(consumed)
        state.update(edge["product_tokens"])
        state = +state
    assert state == Counter(path["final_tokens"]) and state[path["target_token"]] > 0
    assert sum(event.get("photons", 0) for event in path["steps"]) == path["photons"]
    return {"status": "passed", "events_verified": len(path["steps"])}


def hydrolysis_path(path, network, initial_tokens, job):
    """Accept a net acyl-link hydrolysis, without naming an event family."""
    from disk_backend.src.mechanism_search import _mol, _endpoint_status
    try:
        verify_path({"initial_tokens": initial_tokens}, path, network)
        endpoint = _endpoint_status(network, path["final_tokens"], job,
            steps=path["steps"], initial=initial_tokens,
            dependency_indices=path["target_dependency"]["event_indices"])
        if not endpoint["complete"]:
            return False
    except (AssertionError, ValueError, RuntimeError):
        return False

    def pair(a, b):
        return frozenset((a, b))

    def graphs(tokens):
        return [_mol(network, token) for token in tokens]

    final = graphs(path["final_tokens"])
    final_bonds = {pair(bond.GetBeginAtom().GetAtomMapNum(), bond.GetEndAtom().GetAtomMapNum())
                   for molecule in final for bond in molecule.GetBonds()}
    initial_bonds = set()
    formed = set()
    motifs = set()
    water_oxygen = set()
    cuts = []
    target = set(path["target_dependency"]["target_atom_maps"])
    dependent = set(path["target_dependency"]["event_indices"])

    def observe(tokens):
        for molecule in graphs(tokens):
            real = [atom for atom in molecule.GetAtoms() if atom.GetAtomicNum() not in (0, 1)]
            if (len(real) == 1 and real[0].GetSymbol() == "O" and
                    not real[0].GetNumRadicalElectrons() and
                    any(atom.GetAtomicNum() == 1 for atom in molecule.GetAtoms())):
                water_oxygen.add(real[0].GetAtomMapNum())
            for bond in molecule.GetBonds():
                left, right = bond.GetBeginAtom(), bond.GetEndAtom()
                key = pair(left.GetAtomMapNum(), right.GetAtomMapNum())
                if left.GetAtomicNum() and right.GetAtomicNum() and key not in formed:
                    initial_bonds.add(key)
            for carbon in molecule.GetAtoms():
                if carbon.GetSymbol() != "C" or not any(
                        bond.GetBondTypeAsDouble() == 2 and bond.GetOtherAtom(carbon).GetSymbol() == "O"
                        for bond in carbon.GetBonds()):
                    continue
                carbon_map = carbon.GetAtomMapNum()
                for bond in carbon.GetBonds():
                    other = bond.GetOtherAtom(carbon)
                    other_map = other.GetAtomMapNum()
                    if bond.GetBondTypeAsDouble() != 1 or other.GetSymbol() not in ("O", "N", "S", "F", "Cl", "Br"):
                        continue
                    if pair(carbon_map, other_map) not in initial_bonds or pair(carbon_map, other_map) in formed:
                        continue
                    others = [atom for atom in other.GetNeighbors()
                              if atom.GetIdx() != carbon.GetIdx() and atom.GetAtomicNum() not in (0, 1)]
                    if other.GetSymbol() == "O" and not others:
                        continue
                    if not others:
                        motifs.add((carbon_map, other_map, None))
                    for atom in others:
                        atom_map = atom.GetAtomMapNum()
                        if pair(other_map, atom_map) in initial_bonds and pair(other_map, atom_map) not in formed:
                            motifs.add((carbon_map, other_map, atom_map))

    observe(initial_tokens)
    for index, edge in enumerate(path["steps"]):
        observe(edge["reactant_tokens"])
        maps = edge.get("source_atom_maps", [])
        for edit in edge.get("physical_edits", []):
            key = pair(*(maps[i] for i in edit["atoms"]))
            if edit["before"] == 0 and edit["after"]:
                formed.add(key)
            elif edit["before"] and edit["after"] == 0 and index in dependent and key & target:
                cuts.append(key)
    for carbon_map, other_map, atom_map in motifs:
        for cut in cuts:
            if cut in final_bonds:
                continue
            if cut == pair(carbon_map, other_map) and (atom_map is None or pair(other_map, atom_map) in final_bonds):
                center = carbon_map
            elif atom_map is not None and cut == pair(other_map, atom_map) and pair(carbon_map, other_map) in final_bonds:
                center = atom_map
            else:
                continue
            if any(pair(center, oxygen_map) in final_bonds and pair(center, oxygen_map) in formed and
                   oxygen_map not in (carbon_map, other_map, atom_map) for oxygen_map in water_oxygen):
                return True
    return False
