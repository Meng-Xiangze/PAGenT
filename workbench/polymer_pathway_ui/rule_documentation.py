"""Static, reviewed bilingual reading layer. Does not change executable rules."""
import json
from pathlib import Path

from disk_backend.src.rule_object import find_rule


def _human(entry):
    display = entry.get('display') or {}
    out = {}
    for lang in ('zh', 'en'):
        local = display.get(lang) if isinstance(display.get(lang), dict) else {}
        text = (entry.get('model_description') or {}).get(lang) or ''
        out[lang] = {'name': local.get('name') or '', 'summary': text, 'applicability': '',
                     'notes': local.get('notes') or ''}
    return out


def _scheme(entry):
    display = entry.get('display') or {}
    zh = display.get('zh') if isinstance(display.get('zh'), dict) else {}
    en = display.get('en') if isinstance(display.get('en'), dict) else {}
    scheme = dict(zh.get('scheme') or {}) if isinstance(zh.get('scheme'), dict) else {}
    cond = {}
    if isinstance(zh.get('scheme'), dict) and zh['scheme'].get('condition'):
        cond['zh'] = zh['scheme']['condition']
    if isinstance(en.get('scheme'), dict) and en['scheme'].get('condition'):
        cond['en'] = en['scheme']['condition']
    if cond:
        scheme['condition'] = cond
    return scheme


def _entry(library, *names):
    by_id = {e.get('rule_id'): e for e in library.get('entries') or [] if isinstance(e, dict) and e.get('rule_id')}
    for name in names:
        if not isinstance(name, str) or not name:
            continue
        found = by_id.get(name) or find_rule(name)
        if found:
            return found
    return None


def enrich(items):
    library = json.loads(Path(__file__).with_name('rule_library.json').read_text(encoding='utf-8'))
    retired = set(library.get('catalog_retired_rule_ids') or [])
    for item in items:
        family = item.get('family', ''); key = item.get('rule_id', item.get('id', ''))
        suffix = key.split(':')[-1] if isinstance(key, str) else ''
        sixpi = _entry(library, 'concerted.thermal_6pi_electrocyclic')
        if key == 'user.neutral_hexatriene_6pi_electrocyclization' and not item.get('human_description') and sixpi:
            item['human_description'] = _human(sixpi)
            item.setdefault('scheme', _scheme(sixpi))
        entry = None
        if family not in retired and key not in retired and suffix not in retired:
            entry = _entry(library, family, key, suffix)
        if entry:
            item['human'] = _human(entry); item['scheme'] = _scheme(entry)
            display = entry.get('display') or {}
            item['scheme_display'] = {
                lang: dict(local.get('scheme') or {}) if isinstance(local.get('scheme'), dict) else {}
                for lang, local in (('zh', display.get('zh')), ('en', display.get('en')))
                if isinstance(local, dict)
            }
            item['documentation_id'] = entry['rule_id']
            item['recorded_references'] = item.get('references', [])
            sources = (library.get('catalog_rule_sources') or {}).get(entry['rule_id']) or []
            if sources:
                item['references'] = [{'doi': doi} for doi in sources]
        elif str(key).startswith('module:'):
            item['human'] = {'zh': {'name': '实现模块：' + family, 'summary': '这是规则实现的文件分组，不是一条独立反应。请查看上方各反应条目的机制说明和对应文献。', 'applicability': '模块内各规则分别满足自己的局部结构和电子态条件。', 'limitations': '文件中出现的文献仅作为历史索引，不能自动分配给模块中的每条规则。'}, 'en': {'name': 'Implementation module: ' + family, 'summary': 'A source-file grouping, not a separate reaction. Consult the individual reaction entries for mechanisms and assigned references.', 'applicability': 'Each member rule has its own structural and electronic-state conditions.', 'limitations': 'References found in a file are a historical index, not evidence for every member rule.'}}
            item['entry_kind'] = 'module'
        else:
            item['human'] = item.get('human_description') or {'zh': {'name': item.get('name') or '自定义反应', 'summary': item.get('scope', ''), 'applicability': '', 'notes': ''}, 'en': {'name': item.get('name') or family or 'Custom reaction', 'summary': item.get('scope', ''), 'applicability': '', 'notes': ''}}
        from .bibliography import normalize_reference
        item['references'] = [normalize_reference(ref) for ref in item.get('references', [])]
        item['documentation_checked_on'] = library['checked_on']
    return items
