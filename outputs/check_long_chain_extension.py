"""Independently validate nine finite-continuation PE/PP path examples.

Run: python outputs/check_long_chain_extension.py [--input PATH] [--out PATH]

The grafted endpoint carbons and their added H atoms have stable, distinct atom
maps. Original H and O atoms have map 0 in the source data: their permutation
equivalence is not resolved here. This script neither predicts reactions nor
asserts infinite-network or kinetic equivalence; it checks whether each recorded
reaction can be generated with the same rule and product after finite grafting.
"""
import argparse
import json
from collections import Counter
from pathlib import Path

from rdkit import Chem

from bond_energy_model import BondEnergy
from ester_rules import EsterRules, mapped_species
from photo_rules import PhotoRules
from reaction_rules_v3 import molecule


BASE = Path(__file__).resolve().parent

# (original mapped end carbon) -> [(added carbon map, interpretation), ...].
# PE C1--C5 each gains one methyl continuation, giving an n-heptane local
# environment. PP C1/C6 each gains two methyls: one for continuation and one
# for its real side methyl. The source 3-methylpentane then has a 2,4,6-
# trimethylheptane local environment. These added caps are finite proxies.
GRAFTS = {
    "pe_bond_final.json": {
        1: [(101, "left finite continuation")],
        5: [(105, "right finite continuation")],
    },
    "pp_bond_final.json": {
        1: [(101, "left finite continuation"), (102, "left side methyl")],
        6: [(106, "right finite continuation"), (107, "right side methyl")],
    },
    "pp_ch2_bond_final.json": {
        1: [(101, "left finite continuation"), (102, "left side methyl")],
        6: [(106, "right finite continuation"), (107, "right side methyl")],
    },
}


def graft(smiles, grafts):
    """Extend each present mapped endpoint, retaining its original radicals.

    Saturated methyl groups replace equivalent explicit H atoms; the grafted
    atoms are frozen only conceptually for this independent replay check.
    """
    rw = Chem.RWMol(molecule(smiles))
    for endpoint_map, groups in grafts.items():
        found = [a.GetIdx() for a in rw.GetAtoms() if a.GetAtomMapNum() == endpoint_map]
        if not found:
            continue
        if len(found) != 1:
            raise ValueError(f"Endpoint map {endpoint_map} is not unique")
        anchor = found[0]
        removable = [a.GetIdx() for a in rw.GetAtomWithIdx(anchor).GetNeighbors()
                     if a.GetSymbol() == "H" and a.GetAtomMapNum() == 0]
        if len(removable) < len(groups):
            raise ValueError(f"Endpoint map {endpoint_map} lacks H for this extension")
        for h in sorted(removable[:len(groups)], reverse=True):
            rw.RemoveAtom(h)
            if h < anchor:
                anchor -= 1
        for added_carbon_map, _role in groups:
            carbon = Chem.Atom("C")
            carbon.SetNoImplicit(True)
            carbon.SetAtomMapNum(added_carbon_map)
            c = rw.AddAtom(carbon)
            rw.AddBond(anchor, c, Chem.BondType.SINGLE)
            for offset in range(3):
                hydrogen = Chem.Atom("H")
                hydrogen.SetNoImplicit(True)
                hydrogen.SetAtomMapNum(1000 + 10 * added_carbon_map + offset)
                h = rw.AddAtom(hydrogen)
                rw.AddBond(c, h, Chem.BondType.SINGLE)
    return Chem.MolToSmiles(rw.GetMol())


def inventory(smiles_list):
    atoms = Counter()
    maps = Counter()
    for smiles in smiles_list:
        for atom in molecule(smiles).GetAtoms():
            atoms[atom.GetSymbol()] += 1
            if atom.GetAtomMapNum():
                maps[atom.GetAtomMapNum()] += 1
    return atoms, maps


