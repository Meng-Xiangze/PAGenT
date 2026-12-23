"""One proposer, a material pool and a journal of checked steps."""
import json,sys,time,re
from pathlib import Path
from copy import deepcopy
from .store import read,write,digest,record,lock
from .tool_feedback import feedback,molecule_facts,outcome
from . import pathway
from . import conversation_title
from .provider import DEFAULT_MAX_CALLS

S={'type':'string'}
def strings():
 return {'type':'array','items':{'type':'string'}}

def _schema_allows_null(schema):
 if not isinstance(schema, dict):return False
 kind=schema.get('type')
 if kind=='null' or (isinstance(kind, list) and 'null' in kind):return True
 enum=schema.get('enum')
 if isinstance(enum, list) and any(item is None for item in enum):return True
 for key in ('anyOf','oneOf'):
  options=schema.get(key)
  if isinstance(options, list) and any(_schema_allows_null(item) for item in options):return True
 return False

def omit_optional_nulls(value, schema):
 """Treat JSON null as omitted on an optional field whose schema rejects null.

 A required null is left in place so validation can reject it. A null the schema
 already accepts is a chosen value.
 """
 if isinstance(value, list):
  item=schema.get('items') if isinstance(schema, dict) else None
  if not isinstance(item, dict):return value
  return [omit_optional_nulls(entry, item) if isinstance(entry, (dict, list)) else entry for entry in value]
 if not isinstance(value, dict) or not isinstance(schema, dict):return value
 properties=schema.get('properties') if isinstance(schema.get('properties'), dict) else {}
 required=set(schema.get('required') or ())
 cleaned={}
 for key, item in value.items():
  prop=properties.get(key)
  if item is None and key not in required and isinstance(prop, dict) and not _schema_allows_null(prop):
   continue
  if isinstance(item, (dict, list)) and isinstance(prop, dict):cleaned[key]=omit_optional_nulls(item, prop)
  else:cleaned[key]=item
 return cleaned

def prepare_tool_arguments(name, arguments, parameters):
 """Normalize optional nulls without discarding unknown fields."""
 if isinstance(arguments, dict) and isinstance(parameters, dict):
  arguments=omit_optional_nulls(arguments, parameters)
 return arguments

def schema(name,description,properties,optional=()):
 required=[key for key in properties if key not in optional]
 return {'type':'function','function':{'name':name,'description':description,'parameters':{'type':'object','properties':properties,'required':required,'additionalProperties':False}}}

from .prompts import system_prompt,instruction,localized_tools

def root_kernel():
 base=Path(__file__).resolve().parents[2]
 return base/'mechanism'
def load_kernel():
 for item in (root_kernel().parent,root_kernel()):
  if str(item) not in sys.path:sys.path.insert(0,str(item))


def molecular_formula(smiles):
 if not smiles:return None
 from rdkit import Chem
 from rdkit.Chem.rdMolDescriptors import CalcMolFormula
 mol=Chem.MolFromSmiles(smiles)
 if mol is None:return None
 for atom in mol.GetAtoms():atom.SetAtomMapNum(0)
 return CalcMolFormula(mol)

def confirmed_research_canvas(s):
 """A saved and confirmed hand drawing, separate from a later unsaved sketch."""
 draft=s.get('material_draft') or {}
 if (s.get('turn_origin')!='drawing' and draft.get('source')=='hand_drawing'
     and draft.get('confirmed') and not s.get('drawing_pending') and not s.get('structure_pending')):
  return s.get('drawing_document')
 return None


def _confirmed_canvas_edit_needs_request(s, name, args):
 return (name=='propose_drawing_edit'
         and confirmed_research_canvas(s) is not None and args.get('edit_requested') is not True)


def tool_definitions(s, *, validate=False):
 """Expose only relevant fields to the model. Validate the full stored call format."""
 from .facade import model_tool_definitions
 tools=[
 schema('request_user_decision','Ask and wait only when the human question is contradictory or cannot be carried out and the human must say more. Do not use this tool to require a product or a target. An unstated condition is understood as ordinary chemistry. After you ask, hand the dialog back and wait. Do not start another round yourself. The question is shown directly and must be a real question.',{'question':S,'options':strings(),'reason':S,'proposed_changes':{'type':'object','additionalProperties':True}}),
 schema('report_infeasible','When you judge the goal unreasonable, or the mechanism question cannot continue as stated, tell the human why and stop this exploration. reason is that explanation. Then hand the dialog back and wait. Do not start another round yourself. A step that failed verification is not task complete and is not by itself a reason to stop.',{'reason':{'type':'string','minLength':1,'maxLength':4000}})]
 if s.get('turn_origin') != 'drawing':
  tools = [t for t in tools if t['function']['name'] != 'request_user_decision']
 from .web_sources import configured
 if not s.get('offline_sources') and configured():
  tools.extend([
   schema('web_search','Search the public web for a public chemical name, synonym, article title, DOI or similar minimal terms. Results are leads, not source evidence. Do not submit private material or the full user conversation.',{'query':{'type':'string','maxLength':240}}),
   schema('read_source','Read the public source text at a URL. Supply a short focus such as an intermediate label or figure number, or null. Readable text is not verification of a structure figure.',{'url':{'type':'string','maxLength':2000},'focus':{'type':['string','null'],'maxLength':240}})
  ])
 if s.get('rule_intake'):
  load_kernel()
  web_note=(' This session has a web search tool. You may use it to find a citation. A snippet is only a lead; put a DOI or a full reference in citations.'
             if configured() else
             ' This session has no web search tool. Name the citation yourself. The checker only requires the citation field; it does not look up the paper.')
  from pagent_engine.rule_intake import standard_prompt
  tools.append(schema('propose_added_rule',
   'Propose one added reaction rule when the built-in steps do not contain the step you need. The checker uses the rule standard below. It parses the template, checks atoms and charge, checks that a literature rule is one elementary step, and runs it on the test reactant. This call never saves a rule. In every session the user confirms or discards the proposal in the workbench. If the user has turned that reaction off, the checker says so and you must not submit the same template again.'
   +web_note+'\n\n'+standard_prompt(),
   {'id':{'type':'string','pattern':'^user\\.[a-z][a-z0-9_]{0,80}$'},
    'description':{'type':'string','minLength':1},
    'template':{'type':'object','additionalProperties':True},
    'citations':{'type':'array','items':{'type':'string','minLength':1}},
    'test_reactants':{'type':'array','minItems':1,'maxItems':2,'items':{'type':'string','minLength':1,'maxLength':400}},
    'expected_products':{'type':'array','minItems':1,'maxItems':6,'items':{'type':'string','minLength':1,'maxLength':400}}}))
 if s.get('title_context') is not None:
  title_tool=schema(conversation_title.TOOL,
   ('仅设置当前对话标题。仅在用户本轮明确要求改对话标题时将 rename_requested 设为 true。'
    if s.get('language','zh')=='zh' else
    'Set only this conversation’s title. Set rename_requested=true only for a current user request to rename this conversation.'),
   {'title':{'type':'string','minLength':1,'maxLength':200},
    'request_quote':{'type':['string','null'],'maxLength':12000,'description':'Optional provenance only.'},
    'rename_requested':{'type':'boolean'},
    'rename_only':{'type':'boolean'}})
  title_tool['function']['parameters']['required']=['title']
  tools.append(title_tool)
 return localized_tools(model_tool_definitions(s,tools,validate=validate),s.get('language','zh'))


def _journal_tool(s,call):
 """The internal operation a model call ran, from the journal."""
 return (s.get('journal',{}).get(call['id']) or {}).get('tool') or call['function']['name']


