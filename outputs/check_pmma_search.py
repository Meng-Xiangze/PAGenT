"""Regression checks for the protected PMMA-to-MMA search.

The two-step test below actually searches from saturated PMMA.  It checks a
bounded sample, not reaction barriers, complete chemistry, or convergence.
"""
from argparse import Namespace
from pathlib import Path
import json
import sys

from rdkit import Chem, RDLogger

sys.path.insert(0, str(Path(__file__).resolve().parent))
from elementary_event_network import ElementaryBondNetwork
from pmma_models import build_model, expand_boundary, validate_model
from polymer_boundary import PolymerBoundary, pmma_boundary
from reaction_rules_v3 import molecule
from search_pmma_mma import (
    atom_inventory, eligible_mma, is_mma, native_candidates,
    oxygen_participation, run,
)


def heavy_bonds(mol):
    return {
        tuple(sorted((b.GetBeginAtom().GetAtomMapNum(), b.GetEndAtom().GetAtomMapNum()))):
            b.GetBondTypeAsDouble()
        for b in mol.GetBonds()
        if b.GetBeginAtom().GetAtomMapNum() and b.GetEndAtom().GetAtomMapNum()
    }


def h_count(mol, mapping):
    atom = next(a for a in mol.GetAtoms() if a.GetAtomMapNum() == mapping)
    return sum(n.GetSymbol() == 'H' for n in atom.GetNeighbors())


def mapped_target(first_map):
    mol = Chem.MolFromSmiles('C=C(C)C(=O)OC')
    for i, atom in enumerate(mol.GetAtoms()):
        atom.SetAtomMapNum(first_map + i)
    return Chem.MolToSmiles(Chem.AddHs(mol))


