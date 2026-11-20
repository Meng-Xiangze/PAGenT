"""Model-facing receipts and preflight previews, separate from durable tool results."""
import json


def chemical_arguments(tool, args):
    """Only fields interpreted as chemical syntax. Do not replay whole tool inputs."""
    rows = []
    def add(label, value, mode):
        if isinstance(value, str) and value:
            rows.append((label, value, mode))
    if tool == 'define_material':
        add('repeat_smiles', args.get('repeat_smiles'), 'fragment')
    if tool == 'define_explicit_context':
        add('mapped_smiles', args.get('mapped_smiles'), 'molecule')
    if tool in ('build_search_task', 'search_gap'):
        add('target_smiles', args.get('target_smiles'),
            'molecule' if args.get('target_scope', 'molecule') == 'molecule' else 'fragment')
        add('target_smarts', args.get('target_smarts'), 'query')
    if tool == 'build_search_task':
        for i, reactant in enumerate(args.get('reactants') or []):
            add(f'reactants[{i}].smiles', reactant.get('smiles'), 'molecule')
        for field in ('via', 'ordered'):
            for i, item in enumerate(args.get(field) or []):
                add(f'{field}[{i}]', item, 'selector')
        for field, items in (args.get('endpoint') or {}).items():
            if isinstance(items, list):
                for i, item in enumerate(items):
                    add(f'endpoint.{field}[{i}].smiles', item.get('smiles'),
                        'molecule' if item.get('scope', 'molecule') == 'molecule' else 'fragment')
                    add(f'endpoint.{field}[{i}].smarts', item.get('smarts'), 'query')
    if tool == 'verify_step':
        for i, item in enumerate(args.get('products') or []):
            add(f'products[{i}]', item, 'molecule')
    return rows


def structure_preview(tool, args):
    """Explain parser semantics without editing a molecule, query, or session."""
    rows = chemical_arguments(tool, args)
    if not rows:
        return []
    from rdkit import Chem
    from rdkit.Chem.rdMolDescriptors import CalcMolFormula
    options = Chem.SmilesParserParams()
    options.removeHs = False
    result = []
    for field, source, mode in rows:
        item = {'field': field, 'input': source, 'mode': mode}
        result.append(item)
        if mode == 'selector':
            item['hydrogen_policy'] = 'selector_not_reinterpreted'
            continue
        if mode == 'query':
            mol = Chem.MolFromSmarts(source)
            item.update(valid=mol is not None, hydrogen_policy='query_no_hydrogens_inferred')
            if mol is not None:
                item['parsed_smarts'] = Chem.MolToSmarts(mol)
            continue
        mol = Chem.MolFromSmiles(source, options)
        item['valid'] = mol is not None
        if mol is None:
            continue
        item['canonical_smiles'] = Chem.MolToSmiles(mol)
        if mode == 'molecule' and all(atom.GetAtomicNum() for atom in mol.GetAtoms()):
            item['formula'] = CalcMolFormula(mol)
        item['hydrogen_policy'] = ('smiles_valence' if mode == 'molecule' else
                                   'local_smiles_valence_ports_not_capped')
        item['atoms'] = [
            {'input_index': atom.GetIdx() + 1, 'map': atom.GetAtomMapNum() or None,
             'element': atom.GetSymbol(), 'formal_charge': atom.GetFormalCharge(),
             'radical_electrons': atom.GetNumRadicalElectrons(),
             'implicit_h': atom.GetNumImplicitHs(), 'bracket_h': atom.GetNumExplicitHs(),
             'adjacent_h_indices': [n.GetIdx() + 1 for n in atom.GetNeighbors()
                                    if n.GetAtomicNum() == 1],
             'attachment_port': not atom.GetAtomicNum()}
            for atom in mol.GetAtoms()
        ]
    return result


def outcome(result):
    status = result.get('status')
    if status in ('preview_required', 'deferred', 'interrupted', 'ambiguous'):
        return status
    if result.get('error'):
        return 'error'
    if result.get('validated') is False or result.get('verified') is False or status in (
            'rejected', 'not_found', 'not_accepted', 'invalid'):
        return 'rejected'
    if result.get('stop_reason') == 'user_stopped':
        return 'interrupted'
    return 'returned'


def feedback(entry, call_id):
    result = entry['result']
    receipt = {'tool': entry.get('tool'), 'call_id': call_id, 'outcome': outcome(result)}
    for key in ('status', 'validated', 'verified', 'task_digest', 'state_id',
                'structure_sha256', 'recorded_path', 'path_count', 'stop_reason',
                'error_code', 'message', 'reason', 'reused'):
        if key in result:
            receipt[key] = result[key]
    if 'error' in result:
        receipt['error'] = result['error']
    return receipt


def preview_key(tool, args):
    """An exact argument match is required; a changed structure gets a new preview."""
    from hashlib import sha256
    return sha256(json.dumps([tool, args], sort_keys=True, ensure_ascii=False).encode()).hexdigest()