def _resolve_call(s,public,arguments,tools=None):
 """Validate the public call once, then translate it using current session state."""
 from .facade import translate,ToolProblems,schema_problems
 if tools is None:tools=tool_definitions(s,validate=True)
 model={t['function']['name']:t['function'] for t in tools}
 if public in model:
  arguments=prepare_tool_arguments(public,arguments,model[public]['parameters'])
  problems=schema_problems(arguments,model[public]['parameters'])
  if problems:raise ToolProblems(problems)
  return translate(s,public,arguments)
 raise ValueError('Unknown tool: '+public+'. Available tools: '+', '.join(model))


def activity_result(name,result):
 """Small public result facets, excluding arguments, paths and API context."""
 out={k:result[k] for k in ('status','path_count','stop_reason','requires_confirmation','validated','confirmed','review_saved') if k in result}
 if isinstance(result.get('name'),str):out['material']=result['name'][:100]
 if result.get('question'):out['question']=True
 return out


def present_report(text,language='zh'):
 def photons(match):
  key,n=match.group(1),int(match.group(2))
  if language=='en':return ('no light' if n==0 else f'up to {n} photon{"" if n==1 else "s"}') if key=='max_photons' else ('No photon absorbed' if n==0 else f'{n} photon absorption(s)')
  return ('不涉及光照' if n==0 else f'最多 {n} 个光子') if key=='max_photons' else ('未吸光' if n==0 else f'吸光{n}次')
 return re.sub(r'`?\b(max_photons|photons)\s*=\s*(\d+)\b`?',photons,text)


def confirm_material(s,expected,*,source,user_text=None):
 draft=s.get('material_draft')
 if not draft:raise ValueError('No material draft to confirm')
 if draft.get('pending') or s.get('drawing_pending'):raise ValueError('Resolve the drawn continuation connections first')
 if expected!=draft['structure_sha256']:raise ValueError('Material version changed; review the current draft')
 if draft.get('confirmed') and not s.get('structure_pending'):return {'confirmed':True,'already_confirmed':True,'structure_sha256':expected}
 draft['confirmed']=True;s['structure_pending']=False
 if s.get('drawing_summary',{}).get('structure_sha256')==expected:s['drawing_summary']['confirmed']=True
 receipt={'structure_sha256':expected,'version':draft.get('version',1),'source':source,'time':time.time()}
 if user_text:receipt['user_text']=user_text
 draft['confirmation']=receipt
 s.setdefault('action_records',[]).append({'action':'confirm_material',**receipt})
 return {'confirmed':True,'structure_sha256':expected}

def _propose_added_rule(s, arguments):
 """Validate one added rule and hold it until the user confirms in the GUI."""
 load_kernel()
 from pagent_engine.rule_intake import DISABLED_RULE_MESSAGE, assess, disabled_equivalent
 mode='auto' if s.get('rule_intake') else 'literature'
 result=assess(arguments, mode)
 if not result['ok']:
  return {'status':'rejected','stored':False,'errors':result['errors'],'warnings':result.get('warnings') or [],
          'validation':result.get('validation')}
 record=result['record']
 blocked=disabled_equivalent(record.get('template'))
 if blocked:
  return {'status':'rejected','stored':False,'message':DISABLED_RULE_MESSAGE,
          'errors':[DISABLED_RULE_MESSAGE],'disabled_rule_id':blocked.get('id')}
 s['pending_added_rule']=record
 return {'status':'ready_to_confirm','stored':False,'id':record['id'],'kind':record['kind'],
         'description':record['description'],'citations':record['citations'],
         'warnings':result['warnings'],'validation':record['validation']}

def _pool_not_established_receipt():
 from .structure_definition import _problem
 problems=[_problem('pool_not_established','arguments',None,'the material pool already established',
                    'The material pool has not been established.')]
 from pagent_engine.material_pool import MaterialPool
 return {'status':'rejected','reason_code':problems[0]['code'],'reason':problems[0]['message'],
         'message':problems[0]['message'],'problems':problems,'pool_established':False,'n':1,
         'not_a_chemical_step':True,'pool':MaterialPool().complete()}


def _current_n(s):
 return int(s.get('n') or 1)


def _site_label(at):
 if isinstance(at,str) and at.strip():
  label=at.strip()
  if label.startswith('s') and label[1:].isdigit() and int(label[1:])>=1:
   return label
  if label.isdigit() and int(label)>=1:
   return f's{int(label)}'
 if type(at) is int and at>=1:
  return f's{at}'
 return None


def _input_committed(s):
 """Persist across undo. Older sessions may have a live path before this flag existed."""
 return s.get('input_committed') or any(op['kind']=='step' for op in s.get('exploration_log',()))


def _withdraw_root(s,call_id,log):
 """Reset the working pool without reopening an input already used in chemistry."""
 from pagent_engine.material_pool import MaterialPool, pool_to_store, pool_from_complete
 from .structure_definition import task_condition_receipt
 journal=s.get('journal') or {}
 frozen=bool(_input_committed(s))
 if frozen:
  initial=next((e['result']['pool'] for e in reversed(journal.values())
                if e.get('tool')=='define_structure' and e.get('result',{}).get('status')=='accepted'),None)
  if initial is None:return {'status':'rejected','reason_code':'initial_pool_unavailable'}
  restored=pool_from_complete(initial)
  s['input_committed']=True
 else:
  # A draft can be redrawn. Previously declared task constraints still apply.
  restored=MaterialPool()
 for row in log:
  entry=journal.get(row.get('call_id'))
  if isinstance(entry,dict):
   entry['withdrawn']={'by_call_id':call_id,'k':0}
 pending=s.pop('pending_step',None)
 if isinstance(pending,dict):
  entry=journal.get(pending.get('call_id'))
  if isinstance(entry,dict):
   entry['withdrawn']={'by_call_id':call_id,'k':0}
 s['material_pool']=pool_to_store(restored)
 s['n']=1
 s['exploration_log']=[]
 s.pop('path_confirmation',None)
 s.pop('exploration_handed_back',None)
 view=restored.complete()
 withdrawn=[{key:row[key] for key in ('step','call_id','rule_id','direction','atom_roles') if key in row}
            for row in log if row.get('kind')=='step']
 changes=[{'call_id':row.get('call_id'),'tool':row.get('kind')} for row in log if row.get('kind')!='step']
 receipt={'status':'accepted','k':0,'n':1,'root_withdrawn':not frozen,'withdrawn_steps':withdrawn,
          'undone_pool_changes':changes,
          'restored':'initial pool' if frozen else 'before the initial material pool was established',
          'pool':view,'pool_established':frozen,'not_a_chemical_step':True,'same_exploration':True}
 receipt.update(task_condition_receipt(s))
 return receipt


