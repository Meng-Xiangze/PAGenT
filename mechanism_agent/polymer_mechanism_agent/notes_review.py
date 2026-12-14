"""Isolated expert-notes reviewer for submitted reaction steps.

When the session has expert notes, a step whose rearrangement decision is accepted is shown, with its
final structure after that decision, to a reviewer in a
brand-new messages list: the notes, the conversation, the accepted path, the new step and the main model's
justification for it, if it gave one. Nothing else from the main conversation, and no earlier review,
is passed. The reviewer has one read-only tool, check_alternative: a dry run of the check_steps engine
check on a copy of the pre-step session, capped at MAX_DRY_RUNS calls. Any reply other than
"No objection" rejects the step, and the reply goes verbatim into the rejected receipt. It is raw API
calls: they create no session, task or conversation entry.
"""
import json
import re
from copy import deepcopy

MAX_DRY_RUNS = 6
TOOL = 'check_alternative'

SYSTEM = {
    'zh': '你是机理审阅员。你会收到一份专家笔记和他人新提交的一步基元反应，请依据专家笔记和【对话】审阅这一步。',
    'en': 'You are a mechanism reviewer. You will receive a set of expert notes and one elementary step newly submitted by someone else. Review that step against the expert notes and [Conversation].',
}
REQUEST = {
    'zh': ('用户指令的意图优先于专家笔记的默认倾向。只审阅新提交的步骤。只有当你能指出一个能达到同一目标、按全部笔记优先级更高、且引擎核验通过的具体替代做法时，才提出异议：先用 check_alternative 试运行它（rule_id 和 atom_roles 与 check_steps 相同，最多 6 次）。试运行未通过时会返回引擎给出的原因：据此改正角色或换一个替代做法再试，次数在上限之内；不要不经试运行就断定写不出更优的替代做法。替代做法可以使用当前物料池中的任何分子，包括新步骤没有用到的分子。异议中写明它的 rule_id、atom_roles 和引擎结果。若你试运行过的替代做法都没有通过，只回复“无异议”。\n'
           '这一条须能直接从上面给出的结构和笔记原文读出，不能依赖你自己对键能、能垒等数值的估计。\n'
           '提出异议前，请先想清楚：拦截这一步会不会导致整个反应过程必然完不成【对话】中用户的目标，或使整体路径不再是长期考虑下的最优解；如果会，也只回复“无异议”。\n'
           '若【对话】中用户明确要求走另一条路径、按教科书或标准规则处理、放宽笔记或放行本步，或【模型说明】给出了站得住的化学理由说明本步为何仍然成立，或上述条件不成立，只回复“无异议”。'),
    'en': ('The user\'s stated intent takes precedence over the expert notes\' default tendencies. Review only the new step. Object only if you can name a concrete alternative that reaches the same goal, that the notes as a whole rank higher, and that the engine passes: first run it with check_alternative (rule_id and atom_roles as in check_steps; at most 6 runs). A run that fails returns the engine\'s reasons: correct the roles or try another alternative and run again, within those runs; do not conclude without a run that a higher-ranked alternative cannot be written. The alternative may use any molecule in the current material pool, including molecules the submitted step does not use. In the objection give its rule_id, atom_roles and the engine result. If no alternative you have run passes, reply only "No objection".\n'
           'This must be read directly from the structures given above and the note text, not from your own estimates of bond energies, barriers or other values.\n'
           'Before objecting, think carefully about whether blocking this step would make the reaction unable to reach the user\'s goal in [Conversation], or leave the overall pathway no longer optimal in the long run; if so, reply only "No objection".\n'
           'If the user in [Conversation] explicitly asks to follow another pathway, to use textbook or standard rules, to relax the notes or to let this step pass, or [Model justification] gives a sound chemical reason why this step is warranted anyway, or the condition does not hold, reply only "No objection".'),
}
NOTATION = {
    'zh': '记号：* 是链在所示片段之外的延续处，不是未配对电子；未配对电子只以括注和总数行为准。',
    'en': 'Notation: * marks where the chain continues beyond the shown segment; it is not an unpaired electron. Unpaired electrons are only those given in parentheses and in the total line.',
}
FACTS_HEAD = {
    'zh': '引擎计算的本步客观事实（过渡态环拓扑、配位数、电荷/自由基/分子数、键变化；可直接采信，不必再从 SMILES 推算）：',
    'en': 'Engine-computed facts of this step (TS ring topology, coordination numbers, charge/radical/molecularity, bond changes; trust them directly instead of re-deriving them from the SMILES):',
}
LABEL = {'zh': '【专家笔记审查：打回】', 'en': '[Expert-notes review: rejected]'}
PASS = {'zh': '无异议', 'en': 'no objection'}
FAILED = {'zh': '审查调用失败：', 'en': 'Reviewer call failed: '}


