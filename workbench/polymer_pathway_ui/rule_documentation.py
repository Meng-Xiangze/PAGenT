"""Static, reviewed bilingual reading layer. Does not change executable rules."""
import json
from pathlib import Path

def enrich(items):
 library=json.loads(Path(__file__).with_name('rule_library.json').read_text(encoding='utf-8'))
 aliases={a:e for e in library['entries'] for a in e['aliases']}
 for item in items:
  family=item.get('family','');key=item.get('rule_id',item.get('id',''))
  if key=='user.neutral_hexatriene_6pi_electrocyclization' and not item.get('human_description'):
   item['human_description']=aliases['thermal 6pi electrocyclic closure']['human']
   item.setdefault('scheme',aliases['thermal 6pi electrocyclic closure'].get('scheme'))
  entry=aliases.get(family) or aliases.get(key) or aliases.get(key.split(':')[-1])
  if entry:
   item['human']=entry['human'];item['scheme']=entry.get('scheme');item['documentation_id']=entry['aliases'][0]
   item['recorded_references']=item.get('references',[])
   item['references']=[dict(library['references'][d.lower()]) for d in entry['sources']]
   for ref in item['references']:
    foundation='9780470084960' in ref.get('doi','') or ref.get('doi') in ('10.1021/ar020230d','10.1016/j.pecs.2010.06.006')
    ref['support']={'zh':'用途：支持上述反应族的基本化学原理；不提供当前底物的过渡态。' if foundation else '用途：提供上述过程的模型体系研究；具体推广限制见本条目的说明。','en':'Use: chemical foundation for the reaction family, not a transition state for the current substrate.' if foundation else 'Use: model-system research on this process; see the entry-specific extrapolation limits above.'}
   if entry.get('reference_support'):
    for ref in item['references']:
     if ref.get('doi','').lower()==entry['sources'][-1].lower():ref['support']=entry['reference_support']
   item['evidence_scope']=entry.get('evidence_scope')
   item['reference_status']='model_or_family_source' if entry['sources'] else 'pending'
   if family in ('real polymer continuation expansion','polymer reaction window activation'):item['reference_status']='not_applicable'
  elif key.startswith('module:'):
   item['human']={'zh':{'name':'实现模块：'+family,'summary':'这是规则实现的文件分组，不是一条独立反应。请查看上方各反应条目的机制说明和对应文献。','applicability':'模块内各规则分别满足自己的局部结构和电子态条件。','limitations':'文件中出现的文献仅作为历史索引，不能自动分配给模块中的每条规则。'},'en':{'name':'Implementation module: '+family,'summary':'A source-file grouping, not a separate reaction. Consult the individual reaction entries for mechanisms and assigned references.','applicability':'Each member rule has its own structural and electronic-state conditions.','limitations':'References found in a file are a historical index, not evidence for every member rule.'}}
   item['entry_kind']='module'
  else:
   item['human']=item.get('human_description') or {'zh':{'name':item.get('name') or '自定义反应','summary':item.get('scope',''),'applicability':'','notes':''},'en':{'name':item.get('name') or family or 'Custom reaction','summary':item.get('scope',''),'applicability':'','notes':''}}
  from .bibliography import normalize_reference
  item['references']=[normalize_reference(ref) for ref in item.get('references',[])]
  item['documentation_checked_on']=library['checked_on']
 return items