def _withdraw_steps(s,a,call_id):
 """Withdraw from accepted step k, or from the root when k is 0.

 k from 1 to n - 1 restores the pool recorded just before step k. n = k.
 The conditions stay as recorded.

 k = 0 clears a draft or restores the committed input before any expansions.

 The model names k. This only executes the restore and reports what it restored.
 It does not judge whether the withdrawal is warranted.
 """
 from .structure_definition import _problem
 from pagent_engine.material_pool import pool_on, pool_from_store, pool_to_store
 n=_current_n(s)
 pool=pool_on(s)
 k=a.get('k')
 if s.get('pending_step') and type(k) is int and k==n:
  # The candidate has never been applied to the material pool.
  pending=s.pop('pending_step')
  entry=s.get('journal',{}).get(pending['call_id'])
  if entry is not None:entry['withdrawn']={'by_call_id':call_id,'k':k}
  return {'status':'accepted','k':k,'n':n,'withdrawn_proposal':pending['call_id'],
          'withdrawn_steps':[],'pool':pool.complete(),'not_a_chemical_step':True}
 log=list(s.get('exploration_log') or [])
 problems=[]
 if not pool.established:
  problems.append(_problem('pool_not_established','k',k,'an established material pool',
                           'The material pool has not been established in this exploration. There is no initial setup and no accepted step to withdraw.'))
 if type(k) is not int:
  problems.append(_problem('k_not_integer','k',k,'0, or an integer step number',
                           'k is 0 to withdraw from the root, or the integer step number of an accepted step.'))
 elif k==0:
  pass
 elif not 1<=k<n:
  problems.append(_problem('k_out_of_range','k',k,f'0, or an integer from 1 to {n-1}' if n>1 else '0',
                           f'k is 0 to withdraw from the root, or the step number of an accepted step, from 1 to n - 1. n is {n}.'
                           if n>1 else 'No committed step is currently retained. k = 0 returns to the root of this exploration.'))
 index=None
 if type(k) is int and 1<=k<n:
  index=next((i for i,row in enumerate(log) if row.get('kind')=='step' and row.get('step')==k),None)
  recorded=sorted(row.get('step') for row in log if row.get('kind')=='step')
  if index is None or recorded!=list(range(1,n)):
   problems.append(_problem('step_not_recorded','k',k,recorded,
                            f'The pool before step {k} and every later accepted step are not all recorded in this exploration, so it cannot be restored. Recorded accepted steps: {recorded}.'))
   index=None
 if problems:
  view=pool.complete()
  return {'status':'rejected','reason_code':problems[0]['code'],'reason':problems[0]['message'],
          'message':problems[0]['message'],'problems':problems,'pool':view,'n':n,
          'pool_established':view['established'],'not_a_chemical_step':True}
 if k==0:
  return _withdraw_root(s,call_id,log)
 s['input_committed']=True
 undone=log[index:]
 restored=pool_from_store(undone[0]['pool_before'])
 s['material_pool']=pool_to_store(restored)
 s['n']=k
 s['exploration_log']=log[:index]
 s.pop('path_confirmation',None)
 s.pop('exploration_handed_back',None)
 journal=s.get('journal') or {}
 for row in undone:
  entry=journal.get(row.get('call_id'))
  if isinstance(entry,dict):
   entry['withdrawn']={'by_call_id':call_id,'k':k}
 view=restored.complete()
 withdrawn=[{key:row[key] for key in ('step','call_id','rule_id','direction','atom_roles') if key in row}
            for row in undone if row.get('kind')=='step']
 changes=[{'call_id':row.get('call_id'),'tool':row.get('kind')} for row in undone if row.get('kind')!='step']
 return {'status':'accepted','k':k,'n':k,'withdrawn_steps':withdrawn,'undone_pool_changes':changes,
         'restored':f'the complete pool as it was just before step {k} was accepted',
         'pool':view,'pool_established':True,'not_a_chemical_step':True,'same_exploration':True,
         'reason':(f'Step {k} and every later accepted step were withdrawn. The pool was restored to its state before step {k}. '
                   f'n is {k}. This is the same exploration.')}


def mechanism_confirmed(s):
 return pathway.confirmed(s)



def _apply_expand_or_supplement(root,s,name,a,call_id):
 """Chain expansion or pool supplement on the current material pool. Not a chemical step. n does not change."""
 from .structure_definition import _problem, smiles_to_one_species
 from pagent_engine.material_pool import pool_on, pool_to_store
 n=_current_n(s)
 pool=pool_on(s)
 if not pool.established:
  receipt=_pool_not_established_receipt()
  receipt['pool']=pool.complete()
  return receipt
 previous=pool.copy()
 problems=[]
 added=None
 if name=='expand_chain':
  site=_site_label(a.get('at') if a.get('site') is None else a.get('site'))
  mol_id=a.get('mol_id')
  segment=a.get('segment_smiles')
  if site is None:
   problems.append(_problem('open_site_missing','at',a.get('at') if a.get('site') is None else a.get('site'),
                            'an open site of a molecule in the current pool, written sN',
                            'Name the open site to expand, as sN, from the complete pool.'))
  given=a.get('mol_id')
  if given not in (None,''):
   if not isinstance(given,str) or not given.strip():
    problems.append(_problem('mol_id_invalid','mol_id',given,'a mol_id from the complete pool',
                             'mol_id is the mol_id of the molecule in the complete pool that has that open site.'))
    mol_id=None
   else:
    mol_id=given.strip()
  elif site is not None:
   owners=[m['mol_id'] for m in pool.complete()['molecules'] if any(x['site']==site for x in m['open_sites'])]
   if len(owners)==1:
    mol_id=owners[0]
   elif not owners:
    open_now=sorted({x['site'] for m in pool.complete()['molecules'] for x in m['open_sites']})
    problems.append(_problem('open_site_not_open','at',site,open_now,
                             f'{site} is not an open site of any molecule in the current pool. Read the open sites from the complete pool.'))
    mol_id=None
   else:
    problems.append(_problem('open_site_molecule_ambiguous','mol_id',given,owners,
                             f'{site} is an open site on more than one molecule. Name the mol_id from the complete pool.'))
    mol_id=None
  source=next((p for m in pool.molecules if m['mol_id']==mol_id for p in m['open_sites'] if p['site']==site),None)
  if not problems and not source:
   problems.append(_problem('open_site_not_open','at',site,'a current site on the selected molecule',
                            f'{site} is not an open site of {mol_id} in the current pool.'))
  unit=None
  if source and source.get('boundary'):
   key=source['boundary'].split(':')[0]
   unit=next(u for u in pool.repeat_units if u['id']==key)
  item=None
  snap=None
  piece_sites=[]
  if not problems and 'node' in source:
   from . import sampling
   try:
    if segment is not None or 'insert' in a:
     raise ValueError('A sampled neighbour cannot be replaced with a written segment')
    added=sampling.expand(pool,s['material_sample'],mol_id,source)
   except sampling.UnknownNeighbour as exc:
    problems.append(_problem('sample_context_unknown','at',site,'a compatible neighbour',str(exc)))
   except ValueError as exc:
    problems.append(_problem('sample_invalid','at',site,'the assigned neighbour',str(exc)))
  elif not problems and unit and ('connections' in unit or segment is None):
   from .continuations import expand_periodic
   try:
    insert=_site_label(a.get('insert'))
    if 'insert' in a and not insert:raise ValueError('Invalid insertion site')
    added=expand_periodic(pool,mol_id,source,unit,segment,insert)
   except ValueError as exc:
    problems.append(_problem('repeat_invalid','at',site,'the declared repeat unit',str(exc)))
  elif not problems:
   if not isinstance(segment,str) or not segment.strip():
    problems.append(_problem('segment_smiles_missing','segment_smiles',segment,'a segment with an insertion site',
                             'This open site requires an explicit chain segment.'))
   else:
    item,found=smiles_to_one_species(segment, field='segment_smiles', assign_unlabeled_sites=False)
    problems+=found
  if item is not None and not problems:
   piece_sites=list(item.get('open_sites') or [])
   insert=_site_label(a.get('insert'))
   snap=None
   if not piece_sites:
    problems.append(_problem('insertion_mark_missing','segment_smiles',segment,
                             'a * on the piece at the atom that joins the open site',
                             'The piece must have a * at the insertion point. That * joins the open site and closes. '
                             'A further * is a new open tail. No further * is a finite end.'))
   elif insert is not None:
    matches=[row for row in piece_sites if row.get('site')==insert]
    if len(matches)!=1:
     problems.append(_problem('insertion_mark_not_on_piece','insert',insert,
                              'sN of a written [*:N] on the piece',
                              f'{insert} is not a written [*:N] on this piece. Mark the insertion * as [*:N] and pass that sN as insert.'))
    else:
     snap=matches[0]
   elif len(piece_sites)==1:
    snap=piece_sites[0]
   else:
    problems.append(_problem('insertion_mark_ambiguous','insert',a.get('insert'),
                             'insert = sN of the written [*:N] that joins the open site',
                             'This piece has more than one *. Mark the insertion * as [*:N] and pass that sN as insert. The other * stay as new open sites on this molecule.'))
  if item is not None and not problems and snap is not None:
   remaining=[row for row in piece_sites if row is not snap]
   found,view,added=pool.expand(
       mol_id, [{'site':site,'atom':snap['atom'],'order':1,'stereo_slot':snap.get('stereo_slot')}],
       item['atoms'], bonds=item.get('bonds'), new_open_sites=remaining)
   problems+=found
   if not problems and source.get('boundary'):
    from .continuations import advance
    try:advance(pool,source,unit,segment,snap.get('site'),added)
    except ValueError as exc:
     problems.append(_problem('repeat_invalid','segment_smiles',segment,'the declared continuation',str(exc)))
 else:
  kind=a.get('kind')
  if kind not in ('another_chain','another_allowed_molecule'):
   problems.append(_problem('supplement_kind_invalid','kind',kind,
                            'another_chain or another_allowed_molecule',
                            'kind is another_chain to add another polymer chain, or another_allowed_molecule to add another molecule of an already-allowed supply.'))
  written=a.get('mapped_smiles')
  if not isinstance(written,str) or not written.strip():
   problems.append(_problem('mapped_smiles_missing','mapped_smiles',written,
                            'a SMILES of one connected species',
                            'Write the species to add. The pool assigns its atom numbers. Do not write the new numbers yourself.'))
  item=None
  if not problems:
   item,found=smiles_to_one_species(written, field='mapped_smiles')
   problems+=found
  if item is not None and not problems:
   found,view,added=pool.supplement(
       item['atoms'], bonds=item.get('bonds'), open_sites=item.get('open_sites'),
       electronic_state=item.get('electronic_state'))
   problems+=found
   if not problems and a.get('repeat_units'):
    from .continuations import register
    try:
     if len(a['repeat_units'])!=1 or a['repeat_units'][0]['component']!=1 or kind!='another_chain':
      raise ValueError('Only one repeat declaration for the supplied chain is allowed')
     register(pool,[dict(a['repeat_units'][0],component=len(pool.molecules))])
    except ValueError as exc:
     problems.append(_problem('repeat_invalid','repeat_units',a['repeat_units'],'the supplied chain',str(exc)))
 if problems:
  s['material_pool']=pool_to_store(previous)
  view=previous.complete()
  reason=problems[0]['message']
  return {'status':'rejected','reason_code':problems[0]['code'],'reason':reason,'message':reason,
          'problems':problems,'pool':view,'n':n,'pool_established':view['established'],'not_a_chemical_step':True}
 s['material_pool']=pool_to_store(pool)
 s.pop('path_confirmation',None)
 s.pop('exploration_handed_back',None)
 s.setdefault('exploration_log',[]).append({'kind':name,'call_id':call_id,'n':n})
 view=pool.complete()
 what=('The chain was expanded at an open site. New atoms were numbered by the pool.' if name=='expand_chain' else
       'Another polymer chain, or another molecule of an allowed supply, was added. New atoms were numbered by the pool.')
 return {'status':'accepted','pool':view,'n':n,'added':added,
         'pool_established':True,'not_a_chemical_step':True,
         'reason':what}


