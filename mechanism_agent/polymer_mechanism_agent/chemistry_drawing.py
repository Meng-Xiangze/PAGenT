"""Validate depictable chat structures without applying a reaction or chemical policy."""
from rdkit import Chem, rdBase


def draw_chemistry(args, language='zh'):
    reactants = args.get('reactants') or []
    products = args.get('products') or []
    zh = language != 'en'
    parser = Chem.SmilesParserParams()
    parser.removeHs = False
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
    if not reactants:
        return {'status': 'rejected', 'reason_code': 'missing_structure',
                'reason': '请给出至少一个结构。' if zh else 'Provide at least one structure.',
                'state_changed': False}
    return {'status': 'drawn', 'state_changed': False, 'reaction_verified': False,
            'chemical_drawing': {'kind': 'reaction' if products else 'structure',
                                 'reactants': reactants, 'products': products,
                                 'caption': (args.get('caption') or '').strip()}}
