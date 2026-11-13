"""Targeted rule-coverage probes, not a free PMMA pathway search.

The deliberately small three-repeat graph is a unit test. Artificial methyl
caps are frozen. It does not prove independence from end proximity or quantify
competition; use a larger interior window for the production search.
"""
from collections import Counter
from pathlib import Path
import sys

from rdkit import Chem, RDLogger

sys.path.insert(0, str(Path(__file__).resolve().parent))
from elementary_event_network import ElementaryBondNetwork
from reaction_rules_v3 import molecule
from search_reaction_paths import normalized_forms

RDLogger.DisableLog("rdApp.warning")

SUBSTRATE = (
    "[CH3:1][C:2]([CH3:3])([C:4](=[O:5])[O:6][CH3:7])"
    "[CH2:8][C:9]([CH3:10])([C:11](=[O:12])[O:13][CH3:14])"
    "[CH2:15][C:16]([CH3:17])([C:18](=[O:19])[O:20][CH3:21])[CH3:22]"
)
TARGET = set(normalized_forms("C=C(C)C(=O)OC"))


def atom_inventory(network, tokens):
    result = Counter()
    for token in tokens:
        for atom in molecule(network.graph(token)).GetAtoms():
            result[(atom.GetSymbol(), atom.GetIsotope(), atom.GetAtomMapNum())] += 1
    return result


def atom_maps(network, token):
    return {a.GetAtomMapNum() for a in molecule(network.graph(token)).GetAtoms()}


def edits_in_maps(edge, field="physical_edits"):
    source = molecule(".".join(edge["reactants"]))
    maps = edge["source_atom_maps"]
    return [
        (source.GetAtomWithIdx(e["atoms"][0]).GetSymbol(),
         maps[e["atoms"][0]],
         source.GetAtomWithIdx(e["atoms"][1]).GetSymbol(),
         maps[e["atoms"][1]], e["before"], e["after"])
        for e in edge.get(field, [])
    ]


def has_edit(edge, sites, before, after):
    return any({a[1], a[3]} == sites and a[4:] == (before, after)
               for a in edits_in_maps(edge))


def conserved(network, edge):
    assert atom_inventory(network, edge["reactant_tokens"]) == atom_inventory(
        network, edge["product_tokens"]), edge["family"]


def is_target(network, token):
    return bool(TARGET.intersection(normalized_forms(network.graph(token))))


def main():
    network = ElementaryBondNetwork(256, atom_limit=90, guard_maps=[1, 22])
    polymer = network.initial(SUBSTRATE)
    candidates = network.candidates((polymer,))
    # A guard prevents physical changes to both artificial methyl caps. Atom
    # inventories are mapped, including all explicit hydrogen atoms.
    for edge in candidates:
        conserved(network, edge)
        assert all(1 not in (p[1], p[3]) and 22 not in (p[1], p[3])
                   for p in edits_in_maps(edge))

    first = next(e for e in candidates if e["family"] == "sigma homolysis"
                 and has_edit(e, {9, 15}, 1, 0))
    macroradical = next(t for t in first["product_tokens"] if 9 in atom_maps(network, t))
    other_fragment = next(t for t in first["product_tokens"] if t != macroradical)
    assert not network.excitation(macroradical), "the radical cannot directly absorb"
    beta = next(e for e in network.candidates((macroradical,))
                if e["family"] == "beta scission"
                and any(is_target(network, t) for t in e["product_tokens"]))
    conserved(network, beta)
    assert has_edit(beta, {2, 8}, 1, 0) and has_edit(beta, {8, 9}, 1, 2)
    target = next(t for t in beta["product_tokens"] if is_target(network, t))
    assert atom_maps(network, target) >= {8, 9, 10, 11, 12, 13, 14}
    assert atom_inventory(network, (polymer,)) == atom_inventory(
        network, (*beta["product_tokens"], other_fragment))
    assert sum(a.GetNumRadicalElectrons() for a in molecule(network.graph(other_fragment)).GetAtoms()) == 1
    beta_remnant = next(t for t in beta["product_tokens"] if t != target)
    assert sum(a.GetNumRadicalElectrons() for a in molecule(network.graph(beta_remnant)).GetAtoms()) == 1
    assert not any(a.GetNumRadicalElectrons() for a in molecule(network.graph(target)).GetAtoms())
    assert not any(atom.GetFormalCharge() for t in beta["product_tokens"]
                   for atom in molecule(network.graph(t)).GetAtoms())

    # A triplet O2 molecule can be captured by the same macro-radical.
    oxygen = network.initial("O=O")
    assert network.descriptor(oxygen)["term"] == "X3Sigma_g-"
    capture = next(e for e in network.candidates((macroradical, oxygen))
                   if e["family"] == "radical addition to pi bond"
                   and any(p[4:] == (0, 1) and {p[0], p[2]} == {"C", "O"}
                           and 9 in (p[1], p[3]) for p in edits_in_maps(e)))
    conserved(network, capture)

    # The ester may absorb only as a closed-shell ground-state graph in this
    # formal model; actual band, intensity and excitation surface are unknown.
    absorptions = network.excitation(polymer)
    absorption = next(e for e in absorptions
                      if set(e["excitation_bond_maps"]) == {11, 12})
    assert absorption["photons"] == 1 and not absorption["physical_edits"]
    excited = absorption["product_tokens"][0]
    assert network.descriptor(excited)["kind"] == "carbonyl_excited_diradical"
    assert network.descriptor(excited)["spin"] == "singlet"
    alpha = next(e for e in network.candidates((excited,))
                 if e["family"] == "excited carbonyl alpha cleavage"
                 and has_edit(e, {9, 11}, 1, 0))
    conserved(network, alpha)
    assert alpha["photons"] == 0
    ensemble = alpha["product_tokens"][0]
    assert network.descriptor(ensemble)["kind"] == "correlated_fragment_ensemble"
    release = next(e for e in network.state_channels((ensemble,))
                   if e["family"] == "fragment correlation release")
    fragment = next(t for t in release["product_tokens"] if 9 in atom_maps(network, t))
    assert 11 not in atom_maps(network, fragment), "cleaved repeat loses its ester group"
    relaxed = next(e for e in network.state_channels((fragment,))
                   if e["family"] == "product electronic relaxation")
    assert relaxed["photons"] == release["photons"] == 0

    print("PASS: cap guards, sigma homolysis, beta scission, triplet O2 capture, "
          "carbonyl absorption/alpha cleavage, and product-state bookkeeping")
    for name, edge in (("homolysis", first), ("beta", beta), ("O2 capture", capture),
                       ("absorption", absorption), ("photo alpha", alpha)):
        print(name, "physical", edits_in_maps(edge),
              "resonance", edits_in_maps(edge, "resonance_edits"),
              "dH_bond", edge["energy"]["dH_bond_kJ_mol"],
              "photons", edge["photons"])
    print("Caution: capped three-repeat rule probe, not a searched or validated PMMA mechanism.")


if __name__ == "__main__":
    main()