def _batch_conflict(writes,name):
 """Only independent additions can share a reply with another path change."""
 if name not in ('define_structure','expand_chain','supplement_pool','verify_step','withdraw_steps',
                 'confirm_path','report_infeasible','request_user_decision'):
  return False
 if writes:return name!='supplement_pool' or writes[0]!=name
 writes.append(name)
 return False



def execute(root,s,name,a,call_id,*,batch=None):
 if batch is not None and _batch_conflict(batch,name):
  return {'status':'deferred','reason':'prior_result_not_observed','task_changed':False}
 root=Path(root)
 if name==conversation_title.TOOL:return conversation_title.apply(root,s,a)
 if name=='confirm_path':return pathway.confirm(s,a['path_id'],a.get('refinement'))
 if name=='evidence':
  from .evidence import handle
  return handle(a,s.get('evidence'),session=s)
 if name in ('web_search','read_source'):
  from .web_sources import read_public_source,search_public_web
  return search_public_web(a['query']) if name=='web_search' else read_public_source(a['url'],a.get('focus'))
 if name=='propose_added_rule':
  return _propose_added_rule(s,a)
 if name=='inspect_motif':
  from .endpoints import inspect_pattern
  return inspect_pattern(a['pattern'])
 if name=='inspect_geometry':
  from .fragments import geometry
  return geometry(s,**a)
 if name=='inspect_tool_receipt':
  rows=[]
  for cid,entry in reversed(list(s.get('journal',{}).items())):
   if entry.get('status')!='complete' or entry.get('tool')==name:continue
   if (a.get('call_id') and cid!=a['call_id']) or (a.get('tool') and a['tool'] not in (entry.get('tool'),entry.get('model_tool'))):continue
   rows.append(_model_receipt(s,entry,cid))
   if a.get('call_id') or len(rows)>=5:break
  return {'status':'matched' if rows else 'no_receipt','receipts':rows}
 if name=='inspect_structure':
  from .drawing import inspect_structure
  if a.get('source')=='research':
   from .structure_definition import _parse_written_smiles
   if a.get('focus')=='changes':
    return {'status':'unavailable','reason':'canvas_changes_only','facts':{'source':'research','available':False}}
   draft=s.get('material_draft') or {}
   smiles=draft.get('written_smiles') or draft.get('mapped_smiles') or draft.get('repeat_smiles')
   mol=_parse_written_smiles(smiles) if smiles else None
   if mol is None:
    return {'status':'unavailable','facts':{'source':'research','available':False},
            'reason':'no_recorded_research_input'}
   from rdkit.Chem import rdCIPLabeler
   rdCIPLabeler.AssignCIPLabels(mol)
   facts=molecule_facts(mol,scope='polymer_fragment' if draft.get('kind')=='described_repeat' else 'molecule')
   for row,atom in zip(facts['atoms'],mol.GetAtoms()):
    row['id']='a'+str(row['map'] or row['index'])
    row['cip']=atom.GetProp('_CIPCode') if atom.HasProp('_CIPCode') else None
   wanted=set(a.get('atom_ids') or ())
   return {'status':'recorded','facts':{'source':'research','available':True,**facts},
           'unmatched_atom_ids':sorted(wanted-{row['id'] for row in facts['atoms']})}
  result=inspect_structure(s,a.get('focus','summary'),a.get('atom_ids',[]))
  result['facts']['requested_source']='drawing'
  if not result['facts'].get('available') or result['facts'].get('empty'):
   result['status']='unavailable'
  return result
 if name=='propose_drawing_edit':
  from .drawing import propose_edit_request,apply_edit_result
  return apply_edit_result(s,propose_edit_request(s,a))
 if name in ('expand_chain','supplement_pool'):
  return _apply_expand_or_supplement(root,s,name,a,call_id)
 if name=='define_structure':
  load_kernel()
  from .structure_definition import define_structure
  from pagent_engine.material_pool import pool_on,pool_to_store
  from .endpoints import same_requirements,validate
  previous_target=s.get('endpoint')
  continuing=not s.get('exploration_handed_back')
  target=a['endpoint']
  # An open draft has no structural requirement yet. Its first concrete goal
  # still needs verbatim quotes from the original question in facade.resolve.
  if continuing and previous_target is not None and target!=previous_target:
   return {'status':'rejected','reason_code':'endpoint_changed','endpoint':previous_target}
  if continuing and _input_committed(s):
   return {'status':'rejected','reason_code':'initial_pool_locked','n':_current_n(s)}
  notes=s.get('journal',{}).get(call_id,{}).get('model_notes',{})
  quotes=notes.get('endpoint_quotes',{})
  draft=s.get('cleavage_draft')
  if draft and not same_requirements(draft,target,quotes):
   return {'status':'rejected','reason_code':'endpoint_changed','endpoint':draft['target'],
           'message':'Only the unmatched input patterns may change. Other clauses and quotes remain fixed.'}
  if target:validate(target)
  previous_log=list(s.get('exploration_log') or [])
  previous_pending=dict(s.get('pending_step') or {})
  built,problems=define_structure(s,a)
  if problems:
   if not draft and built.get('missing_cleavages') and (not continuing or previous_target is None):
    s['cleavage_draft']=dict(target=target,quotes=quotes,missing=built['missing_cleavages'])
   previous=pool_on(s)
   s.setdefault('material_pool',pool_to_store(previous))
   pool=previous.complete()
   return {'status':'rejected','validated':False,'reason_code':problems[0]['code'],'message':problems[0]['message'],
           'problems':problems,'pool_established':pool['established'],'n':_current_n(s),'pool':pool,'not_a_chemical_step':True}
  s.pop('cleavage_draft',None)
  if not continuing or 'endpoint_source' not in s:
   s['endpoint_source']=s.get('last_user_text','')
  if not continuing or previous_target is None:
   s['endpoint_quotes']=quotes
   s['open_question']=notes.get('open_question')
   s.pop('endpoint_refinement',None)
   s.pop('input_committed',None)
  s['endpoint']=target
  s.pop('path_confirmation',None)
  out={'status':'accepted',**built}
  if target:out['endpoint']=target
  if built.get('re_established'):
   # The steps of the replaced pool are no longer accepted steps of this exploration.
   for row in previous_log:
    entry=(s.get('journal') or {}).get(row.get('call_id'))
    if row.get('kind')=='step' and isinstance(entry,dict):
     entry['withdrawn']={'by_call_id':call_id,'re_established':True}
   pending_cid=previous_pending.get('call_id')
   if pending_cid:
    entry=(s.get('journal') or {}).get(pending_cid)
    if isinstance(entry,dict):
     entry['withdrawn']={'by_call_id':call_id,'re_established':True}
  view=pool_on(s).complete()
  out.setdefault('pool',view)
  out.setdefault('n',1)
  out['pool_established']=view['established']
  out['not_a_chemical_step']=True
  return out
 if name=='withdraw_steps':
  return _withdraw_steps(s,a,call_id)
 if name=='verify_step':
  from .pool_step import check_written_step
  from pagent_engine.material_pool import pool_on as _pool_on, pool_to_store as _pool_to_store
  pool_before=_pool_to_store(_pool_on(s))
  pending=s.get('pending_step')
  if 'check_id' not in a:
   # check_steps records a proposal. Only commit_step can change the pool.
   outcome=check_written_step(s,a)
   outcome.pop('pool_store',None)
   if outcome.get('status')=='accepted':
    s['pending_step']={'n':outcome.get('n') or 1,'call_id':call_id,'rule_id':outcome.get('rule_id'),'atom_roles':outcome.get('atom_roles'),
                       'direction':outcome['direction'],**({'transition':a['transition']} if 'transition' in a else {})}
    outcome['check_id']=call_id
    outcome['status']='waiting_for_commit'
    outcome['pool']=_pool_on(s).complete()
   return outcome
  if not pending or a.get('check_id')!=pending['call_id']:
   return {'status':'rejected','reason_code':'stale_check'}
  proposal={'rule_id':pending['rule_id'],'atom_roles':pending['atom_roles'],'committed':True,
            'direction':pending['direction'],**({'transition':pending['transition']} if 'transition' in pending else {})}
  if 'electron_rearrangement' in a:proposal['electron_rearrangement']=a['electron_rearrangement']
  outcome=check_written_step(s,proposal)
  store=outcome.pop('pool_store',None)
  outcome['rule_checked_call_id']=pending['call_id']
  if outcome.get('status')!='accepted':
   outcome['step_still_waiting']=True
  if outcome.get('status')=='accepted' and store is not None:
   s.pop('pending_step',None)
   step=outcome.get('n') or 1
   s.setdefault('exploration_log',[]).append({'kind':'step','step':step,'call_id':call_id,
       'rule_id':outcome.get('rule_id'),'atom_roles':outcome.get('atom_roles'),'direction':outcome['direction'],
       'reason':a['reason'],
       **({'electron':outcome['electron']} if 'electron' in outcome else {}),
       **({'photo':outcome['photo']} if 'photo' in outcome else {}),
       **({'absorbed_photons':outcome['absorbed_photons']} if outcome.get('absorbed_photons') else {}),
       **({'electron_rearrangement':outcome['electron_rearrangement']['requested']} if outcome.get('electron_rearrangement') else {}),
       'pool_before':pool_before})
   s['input_committed']=True
   outcome['accepted_step']=step
   outcome['commit_reason']=a['reason']
   s['material_pool']=store
   s.pop('path_confirmation',None)
   s['n']=(outcome.get('n') or 1)+1
   s.pop('exploration_handed_back',None)
   outcome['n']=s['n']
   outcome['pool']=_pool_on(s).complete()
  return outcome
 if name=='report_infeasible':
  reason=str(a.get('reason') or '').strip()
  if not reason:raise ValueError('Tell the human why this exploration is stopping.')
  s.pop('path_confirmation',None)
  s['question']=None;s['status']='not_achievable';s['report']=reason;s['exploration_handed_back']=True
  return {'status':'not_achievable','reason':reason,'report':reason}
 if name=='request_user_decision':
  if len(a['options'])==1:raise ValueError('Use a free-text question or at least two meaningful choices')
  s['question']={'id':'q_'+digest([call_id,a])[:12],**a};s['status']='waiting_user';return s['question']
 raise ValueError("Unknown generation tool")

