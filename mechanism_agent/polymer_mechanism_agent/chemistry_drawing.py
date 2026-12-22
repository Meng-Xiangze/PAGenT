"""Engine-side structures of accepted steps for the page: SMILES of each pool molecule and the O2 term labels.

The model does not draw reactions. The page shows the structures the engine verified.
"""
from rdkit import Chem, rdBase


def depiction_smiles(molecule):
    """Use the same tetrahedral ligand order and continuation sites as endpoint checks."""
    from .endpoints import graph
    if not isinstance(molecule, dict) or not molecule.get('atoms'):
        return None
    with rdBase.BlockLogs():
        try:
            mol = graph(molecule, keep_hs=True)
            for atom in mol.GetAtoms():
                if atom.HasProp('number'):
                    atom.SetAtomMapNum(atom.GetIntProp('number'))
            return Chem.MolToSmiles(mol)
        except (KeyError, ValueError, TypeError, RuntimeError):
            return None


def pool_species(pool):
    """Ordered species and oxygen terms from a retained receipt, before any reaction."""
    return [dict(smiles=depiction_smiles(m), term=_o2_term_of(m), sites=m.get('open_sites', []))
            for m in pool.get('molecules', [])]


def _o2_term_of(molecule):
    """The recorded term of a neutral O2 pool molecule, else None."""
    from .pool_step import _is_written_o2, _oxygen_term
    return _oxygen_term(molecule) if _is_written_o2(molecule) else None


def _is_o2_key(key):
    return key in ('O=O', '[O][O]')


O2_TERM_LABELS = {'unknown': 'O₂ (?)', 'X3Sigma_g-': '³O₂', 'triplet': '³O₂', 'a1Delta_g': '¹O₂', 'b1Sigma_g+': '¹O₂ (b¹Σg⁺)'}


def o2_state_change_fields(reactants, products, reactant_terms, product_terms, rule_id=None):
    """Compact drawing fields for a step that only changes the O2 electronic term.

    One O2 on each side, same structure, different recorded terms. Other steps
    are left as a before/after pair.
    """
    if len(reactants or []) != 1 or len(products or []) != 1:
        return None
    if not (_is_o2_key(page_species_key(reactants[0])) and _is_o2_key(page_species_key(products[0]))):
        return None
    src = (reactant_terms or [None] + [])[0] if reactant_terms else None
    dst = (product_terms or [None] + [])[0] if product_terms else None
    left, right = O2_TERM_LABELS.get(src), O2_TERM_LABELS.get(dst)
    if not left or not right or src == dst:
        return None
    fields = {
        'presentation': 'o2_state_change',
        'state_change': {'from': src, 'to': dst, 'label': left + ' → ' + right},
    }
    if isinstance(rule_id, str) and rule_id:
        fields['rule_id'] = rule_id
    return fields


def page_reaction_view(record):
    """The page still reads reaction_view.before and after as SMILES strings."""
    if not isinstance(record, dict) or record.get('reaction_view'):
        return None
    before = record.get('before') if isinstance(record.get('before'), dict) else None
    after = record.get('after') if isinstance(record.get('after'), dict) else None
    if not before or not after:
        return None
    replaced = record.get('replaced') if isinstance(record.get('replaced'), dict) else {}
    consumed = [mol_id for mol_id in replaced.get('consumed_mol_ids') or [] if isinstance(mol_id, str)]
    created = [row.get('mol_id') for row in replaced.get('new_molecules') or []
               if isinstance(row, dict) and isinstance(row.get('mol_id'), str)]
    before_by = {row.get('mol_id'): row for row in before.get('molecules') or [] if isinstance(row, dict)}
    after_by = {row.get('mol_id'): row for row in after.get('molecules') or [] if isinstance(row, dict)}
    if consumed or created:
        before_mols = [before_by[mol_id] for mol_id in consumed if mol_id in before_by]
        after_mols = [after_by[mol_id] for mol_id in created if mol_id in after_by]
    else:
        before_mols = [row for row in before.get('molecules') or [] if isinstance(row, dict)]
        after_mols = [row for row in after.get('molecules') or [] if isinstance(row, dict)]
    smiles_before = [depiction_smiles(row) for row in before_mols]
    smiles_after = [depiction_smiles(row) for row in after_mols]
    if any(value is None for value in smiles_before + smiles_after):
        return None
    view = {'before': smiles_before, 'after': smiles_after}
    for side, mols in (('before', before_mols), ('after', after_mols)):
        terms = [_o2_term_of(row) for row in mols]
        if any(terms):
            view[side + '_terms'] = terms
    change = o2_state_change_fields(
        smiles_before, smiles_after,
        view.get('before_terms'), view.get('after_terms'),
        record.get('rule_id') if isinstance(record.get('rule_id'), str) else None)
    if change:
        view.update(change)
    return view


def page_species_key(smiles):
    """Same structure on the page, ignoring atom maps.

    Written [H] and unwritten hydrogen on that atom are the same structure
    here. The page draws both as ordinary hydrogen.
    """
    if not isinstance(smiles, str) or not smiles.strip():
        return None
    params = Chem.SmilesParserParams()
    params.removeHs = False
    with rdBase.BlockLogs():
        mol = Chem.MolFromSmiles(smiles, params)
        if mol is None:
            return None
        for atom in mol.GetAtoms():
            atom.SetAtomMapNum(0)
        return Chem.MolToSmiles(Chem.RemoveHs(mol))
