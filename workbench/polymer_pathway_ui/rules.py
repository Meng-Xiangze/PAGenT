"""Read-only builtin inventory plus AI-assisted declarative user-rule drafts."""
import ast,json,re,time
from pathlib import Path
from .common import DATA,KERNEL,read,write,digest
from disk_backend.src.user_rule_specs import validate_rule,generate

def catalog():
 source=KERNEL/'disk_backend'/'src';found={}
 evidence_file=KERNEL/'reports'/'academic_review'/'rule_evidence.json'
 for item in read(evidence_file,[]):
  if item.get('rule_id'):found[item['rule_id']]={**item,'builtin':True,'catalog_scope':'recorded benchmark event'}
 for path in source.glob('*rules*.py'):
  tree=ast.parse(path.read_text(encoding='utf-8-sig'));references=sorted(set(re.findall(r'10\.\d{4,9}/[^\s\x27\x22<>\],)]+|https?://[^\s\x27\x22<>\],)]+',path.read_text(encoding='utf-8-sig'))))
  literals=[]
  emit_positions={n.name:next((i for i,a in enumerate(n.args.args) if a.arg=='family'),0) for n in ast.walk(tree) if isinstance(n,ast.FunctionDef) and n.name in ('emit','emit_raw')}
  for node in ast.walk(tree):
   if isinstance(node,ast.Call) and isinstance(node.func,ast.Name) and node.func.id in ('emit','emit_raw'):
    pos=emit_positions.get(node.func.id,0)
    if len(node.args)>pos and isinstance(node.args[pos],ast.Constant) and isinstance(node.args[pos].value,str):literals.append(node.args[pos].value)
   if isinstance(node,ast.Dict):
    for key,value in zip(node.keys,node.values):
     if isinstance(key,ast.Constant) and key.value=='rule_id' and isinstance(value,ast.Constant) and isinstance(value.value,str):literals.append(value.value)
  # Dynamic emit families are shown as source templates, not claimed runtime IDs.
  for name in sorted(set(literals)):
   key=name if '.' in name and ' ' not in name else path.stem+':'+name
   item=found.setdefault(key,{'rule_id':key,'family':name,'builtin':True,'evidence':{'grade':'pending','scope':'Source template; individual literature assignment pending.'},'catalog_scope':'source template; dynamic rule IDs may differ'})
   item.setdefault('source_files',[]).append(str(path.relative_to(KERNEL)))
   item['module_references']=references
  key='module:'+path.stem
  found[key]={'rule_id':key,'family':path.stem,'builtin':True,'catalog_scope':'source module; dynamic templates','source_files':[str(path.relative_to(KERNEL))],'module_references':references,'evidence':{'grade':'module_index','scope':ast.get_docstring(tree) or ''}}
 library=read(Path(__file__).with_name('rule_library.json'),{})
 for entry in library.get('entries',[]):
  if entry.get('catalog_retired'):continue
  module=entry.get('source_module')
  if module and (source/(module+'.py')).exists():
   family=entry['aliases'][0];key=module+':'+family
   found.setdefault(key,{'rule_id':key,'family':family,'builtin':True,'catalog_scope':'documented dynamic source template','source_files':['disk_backend/src/'+module+'.py']})
 for item in found.values():
  evidence=item.get('evidence') or {};direct=[]
  for key in ('doi','url'):
   direct.extend(evidence.get(key,[]) if isinstance(evidence.get(key,[]),list) else [evidence[key]])
  item['references']=[{'citation':v,'url':v if v.startswith('http') else 'https://doi.org/'+v,'status':'recorded_source'} for v in direct]
  item['reference_status']='recorded_source' if direct else 'pending'
 retired={alias for entry in library.get('entries',[]) if entry.get('catalog_retired') for alias in entry['aliases']}
 active=[item for item in found.values() if item.get('family') not in retired
         and item.get('rule_id') not in retired and item.get('rule_id','').split(':')[-1] not in retired]
 from .rule_documentation import enrich
 items=enrich(sorted(active,key=lambda r:r['rule_id'])+[read(p) for p in sorted((DATA/'rules').glob('*.json'))])
 by_alias={alias:entry for entry in library['entries'] for alias in entry['aliases']}
 for item in items:
  if item.get('builtin'):
   entry=by_alias.get(item.get('documentation_id'))
   if entry: item.update(rule_prompt_fields(entry))
  else:item.update(rule_prompt_fields(item,custom=True))
 return items

