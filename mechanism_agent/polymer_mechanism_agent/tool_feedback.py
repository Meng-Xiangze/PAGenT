"""Stable tool receipts; chemistry facts are produced by the tool owning the data."""

RECEIPT_SCHEMA = 'pagent.tool-receipt.v2'


def refusal(status, reason_code, message, detail=None):
    """One English refusal. message is a single line; detail holds the structured data."""
    return {'status': status, 'reason_code': reason_code, 'message': message,
            'detail': {} if detail is None else detail}


def outcome(result):
    if result.get('error'):
        return 'error'
    status = result.get('status')
    if status in ('deferred', 'interrupted', 'ambiguous'):
        return status
    if result.get('validated') is False or result.get('verified') is False or status in ('rejected', 'invalid'):
        return 'rejected'
    if result.get('stop_reason') == 'user_stopped':
        return 'interrupted'
    return 'returned'


def feedback(entry, call_id, evidence=None, *, language='en'):
    """Build one English receipt; do not translate user-supplied evidence."""
    from .receipt_guidance import receipt_guidance
    result = entry['result']
    visible = dict(result if evidence is None else evidence)
    producer_action = visible.pop('next_action', None)
    guide = receipt_guidance(entry.get('tool'), result, 'en', evidence=visible)
    pool_receipt = 'pool' in result and entry.get('tool') != 'verify_step'
    if producer_action and (
            pool_receipt or
            guide['next_action']['code'] in
            ('use_returned_evidence', 'resolve_prerequisite')):
        guide['next_action'] = dict(guide['next_action'], text=producer_action)
    elif pool_receipt and guide['next_action']['code'] == 'report_rejected_input':
        guide['next_action'] = dict(guide['next_action'], text=(
            'The pool is unchanged. n is unchanged. problems lists every reason. Read this complete pool.'))
    from .facade import envelope
    return envelope(entry, call_id, visible, guide, outcome(result))


def molecule_facts(mol, *, scope='molecule'):
    """Project an already parsed RDKit molecule without filling, capping or editing it."""
    from rdkit import Chem
    from rdkit.Chem.rdMolDescriptors import CalcMolFormula
    atoms = list(mol.GetAtoms())
    def ref(atom):
        return atom.GetAtomMapNum() or None
    finite = scope == 'molecule' and all(atom.GetAtomicNum() for atom in atoms)
    return {'scope': scope, 'canonical_smiles': Chem.MolToSmiles(mol),
            'formula': CalcMolFormula(mol) if finite else None,
            'formal_charge': sum(atom.GetFormalCharge() for atom in atoms),
            'atoms': [
                {'index': atom.GetIdx() + 1, 'map': ref(atom), 'element': atom.GetSymbol(),
                 'formal_charge': atom.GetFormalCharge(),
                 'radical_electrons': atom.GetNumRadicalElectrons(),
                 'implicit_h': atom.GetNumImplicitHs(), 'bracket_h': atom.GetNumExplicitHs(),
                 'explicit_h_neighbors': [n.GetIdx() + 1 for n in atom.GetNeighbors() if n.GetAtomicNum() == 1],
                 'attachment_port': atom.GetAtomicNum() == 0}
                for atom in atoms],
            'bonds': [
                {'atoms': [bond.GetBeginAtomIdx() + 1, bond.GetEndAtomIdx() + 1],
                 'order': bond.GetBondTypeAsDouble()}
                for bond in mol.GetBonds()]}


def target_facts(spec, mol=None):
    """Read the selector the tool actually uses. Query atoms don't imply valence/H."""
    if not spec:
        return None
    from rdkit import Chem
    scope = spec.get('scope', 'molecule')
    if spec.get('smarts'):
        return {'scope': scope, 'smarts': spec['smarts'], 'hydrogen_policy': 'query_constraints_only'}
    if mol is None:
        mol = Chem.MolFromSmiles(spec['smiles'])
    return {'smiles': spec['smiles'], **molecule_facts(mol, scope=scope)} if mol is not None else None
