"""Isolated expert-notes reviewer for submitted reaction steps.

When the session has expert notes, a step that passes the rule check is shown to a reviewer in a
brand-new messages list: the notes, the task, the accepted path and the new step. Nothing else from
the main conversation, and no earlier review, is passed. The reviewer has no tools. Its text is
advice placed verbatim in the step's receipt; it is not parsed and it gates nothing. It is a raw API
call: it creates no session, task or conversation entry.
"""
import json

SYSTEM = {
    'zh': '你是机理审阅员。你会收到一份专家笔记和一条由他人提出的基元反应路径，请只依据专家笔记审阅该路径中的每一步。',
    'en': 'You are a mechanism reviewer. You will receive a set of expert notes and an elementary-reaction pathway proposed by someone else. Review each step of that pathway against the expert notes only.',
}
LABEL = {'zh': '【审查建议】', 'en': '[Reviewer advice]'}
FAILED = {'zh': '审查调用失败：', 'en': 'Reviewer call failed: '}


def notes_text(s):
    """The session's notes snapshot in the session language, or '' when there are none."""
    notes = s.get('expert_notes') if isinstance(s.get('expert_notes'), dict) else {}
    return ((notes.get('text') or {}).get(s.get('language', 'zh')) or '').strip()


def task_text(s):
    """The user message that started the session."""
    for m in s.get('messages') or []:
        if m.get('role') == 'user' and not m.get('internal') and not m.get('ui_action'):
            text = m.get('public_content') if m.get('public_content') is not None else m.get('content')
            return text if isinstance(text, str) else ''
    return ''


def molecule_smiles(mol):
    """Mapped SMILES of one pool molecule view: pool atom numbers as map numbers, * for open sites."""
    from rdkit import Chem
    rw = Chem.RWMol()
    index = {}
    for atom in mol.get('atoms') or []:
        node = Chem.Atom(atom['element'])
        node.SetFormalCharge(int(atom.get('formal_charge') or 0))
        node.SetNumRadicalElectrons(int(atom.get('unpaired_electrons') or 0))
        node.SetNumExplicitHs(int(atom.get('hydrogen') or 0))
        node.SetNoImplicit(True)
        node.SetAtomMapNum(int(atom['number']))
        index[atom['number']] = rw.AddAtom(node)
    orders = {1: Chem.BondType.SINGLE, 2: Chem.BondType.DOUBLE, 3: Chem.BondType.TRIPLE}
    for bond in mol.get('bonds') or []:
        a, b = bond['atoms']
        rw.AddBond(index[a], index[b], orders.get(int(round(float(bond.get('order') or 1))), Chem.BondType.SINGLE))
    for site in mol.get('open_sites') or []:
        star = Chem.Atom(0)
        star.SetNoImplicit(True)
        rw.AddBond(index[site['atom']], rw.AddAtom(star), Chem.BondType.SINGLE)
    return Chem.MolToSmiles(rw.GetMol(), canonical=False)


def side_smiles(side):
    return '.'.join(molecule_smiles(m) for m in (side or {}).get('molecules') or [])


def step_line(number, rule_id, result, language):
    eq = side_smiles(result.get('before')) + ' >> ' + side_smiles(result.get('after'))
    return ('第%d步 [规则 %s]：%s' if language == 'zh' else 'Step %d [rule %s]: %s') % (number, rule_id, eq)


def accepted_path(s, language):
    journal = s.get('journal') or {}
    rows = []
    for row in s.get('exploration_log') or []:
        if row.get('kind') != 'step':
            continue
        result = (journal.get(row.get('call_id')) or {}).get('result') or {}
        rows.append(step_line(row.get('step') or len(rows) + 1, row.get('rule_id') or result.get('rule_id'), result, language))
    return rows


def pool_section(s, outcome, language):
    """Every molecule of the pool as it stands before this step (check_steps commits nothing yet), plus recorded conditions."""
    pool = outcome.get('pool')
    if not isinstance(pool, dict):
        from disk_backend.src.material_pool import pool_on
        pool = pool_on(s).complete()
    rows = []
    for mol in pool.get('molecules') or []:
        row = '%s: %s' % (mol.get('mol_id'), molecule_smiles(mol))
        if mol.get('electronic_state'):
            row += ('（%s）' if language == 'zh' else ' (%s)') % mol['electronic_state']
        rows.append(row)
    text = '\n'.join(rows) or ('无' if language == 'zh' else 'None')
    conditions = s.get('model_conditions') or {}
    if conditions:
        text += ('\n条件：' if language == 'zh' else '\nConditions: ') + json.dumps(conditions, ensure_ascii=False, separators=(',', ':'))
    return text


def review_messages(s, outcome):
    """A brand-new messages list: notes, task, accepted path and the new step only."""
    language = s.get('language', 'zh')
    path = accepted_path(s, language)
    new = step_line(outcome.get('n') or len(path) + 1, outcome.get('rule_id'), outcome, language)
    if language == 'zh':
        user = ('【专家笔记】\n' + notes_text(s) + '\n\n【任务】\n' + task_text(s) +
                '\n\n【当前物料池（本步前）】\n' + pool_section(s, outcome, language) +
                '\n\n【已接受的路径】\n' + ('\n'.join(path) or '无') +
                '\n\n【新提交的步骤】\n' + new +
                '\n\n【请求】\n请只审阅新提交的步骤：它是否违反专家笔记中的某一句话？若违反，引用笔记中的那句原文，并说明违反在哪里；若不违反，说明不违反。')
    else:
        user = ('[Expert Notes]\n' + notes_text(s) + '\n\n[Task]\n' + task_text(s) +
                '\n\n[Current material pool (before this step)]\n' + pool_section(s, outcome, language) +
                '\n\n[Accepted path]\n' + ('\n'.join(path) or 'None') +
                '\n\n[New step]\n' + new +
                '\n\n[Request]\nReview only the new step: does it break any sentence of the expert notes? If it does, quote that sentence and say where it is broken; if it does not, say so.')
    return [{'role': 'system', 'content': SYSTEM[language]}, {'role': 'user', 'content': user}]


def call_reviewer(messages):
    """One raw API call with the session's connection, model, reasoning_effort and extra_body; no tools.
    Its stream events are not shown in the main conversation."""
    from openai import OpenAI
    from .connection import api_settings
    from .provider import invoke, model_client_kwargs, progress_sink
    c, key = api_settings()
    client = OpenAI(api_key=key, base_url=c['base_url'], **model_client_kwargs())
    token = progress_sink.set(None)
    try:
        msg, _ = invoke(client, c, messages, [])
    finally:
        progress_sink.reset(token)
        client.close()
    return (msg.get('content') or '').strip()


def review(s, outcome):
    """The reviewer's advice for a step that passed its rule, or None when the session has no notes."""
    if not notes_text(s):
        return None
    from .provider import ModelStopped
    language = s.get('language', 'zh')
    try:
        text = call_reviewer(review_messages(s, outcome))
    except ModelStopped:
        raise
    except Exception as exc:
        detail = str(exc)
        try:
            from .connection import api_settings
            key = api_settings()[1]
            if key:
                detail = detail.replace(key, '[redacted]')
        except Exception:
            pass
        text = FAILED[language] + '%s: %s' % (type(exc).__name__, detail[:300])
    return LABEL[language] + '\n' + text