def notes_text(s):
    """The session's notes snapshot in the session language, or '' when there are none."""
    notes = s.get('expert_notes') if isinstance(s.get('expert_notes'), dict) else {}
    return ((notes.get('text') or {}).get(s.get('language', 'zh')) or '').strip()


def conversation_text(s):
    """The plain-text dialogue so far, in order: each user message and each assistant text reply, labelled, separated by blank lines.

    Tool call payloads, tool results, reasoning, internal and ui_action messages are left out."""
    zh = s.get('language', 'zh') == 'zh'
    texts = []
    for m in s.get('messages') or []:
        role = m.get('role')
        if m.get('internal') or (role == 'user' and m.get('ui_action')) or role not in ('user', 'assistant'):
            continue
        text = m.get('public_content') if role == 'user' and m.get('public_content') is not None else m.get('content')
        if isinstance(text, str) and text.strip():
            label = ('用户：' if role == 'user' else '助手：') if zh else ('User: ' if role == 'user' else 'Assistant: ')
            texts.append(label + text.strip())
    return '\n\n'.join(texts)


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


def electronic_state(mol):
    """The molecule's electronic state as the engine reads it: its recorded state, else triplet for a written neutral O=O."""
    if mol.get('electronic_state'):
        return mol['electronic_state']
    from disk_backend.src.material_pool import _is_neutral_o2
    return 'triplet' if _is_neutral_o2(mol) else None


def unpaired_electrons(mol):
    """Unpaired electrons of one molecule: the atoms' own count, or 2 for a triplet written with none on its atoms."""
    count = sum(int(atom.get('unpaired_electrons') or 0) for atom in mol.get('atoms') or [])
    return 2 if count == 0 and electronic_state(mol) == 'triplet' else count


def molecule_text(mol, language):
    """Mapped SMILES, then the electronic state when the molecule has one, then the atoms that carry unpaired electrons."""
    zh = language == 'zh'
    text = molecule_smiles(mol)
    state = electronic_state(mol)
    if state:
        text += ('（%s）' if zh else ' (%s)') % state
    sites = []
    for atom in mol.get('atoms') or []:
        count = int(atom.get('unpaired_electrons') or 0)
        if count:
            sites.append('%s%s%s' % (atom['element'], atom['number'], '×%d' % count if count > 1 else ''))
    if sites:
        text += ('（未配对：%s）' if zh else ' (unpaired: %s)') % ('、' if zh else ', ').join(sites)
    return text


def side_text(side, language):
    return ' + '.join(molecule_text(m, language) for m in (side or {}).get('molecules') or [])


def side_unpaired(side):
    return sum(unpaired_electrons(m) for m in (side or {}).get('molecules') or [])


def step_line(number, rule_id, result, language):
    eq = side_text(result.get('before'), language) + ' >> ' + side_text(result.get('after'), language)
    return ('第%d步 [规则 %s]：%s' if language == 'zh' else 'Step %d [rule %s]: %s') % (number, rule_id, eq)


def unpaired_line(result, language):
    before, after = side_unpaired(result.get('before')), side_unpaired(result.get('after'))
    return ('未配对电子总数：%d → %d' if language == 'zh' else 'Total unpaired electrons: %d -> %d') % (before, after)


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
    """Every molecule of the pool as it stands before this step, plus recorded conditions.

    The review runs after the accepted rearrangement decision, before the step is committed, so the
    session's own pool is still the pre-step pool."""
    from disk_backend.src.material_pool import pool_on
    pool = pool_on(s).complete()
    rows = []
    for mol in pool.get('molecules') or []:
        rows.append('%s: %s' % (mol.get('mol_id'), molecule_text(mol, language)))
    text = '\n'.join(rows) or ('无' if language == 'zh' else 'None')
    conditions = s.get('model_conditions') or {}
    if conditions:
        text += ('\n条件：' if language == 'zh' else '\nConditions: ') + json.dumps(conditions, ensure_ascii=False, separators=(',', ':'))
    return text


