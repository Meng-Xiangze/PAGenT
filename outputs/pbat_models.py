"""Construct PBAT acid-unit/B-bridge neighborhoods with exact atom provenance.

These are finite, methyl-ester-capped graph inputs, not measured PBAT chains.
The two outer methoxy groups are protected model boundaries. No intermediate,
pathway, kinetic weighting, light absorption or DFT result is preselected.

Acid units:
  A  -C(=O)-(CH2)4-C(=O)-
  T  -C(=O)-p-C6H4-C(=O)-
Bridge:
  B  -O-(CH2)4-O-

API: build_model('AA'|'AT'|'TT') and build_models(). Every heavy atom has a
unique positive map; hydrogen is explicit and retains the existing map-0
convention. Returned targets describe atom roles, never required intermediates.
"""
import argparse
import json
from collections import Counter
from pathlib import Path

from rdkit import Chem
from rdkit.Chem import rdMolDescriptors
from ester_rules import mapped_species
from reaction_rules_v3 import molecule


TARGET_ROLES = (
    'inner_A_carbonyl', 'inner_T_carbonyl', 'BDO_alpha_O', 'BDO_inner_CH2',
    'adipate_alpha_CH2', 'adipate_inner_CH2', 'aryl_ipso', 'aryl_CH',
)
EXPECTED_FORMULAS = {'AA': 'C18H30O8', 'AT': 'C20H26O8', 'TT': 'C22H22O8'}


def build_model(name):
    """Return a mapped, labeled AA, AT or TT finite local polymer model."""
    name = name.upper()
    if name not in EXPECTED_FORMULAS:
        raise ValueError('Expected AA, AT or TT')

    rw = Chem.RWMol()
    roles_by_index = {}
    acid_members = []
    guard_indices = []
    boundaries = []

    def atom(element, role):
        idx = rw.AddAtom(Chem.Atom(element))
        roles_by_index[idx] = role
        return idx

    def bond(a, b, order=Chem.BondType.SINGLE):
        rw.AddBond(a, b, order)

    def acid(kind, side):
        outer = atom('C', f'outer_{kind}_carbonyl')
        outer_oxygen = atom('O', f'outer_{kind}_carbonyl_oxygen')
        bond(outer, outer_oxygen, Chem.BondType.DOUBLE)
        inner = atom('C', f'inner_{kind}_carbonyl')
        inner_oxygen = atom('O', f'inner_{kind}_carbonyl_oxygen')
        bond(inner, inner_oxygen, Chem.BondType.DOUBLE)
        if kind == 'A':
            members = [atom('C', 'adipate_alpha_CH2' if j in (0, 3)
                            else 'adipate_inner_CH2') for j in range(4)]
            for a, b in zip([outer] + members, members + [inner]):
                bond(a, b)
        else:
            members = [atom('C', 'aryl_ipso' if j in (0, 3) else 'aryl_CH')
                       for j in range(6)]
            for j in range(6):
                # Sanitization recognizes these Kekule bonds as one aryl ring.
                bond(members[j], members[(j + 1) % 6],
                     Chem.BondType.DOUBLE if j % 2 == 0 else Chem.BondType.SINGLE)
            bond(outer, members[0])
            bond(inner, members[3])

        cap_oxygen = atom('O', f'guard_{side}_methoxy_oxygen')
        cap_carbon = atom('C', f'guard_{side}_methoxy_carbon')
        bond(outer, cap_oxygen)
        bond(cap_oxygen, cap_carbon)
        guard_indices.extend([cap_oxygen, cap_carbon])
        boundaries.append({'side': side, 'acid_kind': kind,
                           'guard_oxygen_index': cap_oxygen,
                           'guard_carbon_index': cap_carbon})
        acid_members.append({'kind': kind, 'side': side, 'outer_index': outer,
                             'inner_index': inner, 'linker_indices': members})
        return inner

    left_inner = acid(name[0], 'left')
    right_inner = acid(name[1], 'right')
    left_oxygen = atom('O', 'BDO_left_ester_oxygen')
    right_oxygen = atom('O', 'BDO_right_ester_oxygen')
    bridge = [atom('C', 'BDO_alpha_O' if j in (0, 3) else 'BDO_inner_CH2')
              for j in range(4)]
    bond(left_inner, left_oxygen)
    for a, b in zip([left_oxygen] + bridge, bridge + [right_oxygen]):
        bond(a, b)
    bond(right_oxygen, right_inner)

    m = rw.GetMol()
    Chem.SanitizeMol(m)
    for a in m.GetAtoms():
        a.SetAtomMapNum(a.GetIdx() + 1)
    m = Chem.AddHs(m)
    smiles = mapped_species(Chem.MolToSmiles(m))
    roles = {idx + 1: role for idx, role in roles_by_index.items()}
    target_maps = {role: sorted(k for k, v in roles.items() if v == role)
                   for role in TARGET_ROLES}
    for item in boundaries:
        item['guard_oxygen_map'] = item.pop('guard_oxygen_index') + 1
        item['guard_carbon_map'] = item.pop('guard_carbon_index') + 1
        item.update({
            'replace_one_methyl_H': True,
            'additional_CH2_before_next_ester_O': 3,
            'continuation': '-CH2-CH2-CH2-O-C(=O)-R-',
            'next_acid_identity': 'A or T, unresolved; enumerate if expanded',
            'policy': 'Cap atoms are protected during finite-model search; expand from the real anchor before using them reactively.',
        })
    acid_units = []
    for a in acid_members:
        acid_units.append({'kind': a['kind'], 'side': a['side'],
                           'outer_carbonyl_map': a['outer_index'] + 1,
                           'inner_carbonyl_map': a['inner_index'] + 1,
                           'linker_maps': [idx + 1 for idx in a['linker_indices']]})
    result = {
        'name': name,
        'smiles': smiles,
        'formula': rdMolDescriptors.CalcMolFormula(m),
        'roles': roles,
        'guard_maps': sorted(i + 1 for i in guard_indices),
        'target_maps': target_maps,
        'boundary_grafts': boundaries,
        'acid_units': acid_units,
        'BDO_bridge_maps': [left_oxygen + 1] + [i + 1 for i in bridge] + [right_oxygen + 1],
        'source_model': 'Finite methyl-ester-capped acid-B-acid fragment',
        'limits': ['Caps are artificial boundaries and may not initiate reactions.',
                   'AT is a local sequence; no AA/AT/TT probabilities or composition are assumed.',
                   'Maps identify heavy atoms; explicit hydrogens use map 0 and symmetric H identities are unresolved.'],
    }
    validate_model(result)
    return result