def check_step(edge, grafts, thermo):
    reactants = [graft(s, grafts) for s in edge["reactants"]]
    products = [graft(s, grafts) for s in edge["products"]]
    in_inventory = inventory(reactants)
    out_inventory = inventory(products)
    target = mapped_species(".".join(products))
    rule = PhotoRules(".".join(reactants)) if edge["photons"] else EsterRules(".".join(reactants))
    info = rule.info(rule.initial)
    if info is None:
        raise ValueError("Extended reactants have unsupported electronic graph")

    expected_family = edge.get("original_family", edge["family"])
    # Historical CO+HO2 steps used the former unrestricted template name.
    # They now pass only if the dedicated CO/peroxy rule gives the same graph.
    if expected_family == "atom transfer / pi rearrangement":
        expected_family = "CO peroxide oxygen transfer"
    if edge["photons"]:
        source_state = edge.get("explicit_electronic_state", {})
        matches = [(state, event) for state, event in rule.light_absorptions(rule.initial, info)
                   if state["graph"] == target and event["family"] == expected_family
                   and state["kind"] == source_state.get("kind")]
        mode = "explicit_absorption"
    else:
        matches = [(new, event) for _t, new, event in rule.generate(rule.initial, info)
                   if new["key"] == target and event["family"] == expected_family]
        mode = "ground_or_existing_electronic_graph"

    new_heat = thermo.reaction(reactants, products, edge["photons"])["dH_bond_kJ_mol"]
    original_heat = edge["energy"]["dH_bond_kJ_mol"]
    return {
        "family": edge["family"],
        "matched_generator_family": expected_family,
        "mode": mode,
        "photons": edge["photons"],
        "extended_reactants": reactants,
        "extended_products": products,
        "rule_and_product_match": bool(matches),
        "matching_rule_count": len(matches),
        "atom_counts_match": in_inventory[0] == out_inventory[0],
        "nonzero_atom_maps_match": in_inventory[1] == out_inventory[1],
        "source_heat_kJ_mol": original_heat,
        "extended_heat_kJ_mol": new_heat,
        "heat_matches": abs(new_heat - original_heat) < 1e-7,
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", type=Path, default=BASE / "pe_pp_bond_typical_paths.json")
    parser.add_argument("--out", type=Path, default=BASE / "long_chain_extension_checks.json")
    args = parser.parse_args()
    data = json.loads(args.input.read_text(encoding="utf-8"))
    thermo = BondEnergy()
    routes = []
    for path in data["representatives"]:
        if path["source"] not in GRAFTS:
            raise ValueError(f"Unknown source model: {path['source']}")
        checks = []
        for index, edge in enumerate(path["path"]["steps"], 1):
            try:
                check = check_step(edge, GRAFTS[path["source"]], thermo)
            except (ValueError, KeyError, RuntimeError) as exc:
                check = {"error": f"{type(exc).__name__}: {exc}"}
            checks.append({"step": index, **check})
        routes.append({"name": path["name"], "source": path["source"], "steps": checks})

    all_steps = [step for route in routes for step in route["steps"]]
    fields = ("rule_and_product_match", "atom_counts_match", "nonzero_atom_maps_match", "heat_matches")
    failed = [step for step in all_steps if not all(step.get(k, False) for k in fields)]
    result = {
        "input": str(args.input),
        "scope": "9 recorded paths, each reaction independently checked on a finite saturated graph extension",
        "grafts": GRAFTS,
        "route_count": len(routes),
        "step_count": len(all_steps),
        "failures": len(failed),
        "no_DFT": True,
        "limitations": [
            "Finite methyl continuations verify local rule and bond-model agreement, not an infinite-network search or kinetic rates.",
            "Source H and oxygen atoms have map 0; their individual identities and symmetric permutations are not resolved.",
            "These per-step checks do not implement frozen-region port management or whole-path identity reconstruction.",
            "Spin crossing, cage escape and state energies are not established by graph matching.",
        ],
        "routes": routes,
    }
    args.out.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"{'PASS' if not failed else 'FAIL'} {len(routes)} routes, {len(all_steps)} steps; {len(failed)} failed; {args.out}")
    if failed:
        for step in failed:
            print(step)
        raise SystemExit(1)


if __name__ == "__main__":
    main()