def review_messages(s, outcome, justification=None):
    """A brand-new messages list: notes, task, accepted path, the new step and the model's justification only."""
    language = s.get('language', 'zh')
    path = accepted_path(s, language)
    new = step_line(outcome.get('n') or len(path) + 1, outcome.get('rule_id'), outcome, language) + '\n' + unpaired_line(outcome, language)
    facts = outcome.get('step_facts')
    if facts:
        new += '\n' + FACTS_HEAD[language] + '\n' + '\n'.join('- ' + line for line in facts)
    if language == 'zh':
        user = ('【专家笔记】\n' + notes_text(s) + '\n\n【对话】\n' + conversation_text(s) +
                '\n\n【当前物料池（本步前）】\n' + NOTATION['zh'] + '\n' + pool_section(s, outcome, language) +
                '\n\n【已接受的路径】\n' + ('\n'.join(path) or '无') +
                '\n\n【新提交的步骤】\n' + new +
                '\n\n【模型说明】\n' + (justification or '无') +
                '\n\n【请求】\n' + REQUEST['zh'])
    else:
        user = ('[Expert Notes]\n' + notes_text(s) + '\n\n[Conversation]\n' + conversation_text(s) +
                '\n\n[Current material pool (before this step)]\n' + NOTATION['en'] + '\n' + pool_section(s, outcome, language) +
                '\n\n[Accepted path]\n' + ('\n'.join(path) or 'None') +
                '\n\n[New step]\n' + new +
                '\n\n[Model justification]\n' + (justification or 'None') +
                '\n\n[Request]\n' + REQUEST['en'])
    return [{'role': 'system', 'content': SYSTEM[language]}, {'role': 'user', 'content': user}]


TOOL_TEXT = {
    'zh': ('试运行：在本步前物料池的副本上执行与 check_steps 完全相同的引擎核验（规则角色、键变化、守恒、价态、桥环过渡态等规则层检查），'
           '通过时返回本步前后结构和 step_facts（含超配位）。不改变会话、物料池或 n。rule_id 和 atom_roles 的写法与 check_steps 相同。'),
    'en': ('Dry run: the same engine check as check_steps (rule roles, bond changes, conservation, valence, the rule-layer checks '
           'such as bridged_ts) on a copy of the material pool before the new step; when it passes it returns the step before >> after '
           'and step_facts (including hypercoordination). It changes nothing in the session, the pool or n. rule_id and atom_roles are written as in check_steps.'),
}


def tool_schema(s):
    """check_alternative: check_steps' rule_id + atom_roles parameters, with the session's rule cards."""
    from .facade import check_steps_schema
    from .pool_step import rules_for_verification
    from .rule_cards import prompt_rule_cards
    language = s.get('language', 'zh')
    tool = deepcopy(check_steps_schema())
    cards = prompt_rule_cards(language, rules_for_verification(s))
    tool['function']['name'] = TOOL
    tool['function']['description'] = TOOL_TEXT[language] + ('\n\n' + cards if cards else '')
    return tool


def dry_run(s, arguments):
    """check_steps on a deep copy of the session: the rule check and, when it passes, step_facts. Never writes s."""
    from .pool_step import check_written_step
    from .step_facts import receipt_facts
    language = s.get('language', 'zh')
    trial = deepcopy(s)
    args = arguments if isinstance(arguments, dict) else {}
    out = check_written_step(trial, {'rule_id': args.get('rule_id'), 'atom_roles': args.get('atom_roles')})
    if out.get('status') != 'accepted':
        return {'status': 'rejected', 'reason_code': out.get('reason_code'),
                'problems': [p.get('message') for p in out.get('problems') or []]}
    return {'status': 'passed', 'rule_id': out.get('rule_id'), 'atom_roles': out.get('atom_roles'),
            'step': step_line(trial.get('n') or 1, out.get('rule_id'), out, language),
            'unpaired': unpaired_line(out, language), 'step_facts': receipt_facts(trial, out) or []}