def build_models():
    """Return independent mapped finite AA, AT and TT environments."""
    return {name: build_model(name) for name in ('AA', 'AT', 'TT')}


def validate_model(case):
    """Independently check connections, para substitution and target roles."""
    m = molecule(case['smiles'])
    heavy = [a for a in m.GetAtoms() if a.GetSymbol() != 'H']
    heavy_maps = [a.GetAtomMapNum() for a in heavy]
    if len(heavy_maps) != len(set(heavy_maps)) or not all(heavy_maps):
        raise AssertionError('Heavy atom map identity is not unique')
    if any(a.GetAtomMapNum() for a in m.GetAtoms() if a.GetSymbol() == 'H'):
        raise AssertionError('This model uses H map 0')
    if set(heavy_maps) != set(case['roles']):
        raise AssertionError('Every heavy atom must have a role')
    if rdMolDescriptors.CalcMolFormula(m) != EXPECTED_FORMULAS[case['name']]:
        raise AssertionError(('Unexpected molecular formula', case['name']))
    if len(Chem.GetMolFrags(m)) != 1:
        raise AssertionError('The two acid units must share one BDO bridge')
    by_map = {a.GetAtomMapNum(): a for a in heavy}

    def bonded(a, b, order=1):
        x, y = by_map[a].GetIdx(), by_map[b].GetIdx()
        bnd = m.GetBondBetweenAtoms(x, y)
        return bool(bnd and bnd.GetBondTypeAsDouble() == order)

    for unit in case['acid_units']:
        linker = unit['linker_maps']
        assert len(linker) == (4 if unit['kind'] == 'A' else 6)
        assert bonded(unit['outer_carbonyl_map'], linker[0])
        assert bonded(unit['inner_carbonyl_map'], linker[-1] if unit['kind'] == 'A' else linker[3])
        if unit['kind'] == 'A':
            assert all(bonded(a, b) for a, b in zip(linker, linker[1:]))
            assert all(sum(n.GetSymbol() == 'H' for n in by_map[k].GetNeighbors()) == 2 for k in linker)
        else:
            ring = m.GetRingInfo().AtomRings()
            ids = {by_map[k].GetIdx() for k in linker}
            assert any(set(r) == ids and len(r) == 6 for r in ring)
            assert all(by_map[k].GetSymbol() == 'C' for k in linker)
            ring_bonds = [m.GetBondBetweenAtoms(by_map[linker[j]].GetIdx(),
                                              by_map[linker[(j + 1) % 6]].GetIdx()) for j in range(6)]
            assert all(ring_bonds) and sum(b.GetBondTypeAsDouble() == 2 for b in ring_bonds) == 3
            assert len(Chem.GetShortestPath(m, by_map[linker[0]].GetIdx(), by_map[linker[3]].GetIdx())) == 4
            assert all(sum(n.GetSymbol() == 'H' for n in by_map[k].GetNeighbors()) == (0 if j in (0, 3) else 1)
                       for j, k in enumerate(linker))
        for carbonyl in (unit['outer_carbonyl_map'], unit['inner_carbonyl_map']):
            c = by_map[carbonyl]
            assert sum(n.GetSymbol() == 'O' and m.GetBondBetweenAtoms(c.GetIdx(), n.GetIdx()).GetBondTypeAsDouble() == 2
                       for n in c.GetNeighbors()) == 1
            assert sum(n.GetSymbol() == 'O' and m.GetBondBetweenAtoms(c.GetIdx(), n.GetIdx()).GetBondTypeAsDouble() == 1
                       for n in c.GetNeighbors()) == 1

    bridge = case['BDO_bridge_maps']
    assert len(bridge) == 6 and [by_map[k].GetSymbol() for k in bridge] == ['O', 'C', 'C', 'C', 'C', 'O']
    assert all(bonded(a, b) for a, b in zip(bridge, bridge[1:]))
    assert all(sum(n.GetSymbol() == 'H' for n in by_map[k].GetNeighbors()) == 2 for k in bridge[1:-1])
    assert bonded(bridge[0], case['acid_units'][0]['inner_carbonyl_map'])
    assert bonded(bridge[-1], case['acid_units'][1]['inner_carbonyl_map'])
    assert set(case['guard_maps']) == {b[f'guard_{el}_map'] for b in case['boundary_grafts'] for el in ('oxygen', 'carbon')}
    for boundary in case['boundary_grafts']:
        o, c = boundary['guard_oxygen_map'], boundary['guard_carbon_map']
        assert by_map[o].GetSymbol() == 'O' and by_map[c].GetSymbol() == 'C' and bonded(o, c)
        assert sum(n.GetSymbol() == 'H' for n in by_map[c].GetNeighbors()) == 3
    counts = Counter(a['kind'] for a in case['acid_units'])
    assert len(case['target_maps']['inner_A_carbonyl']) == counts['A']
    assert len(case['target_maps']['inner_T_carbonyl']) == counts['T']
    assert len(case['target_maps']['adipate_alpha_CH2']) == 2 * counts['A']
    assert len(case['target_maps']['adipate_inner_CH2']) == 2 * counts['A']
    assert len(case['target_maps']['aryl_ipso']) == 2 * counts['T']
    assert len(case['target_maps']['aryl_CH']) == 4 * counts['T']
    assert len(case['target_maps']['BDO_alpha_O']) == 2
    assert len(case['target_maps']['BDO_inner_CH2']) == 2
    return True


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--out', type=Path, help='Optional JSON model output')
    args = p.parse_args()
    cases = build_models()
    for name, case in cases.items():
        m = molecule(case['smiles'])
        print(name, case['formula'], f"heavy={sum(a.GetSymbol() != 'H' for a in m.GetAtoms())}",
              f"atoms_with_H={m.GetNumAtoms()}", f"guard={case['guard_maps']}",
              'targets=' + ','.join(f'{k}:{len(v)}' for k, v in case['target_maps'].items()))
    if args.out:
        args.out.write_text(json.dumps(cases, ensure_ascii=False, indent=2), encoding='utf-8')
    print('PASS A/T connectivity, para aryl substitution, BDO length, H counts and unique heavy maps')


if __name__ == '__main__':
    main()
