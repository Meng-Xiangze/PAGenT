"""Static, reviewed bilingual reading layer. Does not change executable rules."""
from pagent_engine.rule_object import load_library, find_rule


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


def enrich(items):
    from .bibliography import normalize_reference
    library = load_library()
    for item in items:
        entry = find_rule(item['rule_id'])
        display = entry.get('display') or {}
        item['human'] = _human(entry)
        item['scheme'] = _scheme(entry)
        item['scheme_display'] = {lang: local.get('scheme', {}) for lang,local in display.items()}
        item['documentation_id'] = entry['rule_id']
        sources = library['catalog_rule_sources'].get(entry['rule_id'], [])
        item['references'] = [normalize_reference({'doi': doi}) for doi in sources]
        item['documentation_checked_on'] = library['checked_on']
    return items
