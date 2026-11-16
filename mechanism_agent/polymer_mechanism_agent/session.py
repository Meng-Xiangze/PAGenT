"""Natural-language polymer mechanism generation, with semantic task fields."""
import json,sys,time
from pathlib import Path
from copy import deepcopy
from .store import read,write,digest,record,lock

S={'type':'string'};IDS={'type':'array','items':S}
def schema(name,description,properties):
 return {'type':'function','function':{'name':name,'description':description,'parameters':{'type':'object','properties':properties,'required':list(properties),'additionalProperties':False}}}

SYSTEM="""You are a polymer reaction-mechanism generation agent. Interpret user meaning into structured material, target, conditions and search settings. Query the real material library, build a validated task from genuine polymer context, run the existing generator, inspect actual paths and review them in generator rank order. Default two paths, optional depth in min_paths mode; fixed_depth mode needs depth. Timeout is independent, default 120 seconds unless explicitly disabled or changed. No mandatory intermediate unless requested. Missing essential fields require a concise question. Rude wording with a valid task is still a task; unrelated or unclear input requires clarification. Do not classify language with keyword/profanity filters. Search depth increases require an actual user answer to the pending proposal. Use continue_search for approved continuation, reusing checkpoints. Work only on mechanism generation and search review. No remote compute or quantum-calculation tools are available. Give concise actual results, changed settings and concrete remaining questions."""
SYSTEM+=' Respond in the user\'s language. Ask only for missing material, target or qualitative reaction conditions in one short question; exact temperatures are optional. Report concrete paths and verification concisely. Base chemical statements on returned records; do not invent experimental comparisons or add generic proof/disclaimer paragraphs. physical_edits use local atom indices; resolve them with source_atom_maps before calling them mapped atom identifiers.'
SYSTEM+=' Stopping semantics: a request for one or N pathways means search_mode=min_paths, path_count=N, requested_depth=null unless the user separately specifies a depth. Choose fixed_depth ONLY when the user explicitly asks for a fixed-depth search. Default timeout_enabled=true and timeout_seconds=120. Do not ask users to supply optional defaults. For example, PMMA pyrolysis to MMA without light or oxygen with one path is a complete task, min_paths=1, no mandatory depth.'
SYSTEM+=' Material abbreviations are shortcuts, not a closed material whitelist. For a new polymer, use define_material to translate the user description into a two-port mapped repeat SMILES. Count backbone/side-group atoms and specify attachment positions, protonation, repeat connectivity and topology. Do not infer crosslink density, sequence or stereochemistry that was not supplied. If connectivity is ambiguous, ask a focused question. A material draft must be shown and confirmed before a search task can use it. Never insert literature pathways or intermediates while constructing a material.'
SYSTEM+=' A structure-only request is actionable: interpret it as action=model_material and then call define_material. It does not require a reaction target or reaction conditions yet. Set clarification only for genuinely missing scientific information, not for workflow statements such as "user wants a draft first"; structure confirmation happens after the draft is drawn.'
CATALOG={'PMMA':'pmma_dark_mma_reviewed.json','PE':'pe_thermal_alkene.json','PP':'pp_thermal_alkene.json','PS':'ps_thermal_styrene.json','PVC':'pvc_thermal_hcl.json','PDMS':'pdms_acid_silanol.json'}

def root_kernel():
 base=Path(__file__).resolve().parents[2]
 return base/('mechanism' if (base/'mechanism').exists() else 'mechanism_kernel')
def load_kernel():
 sys.path.insert(0,str(root_kernel()));import mechanism_api;return mechanism_api


def state_summary(s):
 return {k:s.get(k) for k in ('last_user_text','semantic_intent','material_draft','intent','search_summary','review','question','api_calls','limits')}

