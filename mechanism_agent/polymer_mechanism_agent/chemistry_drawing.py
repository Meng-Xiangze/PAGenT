"""Validate depictable chat structures without applying a reaction or chemical policy."""
from collections import Counter
from rdkit import Chem, rdBase


def _identity(molecule):
    clean = Chem.Mol(molecule)
    for atom in clean.GetAtoms():
        atom.SetAtomMapNum(0)
    clean = Chem.RemoveHs(clean)
    return Chem.MolToSmiles(clean, isomericSmiles=True)


def _facts(molecule):
    atoms = Counter((a.GetSymbol(), a.GetIsotope()) for a in Chem.AddHs(molecule).GetAtoms())
    return (atoms, sum(a.GetFormalCharge() for a in molecule.GetAtoms()),
            sum(a.GetNumRadicalElectrons() for a in molecule.GetAtoms()))


def _reactant_mismatches(molecules, rows):
    available = {}
    with rdBase.BlockLogs():
        for row in rows:
            source = row.get('smiles') or row.get('mapped_smiles')
            mol = Chem.MolFromSmiles(source) if source else None
            if mol is None:
                continue
            for frag in Chem.GetMolFrags(mol, asMols=True):
                key = _identity(frag)
                if key not in available:
                    atoms, charge, radicals = _facts(frag)
                    available[key] = [0, atoms, charge, radicals]
                available[key][0] += 1
    mismatches = []
    for index, molecule in enumerate(molecules, 1):
        for frag in Chem.GetMolFrags(molecule, asMols=True):
            key = _identity(frag)
            if key in available and available[key][0]:
                available[key][0] -= 1
                continue
            atoms, charge, radicals = _facts(frag)
            candidates = []
            heavy = {k:v for k,v in atoms.items() if k[0]!='H'}
            for exact, (count, expected, expected_charge, expected_radicals) in available.items():
                if {k:v for k,v in expected.items() if k[0]!='H'} != heavy:
                    continue
                candidates.append({
                    'recorded_smiles':exact, 'remaining_count':count,
                    'hydrogen_delta':sum(v for k,v in atoms.items() if k[0]=='H')-
                                     sum(v for k,v in expected.items() if k[0]=='H'),
                    'formal_charge_delta':charge-expected_charge,
                    'unpaired_electron_delta':radicals-expected_radicals,
                })
            candidates.sort(key=lambda c: (abs(c['hydrogen_delta']), abs(c['formal_charge_delta']),
                                           abs(c['unpaired_electron_delta']), c['recorded_smiles']))
            mismatches.append({'reactant_number':index, 'submitted_smiles':key,
                               'same_heavy_atom_inventory':candidates[:3]})
    return mismatches


def _balance_delta(reactants, products):
    delta = Counter()
    charge = 0
    for sign, molecules in ((-1, reactants), (1, products)):
        for mol in molecules:
            atoms, formal_charge, _ = _facts(mol)
            for k,n in atoms.items():
                delta[k] += sign*n
            charge += sign*formal_charge
    return {'atoms': {f'{isotope or ""}{element}':n for (element,isotope),n in sorted(delta.items()) if n},
            'formal_charge':charge}


def draw_chemistry(args, language='zh', *, mixture=None):
    reactants = args.get('reactants') or []
    products = args.get('products') or []
    zh = language != 'en'
    parser = Chem.SmilesParserParams()
    parser.removeHs = False
    parsed = {'reactants': [], 'products': []}
    for side, items in (('reactants', reactants), ('products', products)):
        for index, smiles in enumerate(items, 1):
            with rdBase.BlockLogs():
                molecule = (Chem.MolFromSmiles(smiles, parser)
                            if isinstance(smiles, str) and smiles.strip() else None)
            if molecule is None or not 0 < molecule.GetNumAtoms() <= 300:
                return {'status': 'rejected', 'reason_code': 'structure_not_drawable',
                        'reason': ('这项结构无法绘制，请核对 SMILES 或将长链简化为明确标注的局部片段。'
                                   if zh else 'This structure cannot be drawn. Check its SMILES or show a clearly labeled local fragment.'),
                        'side': side, 'item_number': index, 'state_changed': False}
            parsed[side].append(molecule)
    if not reactants:
        return {'status': 'rejected', 'reason_code': 'missing_structure',
                'reason': '请给出至少一个结构。' if zh else 'Provide at least one structure.',
                'state_changed': False}
    basis = args.get('basis') or ('current' if mixture and products else 'illustration')
    caption = (args.get('caption') or '').strip()
    checked = {}
    if products and basis == 'current':
        if not mixture:
            return {'status':'rejected','reason_code':'no_current_state','state_changed':False,
                    'reason':'没有已记录的当前物料状态。' if zh else 'There is no recorded current mixture.'}
        checked = {'reference_prefix':mixture['prefix_digest']}
        mismatches = _reactant_mismatches(parsed['reactants'],mixture['species'])
        if mismatches:
            return {'status':'rejected','reason_code':'reactants_do_not_match_current_state',
                    'reason':('图中反应物与当前已核对状态不一致。回执中的差值按「图中减当前」计算。'
                              if zh else 'Drawn reactants do not match the current recorded state. Deltas are drawn minus recorded.'),
                    'state_changed':False,'reaction_verified':False,
                    'reactant_mismatches':mismatches,**checked}
        delta = _balance_delta(parsed['reactants'],parsed['products'])
        if delta['atoms'] or delta['formal_charge']:
            return {'status':'rejected','reason_code':'drawing_not_balanced',
                    'reason':('这张图的反应物与产物不守恒。差值按「产物减反应物」计算。'
                              if zh else 'Drawn reactants and products do not balance. Deltas are products minus reactants.'),
                    'state_changed':False,'reaction_verified':False,'balance_delta':delta,**checked}
        checked['reactants_match_current_state'] = True
    if products:
        label = (('候选步骤，未验证。' if zh else 'Proposed step, not verified.') if checked else
                 ('独立示意，未验证。' if zh else 'Standalone illustration, not verified.'))
        caption = (label+' '+caption).strip()
    return {'status': 'drawn', 'state_changed': False, 'reaction_verified': False, 'basis':basis, **checked,
            'chemical_drawing': {'kind': 'reaction' if products else 'structure',
                                 'reactants': reactants, 'products': products, 'caption':caption}}
