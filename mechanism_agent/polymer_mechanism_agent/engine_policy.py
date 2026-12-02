"""Mechanism requests go through the engine unless the user explicitly opts out.

The wording check is only the backstop. The system prompt covers paraphrases.
It does not decide that a question is simple enough to skip verification.
"""
import re

from .prompts import instruction

ENGINE_TOOLS = frozenset({
    'define_structure', 'define_material', 'define_explicit_context', 'build_search_task',
    'verify_step', 'submit_mechanism', 'search_gap', 'search_paths',
    'continue_search', 'review_paths', 'select_intermediate',
})

_OPT_OUT = re.compile(
    r'不用调用工具|不要调用工具|无需调用工具|不调用工具|'
    r'不用工具|不要用工具|不使用工具|无需使用工具|别用工具|'
    r'直接回答|不用验证|不要验证|无需验证|不经验证|'
    r'不用引擎|不要用引擎|不经过引擎|不走引擎|不用机理引擎|'
    r'凭知识|根据知识|只根据知识|'
    r"\bno tools\b|\bwithout tools\b|"
    r"\bdon'?t use (?:the )?tools\b|\bdo not use (?:the )?tools\b|"
    r"\bdon'?t call (?:any )?tools\b|\bdo not call (?:any )?tools\b|"
    r"\bwithout the engine\b|\bno engine\b|"
    r"\bdon'?t use the engine\b|\bdo not use the engine\b|\bskip the engine\b|"
    r"\bwithout verification\b|\bno verification\b|\bskip verification\b|"
    r"\banswer from knowledge\b|\banswer directly\b|\bdirectly answer\b|"
    r"\bdon'?t verify\b|\bdo not verify\b|\bwithout verifying\b",
    re.IGNORECASE)

_MECHANISM = re.compile(
    r'机理|基元|反应路径|反应途径|反应历程|'
    r'如何生成|怎么生成|怎样生成|如何形成|怎么形成|怎样形成|'
    r'如何释放|怎么释放|怎样释放|释放出|会释放|释放|'
    r'\bmechanisms?\b|\bpathways?\b|'
    r'\belementary\s+(?:steps?|reactions?|pathways?)\b|'
    r'\breaction\s+steps?\b|'
    r'\breleases?\b|\breleased\b|'
    r'\bproduces?\b|\bproduced\b|\bproducing\b|'
    r'\bhow\b(?:\s+\w+){0,12}\s+(?:form|forms|formed|forming)\b',
    re.IGNORECASE)

_DEFINITION = re.compile(
    r'什么是(?:反应)?机理|什么是基元|何谓(?:反应)?机理|'
    r'基元(?:步骤|反应|步)?是什么|机理是什么意思|'
    r'\bwhat is an? (?:reaction )?mechanism\b|'
    r'\bwhat are (?:reaction )?mechanisms\b|'
    r'\bwhat is an elementary step\b|'
    r'\bwhat does (?:an )?elementary step mean\b|'
    r'\bdefine (?:a |an )?(?:reaction )?mechanism\b',
    re.IGNORECASE)

_ALREADY_UNVERIFIED = re.compile(
    r'未经核验|未经验证|未经机理引擎|没有经过机理引擎|'
    r'\bunverified\b|\bnot verified\b|not checked by the mechanism engine',
    re.IGNORECASE)


def explicit_engine_opt_out(text):
    """True only when the user explicitly asks to skip tools or the engine."""
    return bool(isinstance(text, str) and _OPT_OUT.search(text))


def asks_for_mechanism(text):
    """A request for a mechanism, pathway, elementary step, or product formation."""
    if not isinstance(text, str) or not text.strip():
        return False
    if _DEFINITION.search(text) and not _MECHANISM.search(_DEFINITION.sub(' ', text)):
        return False
    return bool(_MECHANISM.search(text))


def engine_engaged(session):
    """This turn already called the mechanism engine, successfully or not."""
    since = session.get('turn_started') or 0
    for entry in (session.get('journal') or {}).values():
        if entry.get('tool') not in ENGINE_TOOLS or entry.get('status') != 'complete':
            continue
        if since and (entry.get('completed_at') or 0) < since:
            continue
        if (entry.get('result') or {}).get('error'):
            continue
        return True
    return False


def with_unverified_disclaimer(text, language='zh'):
    body = (text or '').strip()
    note = instruction('unverified_disclaimer', language)
    if _ALREADY_UNVERIFIED.search(body):
        return body
    return note if not body else body + '\n\n' + note


def mechanism_finish(session, text):
    """Decide whether a final answer may be shown.

    Returns ('deliver', text), ('redirect', notice), or ('block', notice).
    """
    user = session.get('last_user_text') or ''
    language = session.get('language') or 'zh'
    if session.get('rule_intake'):
        return 'deliver', text
    if not asks_for_mechanism(user):
        return 'deliver', text
    if explicit_engine_opt_out(user):
        return 'deliver', with_unverified_disclaimer(text, language)
    if engine_engaged(session):
        return 'deliver', text
    if session.get('engine_redirects', 0) >= 1:
        return 'block', instruction('engine_not_used', language)
    return 'redirect', instruction('require_engine', language)


def withhold_unverified_drawings(session):
    """A blocked mechanism answer must not keep an illustration as the result."""
    since = session.get('turn_started') or 0
    for entry in (session.get('journal') or {}).values():
        if entry.get('tool') != 'draw_chemistry':
            continue
        if since and (entry.get('completed_at') or 0) < since:
            continue
        result = entry.get('result')
        if isinstance(result, dict) and result.get('chemical_drawing'):
            result['withheld_answer'] = True