def test_rule(rule):
 from rdkit import Chem
 from disk_backend.src.reaction_engine import UnifiedReactionNetwork
 from disk_backend.src.event_policy import validate_event
 validate_rule(rule);results=[]
 for case in rule['tests']:
  offset=1;mols=[]
  for smiles in case['reactants']:
   mol=Chem.AddHs(Chem.MolFromSmiles(smiles))
   for atom in mol.GetAtoms():atom.SetAtomMapNum(offset);offset+=1
   mols.append(mol)
  network=UnifiedReactionNetwork(96,192,policy='restricted_ions',allow_thermal=True,enable_ionic=True)
  tokens=tuple(network.ordinary(Chem.MolToSmiles(m)) for m in mols);events=[]
  from disk_backend.src.chemical_state import parse_molecule
  mols=[parse_molecule(network.graph(token)) for token in tokens]
  for spec in generate(mols,[rule]):
   edge=network._local_chemical_event(tokens,spec)
   if edge:
    from disk_backend.src.event_policy import atomic_radical_policy
    if atomic_radical_policy(edge['reactants'],edge['products'])['allowed']:
     validate_event(edge,policy='restricted_ions');events.append(edge)
  passed=bool(events)==(case['expected']=='match');results.append({'reactants':case['reactants'],'expected':case['expected'],'events':len(events),'passed':passed,'examples':[{'reactants':e['reactants'],'products':e['products'],'physical_edits':e['physical_edits'],'radical_edits':e.get('radical_edits'),'charge_edits':e.get('charge_edits')} for e in events[:2]]})
 return {'status':'passed' if all(r['passed'] for r in results) else 'failed','tests':results}

def model_prompt(rule):
 explicit=rule.get('model_prompt')
 if explicit is not None and (not isinstance(explicit,dict) or set(explicit)!={'zh','en'} or
     any(not isinstance(text,str) or not text.strip() or len(' '.join(text.split()))>500 for text in explicit.values())):
  raise ValueError('模型注入文本需提供中英文，各 1–500 字符。 / Provide 1–500 characters for each language.')
 human=rule.get('human_description') or {}
 if explicit:return {lang:' '.join(explicit[lang].split()) for lang in ('zh','en')}
 return {lang:' '.join((human.get(lang,{}).get('applicability','')+' '+human.get(lang,{}).get('summary','')).split())[:500]
         for lang in ('zh','en')}


def rule_prompt_fields(rule,custom=False):
 from polymer_mechanism_agent.rule_cards import rule_prompt_text
 text=model_prompt(rule) if custom else rule.get('model_prompt')
 source={**rule,'status':'enabled',**({'model_prompt':text} if text and all(text.values()) else {})} if custom else rule
 preview={lang:rule_prompt_text(source,lang,custom=custom) for lang in ('zh','en')}
 return ({'model_prompt':text,'model_prompt_preview':preview} if any(preview.values()) else {})


def save_draft(rule):
 rule={k:v for k,v in rule.items() if k!='model_prompt_preview'}
 if rule.get('human_description') or rule.get('scheme'):validate_display(rule)
 from .bibliography import normalize_reference
 rule={**rule,'references':[{**normalize_reference(ref,resolve=True),'status':'user_provided'} for ref in rule.get('references',[])]}
 validate_rule(rule);key=rule['id'];old=read(DATA/'rules'/(key+'.json'),{})
 text=model_prompt(rule)
 if all(text.values()):rule['model_prompt']=text
 if old and rule.get('version')!=old['version']:raise ValueError('This rule has changed. Reopen the latest saved version before editing.')
 rule={**rule,'builtin':False,'status':'draft','version':int(old.get('version',0))+1,'created':time.time()}
 # AI and imported references cannot self-certify their bibliographic accuracy.
 for ref in rule['references']:ref['status']='user_provided'
 rule['validation']=test_rule(rule);rule['content_sha256']=digest({k:v for k,v in rule.items() if k!='content_sha256'})
 if old:write(DATA/'rule_history'/key/(str(old['version'])+'.json'),old)
 write(DATA/'rules'/(key+'.json'),rule);return {**rule,**rule_prompt_fields(rule,custom=True)}