def model_state(s):
 """A chemical and research view, rather than the application's storage schema."""
 zh=s.get('language','zh')!='en'
 def document(doc):
  if doc is None:return None
  view={'reference':digest(doc),'name':doc.get('name',''),'scope':({'finite':'完整分子','periodic':'带真实续链的结构单元','unspecified':'范围待说明'} if zh else {'finite':'Complete molecule','periodic':'Real-continuation unit','unspecified':'Extent unspecified'}).get(doc.get('mode')),'bonds':doc.get('bonds',[]),'connections':doc.get('connections',[])}
  view['atoms']=[{k:a.get(k,0) for k in ('id','element','charge','radical','isotope')} for a in doc.get('atoms',[])]
  if doc.get('notes'):view['user_notes']=doc['notes']
  if doc.get('atoms'):
   try:
    from .drawing import prepare_document
    facts=prepare_document(doc);view['mapped_smiles']=facts['mapped_smiles'];view['needs_connections']=facts['pending']
    links=facts['drawing_document']['connections']
    if links and len(links)*2==len(facts['ports']) and '.' not in facts['mapped_smiles']:
     sites={a['id']:'s'+str(i) for i,a in enumerate(view['atoms'],1) if a['element']=='*'}
     pairs=[dict(a=sites[c['a']],b=sites[c['b']],offset=c['offset']) for c in links]
     view['repeat_units']=[dict(component=1,connections=pairs)]
    for a,actual in zip([a for a in view['atoms'] if a['element']!='*'],facts['atom_states']):a['attached_hydrogens']=actual['hydrogens']
   except (ValueError,TypeError,KeyError) as exc:view['drawing_issue']=str(exc)
  return view
 proposal=s.get('drawing_proposal')
 from .drawing import visible_document
 current=document(visible_document(s))
 if current is not None and not proposal and s.get('drawing_assistance_issues'):
  current['saved_draft_issues']=deepcopy(s['drawing_assistance_issues'])
 if current and current.get('atoms'):
  from .drawing import inspect_structure
  try:current['verified_description']=inspect_structure(s,'atoms',[])['reply']
  except ValueError:pass
 from pagent_engine.material_pool import pool_on
 from .pool_step import rule_graph
 pool=pool_on(s).complete()
 pool['molecules']=[rule_graph(m) for m in pool['molecules']]
 for unit in pool.get('repeat_units',[]):unit.pop('tails',None)
 recent=[]
 for cid,entry in sorted(((cid,e) for cid,e in (s.get('journal') or {}).items() if e.get('status')=='complete'),
                         key=lambda item:item[1].get('completed_at') or 0)[-4:]:
  recent.append(_pool_receipt_glance(cid,entry))
 return {('当前可见画布' if zh else 'Visible canvas'):current,
         ('尚未采用的建议' if zh else 'Unadopted proposal'):({'structure':document(proposal['document']),'actual_structure':proposal.get('actual_structure'),'completion_required':proposal.get('pending',[])} if proposal else None),
         ('已确定的条件和物料供给' if zh else 'Conditions and supply already set'):{k:v for k,v in (s.get('model_conditions') or {}).items() if k!='enable_ionic'},
         'path':pathway.snapshot(s),
         'check_id':(s.get('pending_step') or {}).get('call_id'),
         'n':s.get('n') or 1,
         ('完整物料池' if zh else 'Complete pool'):pool,
         ('最近操作回执' if zh else 'Recent receipts'):recent}


