"""Small cached RDKit renderings of the exact species returned in tool receipts."""
from functools import lru_cache


@lru_cache(maxsize=256)
def species_svg(smiles):
    from rdkit import Chem, rdBase
    from rdkit.Chem import rdDepictor
    from rdkit.Chem.Draw import rdMolDraw2D

    if not 0 < len(smiles) <= 4096:
        raise ValueError('Unsupported structure length')
    with rdBase.BlockLogs():
        mol = Chem.MolFromSmiles(smiles)
    if mol is None or not 0 < mol.GetNumAtoms() <= 200:
        raise ValueError('Cannot draw this molecular structure')
    for atom in mol.GetAtoms():
        atom.SetAtomMapNum(0)
    rdDepictor.Compute2DCoords(mol)
    width = min(780, max(120, 25 * mol.GetNumAtoms() + 72))
    drawer = rdMolDraw2D.MolDraw2DSVG(width, 130)
    options = drawer.drawOptions()
    options.clearBackground = False
    options.padding = .12
    options.bondLineWidth = 2
    options.fixedBondLength = 26
    options.maxFontSize = 21
    options.minFontSize = 12
    drawer.DrawMolecule(mol)
    drawer.FinishDrawing()
    return drawer.GetDrawingText()
