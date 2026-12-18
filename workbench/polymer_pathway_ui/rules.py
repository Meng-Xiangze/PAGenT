"""Read the same primitive library as the engine."""
from .common import DATA,read

def catalog():
 from pagent_engine.rule_object import load_library
 from .rule_documentation import enrich
 entries=load_library()['entries']
 items=enrich([dict(rule_id=r['rule_id'], family=r['rule_id'], builtin=True) for r in entries])
 for item,entry in zip(items,entries,strict=True):
  item.update(rule_prompt_fields(entry))
 return items


def model_prompt(rule):
 explicit=rule.get('model_prompt')
 if explicit is not None and (not isinstance(explicit,dict) or set(explicit)!={'zh','en'} or
     any(not isinstance(text,str) or not text.strip() for text in explicit.values())):
  raise ValueError('模型注入文本需提供中英文，且不能为空。 / Provide non-empty text for each language.')
 human=rule.get('human_description') or {}
 if explicit:return {lang:' '.join(explicit[lang].split()) for lang in ('zh','en')}
 return {lang:' '.join((human.get(lang,{}).get('applicability','')+' '+human.get(lang,{}).get('summary','')).split())
         for lang in ('zh','en')}


def rule_prompt_fields(rule,custom=False):
 from polymer_mechanism_agent.rule_cards import rule_prompt_text
 text=model_prompt(rule) if custom else rule.get('model_description')
 source={**rule,'status':'enabled',**({'model_prompt':text} if text and all(text.values()) else {})} if custom else rule
 preview={lang:rule_prompt_text(source,lang,custom=custom) for lang in ('zh','en')}
 return ({'model_prompt':text,'model_prompt_preview':preview} if any(preview.values()) else {})


def activated():
 """User-authored records saved by earlier versions. Never create generated rules automatically."""
 return [r for r in (read(p) for p in (DATA/'rules').glob('*.json')) if r.get('status')=='enabled']