def main():
    RDLogger.DisableLog('rdApp.warning')
    for repeats in (2, 3, 4):
        assert validate_model(build_model(repeats))

    model = build_model(3)
    extended = expand_boundary(model)
    boundary, graft_model = pmma_boundary(model, {1001,1002})
    old, new = molecule(model['smiles']), molecule(extended['smiles'])
    old_maps = set(map(int, model['roles']))
    assert old_maps <= set(map(int, extended['roles']))
    assert not old_maps.intersection(extended['guard_maps'])
    assert heavy_bonds(old).items() <= heavy_bonds(new).items()
    left, right = model['backbone_maps'][0], model['backbone_maps'][-1]
    assert (h_count(old, left), h_count(new, left)) == (1, 0)
    assert (h_count(old, right), h_count(new, right)) == (3, 2)
    assert extended['repeats'] == 5 and validate_model(extended)
    assert boundary.describe(model['smiles'])[0]['kind'] == 'polymer_region'
    assert len(boundary.describe(model['smiles'])[0]['ports']) == 2
    assert {p['anchor_map'] for p in model['ports']} == {left,right}
    grafted=boundary.graft(model['smiles'])
    assert heavy_bonds(molecule(grafted['graph'])) == heavy_bonds(molecule(graft_model['smiles']))
    assert grafted['original_maps_preserved'] and len(grafted['ports']) == 2

    # Moving the notional repeat boundary is not chemical rearrangement.
    adjacent = {(c['quaternary_C'], c['methylene_C']) for c in native_candidates(model)}
    first_q = model['units'][0]['backbone_quaternary']
    assert (first_q, model['units'][0]['backbone_CH2']) in adjacent
    assert (first_q, model['units'][1]['backbone_CH2']) in adjacent

    net = ElementaryBondNetwork(48, atom_limit=88, guard_maps=model['guard_maps'])
    assert is_mma(mapped_target(100))
    assert not is_mma(Chem.MolToSmiles(Chem.AddHs(Chem.MolFromSmiles('C=CC(=O)OCC'))))
    assert not is_mma(Chem.MolToSmiles(Chem.AddHs(Chem.MolFromSmiles('C=C(C)C(=O)[O-]'))))
    safe = net.initial(mapped_target(100))
    cap = Chem.MolFromSmiles('C=C(C)C(=O)OC')
    for atom, mapping in zip(cap.GetAtoms(), [100,101,right,103,104,105,106]):
        atom.SetAtomMapNum(mapping)
    fake = Chem.MolToSmiles(Chem.AddHs(cap))
    guard = net.initial(fake)  # fake target carries the right continuation port
    result = boundary.resolve_target(fake,is_mma)
    assert result['initial_status']=='unresolved' and result['raw_graph_is_target']
    assert result['initial_components'][0]['kind']=='polymer_region'
    assert result['status']=='expanded_not_target' and result['expansion_audit']['attempted']
    assert result['expansion_audit']['original_maps_preserved']
    assert result['expansion_audit']['remaining_open_ports']
    assert not is_mma(result['expansion_audit']['graph'])
    assert PolymerBoundary(model['ports']).resolve_target(fake,is_mma)['status']=='unresolved'
    assert eligible_mma(net, safe, boundary)
    assert not eligible_mma(net, guard, boundary)
    oxygen = net.initial('[O:1001]=[O:1002]')
    assert oxygen.startswith('O|') and net.descriptor(oxygen)['term'] == 'X3Sigma_g-'
    assert not net.excitation(oxygen)
    assert oxygen_participation({'reactant_tokens': [oxygen]})
    assert not oxygen_participation({'reactant_tokens': [oxygen], 'physical_event': False})

    # Small actual free search: no saved radical, intermediate, or MMA seed.
    work = Path(__file__).resolve().parent.parent / 'work'
    work.mkdir(exist_ok=True)
    outfile = work / 'pmma_regression_smoke.json'
    args = Namespace(repeats=3, oxygen_molecules=0, max_photons=0, beam=2,
                     depth=2, budget=4, local=48, atom_limit=88,
                     class_cap=12, out=str(outfile))
    run(args)
    data = json.loads(outfile.read_text(encoding='utf-8'))
    assert data['complete'] and data['no_DFT'] and not data['seed_intermediates']
    assert not data['mandatory_intermediates'] and len(data['start']) == 1
    assert data['paths'], 'Search did not find any valid free neutral MMA'
    expected = atom_inventory(net, data['start'])
    for path in data['paths']:
        assert path['photons'] == 0 and not path['oxygen_involved']
        assert eligible_mma(net, path['MMA_token'], boundary)
        assert path['boundary_resolution']['target']['status']=='target'
        assert not path['boundary_resolution']['target']['ports']
        assert any(c['kind']=='polymer_region' for f in path['boundary_resolution']['final_components'] for c in f['components'])
        assert not set(path['MMA_provenance']['heavy_maps']).intersection(model['guard_maps'])
        assert atom_inventory(net, path['final_tokens']) == expected
        assert sum(e['photons'] for e in path['steps']) == 0
        assert sum(e['energy']['dH_bond_kJ_mol'] for e in path['steps']) == path['net_dH_bond_kJ_mol']
        for edge in path['steps']:
            assert atom_inventory(net, edge['reactant_tokens']) == atom_inventory(net, edge['product_tokens'])
            maps = edge['source_atom_maps']
            assert not any(maps[i] in model['guard_maps']
                           for edit in edge.get('physical_edits', edge['edits'])
                           for i in edit['atoms'])
    assert any([e['family'] for e in p['steps']] == ['sigma homolysis', 'beta scission']
               for p in data['paths'])
    first = data['paths'][0]['steps'][0]
    radical = next(t for t in first['product_tokens']
                   if any(a.GetNumRadicalElectrons() for a in molecule(net.graph(t)).GetAtoms()))
    assert not net.excitation(radical)
    print('PASS: protected PMMA windows, continuation, target identity and caps,')
    print('O2/excitation bookkeeping, and bounded unseeded MMA pathway search')


if __name__ == '__main__':
    main()