SEMANTIC=schema('interpret_request','Semantically interpret the latest user message and conversation into task fields. Do not use word matching; distinguish quotations/negations/insults from real intent. Inherit known fields from the same session. Missing required fields must produce clarification, not a compute action.',{'action':{'type':'string','enum':['model_material','generate','continue','clarify','out_of_scope']},'material':{'type':['string','null']},'target':{'type':['string','null']},'conditions':{'type':['string','null']},'path_count':{'type':'integer','minimum':1,'maximum':100},'search_mode':{'type':'string','enum':['fixed_depth','min_paths']},'requested_depth':{'type':['integer','null']},'timeout_enabled':{'type':'boolean'},'timeout_seconds':{'type':['integer','null']},'search_change_consent':{'type':'string','enum':['approved','rejected','none','unclear']},'search_consent_quote':{'type':['string','null']},'clarification':{'type':['string','null']}})


def tool_definitions(s):
 if s.get('interpretation_needed'):return [SEMANTIC]
 number={'type':'integer'};boolean={'type':'boolean'}
 return [
 schema('catalog','Inspect genuine material structures and generation capabilities.',{}),
 schema('define_material','Translate an explicitly described new polymer into a reviewable repeat structure, or identify missing connectivity. No search is performed.',{'name':S,'repeat_smiles':{'type':['string','null']},'topology':{'type':'string','enum':['linear','cyclic','branched','network','unclear']},'description':S,'assumptions':IDS,'clarification':{'type':['string','null']}}),
 schema('build_search_task','Build and validate generation task; structure only from library, target and constraints from user.',{'material':S,'target_smiles':S,'target_scope':{'type':'string','enum':['molecule','polymer_fragment']},'path_count':number,'thermal':boolean,'photons':number,'oxygen_molecules':number,'depth':{'type':['integer','null']},'stop_mode':{'type':'string','enum':['fixed_depth','min_paths']},'timeout_enabled':boolean,'timeout_seconds':{'type':['integer','null']},'via':IDS,'ordered':IDS,'assumptions':IDS}),
 schema('search_paths','Run current generation task or resume its saved checkpoint; no arguments.',{}),
 schema('continue_search','Continue at a user-approved depth, preserving scientific task and checkpoint.',{'depth':number}),
 schema('inspect_paths','Replay/check actual generated candidate paths.',{}),
 schema('review_paths','Save ranked candidate selection and concise report.',{'selected_ranks':{'type':'array','items':number},'excluded':IDS,'report':S}),
 schema('request_user_decision','Pause for clarification or search-limit approval.',{'question':S,'options':IDS,'reason':S,'proposed_changes':{'type':'object','additionalProperties':True}})]