def ai_draft(description,citations):
 from polymer_mechanism_agent.connection import api_settings
 from polymer_mechanism_agent.provider import invoke, model_client_kwargs
 from openai import OpenAI
 config,key=api_settings();client=OpenAI(api_key=key,base_url=config['base_url'],**model_client_kwargs())
 system='''Prepare ONE declarative ordinary-state elementary local reaction rule for a polymer mechanism generator. Never write executable code. Never invent citations. Use only the supplied references, mark them user_provided. If a requested process cannot be expressed as one thermal or ionic local step, ask for clarification instead of inventing a concerted transformation. All H atoms in tests become explicit. Use one or two connected reactant SMARTS; all query atoms need distinct positive local labels across patterns. No dummy atoms or open ports as reactive sites; no photo or O2-state channels. Bond edits specify before/after orders 0/1/2/3 using labels. Atom edits specify before/after formal charge or radical counts. Products must conserve inventory, total charge and valence, avoid unsupported isolated atomic radicals and ordinary charge separation. Include positive and negative real small-model tests. Return by propose_rule. Schema fields: id user.<snake_case>, name, scope, condition thermal or ionic, reactant_smarts list, bond_edits list {labels:[a,b],before,after}, atom_edits list {label,field:charge|radicals,before,after}, references [{citation,url,status:user_provided}], tests [{reactants:[SMILES],expected:match|no_match}], version integer. If information is missing use clarification and rule=null.'''
 system+=' References must include structured authors, title, journal, year, volume, pages, doi, url and original citation where available. Use only supplied information; missing fields may remain empty. The program resolves DOI metadata and applies the shared bibliography style. Include human_description with zh and en objects, each containing name, summary, applicability, notes in accessible scientific prose. Explain actual bond changes without code or parameter names. In applicability, specify the actual functional groups, connectivity, hydrogen positions, reagents, charge/radical state and light/thermal requirement supported by the proposed template. Avoid generic phrases such as local structure, inventory and electronic-state constraints; do not invent a temperature or claim a reaction is fast. Cite only supplied sources. Use natural Chinese chemistry terminology. Preserve chemical formulae, hydrogen positions and radical dots. Use this Chinese glossary consistently: ROO radical = 有机过氧自由基; HOO radical (HO2 radical) = 氢过氧自由基; ROOH = 有机氢过氧化物; HOOH (H2O2) = 过氧化氢. Never collapse these distinct species into one name. Notes should describe concrete mechanism features rather than verification status, defensive disclaimers or development diagnostics. Keep source-review status in metadata, not user-facing prose.'
 system+=' Include model_prompt with zh and en strings, each one concise fixed instruction card of up to 500 characters: explain the required species, conditions and exact chemical change. Do not invent constraints absent from the executable rule. This field is maintained with the rule and shown before activation.'
 system+=' Every rule must also include scheme {reactants:string, products:string, condition:{zh:string,en:string}} with a simple human-readable chemical equation. Use Unicode subscripts, superscript charge signs and radical dots; retain all transferred atoms and charges. Keep it to this single elementary step. R and R-prime may abbreviate unchanged substituents. The equation must agree with the actual SMARTS and bond/atom edits. Required public elements: bilingual name, summary, applicability, optional concrete notes, scheme, and references. Do not put code, validation labels or verification disclaimers into those descriptions.'
 tools=[{'type':'function','function':{'name':'propose_rule','description':'Return a reviewable rule draft or concise clarification.','parameters':{'type':'object','properties':{'rule':{'type':['object','null']},'clarification':{'type':['string','null']}},'required':['rule','clarification']}}}]
 try:message,metadata=invoke(client,config,[{'role':'system','content':system},{'role':'user','content':json.dumps({'description':description,'references':citations},ensure_ascii=False)}],tools)
 except Exception as exc:raise ValueError(str(exc).replace(key,'[redacted]')) from None
 calls=message.get('tool_calls',[])
 if not calls:raise ValueError('Model did not return a structured rule draft')
 args=json.loads(calls[0]['function']['arguments'])
 if args.get('clarification'):return {'clarification':args['clarification']}
 if (DATA/'rules'/(args['rule'].get('id','')+'.json')).exists():return {'clarification':'已有相同标识的规则。请从列表打开现有条目修改，或为新规则使用不同标识。 / This rule ID already exists. Open it from the list to edit, or use a new ID.'}
 validate_display(args['rule'])
 rule=save_draft(args['rule']);preview=rule.pop('model_prompt_preview',None);rule['model_receipt']={k:v for k,v in metadata.items() if k in ('model','response_id','usage')};write(DATA/'rules'/(rule['id']+'.json'),rule);return {**rule,**({'model_prompt_preview':preview} if preview else {})}

def activated():return [r for r in (read(p) for p in (DATA/'rules').glob('*.json')) if r.get('status')=='enabled']


def validate_display(rule):
 for language in ('zh','en'):
  human=(rule.get('human_description') or {}).get(language) or {}
  for field in ('name','summary','applicability'):
   if not isinstance(human.get(field),str) or not human[field].strip():raise ValueError('请补齐中英文名称、反应说明和适用条件。 / Complete the bilingual name, description and applicability.')
 scheme=rule.get('scheme') or {}
 if any(not isinstance(scheme.get(field),str) or not scheme[field].strip() for field in ('reactants','products')):raise ValueError('请补齐反应式两侧的结构。 / Provide both sides of the reaction scheme.')
 return rule