def call_reviewer(messages, s, record):
    """The session's connection, model, reasoning_effort and extra_body, with check_alternative as its only tool.

    Returns the reply; record collects each dry run and the reasoning as they come. A request for more
    than MAX_DRY_RUNS dry runs ends the review with no objection. Its stream events are not shown in the
    main conversation."""
    from openai import OpenAI
    from .connection import api_settings
    from .provider import invoke, model_client_kwargs, progress_sink
    language = s.get('language', 'zh')
    c, key = api_settings()
    client = OpenAI(api_key=key, base_url=c['base_url'], **model_client_kwargs())
    token = progress_sink.set(None)
    tools = [tool_schema(s)]
    messages = list(messages)
    try:
        while True:
            msg, _ = invoke(client, c, messages, tools)
            if msg.get('reasoning_content'):
                record['reasoning'].append(msg['reasoning_content'])
            calls = msg.get('tool_calls') or []
            if not calls:
                return (msg.get('content') or '').strip()
            if len(record['dry_runs']) + len(calls) > MAX_DRY_RUNS:
                record['cap_reached'] = True
                return PASS[language]
            messages.append(msg)
            for call in calls:
                try:
                    arguments = json.loads(call['function']['arguments'] or '{}')
                    result = dry_run(s, arguments) if call['function']['name'] == TOOL else {'error': 'unknown tool'}
                except Exception as exc:
                    arguments, result = call['function'].get('arguments'), {'error': '%s: %s' % (type(exc).__name__, str(exc)[:300])}
                record['dry_runs'].append({'arguments': arguments, 'result': result})
                messages.append({'role': 'tool', 'tool_call_id': call['id'], 'content': json.dumps(result, ensure_ascii=False, default=str)})
    finally:
        progress_sink.reset(token)
        client.close()


def verdict(text):
    """The reply's final non-empty line, without quotes, emphasis or end punctuation, lower-cased."""
    lines = [line for line in (text or '').splitlines() if line.strip()]
    return (lines[-1] if lines else '').strip(' \t“”"\'*_`。.!！').lower()


def _plain(text):
    return re.sub(r'[\s"' + "'" + chr(96) + ']', '', text or '')


def cited_alternative(s, outcome):
    """The call_id of an earlier objection in this session whose cited, engine-passed alternative is this step, else None.

    A dry run counts as cited when the objection's reply names its rule_id and every role of its atom_roles."""
    rule, roles = str(outcome.get('rule_id') or ''), outcome.get('atom_roles')
    for call_id, entry in (s.get('journal') or {}).items():
        rec = entry.get('expert_notes_review_record') or {}
        reply = rec.get('reply') or ''
        if not reply or rec.get('skipped') or rec.get('error') or rec.get('cap_reached') or rec.get('objection_without_passed_dry_run') or verdict(reply) in PASS.values():
            continue
        text = _plain(reply)
        for run in rec.get('dry_runs') or []:
            args, result = run.get('arguments'), run.get('result') or {}
            if not isinstance(args, dict) or result.get('status') != 'passed' or args.get('atom_roles') != roles:
                continue
            short = str(args.get('rule_id') or '').split('.')[-1]
            if short and rule.split('.')[-1] == short and short in text and all(_plain('%s:%s' % (k, json.dumps(v))) in text for k, v in (roles or {}).items()):
                return call_id
    return None


def review(s, outcome, justification=None):
    """(objection, record) for a step whose rearrangement decision was accepted.

    objection is None when the reply's final line is "No objection", or the reviewer objects without any dry run that
    passed. A failed call is returned as an objection too, so the step is not accepted unreviewed. record
    holds the reviewer's dry runs, its reasoning and its reply; both are None when the session has no notes."""
    if not notes_text(s):
        return None, None
    from .provider import ModelStopped
    language = s.get('language', 'zh')
    source = cited_alternative(s, outcome)
    if source:
        return None, {'dry_runs': [], 'reasoning': [], 'skipped': "accepted as the reviewer's own passed alternative", 'alternative_of_call_id': source}
    record = {'dry_runs': [], 'reasoning': []}
    try:
        text = call_reviewer(review_messages(s, outcome, justification), s, record)
        record['reply'] = text
        if verdict(text) == PASS[language]:
            return None, record
        if not any((run.get('result') or {}).get('status') == 'passed' for run in record['dry_runs']):
            record['objection_without_passed_dry_run'] = True
            return None, record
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
        record['error'] = text
    return LABEL[language] + '\n' + text, record