def execute(root,s,name,a,call_id):
 root=Path(root)
 if name=='interpret_request':
  previous=s.get('pending_question')
  if a['search_change_consent']=='approved':
   quote=a['search_consent_quote']
   if not previous or not quote or quote not in s['last_user_text']:raise ValueError('Search increase needs an actual user answer to the pending question')
   s['approved_search_change']=previous.get('proposed_changes',{})
  elif a['search_change_consent'] in ('rejected','unclear'):s['approved_search_change']={}
  required=('material',) if a['action']=='model_material' else ('material','target','conditions')
  missing=[k for k in required if not a[k]]
  if a['action']!='model_material':
   if a.get('search_mode')=='fixed_depth' and a.get('requested_depth') is None:missing.append('requested_depth')
   if a.get('timeout_enabled') is True and a.get('timeout_seconds') is None:missing.append('timeout_seconds')
  s['semantic_intent']=a;s['interpretation_needed']=False
  if a['action'] in ('clarify','out_of_scope') or missing or a['clarification']:
   question=a['clarification'] or ('请补充：'+','.join(missing))
   s['question']={'id':'q_'+digest([call_id,a])[:12],'question':question,'options':[],'reason':'Semantic task fields incomplete or out of scope','proposed_changes':{}};s['status']='waiting_user'
  else:s['question']=None;s['status']='ready'
  return {'parsed':a,'missing':missing,'question':s.get('question'),'next_action':'Ask the clarification question and stop.' if s.get('question') else 'Interpretation complete. Choose from the generation tools now available; do not repeat interpretation.'}
 if s.get('interpretation_needed'):raise ValueError('Complete semantic template interpretation before other tools')
 if s.get('question'):raise ValueError('Waiting for a user answer; no further tool side effect is permitted')
 if name=='define_material':
  if a['clarification'] or not a['repeat_smiles'] or a['topology']!='linear':
   s['question']={'id':'q_'+digest([call_id,a])[:12],'question':a['clarification'] or '请明确重复单元、连接位置及网络拓扑。 / Please specify repeat connectivity and topology.','options':[],'reason':'Material connectivity needs clarification','proposed_changes':{}};s['status']='waiting_user';return s['question']
  from rdkit import Chem
  mol=Chem.MolFromSmiles(a['repeat_smiles']);ports=[] if mol is None else [atom for atom in mol.GetAtoms() if atom.GetAtomicNum()==0]
  if mol is None or len(Chem.GetMolFrags(mol))!=1 or len(ports)!=2 or {p.GetAtomMapNum() for p in ports}!={1,2} or any(p.GetDegree()!=1 for p in ports):raise ValueError('A linear repeat requires one connected graph and two degree-one ports [*:1] and [*:2]')
  for atom in mol.GetAtoms():
   if atom.GetAtomicNum():atom.SetAtomMapNum(0)
  a={**a,'repeat_smiles':Chem.MolToSmiles(mol)}
  load_kernel()
  from disk_backend.src.polymer_context import context_from_repeat_smiles
  context=context_from_repeat_smiles(a['repeat_smiles'],minimum_repeats=3,atom_budget=180)
  s['material_draft']={**a,'structure_sha256':digest(a['repeat_smiles']),'confirmed':False,'preview_context':context.snapshot()};s['structure_pending']=True
  return {'status':'structure_ready','name':a['name'],'repeat_smiles':a['repeat_smiles'],'assumptions':a['assumptions'],'requires_confirmation':True}
 if s.get('structure_pending') and name in ('build_search_task','search_paths','continue_search'):raise ValueError('Confirm the proposed material structure before building or searching')
 if s.get('task_review_pending') and name in ('search_paths','continue_search'):raise ValueError('Task is awaiting user review in the workbench')
 api=load_kernel()
 if name=='catalog':
  materials=[]
  for material,file in CATALOG.items():
   path=root_kernel()/'examples'/file
   if path.exists():
    data=read(path);materials.append({'material':material,'available':True,'structure_kind':'repeat_unit' if 'polymer' in data else 'real_context','source':file})
  caps=api.query_capabilities()
  return {'materials':materials,'capabilities':{'keys':list(caps),'generation_backend':'existing memory kernel','default_search_depth':12,'default_paths':2,'mandatory_intermediates_default':[]},'scope':'Model library supplies structures only, never expected pathways or compulsory intermediates.'}
 if name=='build_search_task':
  material=a['material'].upper()
  custom=material not in CATALOG
  if custom and not (s.get('material_draft') or {}).get('confirmed'):raise ValueError('Use define_material and obtain structure confirmation for a new polymer')
  from .search_policy import search_limits
  policy=search_limits(mode=a.get('stop_mode','min_paths'),path_count=a['path_count'],depth=a.get('depth'),timeout_enabled=a.get('timeout_enabled',True),timeout_seconds=a.get('timeout_seconds',120))
  effective_depth=policy['depth']
  if a['photons']<0 or not 0<=a['oxygen_molecules']<=10 or a['photons']>4:raise ValueError('Invalid task bounds')
  prior=s.get('intent');previous_depth=(prior.get('depth') or 12) if prior else None
  s.pop('search_resume_source',None);s.pop('search_resume_depth',None)
  if prior and effective_depth>previous_depth:
   approved=s.get('approved_search_change',{})
   if not isinstance(approved,dict) or effective_depth>approved.get('depth',0):raise ValueError('Increasing depth requires user approval for that specific proposed limit; ask first')
  template=({'polymer':{'id':s['material_draft']['name'],'repeat_smiles':s['material_draft']['repeat_smiles'],'minimum_repeats':3,'atom_budget':180,'initial_active':'materialized'}} if custom else read(root_kernel()/'examples'/CATALOG[material]));job={'schema_version':'mechanism-job-v1','mode':'paths','reactants':[],'target':{'smiles':a['target_smiles'],'scope':a['target_scope']},'constraints':{'via':a['via'],'ordered':a['ordered'],'scope':'target_dependency'},'conditions':{'allow_thermal':a['thermal'],'max_photons':a['photons'],'enable_ionic':False,'policy':'restricted_ions'},'search':{'depth':effective_depth,'budget':2500,'beam':8,'family_cap':32,'local':16,'atom_limit':180,'max_paths':policy['max_paths'],'stop_after_paths':policy['stop_after_paths'],'time_budget_seconds':policy['time_budget_seconds'],'checkpoint_every':10,'min_photons':0}}
  for key in ('polymer','contexts'):
   if key in template:job[key]=deepcopy(template[key])
  if a['oxygen_molecules']:job['reactants'].append({'smiles':'[O][O]','count':a['oxygen_molecules'],'role':'oxidant'})
  from disk_backend.src.mechanism_search import normalize_job
  normalized=normalize_job(job);key=digest(normalized);directory=root/'searches'/key[:16];directory.mkdir(parents=True,exist_ok=True)
  if prior and effective_depth>previous_depth and s.get('job_path'):
   previous_job=read(s['job_path']);old_compare=deepcopy(previous_job);new_compare=deepcopy(job)
   old_compare['search'].pop('depth',None);new_compare['search'].pop('depth',None)
   old_checkpoint=Path(s['search_directory'])/'checkpoint.json.gz'
   if old_compare==new_compare and old_checkpoint.exists() and not (directory/'checkpoint.json.gz').exists():
    import shutil;shutil.copy2(old_checkpoint,directory/'checkpoint.json.gz');s['search_resume_depth']=effective_depth;s['search_resume_source']=str(old_checkpoint)
  write(directory/'job.json',job)
  s.update(intent=a,job_path=str(directory/'job.json'),search_directory=str(directory),search_summary=None,review=None,approved_search_change=False)
  if s.get('require_task_review'):s['task_review_pending']=True
  return {'task_digest':key,'validated':True,'structure_source':'user_confirmed_repeat' if custom else CATALOG[material],'target':normalized['target'],'conditions':normalized['conditions'],'search':normalized['search'],'assumptions':a['assumptions'],'no_reference_intermediate_seeds':not a['via'] and not a['ordered']}
 if name=='continue_search':
  if not s.get('intent') or not s.get('search_directory'):raise ValueError('No saved search to continue')
  approved=s.get('approved_search_change',{})
  if not isinstance(approved,dict) or a['depth']>approved.get('depth',0):raise ValueError('Ask the user to approve this depth before continuation')
  args=deepcopy(s['intent']);args['depth']=a['depth'];built=execute(root,s,'build_search_task',args,call_id+'_build');result=execute(root,s,'search_paths',{},call_id+'_search');return {'validated_task':built,'continued_search':result}
 if name=='search_paths':
  if not s.get('job_path'):raise ValueError('Build a validated task first')
  directory=Path(s['search_directory']);target=directory/'result.json';checkpoint=directory/'checkpoint.json.gz'
  if target.exists():result=read(target);reused=True
  else:
   if checkpoint.exists():result=api.resume_task(str(checkpoint),storage='memory',**({'depth':s['search_resume_depth']} if s.get('search_resume_depth') else {}))
   else:result=api.run_task(read(s['job_path']),storage='memory',db_path=str(checkpoint))
   api.export_result(result,str(target),storage='memory');reused=False
  s['result_path']=str(target);s['search_summary']={'path_count':len(result.get('paths',[])),'stop_reason':result.get('stop_reason'),'truncation_diagnostics':result.get('truncation_diagnostics'),'depth_limit':s['intent'].get('depth') or 12,'stop_mode':s['intent'].get('stop_mode','min_paths'),'requested_path_count':s['intent']['path_count'],'timeout_enabled':s['intent'].get('timeout_enabled',True),'checkpoint_exists':checkpoint.exists(),'result_path':str(target),'reused':reused,'continued_from_checkpoint':s.get('search_resume_source')}
  return {**s['search_summary'],'candidates':compact_paths(result)}
 if name=='inspect_paths':
  if not s.get('result_path'):raise ValueError('Run search first')
  data=read(s['result_path']);verification=api.verify_result(data)
  return {'paths':compact_paths(data),'verification':verification,'input_ledger':data['input_ledger']}
 if name=='review_paths':
  count=s.get('search_summary',{}).get('path_count',0);ranks=a['selected_ranks']
  if sorted(set(ranks))!=ranks or any(x<1 or x>count for x in ranks):raise ValueError('Select actual paths in original rank order')
  s['review']=a;return {'review_saved':True,'selected_ranks':ranks,'report':a['report']}
 if name=='request_user_decision':
  if len(a['options'])==1:raise ValueError('Use a free-text question or at least two meaningful choices')
  s['question']={'id':'q_'+digest([call_id,a])[:12],**a};s['status']='waiting_user';return s['question']
 raise ValueError("Unknown generation tool")