def _pool_receipt_glance(cid,entry):
 result=entry.get('result') or {}
 if not isinstance(result,dict):return {'call_id':cid,'tool':entry.get('model_tool') or entry.get('tool'),'error':str(result)}
 glance={'call_id':cid,'tool':entry.get('model_tool') or entry.get('tool'),
         'status':result.get('status'),'n':result.get('n'),
         'pool_established':result.get('pool_established')}
 if result.get('error'):
  glance['error']=result.get('error')
 if result.get('reason_code'):
  glance['reason_code']=result.get('reason_code')
 if result.get('problems'):
  glance['problems']=result.get('problems')
 if result.get('replaced'):
  glance['replaced']=result.get('replaced')
 return glance


def model_tool_result(name,result,language='zh'):
 if not isinstance(result,dict):return result
 if name=='propose_drawing_edit' and not result.get('error') and result.get('status') not in ('deferred','interrupted'):
  proposal=result.get('proposal') or {}
  return {k:v for k,v in {'status':result.get('status'),'actual_structure':result.get('actual_structure') or proposal.get('actual_structure'),'reference':result.get('reference'),'completion_required':result.get('completion_required',[]),'changes':result.get('changes') or proposal.get('changes')}.items() if v is not None}
 return {k:v for k,v in result.items() if k not in ('job_path','result_path','search_directory')}


def _model_receipt(s,entry,cid):
 """Use the same view for ordinary tool messages and explicit receipt queries."""
 view=dict(model_tool_result(entry.get('tool'),entry['result'],'en'))
 view.pop('pool',None)
 if entry.get('tool')=='verify_step' and view.get('step_facts'):
  view.pop('before',None)
  if cid!=(s.get('pending_step') or {}).get('call_id'):
   view.pop('after',None)
 return feedback(entry,cid,view)


def provider_messages(s):
 """Show the current pool once in the final snapshot. Keep the full journal for inspect."""
 messages=[];retired=set()
 # Hand the result of setup to the reaction stage, not the earlier planning
 # transcript generated with a different tool set. Keep tool pairs intact.
 material=None
 if s.get('turn_origin')=='research' and (s.get('material_pool') or {}).get('established'):
  material=next((e['result'] for e in reversed(s.get('journal',{}).values())
                 if e.get('tool')=='define_structure' and e.get('result',{}).get('status')=='accepted'),None)
 for original in s['messages']:
  if original.get('internal') or original.get('ui_action'):continue
  m=deepcopy(original)
  m.pop('activity_turn',None)
  if m.get('public_content') is not None:m['content']=m.pop('public_content')
  if m.get('role')=='system':continue
  if m.get('tool_calls'):
   if material and all(c['function']['name']=='define_structure' for c in m['tool_calls']):
    retired.update(c['id'] for c in m['tool_calls'])
    continue
   retired.update(c['id'] for c in m['tool_calls'] if c['function']['name']=='interpret_request')
   m['tool_calls']=[c for c in m['tool_calls'] if c['id'] not in retired]
   if not m['tool_calls']:continue
   if m.get('provider_output') is not None:
    remaining={c['id'] for c in m['tool_calls']}
    m['provider_output']=[item for item in m['provider_output']
                          if item.get('type')!='function_call' or item.get('call_id') in remaining]
  if m.get('role')=='tool':
   if m.get('tool_call_id') in retired:continue
   entry=s.get('journal',{}).get(m.get('tool_call_id'),{})
   if entry.get('result') is not None:
    m['content']=json.dumps(_model_receipt(s,entry,m.get('tool_call_id')),ensure_ascii=False,default=str)
  messages.append(m)
 language=s.get('language','zh')
 from .facade import setting_up
 setup=setting_up(s)
 from .rule_cards import prompt_rule_cards
 from .pool_step import rules_for_verification
 cards='' if setup else prompt_rule_cards(language,rules_for_verification(s))
 rules=('\n\n'+instruction('rules_for_proposal',language)+'\n'+cards) if cards else ''
 from .structure_definition import exposure
 conditions=exposure(s.get('last_user_text') or '') if setup else s.get('model_conditions') or {}
 if conditions.get('radiation') and s.get('turn_origin')!='drawing':
  rules='\n\n'+instruction('radiation',language)+rules
 if not setup and (s.get('model_conditions') or {}).get('max_photons',0)!=0:
  rules='\n\n'+instruction('photophysics',language)+rules
 if s.get('rule_intake'):
  editor=('这次对话只用来写一条反应规则。按规则标准调用 propose_added_rule。不要建立搜索任务。用平常的话说明检查结果。用户在界面确认或放弃之前，不要说规则已经保存。如果工具说用户已停用这条规则，不要换一个编号再提交同一条反应。'
                 if language=='zh' else
                 'This conversation is only for writing one reaction rule. Call propose_added_rule and follow the rule standard in that tool. Do not build a search. Explain the check in everyday language. Do not say the rule is saved before the user confirms or discards it. If the tool says the user turned that rule off, do not submit the same reaction under another id.')
  return [{'role':'system','content':editor+rules},*messages]
 drawing_turn=''
 if s.get('turn_origin')=='drawing':
  drawing_turn=(
   '本轮来自绘图助手。用户只写结构名称、片段或改动描述时，按当前画布上的绘制或编辑请求处理，用 draw 产出可见结构，不要只给文字解释。延长写出的链段也可以用星号：星号是链在此处继续的标记，也是之后再接一段的位置。不要因为结构模式是完整分子就去掉星号，也不要求把星号两两配对。若确实缺少会改变结构连接的信息，用 request_user_decision 问一个具体问题；不要把网络片段擅自换成未反应的单体或计划外结构。明确的核对、解释或保存请求照常处理。'
   if language=='zh' else
   'This turn came from the Drawing Assistant. A structure name, a fragment, or an edit is a request to change the canvas: call draw and produce the structure. To extend the written segment, use *. A * marks where the chain continues, and it is the place where another segment can be attached. Do not drop a * because the structure mode is finite, and do not require * marks to be paired. If the missing fact would change the connectivity, ask one question with request_user_decision. Do not replace a requested network fragment with an unreacted monomer or a different structure. Inspection, explanation and save requests are handled as usual.')
 elif confirmed_research_canvas(s) is not None:
  drawing_turn=(
   '本轮在主对话。画布只用于人和你交流结构，不是后面研究的持久状态。要研究反应时，用 define_structure 记录研究结构，再用 check_steps 核验步骤。只有用户明确要求把当前画布当作研究结构时，才用 define_structure 按画布上的结构记录研究结构。不要另建任务。旧绘图描述不是本轮编辑指令。只有用户本轮明确要求修改结构或续链时才调用绘图编辑工具，并设置 edit_requested=true。'
   if language=='zh' else
   'This is main chat. The canvas is only for you and the person to communicate a structure; it is not a persistent state for later research. To study a reaction, record the research structure with define_structure, then check steps with check_steps. Record the canvas as the research structure with define_structure only when the user explicitly asks for that. Do not build a separate task. An earlier drawing instruction is not an edit for this turn. Set edit_requested=true only when this turn asks to edit the canvas or its continuations.')
 if drawing_turn:drawing_turn='\n\n'+drawing_turn
 title_policy=('\n\n'+conversation_title.prompt(s['title_context'],language)) if s.get('title_context') is not None else ''
 view=model_state(s)
 if material:
  view['initial_input']={k:material[k] for k in ('name','written_smiles','assumptions') if k in material}
  if material.get('unresolved_cleavages'):
   from .endpoints import recheck_inputs
   view['initial_input']['cleaved']=recheck_inputs(s)
 if s.get('title_context') is not None:view['conversation_title']=s['title_context'].get('current_title')
 notes=(s.get('expert_notes') or {}).get('text',{}).get(language) if isinstance(s.get('expert_notes'),dict) else None
 notes='\n\n'+notes if notes else ''
 if setup:notes=''
 elif s.get('evidence') and s.get('turn_origin')!='drawing':
  from .evidence import render
  notes+=render(s['evidence'],language)
 return [{'role':'system','content':system_prompt(language,setup=setup)+notes+drawing_turn+title_policy+rules},*messages,{'role':'user','internal':True,'content':instruction('snapshot',language)+json.dumps(view,ensure_ascii=False,default=str)}]


def close_interrupted_calls(s,reason='stopped_by_user'):
 """Seal the last batch before any new input. Never execute tools from history."""
 from .provider import emit
 batch=next((m for m in reversed(s['messages']) if m.get('role')!='tool'),{})
 for call in batch.get('tool_calls') or []:
  cid=call['id']
  if any(m.get('tool_call_id')==cid for m in s['messages']):continue
  entry=s['journal'].get(cid,{})
  if entry.get('status')=='complete':
   result=entry['result']
  else:
   result={'status':'interrupted','reason_code':reason,'task_changed':False}
   name=call['function']['name']
   s['journal'][cid]={**entry,'status':'complete','tool':entry.get('tool',name),'model_tool':name,
                      'result':result,'completed_at':time.time()}
   if entry.get('status')=='started':emit('tool_end',tool=s['journal'][cid]['tool'],call_id=cid,result=result,awaiting_user=False)
  s['messages'].append({'role':'tool','tool_call_id':cid,'content':json.dumps(result,ensure_ascii=False),'created_at':time.time()})


def _freeze_inputs(s,custom_rules):
 """One set of inputs for the entire exploration, including disabled choices."""
 from .evidence import snapshot as cards
 from .expert_notes import snapshot as notes
 from pagent_engine.rule_intake import added_rule_snapshot, engine_rules_for_ids
 from pagent_engine.rule_object import load_library
 version=digest(load_library())
 if s.setdefault('rule_library_hash',version)!=version:
  raise ValueError('The built-in rule library changed. Start a new session.')
 if s.get('custom_rules') is None:
  if custom_rules is None:
   custom_rules=engine_rules_for_ids(added_rule_snapshot(s))
  s['custom_rules']=deepcopy(custom_rules)
 s['enabled_added_rule_ids']=[row['id'] for row in s['custom_rules'] if row.get('kind') in ('user','literature')]
 if 'evidence' not in s:s['evidence']=cards() if not s.get('messages') else None
 if 'expert_notes' not in s:s['expert_notes']=notes() if not s.get('messages') else None

def _turn_result(s):
 """Read a committed result identically on return, late stop, or restart."""
 if s.get('question'):
  return {'status':'waiting_user','question':s['question'],'api_calls':s['api_calls']}
 if s.get('status') in ('reported','not_achievable') and s.get('report'):
  result={'status':s['status'],'report':s['report'],'api_calls':s['api_calls']}
  if s['status']=='reported':
   result['mechanism_confirmed']=mechanism_confirmed(s)
   result['endpoint_verified']=s['path_confirmation']['endpoint_verified'] if result['mechanism_confirmed'] else None
   if result['mechanism_confirmed'] and 'sample_id' in s['path_confirmation']:
    result['sample_id']=s['path_confirmation']['sample_id']
  return result