def compact_paths(result):
 paths=[]
 for i,path in enumerate(result.get('paths',[])[:10],1):
  paths.append({'rank':i,'path_digest':digest(path),'photons':path.get('photons'),'target_dependency':path.get('target_dependency'),'steps':[{k:e.get(k) for k in ('rule_id','event_kind','physical_edits','radical_edits','charge_edits','source_atom_maps','reactant_tokens','product_tokens','evidence')} for e in path['steps']]})
 return paths

def ask(text,session_directory,*,max_api_calls=None,language=None,require_task_review=False,stop_requested=None):
 from .connection import api_settings
 from .provider import invoke
 from openai import OpenAI
 from jsonschema import validate
 root=Path(session_directory).resolve();root.mkdir(parents=True,exist_ok=True)
 with lock(root):
  state_path=root/'session.json'
  if state_path.exists():
   s=read(state_path)
  else:
   s={'schema':'mechanism-generation-session-v1','api_calls':0,'journal':{},'messages':[],'question':None,'status':'ready','limits':{'max_api_calls':max_api_calls or 30}}
  if language is not None:
   if language not in ('zh','en'):raise ValueError('language must be zh or en')
   s['language']=language
  s['require_task_review']=require_task_review
  if text:
   if s.get('question'):
    s['pending_question']=s['question'];s.setdefault('answered_questions',[]).append({'question':s['question'],'answer':text})
   s['question']=None;s['interpretation_needed']=True
   s['last_user_text']=text;s['messages'].append({'role':'user','content':text})
  if not s['messages']:raise ValueError('Initial user request required')
  if s.get('question') and not text:return {'status':'waiting_user','question':s['question']}
  c,key=api_settings();client=OpenAI(api_key=key,base_url=c['base_url'],timeout=180,max_retries=0)
  if s.get('api_format') and s['api_format']!=c['api_format']:raise ValueError('Interface changed; use a new session rather than converting active tool history')
  s['api_format']=c['api_format']
  if not any(m['role']=='system' for m in s['messages']):s['messages'].insert(0,{'role':'system','content':SYSTEM})
  s['status']='running';write(state_path,s)
  # Replay a tool result after interruption; never replay its side effect.
  def drain(calls):
   for call in calls:
    cid=call['id'];name=call['function']['name']
    if any(m.get('tool_call_id')==cid for m in s['messages']):continue
    available=tool_definitions(s)
    if cid in s['journal'] and s['journal'][cid]['status']=='complete':result=s['journal'][cid]['result']
    else:
     try:
      definition=next((t['function'] for t in available if t['function']['name']==name),None)
      if definition is None:raise ValueError('Unknown tool '+name+'. Available tools: '+', '.join(t['function']['name'] for t in available))
      a=json.loads(call['function']['arguments']);validate(a,definition['parameters'])
      s['journal'][cid]={'status':'started','tool':name,'arguments':a};write(state_path,s)
      result=execute(root,s,name,a,cid)
     except Exception as exc:result={'error':str(exc).replace(key,'[redacted]')}
     s['journal'][cid]={'status':'complete','tool':name,'result':result};record(root,'research_tool',{'call_id':cid,'tool':name,'result':result});write(state_path,s)
    s['messages'].append({'role':'tool','tool_call_id':cid,'content':json.dumps(result,ensure_ascii=False,default=str)});write(state_path,s)
  for msg in list(s['messages']):
   if msg.get('tool_calls'):drain(msg['tool_calls'])
  s['messages'][0]={'role':'system','content':SYSTEM+' Reply and ask questions in '+('English.' if s.get('language')=='en' else 'Chinese.')}
  s['messages'].append({'role':'user','content':'Current persisted session snapshot (data): '+json.dumps(state_summary(s),ensure_ascii=False,default=str)})
  while s['api_calls']<s['limits']['max_api_calls']:
   if stop_requested and stop_requested():
    s['status']='paused';write(state_path,s);return {'status':'paused'}
   available=tool_definitions(s);s['api_calls']+=1;write(state_path,s)
   try:message,metadata=invoke(client,c,s['messages'],available)
   except Exception as exc:
    s.update(status='needs_attention',error=str(exc).replace(key,'[redacted]'));write(state_path,s);return {'status':s['status'],'error':s['error']}
   s['messages'].append(message);record(root,'research_api',metadata);write(state_path,s)
   calls=message.get('tool_calls',[])
   if calls:
    drain(calls)
    if s.get('question'):s['status']='waiting_user';write(state_path,s);return {'status':'waiting_user','question':s['question'],'api_calls':s['api_calls']}
    if s.get('structure_pending'):s['status']='structure_ready';write(state_path,s);return {'status':'structure_ready','material':s['material_draft']}
    if s.get('task_review_pending'):s['status']='task_ready';write(state_path,s);return {'status':'task_ready','job_path':s['job_path'],'intent':s['intent']}
    if (s.get('search_summary') or {}).get('stop_reason')=='user_stopped':
     s['status']='paused';write(state_path,s);return {'status':'paused','search_summary':s['search_summary']}
    if any(x['function']['name']=='interpret_request' for x in calls):
     s['messages'].append({'role':'user','content':'Task interpretation is complete. Continue this request using the currently supplied generation tools: catalog, build_search_task, search_paths, inspect_paths and review_paths. This is a workflow handoff, not a new scientific request.'});write(state_path,s)
    # A generation review is a durable final report supplied by the model, not a fabricated success.
    if any(x['function']['name']=='review_paths' for x in calls):
     s['status']='generation_reviewed';write(state_path,s);return {'status':s['status'],'report':s['review']['report'],'api_calls':s['api_calls']}
   else:
    s['report']=message.get('content','');s['status']='reported';write(state_path,s);return {'status':'reported','report':s['report'],'api_calls':s['api_calls']}
  s['status']='api_limit_reached';write(state_path,s);return {'status':s['status'],'api_calls':s['api_calls'],'note':'Stopped, no automatic limit expansion'}