def ask(text,session_directory,*,language=None,stop_requested=None,custom_rules=None,origin=None,title_context=None,max_calls=DEFAULT_MAX_CALLS,exchange=None,local_sources=False):
 from .connection import api_settings
 from .provider import invoke,ModelStopped,stop_check,emit
 from openai import OpenAI
 if type(max_calls) is not int or max_calls<1:raise ValueError('max_calls must be positive')
 load_kernel()
 root=Path(session_directory).resolve();root.mkdir(parents=True,exist_ok=True)
 with lock(root):
  state_path=root/'session.json'
  s=read(state_path) if state_path.exists() else {'schema':'mechanism-generation-session-v1','api_calls':0,'journal':{},'messages':[],'question':None,'status':'ready'}
  if local_sources:s['offline_sources']=True
  _freeze_inputs(s,custom_rules)
  if language is not None and language not in ('zh','en'):raise ValueError('language must be zh or en')
  if language is not None:s['language']=language
  close_interrupted_calls(s,'interrupted_before_receipt')
  if not text and (saved:=_turn_result(s)):
   write(state_path,s);return {**saved,'reused':True}
  if origin=='rule_intake':s['rule_intake']=True
  if text or origin is not None:
   s['turn_origin']='rule_intake' if s.get('rule_intake') else 'drawing' if origin=='drawing' else 'research'
  # Metadata-only messages must not answer research questions or reset a resumable turn.
  research_keys=('status','error','report','question','pending_question','answered_questions',
                 'turn_started','last_user_text')
  previous_research={key:deepcopy(s[key]) for key in research_keys if key in s} if title_context is not None else {}
  if title_context is not None and s.get('turn_origin')!='drawing':
   s['title_context']=dict(title_context)
  elif text or origin is not None:s.pop('title_context',None)
  if text:
   s.pop('cleavage_draft',None)
   s.pop('pending_jobs',None)
   s['turn_started']=time.time()
   if s.get('question'):
    s['pending_question']=s['question'];s.setdefault('answered_questions',[]).append({'question':s['question'],'answer':text})
   else:s.pop('pending_question',None)
   s['question']=None;s['last_user_text']=text
   s['messages'].append({'role':'user','content':text,'created_at':time.time()})
  if not s['messages']:raise ValueError('Initial user request required')
  if not text and s.get('status') in ('paused','interrupted','needs_attention'):
   completed=[v for v in s.get('journal',{}).values() if v.get('status')=='complete' and not v.get('result',{}).get('error') and v.get('completed_at',0)>=s.get('turn_started',0)]
   last=max(completed,key=lambda v:v.get('completed_at',0)) if completed else {}
   if last.get('tool') in ('propose_drawing_edit',) and s.get('drawing_proposal') and not s['drawing_proposal'].get('pending'):
    s['status']='drawing_proposed';write(state_path,s);return {'status':s['status'],'proposal':s['drawing_proposal'],'reused':True}
  failed_batches=0
  s['status']='running';s.pop('error',None);s.pop('report',None)
  write(state_path,s)
  from .provider import model_client_kwargs
  client=None
  key=None
  if exchange is None:
   c,key=api_settings()
   if s.get('api_format') and s['api_format']!=c['api_format']:raise ValueError('Interface changed; use a new session instead of converting active tool history')
   client=OpenAI(api_key=key,base_url=c['base_url'],**model_client_kwargs())
   s['api_format']=c['api_format']
   def exchange(messages,tools):
    return invoke(client,{**c,'_defer_public_reply':True},messages,tools)
  else:
   s['api_format']='chat'
  def error_text(exc):
   return str(exc).replace(key,'[redacted]') if key else str(exc)
  write(state_path,s)
  token=stop_check.set(stop_requested)
  def needs_attention(zh,en):
   s.update(status='needs_attention',error=zh if s.get('language','zh')=='zh' else en)
   write(state_path,s)
   return {'status':s['status'],'error':s['error'],'api_calls':s['api_calls']}
  def paused():
   close_interrupted_calls(s)
   result=_turn_result(s) or {'status':'paused'}
   s['status']=result['status'];write(state_path,s)
   return result
  def drain(calls):
   writes=[]
   for call in calls:
    cid=call['id'];name=public=call['function']['name'];model_notes={}
    if stop_requested and stop_requested():raise ModelStopped('Stopped by user')
    try:
     arguments=json.loads(call['function']['arguments'])
     name,arguments,model_notes=_resolve_call(s,public,arguments)
     s['journal'][cid]={'status':'started','tool':name,'model_tool':public,'model_notes':model_notes,'arguments':arguments,'started_at':time.time()};write(state_path,s)
     emit('tool_start',tool=name,call_id=cid)
     if stop_requested and stop_requested():raise ModelStopped('Stopped by user')
     working=deepcopy(s)
     if working.get('status')=='not_achievable':
      result={'status':'deferred','reason':'exploration_ended','task_changed':False}
     elif working.get('question'):
      result={'status':'deferred','reason':'awaiting_user_clarification','task_changed':False}
     elif _confirmed_canvas_edit_needs_request(working,name,arguments):
      result={'status':'deferred','reason':'confirmed_canvas_edit_not_requested','task_changed':False}
     else:
      result=execute(root,working,name,arguments,cid,batch=writes)
      if isinstance(result,dict):
       from pagent_engine.material_pool import pool_on as _pool_after
       view=_pool_after(working).complete()
       if view['established'] and name not in ('draw','evidence') and result.get('status')!='deferred':
        result.setdefault('pool',view)
        result.setdefault('n',working.get('n') or 1)
        result.setdefault('pool_established',True)
     s.clear();s.update(working)
    except ModelStopped:raise
    except Exception as exc:
     result={'error':error_text(exc)}
     if getattr(exc,'problems',None):result['problems']=exc.problems
     from pagent_engine.material_pool import pool_on as _pool_on_err
     view=_pool_on_err(s).complete()
     if view['established'] and name!='draw':
      result.setdefault('pool',view)
      result.setdefault('n',s.get('n') or 1)
      result.setdefault('pool_established',True)
      if not result.get('problems'):
       result['problems']=[{'code':result.get('error_code') or 'tool_error','field':None,'actual':public,
                           'expected':'a listed tool','message':result['error']}]
    s['journal'][cid]={**s['journal'].get(cid,{}),'status':'complete','tool':name,'model_tool':public,'result':result,'completed_at':time.time()}
    # Commit the effect and receipt before notifying any observer or honoring stop.
    s['messages'].append({'role':'tool','tool_call_id':cid,'content':json.dumps(result,ensure_ascii=False,default=str),'created_at':time.time()})
    if name=='evidence':
     from .jobs import register
     register(s,cid)
    write(state_path,s);record(root,'research_tool',{'call_id':cid,'tool':name,'result':result})
    if result.get('error'):emit('tool_error',tool=name,call_id=cid,error=result['error'])
    else:emit('tool_end',tool=name,call_id=cid,result=activity_result(name,result),awaiting_user=bool(s.get('question')))
  try:
   for _ in range(max_calls):
    if stop_requested and stop_requested():return paused()
    if s.get('pending_jobs'):
     from .jobs import settle
     if not settle(s,lambda:write(state_path,s),stop_requested,emit):return paused()
    try:
     tools=tool_definitions(s)
     messages=provider_messages(s)
     s['api_calls']+=1;write(state_path,s)
     message,metadata=exchange(messages,tools)
     # The journal also owns IDs from stages no longer in the provider context.
     if any(call['id'] in s['journal'] for call in message.get('tool_calls',[])):
      raise RuntimeError('Duplicate tool call ID')
    except ModelStopped:return paused()
    except Exception as exc:
     s.update(status='needs_attention',error=error_text(exc));write(state_path,s);return {'status':s['status'],'error':s['error']}
    message['public_format']=2;message['created_at']=time.time()
    if metadata.get('turn'):message['activity_turn']=metadata['turn']
    s['messages'].append(message);record(root,'research_api',metadata)
    calls=message.get('tool_calls',[])
    if not calls:
     # Plain chat may end at any time. A started mechanism needs a confirmed current path.
     from pagent_engine.material_pool import pool_on
     research=s.get('turn_origin','research')=='research'
     confirmed=mechanism_confirmed(s)
     started=pool_on(s).established or any(
      entry.get('model_tool')=='define_structure' and entry.get('completed_at',0)>=s.get('turn_started',0)
      for entry in s['journal'].values())
     incomplete=research and started and not confirmed
     if incomplete:
      message['internal']=True
      s.pop('exploration_handed_back',None)
      verdict=pathway.last_check(s)
      if verdict.get('limited'):
       return needs_attention('局部结构或匹配数量超出核对上限，结构终点尚未核实。','Local structure or match count exceeded the verification limit. The endpoint remains unverified.')
      if verdict.get('reason_code')=='endpoint_context_unknown':
       return needs_attention('缺少链边界的邻接信息，无法核实结构终点。','Unknown neighbours at a chain boundary prevent verification.')
      return needs_attention('当前路径尚未确认，或没有满足声明的终点。','The path is unconfirmed or the declared endpoint is unmet.')
     s['report']=message['content']
     message['public_content']=s['report']
     emit('model_text',turn=metadata.get('turn',metadata.get('response_id')),text=s['report'])
     s['status']='reported'
     if research:s['exploration_handed_back']=True
     write(state_path,s)
     return _turn_result(s)
    write(state_path,s)
    drain(calls)
    if stop_requested and stop_requested():return paused()
    if terminal:=_turn_result(s):return terminal
    successful=[x for x in calls if outcome(s['journal'].get(x['id'],{}).get('result',{'error':'missing'}))=='returned']
    title_only=[s['journal'][x['id']]['result'] for x in successful
     if _journal_tool(s,x)==conversation_title.TOOL and s['journal'][x['id']]['result'].get('rename_only')]
    if title_only and all(_journal_tool(s,x)==conversation_title.TOOL for x in calls):
     reply=conversation_title.confirmation(title_only[-1]['title'],s.get('language','zh'))
     for key in research_keys:
      if key in previous_research:s[key]=previous_research[key]
      else:s.pop(key,None)
     s['status']='waiting_user' if s.get('question') else (
      previous_research.get('status') if previous_research.get('status') not in (None,'ready','running') else 'reported')
     s['messages'].append({'role':'assistant','content':reply,'public_format':2,'created_at':time.time()})
     write(state_path,s)
     return {'status':s['status'],'report':reply,'api_calls':s['api_calls'],'metadata_only':True}
    # Rejected/ambiguous chemistry is valid feedback, not a broken tool call.
    errors_only=all(outcome(s['journal'].get(x['id'],{}).get('result',{'error':'missing'}))=='error' for x in calls)
    failed_batches=failed_batches+1 if errors_only else 0
    if failed_batches>=3:
     s.update(status='needs_attention',error='工具连续调用失败，本轮已停止。' if s.get('language','zh')=='zh' else 'Repeated tool calls failed; this run stopped.');write(state_path,s);return {'status':s['status'],'error':s['error']}
   return needs_attention(f'本轮已达到 {max_calls} 次模型调用上限，进度已保存。',f'Turn reached the limit of {max_calls} model calls. Progress saved.')
  except ModelStopped:return paused()
  finally:
   stop_check.reset(token)
   if client is not None:client.close()
