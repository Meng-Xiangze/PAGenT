"""Natural-language polymer mechanism generation, with semantic task fields."""
import json,sys,time,re
from pathlib import Path
from copy import deepcopy
from .store import read,write,digest,record,lock
from .tool_feedback import feedback,molecule_facts,outcome,target_facts
from . import conversation_title

S={'type':'string'}
def strings():
 return {'type':'array','items':{'type':'string'}}
_NEUTRAL_LEWIS_CHARGE={'ozone','carbonyl_oxide','perepoxide','persulfoxide'}
def _charge_opens_ionic(mol):
 """A real ion opens ionic chemistry. A neutral 1,3-dipole or zwitterionic resonance form, such as ozone, does not.
 Chain-continuation placeholders are ignored; they are not ions."""
 from disk_backend.src.chemical_state import _connected_metadata
 for item in _connected_metadata(mol, omit_stubs=True):
  if item['net_charge']:return True
  if not item['has_formal_charges'] or item.get('isolated_CO_encoding'):continue
  if item.get('documented_charge_separation') in _NEUTRAL_LEWIS_CHARGE:continue
  return True
 return False
def _draft_opens_ionic(draft):
 """True when the recorded structure contains a real ion."""
 smiles=(draft or {}).get('written_smiles') or (draft or {}).get('mapped_smiles')
 if not smiles:return False
 from rdkit import Chem
 from disk_backend.src.chemical_state import ChemicalStateError
 mol=Chem.MolFromSmiles(smiles)
 if mol is None:return False
 try:
  return _charge_opens_ionic(mol)
 except ChemicalStateError:
  return False
def accepted_arguments(name, arguments):
 """Drop a clarification the model sometimes attaches to build_search_task. Ask with request_user_decision instead.
 Silently drop retired define_structure field ionic so an old call still validates."""
 if not isinstance(arguments, dict):
  return arguments
 if name=='build_search_task' and 'clarification' in arguments:
  arguments=dict(arguments)
  arguments.pop('clarification', None)
 if name=='define_structure' and 'ionic' in arguments:
  arguments=dict(arguments)
  arguments.pop('ionic', None)
 return arguments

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
 already accepts stays, because it is a chosen value (for example photons).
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
 """Arguments ready for schema validation: stray fields dropped, optional nulls omitted."""
 arguments=accepted_arguments(name, arguments)
 if isinstance(arguments, dict) and isinstance(parameters, dict):
  arguments=omit_optional_nulls(arguments, parameters)
 return arguments

def schema(name,description,properties,optional=()):
 required=[key for key in properties if key not in optional]
 return {'type':'function','function':{'name':name,'description':description,'parameters':{'type':'object','properties':properties,'required':required,'additionalProperties':False}}}

from .prompts import SYSTEM_EN as SYSTEM,system_prompt,instruction,localized_tools

def root_kernel():
 base=Path(__file__).resolve().parents[2]
 return base/('mechanism' if (base/'mechanism').exists() else 'mechanism_kernel')
def load_kernel():
 sys.path.insert(0,str(root_kernel()));import mechanism_api;return mechanism_api

def _explicit_targets(arguments):
 """Products from the targets list. None when the caller used the single-target fields."""
 raw=arguments.get('targets')
 if raw is None:return None
 if not isinstance(raw, list):raise ValueError('targets must be a list of products')
 if not raw:return None
 cleaned=[]
 for item in raw:
  if not isinstance(item, dict):raise ValueError('Each target needs a structure and formed or final')
  mode=item.get('mode')
  if mode not in ('formed','final'):raise ValueError('Each target mode is formed or final')
  smiles=item.get('smiles') or None
  smarts=item.get('smarts') or None
  if bool(smiles)==bool(smarts):raise ValueError('Each target needs smiles or smarts, not both')
  scope=item.get('scope') or arguments.get('target_scope') or 'molecule'
  if scope not in ('molecule','fragment','polymer_fragment'):raise ValueError('Target scope must be molecule, fragment or polymer_fragment')
  spec={'mode':mode,'scope':scope,**({'smiles':smiles} if smiles else {'smarts':smarts})}
  name=item.get('name')
  if isinstance(name, str) and name.strip():spec['name']=name.strip()
  formula=molecular_formula(smiles) if smiles else None
  if formula:spec['formula']=formula
  cleaned.append(spec)
 return cleaned

def molecular_formula(smiles):
 if not smiles:return None
 from rdkit import Chem
 from rdkit.Chem.rdMolDescriptors import CalcMolFormula
 mol=Chem.MolFromSmiles(smiles)
 if mol is None:return None
 for atom in mol.GetAtoms():atom.SetAtomMapNum(0)
 return CalcMolFormula(mol)

def target_element_problem(job, structure=None, *, facts=None):
 """Reject a target whose elements the feed cannot supply.

 A list of targets is checked one by one. Any one the feed cannot make is rejected.
 """
 if structure is None and job.get('targets'):
  collected=[]
  for spec in job['targets']:
   one={}
   failure=target_element_problem(job, spec, facts=one)
   if failure:
    if facts is not None:facts.update(one)
    return failure
   collected.append(one.get('target_structure'))
  if facts is not None:
   facts['target_structure']=collected[0] if len(collected)==1 else collected
   facts['element_inventory']={'status':'no_missing_element_detected','not_accounted_for':[]}
  return None
 from collections import Counter
 from rdkit import Chem
 target=structure if structure is not None else (job.get('target') or {})
 smiles=target if isinstance(target,str) else target.get('smiles')
 smarts=None if isinstance(target,str) else target.get('smarts')
 scope='molecule' if isinstance(target,str) else (target.get('scope') or 'molecule')
 text=smiles or smarts
 if not text:return None
 complete=bool(smiles) and scope=='molecule'
 parsed=Chem.MolFromSmiles(smiles) if smiles else None
 mol=parsed
 if complete and mol is not None:mol=Chem.AddHs(mol)
 elif mol is None and smarts:mol=Chem.MolFromSmarts(smarts);complete=False
 if mol is None:return None
 needed=Counter(atom.GetSymbol() for atom in mol.GetAtoms() if atom.GetAtomicNum()>0)
 if facts is not None:
  spec={'smiles':smiles,'smarts':smarts,'scope':scope}
  # Project the parsed representation, not the H-expanded counting copy.
  facts['target_structure']=target_facts(spec,parsed)
 possible,finite=set(),Counter()
 if (job.get('conditions') or {}).get('oxygen_reservoir'):possible.add('O')
 unknown_exterior=False
 def elements(nodes):
  return [node['attrs']['element'] for node in nodes
          if node.get('attrs',{}).get('element') not in (None,'*')]
 for ctx in job.get('contexts') or []:
  snapshot=ctx.get('snapshot') or {}
  finite.update(elements(snapshot.get('nodes') or []))
  ports=snapshot.get('open_ports') or []
  if not ports:continue
  provider=(ctx.get('provider') or {}).get('content') or {}
  if provider.get('kind')=='static':
   blocks={block['external_id']:block for block in provider['blocks']}
   if any(port['external_id'] not in blocks for port in ports):unknown_exterior=True
   # Use an upper bound, never require an exterior block to be reachable.
   possible.update(e for b in blocks.values() for e in elements(b['graph']['nodes']))
  elif provider.get('kind')=='repeating_chain':
   possible.update(e for t in provider['templates'] for e in elements(t['graph']['nodes']))
  else:unknown_exterior=True
 for item in job.get('reactants') or []:
  raw=item if isinstance(item,str) else item.get('smiles')
  copies=1 if not isinstance(item,dict) else int(item.get('count') or 1)
  part=Chem.MolFromSmiles(raw) if raw else None
  if part is None:continue
  for element,count in Counter(atom.GetSymbol() for atom in Chem.AddHs(part).GetAtoms() if atom.GetAtomicNum()>0).items():
   finite[element]+=count*copies
 missing=[element for element,count in sorted(needed.items()) if element not in possible and (finite[element]<count if complete else finite[element]<=0)]
 if facts is not None:
  facts['element_inventory']={'status':('unknown_outside_window' if unknown_exterior else 'insufficient') if missing else 'no_missing_element_detected',
                              'not_accounted_for':missing}
 if not missing or unknown_exterior:return None
 formula=molecular_formula(smiles) if smiles else text
 absent=[element for element in missing if finite[element]==0]
 short=[element for element in missing if finite[element]>0]
 reasons=[]
 if absent:reasons.append('no '+' or '.join(absent)+' source')
 if short:reasons.append('insufficient '+' or '.join(short)+' inventory')
 return f'target {formula} cannot be supplied: '+ '; '.join(reasons) + '; check the target structure'

def _atom_roles(atoms):
 """Plain roles from the mapped graph: element, hydrogens and neighbors."""
 lines=[]
 for atom in atoms or []:
  before=atom.get('before') or {}
  element=atom.get('element') or before.get('element') or '?'
  hydrogens=before.get('hydrogens') or 0
  if element=='C':formula={0:'C',1:'CH',2:'CH2',3:'CH3',4:'CH4'}.get(hydrogens,f'C with {hydrogens} H')
  else:formula=element+(str(hydrogens) if hydrogens else '')
  bits=[f"map {atom.get('map')} {formula}"]
  if before.get('charge'):bits.append(f"charge {before['charge']}")
  if before.get('radical'):bits.append(f"unpaired electrons {before['radical']}")
  heavy=[n for n in (before.get('neighbors') or []) if n.get('element')!='H']
  if heavy:bits.append('bonded to '+', '.join(f"{n.get('element')}{n.get('map')} order {n.get('order')}" for n in heavy))
  lines.append('; '.join(bits))
 return lines

def stopped_search_payload(s):
 """User stop returns the pathways already found, including an empty list."""
 payload={'status':'paused'}
 for entry in reversed(list(s.get('journal',{}).values())):
  result=entry.get('result') or {}
  if entry.get('tool') in ('search_paths','continue_search') and result.get('stop_reason')=='user_stopped':
   payload.update(path_count=result.get('path_count',0),stop_reason='user_stopped',candidates=result.get('candidates',[]),result_path=result.get('result_path'))
   break
 return payload

def state_summary(s):
 result={k:s.get(k) for k in ('last_user_text','intent','search_summary','review','question','api_calls','limits','task_digest','task_review_pending','structure_pending','drawing_pending','drawing_document','drawing_working_document','drawing_assistance_document','drawing_assistance_issues','drawing_proposal')}
 draft=s.get('material_draft')
 if draft:result['material_draft']={k:v for k,v in draft.items() if k not in ('preview_context','model_inputs','drawing_document')}
 result['action_records']=s.get('action_records',[])[-10:]
 result['available_tools']=[t['function']['name'] for t in tool_definitions(s)]
 return result

SEMANTIC=schema('interpret_request','Semantically interpret the latest user message and conversation into task fields. Do not use word matching; distinguish quotations/negations/insults from real intent. Inherit known fields from the same session. Missing required fields must produce clarification, not a compute action.',{'action':{'type':'string','enum':['model_material','generate','continue','clarify','out_of_scope','confirm_material','revise_material','discuss','start_search','explore']},'material':{'type':['string','null']},'target':{'type':['string','null']},'conditions':{'type':['string','null']},'path_count':{'type':'integer','minimum':1,'maximum':100},'search_mode':{'type':'string','enum':['fixed_depth','min_paths']},'requested_depth':{'type':['integer','null']},'timeout_enabled':{'type':'boolean'},'timeout_seconds':{'type':['integer','null']},'search_change_consent':{'type':'string','enum':['approved','rejected','none','unclear']},'search_consent_quote':{'type':['string','null']},'clarification':{'type':['string','null']}})

LEGACY_DRAW_USE=schema('use_drawn_structure','Historical drawing acceptance parameters.',{'reference':S,'authorization_quote':S,'continue_research':{'type':'boolean'}})


def confirmed_research_canvas(s):
 """A saved and confirmed hand drawing, separate from a later unsaved sketch."""
 draft=s.get('material_draft') or {}
 if (s.get('turn_origin')!='drawing' and draft.get('source')=='hand_drawing'
     and draft.get('confirmed') and not s.get('drawing_pending') and not s.get('structure_pending')):
  return s.get('drawing_document')
 return None


def _confirmed_canvas_edit_needs_request(s, name, args):
 return (name in ('propose_drawing_edit','resolve_drawn_structure')
         and confirmed_research_canvas(s) is not None and args.get('edit_requested') is not True)


def tool_definitions(s):
 """The tools the model sees."""
 from .facade import model_tool_definitions
 return model_tool_definitions(s, internal_tool_definitions(s))


def internal_tool_definitions(s):
 """Every internal operation; model tools translate to exactly one of these."""
 number={'type':'integer'}
 tools=[
 schema('inspect_current_mixture','Read the current mapped mixture. species is the current state as connected instances. Each state row is one connected instance, not an engine token and not a name or a formula. Identity is atom_maps: the real atoms of that component. Two instances with the same mapped graph are two rows when their atom_maps differ. mapped_smiles is that component only. A * drawn there is a continuation mark, not an atom, and it has no atom map. open_ports, when present, are those marks: written_star_map is the number written on that *, anchor_map is the real atom it is attached to, bond_order is the bond of that mark. kind is polymer_region when the instance has open continuation, oxygen for an O2 species (oxygen_term is its recorded term), otherwise complete_species. token_kind and unmapped smiles are kept only as extra fields; do not use them as identity.  Add atom_maps and/or family to enumerate only the legal events at those mapped atoms before proposing a step. The result neither searches a path nor changes the mixture. resonance_form, an index or SMILES, only chooses which drawing of the same state to show; omit it and the engine drawing is used. It is not a step. If enumeration reaches the shared time budget, the event list is partial and includes truncation_note.',{'species_offset':{'type':'integer','minimum':0},'atom_maps':{'type':'array','items':{'type':'integer','minimum':1},'minItems':1,'maxItems':8,'uniqueItems':True,'description':'Real mapped site numbers; all requested maps must participate.'},'family':{'type':'string','minLength':1,'maxLength':100,'description':'Exact reaction family name or engine rule ID.'},'candidate_limit':{'type':'integer','minimum':1,'maximum':6},'resonance_form':{'type':['integer','string','null'],'description':'Optional drawing of the current state: a 0-based index or a SMILES of one resonance form. Null keeps the engine drawing. Not a reaction step.'}},optional=('resonance_form',)),
 schema('inspect_tool_receipt','Read actual recorded tool calls from this session when debugging a wrong operation. No execution or search. Use the exact call ID or null for recent calls; tool may narrow by name. Explain your interpretation separately from the recorded evidence.',{'call_id':{'type':['string','null']},'tool':{'type':['string','null']}}),
 schema('define_material','Define a periodic linear polymer repeat. Every feature in repeat_smiles is copied into each repeat, including radicals, charges and defects. For a specified one-off site or local starting intermediate, use define_explicit_context instead. Each * is an infinite-chain continuation. A repeat has one or two degree-one * ports. Atoms without * are real atoms. Backbone bond cleavage (chain scission) on a repeat-defined polymer materializes the needed window and keeps each * port open.',{'name':S,'repeat_smiles':{'type':['string','null']},'topology':{'type':'string','enum':['linear','cyclic','branched','network','unclear']},'description':S,'expected_backbone_elements':{'type':['array','null'],'items':S,'description':'Optional independent backbone sequence, one element for every backbone atom between the two ports. Use null when the repeat has one port or the sequence is not independently specified.'},'assumptions':strings(),'clarification':{'type':['string','null']}}),
 schema('define_explicit_context','Model a finite connected structure with a selected active region, including a single local radical, defect or intermediate on a polymer. Represent the feature only where it occurs. Supply mapped_smiles for the entire structure and active_atom_maps for the local region. Use the returned material_reference in build_search_task. Use this only for a genuinely specific finite structure. A repeat has one or two * ports. Atoms without * are real atoms. Backbone bond cleavage on a repeat-defined polymer uses define_material, which keeps each * port open.',{'name':S,'mapped_smiles':S,'active_atom_maps':{'type':'array','items':{'type':'integer','minimum':1},'minItems':1},'assumptions':strings()}),
 __import__('polymer_mechanism_agent.drawing',fromlist=['drawing_tool_schema']).drawing_tool_schema(),
 schema('resolve_drawn_structure','Resolve only user-specified connectivity of the saved hand drawing. Atomic graph cannot be changed. Missing connectivity must produce a question instead.',{'mode':{'type':'string','enum':['finite','periodic','unspecified']},'connections':{'type':'array','items':{'type':'object','properties':{'a':S,'b':S,'offset':{'type':'array','items':{'type':'integer'},'minItems':3,'maxItems':3,'description':'One pair defines both directions. For a linear repeat list a,b,[1,0,0] ONCE; do not also list b,a,[-1,0,0].'}},'required':['a','b','offset'],'additionalProperties':False}},'clarification':{'type':['string','null']}}),
 schema('use_drawn_structure','Save the visible drawing when requested. Choose after_save=finish for saving alone, prepare for a request to prepare a task without searching, or proceed when the user also asks to continue research. After prepare, build the requested task using CURRENT; after proceed, carry out the requested research.',{'reference':S,'after_save':{'type':'string','enum':['finish','prepare','proceed']}}),
 schema('confirm_material','Confirm a non-drawn repeat material draft after explicit user acceptance. Use use_drawn_structure for the currently visible drawing or proposal.',{'structure_sha256':S}),
 schema('confirm_task','Accept the prepared task after explicit user instruction to start it.',{'task_digest':S}),
 schema('build_search_task','Build a task from a defined repeat, the current drawing, or explicit molecular reactants. For a molecular mixture set material to null and put every starting species in reactants. A polymer material must already be defined with define_material or define_explicit_context. Use target_smiles for one complete molecule and target_smarts for one substructure. To ask for several products, pass targets and choose formed or final for each. A path counts only when every product is satisfied. Follow what the user stated. Record an unstated reading in assumptions and continue. Ordinary heat stays on. Set gas_phase_pyrolysis for thermal or thermo-oxidative aging, or when the requested product cannot otherwise be reached. Do not add an unstated energy source or reagent. Do not send a clarification field. To work on one spot instead of the whole mixture, pass focus with the atom-map numbers of that spot. List families only when that spot should try just those reaction types.',{'mode':{'type':'string','enum':['paths','network']},'material':{'type':['string','null']},'target_smiles':{'type':['string','null']},'target_smarts':{'type':['string','null']},'target_scope':{'type':'string','enum':['molecule','fragment','polymer_fragment']},'path_count':number,'thermal':{'type':'boolean'},'photons':{'type':['integer','null'],'minimum':0,'description':'null for open illumination (no wavelength means terrestrial sunlight), 0 for dark or thermo-oxidative conditions, or a stated finite cap. Do not add photons the user did not state.'},'depth':{'type':['integer','null']},'stop_mode':{'type':'string','enum':['fixed_depth','min_paths']},'timeout_enabled':{'type':'boolean'},'timeout_seconds':{'type':['integer','null']},'via':strings(),'ordered':strings(),'constraint_scope':{'type':'string','enum':['appearance','target_dependency']},'assumptions':strings()}),
 schema('verify_step','Check one proposed step against the engine rules for the current mixture. The receipt leads with state, then checked_atom_instances. Each state row is one connected instance, not an engine token and not a name or a formula. Identity is atom_maps: the real atoms of that component. Two instances with the same mapped graph are two rows when their atom_maps differ. mapped_smiles is that component only. A * drawn there is a continuation mark, not an atom, and it has no atom map. open_ports, when present, are those marks: written_star_map is the number written on that *, anchor_map is the real atom it is attached to, bond_order is the bond of that mark. kind is polymer_region when the instance has open continuation, oxygen for an O2 species (oxygen_term is its recorded term), otherwise complete_species. token_kind and unmapped smiles are kept only as extra fields; do not use them as identity. checked_atom_instances lists every map in the proposed bond_changes, or in the returned event when the proposal named no maps. Each entry is the instance that contained that map in the mixture the step was checked against. If the map is not in that mixture, not_in_current_state is true. If the map is on several instances, in_several_instances lists them. Every bond_changes list in the receipt (event, nearby_legal_events, matching_legal_events) carries the same atom_instances on each edit. On accepted, state is the mixture after the step. On rejected, ambiguous or deferred, state is the unchanged mixture the step was checked against. These labels do not change whether the step is accepted. On success, use that new state to propose the next step. On failure, say why and list nearby legal events. Pass atom_maps to enumerate only the events at those mapped atoms when the step is named by product or family without bond_changes. Bond edits already focus enumeration on the edited atoms. A mid-chain bond edit is rejected with continuation_required until the real continuation is materialized. continuation_options lists each event_id and the atom maps it materializes. The chemical edit is not verified until it is checked on that window. Only accepted steps can enter a reported path.',{'rule_id':{'type':'string','minLength':1,'maxLength':120,'description':'Exact rule_id of one rule in the rule library.'},'atom_roles':{'type':'object','minProperties':1,'additionalProperties':{'anyOf':[{'type':'integer','minimum':1},{'type':'string','pattern':'^H@[0-9]+$'}]},'description':'Each role name of that rule mapped to one current pool atom number, or "H@n" for one hydrogen on atom n.'}}),
 schema('search_gap','Resolve one unknown local gap from the full verified mixture, 1–2 steps to an explicit nearby intermediate; specify target_smiles. If you can specify the next bond changes, use verify_step instead. Do not aim at a distant final product.',{'target_smiles':{'type':['string','null']},'depth':{'type':['integer','null'],'minimum':1},'budget':{'type':['integer','null'],'minimum':1}}),
 schema('search_paths','Search from this conversation within the prepared depth and budgets. Verify a candidate first. An unset depth uses the default depth and does not change budgets. A local gap stays on search_gap. If enumeration reaches the shared time budget, the result is partial and includes truncation_note.',{'task_digest':{'type':['string','null']}}),
 schema('continue_search','When the user explicitly asks to continue or widen this search, resume its checkpoint or branch from the current verified steps. Do not rebuild the task just to change search breadth. Set resume_requested only for an actual request to resume or widen, never from a negation or quotation.',{'depth':{'type':['integer','null'],'minimum':1},'path_count':{'type':['integer','null'],'minimum':1,'maximum':100},'approval_quote':{'type':['string','null'],'description':'Optional provenance only.'},'resume_requested':{'type':'boolean'},'task_digest':{'type':['string','null'],'description':'For a requested continuation, use the current task digest from its receipt.'}}),
 schema('inspect_structure','Read graph facts without editing or ending the turn. Select research for a model-defined input with atom-map numbers (for example a2); select drawing for canvas atoms, ports or edits. Responses identify the source, including unavailable sources.',{'focus':{'type':'string','enum':['summary','atoms','changes','continuation']},'atom_ids':strings(),'source':{'type':'string','enum':['research','drawing']}}),
 schema('inspect_paths','Read saved paths, oxygen fates, and the local atom environments before and after a chemical event. Return the facts without ending the turn. If replay reaches the shared time budget, verification is partial and includes truncation_note.',{}),
 schema('review_paths','After submit_mechanism or search_paths has recorded a replayed pathway, save the reader-facing mechanism report in the original rank order and explain each elementary reaction in figure order. This does not verify or deliver the pathway.',{'selected_ranks':{'type':'array','items':number},'excluded':strings(),'report':S}),
 schema('request_user_decision','Ask and wait only when the human question is contradictory or cannot be carried out and the human must say more. Do not use this tool to require a product or a target. An unstated condition is understood as ordinary chemistry. After you ask, hand the dialog back and wait. Do not start another round yourself. The question is shown directly and must be a real question.',{'question':S,'options':strings(),'reason':S,'proposed_changes':{'type':'object','additionalProperties':True}}),
 schema('report_infeasible','When you judge the goal unreasonable, or the mechanism question cannot continue as stated, tell the human why and stop this exploration. reason is that explanation. Then hand the dialog back and wait. Do not start another round yourself. A step that failed verification is not task complete and is not by itself a reason to stop.',{'reason':{'type':'string','minLength':1,'maxLength':4000}})]
 explicit=next(t['function'] for t in tools if t['function']['name']=='define_explicit_context')
 explicit['parameters']['properties']['cutoffs']={'type':'array','description':'Optional explicitly known finite model cutoffs. Each pair names a mapped backbone atom and its bonded terminal heavy-atom cap. Use [] when unknown; never infer a cutoff from a chain end. Preserves finite-chain identity and drawing marks; does not change reactions.','items':{'type':'object','properties':{'atom_map':{'type':'integer','minimum':1},'cap_map':{'type':'integer','minimum':1}},'required':['atom_map','cap_map'],'additionalProperties':False}}
 inspect=next(t['function'] for t in tools if t['function']['name']=='inspect_paths')
 inspect['parameters']['properties'].update({
  'view':{'type':'string','enum':['summary','bond_changes','oxygen_fate','local_structure'],'description':'summary: saved results with labeled reaction centers. bond_changes: display bond equations. oxygen_fate: trace supplied O2. local_structure: inspect the atoms and neighbors before and after an event, or find events by changed atoms or reaction family.'},
  'event_id':{'type':['string','integer'],'description':'Recorded chemical event number or ID. For local_structure a unique ID prefix or "last" (last inspected event in this result) also works.'},
  'path_rank':{'type':'integer','minimum':1,'description':'For local_structure: candidate path number, paired with step_number.'},
  'step_number':{'type':'integer','minimum':1,'description':'Chemical step within the selected path, starting at 1; excludes representation changes.'},
  'atom_maps':{'type':'array','uniqueItems':True,'items':{'type':'integer','minimum':1},'description':'Within a selected event: atoms whose neighbors to inspect. Without an event: match events that changed all these atoms.'},
  'rule_id':{'type':'string','description':'Optional reaction family or rule identifier to filter events.'},
 })
 inspect['parameters']['properties']['previous_hit']={'type':'boolean','description':'Read the latest recorded search with verified candidate paths in this conversation, including an earlier search before a change of target. This does not rerun it. Summarize its candidates directly.'}
 build=next(t['function'] for t in tools if t['function']['name']=='build_search_task')
 build['parameters']['properties']['target_smarts']['description']='Substructure in an explicit-H graph. D counts every drawn neighbor including H; use d for heavy-atom degree only when the question specifies it. Avoid adding unrelated degree constraints to functional groups.'
 build['parameters']['properties']['targets']={'type':['array','null'],'description':'Several products. Each one has smiles or smarts, an optional name, and mode. formed means it only has to appear at some step and may be used up later. final means it must still be in the mixture at the end. A path is found only when every product is satisfied. Leave null to use target_smiles or target_smarts for one product.','items':{'type':'object','additionalProperties':False,'required':['mode'],'properties':{'smiles':{'type':['string','null']},'smarts':{'type':['string','null']},'name':{'type':['string','null']},'scope':{'type':'string','enum':['molecule','fragment','polymer_fragment']},'mode':{'type':'string','enum':['formed','final']}}}}
 zh=s.get('language','zh')=='zh'
 build['parameters']['properties']['thermal']['default']=True
 build['parameters']['properties']['thermal']['description']=('基态通道。热或热氧为 true，不需要具体温度；排除加热的酸碱过程为 false。' if zh else 'Ordinary heat is always present. Leave true. Do not turn it off only because the user mentioned light. Judge which thermal step is plausible.')
 build['parameters']['properties']['gas_phase_pyrolysis']={'type':'boolean','description':('gas_phase_pyrolysis：π 键上的 X–Y 四中心加成或消除、均裂等高温通道。热或热氧可为 true。光氧仅当指定产物否则到不了时为 true，并在 assumptions 写明。排除加热的酸碱过程为 false。' if zh else 'gas_phase_pyrolysis: high-temperature channels such as four-centre X–Y addition or elimination and homolysis. True for thermal or thermo-oxidative aging. For photo-oxidation, true only when the requested product is otherwise unreachable, and say so in assumptions. False when heat is excluded.')}
 build['parameters']['properties']['via']['description']=('路径必须经过的物种 SMILES 或 SMARTS，不是规则名或反应类型。' if zh else 'Species SMILES or SMARTS the path must pass through. Not a rule or family name.')
 build['parameters']['properties']['ordered']['description']=('同样是物种 SMILES 或 SMARTS，但必须按此顺序。不是规则名或反应类型。' if zh else 'Species SMILES or SMARTS in this order. Not a rule or family name.')
 build['parameters']['properties']['assumptions']['description']=('可见的假定条件。每条一句，包括你设置的 gas_phase_pyrolysis 以及为到达产物而调用的非默认通道。' if zh else 'Visible assumed conditions, one sentence each, including gas_phase_pyrolysis and any less-default channel used only to reach the product.')
 build['parameters']['properties']['photons']['description']=('未给波长的光照用 null，按地表太阳光谱、按需吸光；无光或热氧用 0；用户给出有限剂量时填该整数。不要给没要求光照的问题加光子。' if zh else 'null for open illumination (no wavelength means roughly the terrestrial solar range), 0 for dark or thermo-oxidative conditions, or an explicitly specified finite cap. Do not add photons the user did not ask for.')
 build['parameters']['properties']['enable_ionic']={'type':'boolean','description':('根据实际提供的酸、碱或其他试剂启用离子反应；中性酸碱也可经质子转移形成离子。明确带电的物料会自动启用。' if s.get('language','zh')=='zh' else 'Enable ionic reactions when justified by the supplied acid, base or other reagents. Neutral acids and bases can form ions by proton transfer. Explicitly charged material enables this automatically.')}
 build['parameters']['properties']['stop_mode']['description']=('“最多 K 步，找到 N 条就停”使用 min_paths，并填 depth=K、path_count=N。仅明确要求遍历到指定深度时使用 fixed_depth。' if s.get('language','zh')=='zh' else 'For N paths within K steps, use min_paths, depth=K and path_count=N. Use fixed_depth for a request to explore to a depth even after finding hits.')
 build['parameters']['properties']['max_expanded_states']={'type':['integer','null'],'minimum':1,'description':'Maximum states to expand, when explicitly requested by the user. Leave null for the existing default.'}
 build['parameters']['properties']['search_strategy']={'type':'string','enum':['adaptive','goal_directed'],'description':('仅在用户明确选择目标导向搜索时使用goal_directed；其他情况使用adaptive。' if s.get('language','zh')=='zh' else 'Use goal_directed only when the user explicitly requests goal-directed search; otherwise use adaptive.')}
 build['parameters']['properties']['min_photons']={'type':'integer','minimum':0,'description':'Minimum photon absorptions in a pathway. A light-driven question requires at least one, even with open illumination.'}
 selector={'type':'object','properties':{'smiles':S,'smarts':S,'scope':{'type':'string','enum':['molecule','fragment','polymer_fragment']},'count':{'type':'integer','minimum':1}},'additionalProperties':False}
 build['parameters']['properties']['endpoint']={'type':'object','properties':{'level':{'type':'string','enum':['local','products','cycle']},'product_states':{'type':'array','items':selector},'forbidden_product_states':{'type':'array','items':selector},'catalysts':{'type':'array','items':selector}},'additionalProperties':False,'description':'Optional final product-state or catalyst-cycle requirements. Selectors describe final structures, not mandatory intermediates.'}
 build['parameters']['properties']['reactants']={'type':'array','description':('用户说明的额外反应物，包括反应性溶剂。热氧的普通氧气用三重态或 oxygen_reservoir，不要把 ¹O₂、HO·、O₂·⁻ 当作外部反应物加入。' if s.get('language','zh')=='zh' else 'Additional reactants the user stated, including reactive solvents. Thermo-oxidative oxygen is triplet O2 or oxygen_reservoir. Do not add ¹O₂, HO·, or O₂·⁻ as external reactants.'),'items':{'type':'object','properties':{'smiles':S,'count':{'type':'integer','minimum':1},'role':{'type':'string','enum':['reactant','oxidant','solvent','reactive_solvent','explicit_reagent','catalyst']},'oxygen_term':{'type':['string','null'],'enum':['X3Sigma_g-','a1Delta_g','b1Sigma_g+','unknown',None]}},'required':['smiles','count','role'],'additionalProperties':False}}
 build['parameters']['properties']['oxygen_reservoir']={'type':['string','null'],'enum':['X3Sigma_g-','a1Delta_g',None],'description':'Open oxygen supply for aging in air/O₂ or photo-oxidation without a finite dose. Use X3Sigma_g- for ambient oxygen, a1Delta_g for a stated singlet supply; leave null for explicitly finite inventory or anoxic conditions. Do not invent a finite O₂ count for an open supply.'}
 build['parameters']['properties']['target_name']={'type':['string','null'],'description':('用户问题里写下的目标名称。没有名称时填null，不要查表或另起名字。' if s.get('language','zh')=='zh' else 'The target name as written by the user. Null when they did not name it. Do not look up or invent a name.')}
 build['parameters']['properties']['research_scope']={'type':'string','enum':['aging_mechanism','other'],'description':'Use aging_mechanism for any aging-mechanism request, even without a target, including photoaging, photo-oxidation and thermo-oxidative aging. Use other only for a genuinely different research goal.'}
 build['parameters']['properties']['user_target_affirmed']={'type':'boolean','description':'True only when the user specifies or affirms the target product or products. A starting structure, example, excluded product or unaccepted suggestion is not a target.'}
 build['parameters']['properties']['focus']={'type':['array','null'],'description':('可选。把搜索指到你要反应的位点。每项填该位点的原子编号；只有想限定反应类型时才填 families。不填就照常搜索整个体系。这只少试别处的真实规则，不会多造反应。' if zh else 'Optional. Point the search at the spots you want to react. Each entry is the atom-map numbers of one spot. Add families only to allow just those reaction types there. Leave this out to search the whole mixture. This only skips other spots. It does not invent steps.'),'items':{'type':'object','additionalProperties':False,'required':['atom_maps'],'properties':{'atom_maps':{'type':'array','minItems':1,'uniqueItems':True,'items':{'type':'integer','minimum':1},'description':'Atom-map numbers of the spot.'},'families':{'type':'array','minItems':1,'uniqueItems':True,'items':{'type':'string','minLength':1,'maxLength':120},'description':'Reaction family names or rule ids allowed at this spot. Omit to allow every family there.'}}}}
 build['parameters']['properties']['target_quote']={'type':['string','null'],'description':'Optional provenance only.'}
 build['parameters']['properties']['lock_conditions']={'type':'boolean','description':'Accepted and ignored. It does not add or remove conditions. Conditions follow what the user stated.'}
 build['parameters']['properties']['use_added_rules']={'type':'boolean','description':'Set false to run this search on the built-in rules only. Omit it to include the added rules that were enabled when this task was created. Use this when the user wants the same case with and without an added rule.'}
 build['parameters']['properties']['added_rule_ids']={'type':['array','null'],'items':{'type':'string'},'description':'Optional subset of the added rule ids snapshotted for this task. Null uses every added rule enabled when the task was created. Ignored when use_added_rules is false. Rules toggled after the task started are not included.'}
 build['parameters']['required']=['material','target_smiles','photons','reactants','research_scope']
 step_properties=next(t['function'] for t in tools if t['function']['name']=='verify_step')['parameters']['properties']
 step_properties['route_hypothesis']={'type':['string','null'],'description':('第一次核对时用一句话写出通往目标的候选路线；同时提供具体第一步。' if s.get('language','zh')=='zh' else 'On the first check, state a brief candidate route toward the target and give the concrete first step.')}
 step_properties['step_summary']={'type':['string','null'],'description':('用当前系统语言写一句人能看懂的反应摘要：具体部位及发生的变化或产生的物种，不列原子序号；这是拟议步骤，工具判断通过与否。' if s.get('language','zh')=='zh' else 'In the system-selected language, write one plain sentence naming the site and what changes or forms, not atom-map indices. This is a proposal; the tool decides whether it passes.')}
 step_properties['event_id']={'type':['string','null'],'description':'Optional exact identifier emitted in matching_legal_events for an ambiguous step. Prefer mapped bond changes when they uniquely specify a step. Do not invent an ID.'}
 step_properties['auto_materialize']={'type':'boolean','description':'When true, expand only toward the missing required atoms and their first shell, at most 4 continuation steps, then check the step once. Stop when those atoms are covered. If the cap is hit the result is window_insufficient, and that is not a missing rule.'}
 step_tool=next(t['function'] for t in tools if t['function']['name']=='verify_step')
 step_parameters=step_tool['parameters']
 step_parameters['required']=['rule_id','atom_roles']
 step_parameters.pop('allOf', None)
 for key in ('bond_changes','products','event_id','atom_maps','family','photons','consumes_oxygen','resonance_form','state_id','auto_materialize','route_hypothesis','step_summary'):
  step_parameters['properties'].pop(key, None)
 from .facade import decide_rearrangement_schema as _decide_schema
 _decide=_decide_schema()['function']['parameters']['properties']
 step_parameters['properties']['electron_rearrangement']=_decide['electron_rearrangement']
 step_parameters['properties']['rearrangement_decision']=_decide['decision']
 step_parameters['properties']['reason']=_decide['reason']
 step_parameters['properties']['justification']=_decide['justification']
 next(t['function'] for t in tools if t['function']['name']=='search_gap')['parameters']['required']=[]
 search_parameters=next(t['function'] for t in tools if t['function']['name']=='search_paths')['parameters']
 search_parameters['required']=[]
 step_fields={key:value for key,value in step_properties.items() if key in
              ('bond_changes','products','event_id','family','photons','consumes_oxygen')}
 tools.append(schema('submit_mechanism',
  'Deliver the pathway you reasoned out: ordered mapped elementary steps from the current initial mixture. The engine checks each step and the endpoint and does not search. A passing receipt records the path; review_paths then saves the reader-facing report and does not itself deliver or verify it. If rejected, correct the step from the receipt or report the route as unverified. Required for a mechanism, pathway, elementary step, or product-formation answer, including one textbook step, unless the user explicitly said to answer without tools or without the engine. An illustration cannot replace this call.',
  {'task_digest':{'type':'string','pattern':'^[a-f0-9]{64}$'},
   'steps':{'type':'array','minItems':1,'items':{'type':'object','properties':step_fields,
    'additionalProperties':False,'anyOf':[{'required':[key],'properties':{key:{'type':kind}}}
     for key,kind in (('bond_changes','array'),('products','array'),('event_id','string'))]}}}))
 from .web_sources import configured
 if configured():
  tools.extend([
   schema('web_search','Search the public web for a public chemical name, synonym, article title, DOI or similar minimal terms. Results are leads, not source evidence. Do not submit private material or the full user conversation.',{'query':{'type':'string','maxLength':240}}),
   schema('read_source','Read the public source text at a URL. Supply a short focus such as an intermediate label or figure number, or null. Readable text is not verification of a structure figure.',{'url':{'type':'string','maxLength':2000},'focus':{'type':['string','null'],'maxLength':240}})
  ])
 for tool in tools:
  f=tool['function']
  if f['name'] in ('propose_drawing_edit','resolve_drawn_structure'):
   f['parameters']['properties']['edit_requested']={'type':'boolean',
    'description':('主对话已有确认画布时，只有用户本轮明确要求改图或改续链才填 true。' if s.get('language','zh')=='zh' else 'With a confirmed canvas in main chat, set true only when the user asks to edit it or its continuations in this turn.')}
   f['parameters']['properties']['edit_request_quote']={'type':['string','null'],'description':'Optional provenance only.'}
 next(t['function'] for t in tools if t['function']['name']=='continue_search')['parameters']['required']=[]
 next(t['function'] for t in tools if t['function']['name']=='inspect_current_mixture')['parameters']['required']=[]
 selector_digest={'type':'string','pattern':'^[a-f0-9]{64}$'}
 branch_tool=schema('select_intermediate',
  ('从已核验的完整中间状态接着做，不重新建任务，也不自动搜索。给回执中的 prefix_digest；也可给已保存路径的 path_digest 和 1 起算的化学 step_number，选择该步结束后的状态。随后对选中状态用 verify_step；不要传 start。'
   if s.get('language','zh')=='zh' else
   'Select a complete, verified intermediate mixture without rebuilding or automatically searching. Give a recorded prefix_digest, or a saved path_digest plus a 1-based chemical step_number to start after that step. Then use verify_step without state_id=start.'),
  {'prefix_digest':selector_digest,'path_digest':selector_digest,'step_number':{'type':'integer','minimum':1}})
 branch_tool['function']['parameters'].update(required=[],oneOf=[
  {'required':['prefix_digest'],'not':{'anyOf':[{'required':['path_digest']},{'required':['step_number']}]}},
  {'required':['path_digest','step_number'],'not':{'required':['prefix_digest']}}])
 tools.append(branch_tool)
 load_kernel()
 from .web_sources import configured as _web_configured
 web_note=(' This session has a web search tool. You may use it to find a citation. A snippet is only a lead; put a DOI or a full reference in citations.'
            if _web_configured() else
            ' This session has no web search tool. Name the citation yourself. The checker only requires the citation field; it does not look up the paper.')
 from disk_backend.src.rule_intake import standard_prompt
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
 from .facade import define_structure_schema
 tools.append(define_structure_schema())
 return localized_tools(tools,s.get('language','zh'))


def _journal_tool(s,call):
 """The internal operation a model call ran, from the journal."""
 return (s.get('journal',{}).get(call['id']) or {}).get('tool') or call['function']['name']


def _resolve_call(s,public,arguments,historical):
 """Model tool -> (internal operation, its arguments, receipt notes). Raises with every problem found."""
 from jsonschema import validate
 from .facade import PUBLIC,translate,ToolProblems,schema_problems
 model={t['function']['name']:t['function'] for t in tool_definitions(s)}
 if public in model and public in PUBLIC:
  arguments=prepare_tool_arguments(public,arguments,model[public]['parameters'])
  problems=schema_problems(arguments,model[public]['parameters'])
  if problems:raise ToolProblems(problems)
  return translate(s,public,arguments)
 if historical:return public,arguments,{}
 raise ValueError('Unknown tool: '+public+'. Available tools: '+', '.join(model))


def activity_result(name,result):
 """Small public result facets, excluding arguments, paths and API context."""
 out={k:result[k] for k in ('status','path_count','stop_reason','requires_confirmation','validated','confirmed','review_saved') if k in result}
 if name in ('verify_step','search_gap'):out['status']=result.get('status')
 if name in ('inspect_paths','submit_mechanism'):out['verification_status']=result.get('verification',{}).get('status')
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
 return {'confirmed':True,'structure_sha256':expected,'next_action':instruction('material_confirmed','en')}

def confirm_task(s,expected,*,source):
 if not s.get('job_path'):raise ValueError('No prepared task')
 actual=digest(read(s['job_path']))
 if expected!=actual:raise ValueError('Task changed; review the current settings')
 s['task_review_pending']=False;s['confirmed_task_digest']=actual
 s.setdefault('action_records',[]).append({'action':'confirm_task','task_digest':actual,'source':source,'time':time.time()})
 return {'confirmed':True,'task_digest':actual}

def verified_paths(root,s,api,data):
 """Replay once per saved result; reuse only a passed verification for that digest."""
 key=digest(data);cached=s.get('inspection') or {}
 if cached.get('result_sha256')==key and cached.get('verification',{}).get('status')=='passed':
  verification=cached['verification'];s['inspection']={**cached,'verified_at':time.time()}
 else:
  verification=api.verify_result(data)
  s['inspection']={'result_sha256':key,'verification':verification,'verified_at':time.time()}
  write(root/'verification.json',{**verification,'result_sha256':key})
  if verification.get('status') not in ('passed','truncated'):raise ValueError('The saved search result failed replay; inspect its verification record')
 if not (root/'verification.json').exists():write(root/'verification.json',{**verification,'result_sha256':key})
 return verification


def _inherit_previous_target(s, arguments):
 """A rebuilt task that omits its target keeps the previous task's target."""
 if arguments.get('target_smiles') or arguments.get('target_smarts') or (isinstance(arguments.get('targets'), list) and arguments.get('targets')):
  return arguments
 if not s.get('job_path'):return arguments
 try:job=read(s['job_path'])
 except (ValueError,OSError):return arguments
 if job.get('targets'):return {**arguments,'targets':job['targets']}
 target=job.get('target') or {}
 if not isinstance(target, dict):return arguments
 extra={}
 if target.get('smiles'):extra['target_smiles']=target['smiles']
 elif target.get('smarts'):extra['target_smarts']=target['smarts']
 else:return arguments
 if target.get('scope'):extra['target_scope']=target['scope']
 if target.get('name') and not arguments.get('target_name'):extra['target_name']=target['name']
 return {**arguments, **extra}


def _route_fallback(s,name,a):
 """A rejected or representation-only step does not start a search. Chat search keeps the prepared depth and budgets."""
 if name not in ('search_paths','search_gap','continue_search'):return None
 if not s.get('job_path') and name=='continue_search':return None
 def defer(reason,en):
  return {'status':'deferred','reason':reason,'next_action':en,'task_changed':False}
 if name=='continue_search':
  if a.get('resume_requested') is not True and not s.get('approved_search_change'):
   return defer('resume_not_requested',
    'Resume only if the user actually requests it; use resume_requested for that request.')
  return None
 if name=='search_paths':
  if s.get('result_path') and s.get('search_directory') and not s.get('search_force_resume'):
   from polymer_pathway_ui.common import load_result, stored_result_path
   stored=stored_result_path(Path(s['search_directory']))
   if stored.is_file() and Path(s['result_path'])==stored and load_result(stored).get('stop_reason')!='user_stopped':
    return None
 route=s.get('route_check') or {}
 accepted=route.get('accepted_call_id')
 if not accepted and route.get('call_id'):
  prior=(s.get('journal',{}).get(route['call_id']) or {}).get('result') or {}
  if prior.get('status')=='accepted' and prior.get('chemical_step',True) and prior.get('step_kind','chemical')=='chemical':
   accepted=route['call_id']
 if route.get('task_digest')!=s.get('task_digest') or not accepted:
  return defer('chemical_step_not_accepted',
   'Use the last verify_step receipt to prepare the window, choose a returned event or fix the proposed edits. A rejected, ambiguous or representation-only step does not authorize search.')
 if name=='search_gap':
  depth=a.get('depth');target=a.get('target_smiles')
  if not isinstance(target,str) or not target.strip() or (depth is not None and (type(depth) is not int or not 1<=depth<=2)):
   return defer('gap_not_local',
    'Give a concrete nearby target_smiles and depth 1–2, or continue with verify_step. Do not substitute a free molecule for an unsupported chain-bound selector.')
  return None
 return None


def chat_search_note(s):
 """Why a chat search is outside the old local window, or None when depth is already 1–2 and no local miss is open."""
 if not s.get('job_path'):return None
 try:depth=(read(s['job_path']).get('search') or {}).get('depth')
 except (ValueError,OSError,AttributeError,KeyError):depth=None
 route=s.get('route_check') or {}
 causes=[]
 if route.get('gap_miss_prefix')==digest(s.get('verified_signatures') or []) and route.get('accepted_call_id'):
  causes.append('repeated_local_miss')
 if type(depth) is not int:causes.append('depth_unset')
 elif depth>2:causes.append('depth_above_local')
 if not causes:return None
 from .search_policy import search_limits
 applied=search_limits()['depth'] if 'depth_unset' in causes else depth
 messages={
  'repeated_local_miss':'A local gap missed on this verified prefix, so this chat search keeps the prepared depth and the existing budgets.',
  'depth_unset':'Search depth was unset, so this chat search uses depth 12 and leaves the existing budgets unchanged.',
  'depth_above_local':'The prepared depth is above 2, so this chat search runs at that depth and keeps the existing budgets.'}
 return {'reason_code':causes[0],'message':messages[causes[0]],
         'detail':{'causes':causes,'prepared_depth':depth if type(depth) is int else None,'applied_depth':applied}}


def apply_chat_search_depth(s):
 """Use the task-builder default depth when none is stored. Budgets stay as they are."""
 note=chat_search_note(s)
 if not note or 'depth_unset' not in note['detail']['causes']:return note
 from .search_policy import search_limits
 job=read(s['job_path']);search=dict(job.get('search') or {});search['depth']=search_limits()['depth'];job['search']=search
 write(s['job_path'],job)
 if isinstance(s.get('intent'),dict):s['intent']['depth']=search['depth']
 s['task_digest']=digest(job)
 return note


def _search_from_verified_prefix(root,s,job,signatures,options,call_id):
 from .step_check import ledger_for
 from .verified_branch import search_verified_prefix
 from .provider import emit, stop_check
 from polymer_pathway_ui.common import load_result, save_search_result
 from search_observer import tool_time_budget, truncation_note
 with tool_time_budget():
  ledger=ledger_for(s['search_directory'],job,signatures)
 if ledger.get('replay_truncated'):
  return {'status':'truncated','truncated':True,'truncation_note':truncation_note(),'reason_code':'replay_time_bound',
          'executed':False,'task_changed':False,'reason':'Replay reached the time budget before the verified prefix was restored.'}
 def progress(info):
  emit('search_progress',**{k:info.get(k) for k in ('elapsed_seconds','expanded','candidate_paths','depth','stop_reason')})
 stop=stop_check.get()
 result=search_verified_prefix(ledger,depth=options['depth'],
          count=options.get('path_count') or job['search']['stop_after_paths'],progress=progress,stop=stop)
 reason=result.get('stop_reason')
 rows=result.get('paths') or []
 base={'from_verified_state':True,'prefix_transitions':len(signatures),'task_changed':False,'executed':True,
       'path_count':len(rows),'stop_reason':reason,'expanded':result.get('expanded'),
       'search_limits':result['job']['search']}
 if reason=='user_stopped':return {**base,'status':'interrupted'}
 if not rows:
  from .mechanism_submission import unstored_search_note
  missed={**base,'status':'no_hit','next_action':('This bounded branch did not reach the target. The verified steps remain available.')}
  note=unstored_search_note(result.get('path_storage_trace'), stored=False,
                            start_matches=result.get('target_already_present'))
  return {**missed, **note} if note else missed
 path=save_search_result(result,Path(root)/'branches'/digest({'call_id':call_id,'prefix':signatures})[:16])
 from .intermediate_selection import remember_result
 remember_result(s)
 verification=verified_paths(root,s,load_kernel(),load_result(path))
 s['result_path']=str(path)
 s['search_summary']={**base,'result_path':str(path),'checkpoint_exists':False}
 return {**base,'status':'hit','candidates':compact_paths(result),
         'verification':{k:verification[k] for k in ('status','events_verified','transitions_verified','paths_replayed') if k in verification}}


def _record_route_check(s,name,a,result,call_id):
 if not s.get('task_digest') or not s.get('job_path'):return
 route=s.get('route_check') or {}
 if route.get('task_digest')!=s['task_digest']:route={}
 if name=='verify_step':
  if a.get('state_id')=='start':route={}
  hypothesis=' '.join((a.get('route_hypothesis') or '').split())
  if hypothesis:result['route_hypothesis']=hypothesis
  if result.get('status')=='accepted':
   route.pop('gap_miss_prefix',None)
   if result.get('chemical_step',True) and result.get('step_kind','chemical')=='chemical':
    route.update(task_digest=s['task_digest'],accepted_call_id=call_id)
 elif name=='search_gap' and result.get('status')=='no_hit' and route.get('accepted_call_id'):
  route['gap_miss_prefix']=digest(s.get('verified_signatures') or [])
 if route:s['route_check']=route
 else:s.pop('route_check',None)


def authored_summary(s, data, text):
 return {'model_summary':text,'summary_language':s.get('language','zh'),'result_sha256':digest(data)}


def _save_current_mixture(s, species, *, photons=0, call_id=None, oxygen_supply=None):
 stamp=s.get('task_digest')
 if stamp and species and all(isinstance(row.get('mapped_smiles'),str) and row['mapped_smiles'] for row in species):
  signatures=s.get('verified_signatures') or []
  s['current_mixture']={'task_digest':stamp,'prefix_digest':digest(signatures),
    'verified_transition_count':len(signatures),'species':species,'photons_used':photons,'source_call_id':call_id,
    'available_oxygen_supply':oxygen_supply}


def _current_mixture(s):
 """Read exact saved state without rerunning chemistry or reconstructing structures."""
 stamp=s.get('task_digest')
 signatures=s.get('verified_signatures') or []
 if not stamp or (signatures and s.get('verified_job_digest')!=stamp):return None
 prefix=digest(signatures)
 saved=s.get('current_mixture') or {}
 if saved.get('task_digest')==stamp and saved.get('prefix_digest')==prefix:return saved
 # Migrate old sessions using completed receipts since the most recent successful
 # task build. Advance only by the same event IDs present in the saved prefix.
 active=[]; state=None; photons=0; source=None; initial=(None,None)
 for cid,entry in s.get('journal',{}).items():
  if entry.get('status')!='complete':continue
  args=entry.get('arguments') or {}; result=entry.get('result') or {}; tool=entry.get('tool')
  if result.get('error'):continue
  if tool=='build_search_task' and result.get('validated'):
   active=[];state=None;source=None;photons=0
   if result.get('task_digest')==stamp:
    state=(result.get('initial_state') or {}).get('species');source=cid
   initial=(state,source)
   continue
  if tool not in ('verify_step','search_gap') or result.get('task_used')!=stamp:continue
  if tool=='verify_step':
   if args.get('state_id')=='start':
    active=[];state,source=initial;photons=0
   if result.get('status')!='accepted':continue
   event_id=(result.get('event') or {}).get('event_id')
   if not event_id:return None
   active.append(json.dumps({'event_id':event_id}))
   photons=result.get('photons')
  else:
   if result.get('status') not in ('hit','partial','no_hit','unreplayed'):continue
   applied=result.get('applied_steps') or []
   if any(not step.get('signature') for step in applied):return None
   active.extend(step['signature'] for step in applied)
   if applied and photons is not None:photons+=sum(int(step.get('photons') or 0) for step in applied)
  if result.get('state'):state=result['state'];source=cid
  elif tool=='verify_step' or applied:state=None;source=None
 if active!=signatures or not state or not all(isinstance(row.get('mapped_smiles'),str) and row['mapped_smiles'] for row in state):
  return None
 return {'task_digest':stamp,'prefix_digest':prefix,'verified_transition_count':len(signatures),
         'species':state,'photons_used':photons,'source_call_id':source}


def _mixture_view(s, *, offset=0, compact=False):
 current=_current_mixture(s)
 if not current:return None
 from .intermediate_selection import available_intermediates
 rows=current['species']
 shown=[];size=0
 for row in rows[offset:]:
  value={key:row[key] for key in
         ('kind','atom_maps','mapped_smiles','open_ports','oxygen_term','token_kind','smiles')
         if key in row and row[key] not in (None, [])}
  length=len(value['mapped_smiles'])
  if len(shown)>=(8 if compact else 6) or (size+length>5000 and (compact or shown)):break
  size+=length;shown.append(value)
 next_offset=offset+len(shown)
 return {**{key:current[key] for key in ('task_digest','prefix_digest','verified_transition_count','photons_used','source_call_id')},
         'state_id':'current' if current['verified_transition_count'] else 'start',
         'available_intermediates':available_intermediates(s,limit=8),
         'species_count':len(rows),'species':shown,'species_offset':offset,
         **({'available_oxygen_supply':current['available_oxygen_supply']} if current.get('available_oxygen_supply') else {}),
         'next_species_offset':next_offset if next_offset<len(rows) else None}


def _propose_added_rule(s, arguments):
 """Validate one added rule and hold it until the user confirms in the GUI."""
 load_kernel()
 from disk_backend.src.rule_intake import DISABLED_RULE_MESSAGE, assess, disabled_equivalent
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
         'warnings':result['warnings'],'validation':record['validation'],
         'next_action':'Explain this result in plain language. Do not say the rule is saved. The user confirms or discards it in the workbench.'}


def _apply_model_conditions(job,s):
 """Copy conditions the model set onto the job. Unset keys keep the job value."""
 stored=s.get('model_conditions') or {}
 conditions=dict(job.get('conditions') or {})
 if 'gas_phase_pyrolysis' in stored:
  if stored['gas_phase_pyrolysis'] is True:
   conditions['gas_phase_pyrolysis']=True
  else:
   conditions.pop('gas_phase_pyrolysis',None)
 if 'enable_ionic' in stored:
  conditions['enable_ionic']=bool(stored['enable_ionic'])
 if _draft_opens_ionic(s.get('material_draft') or {}):
  conditions['enable_ionic']=True
  stored=dict(s.get('model_conditions') or {})
  stored['enable_ionic']=True
  s['model_conditions']=stored
 if stored.get('light')=='dark':
  conditions['light']='dark'
  conditions['max_photons']=0
 elif 'max_photons' in stored:
  conditions.pop('light',None)
  conditions['max_photons']=stored['max_photons']
 if stored.get('oxygen_reservoir'):
  conditions['oxygen_reservoir']={'oxygen_term':stored['oxygen_reservoir']}
 else:
  conditions.pop('oxygen_reservoir',None)
 job['conditions']=conditions
 template=((s.get('material_draft') or {}).get('model_inputs') or {})
 if 'reactants' in template:
  job['reactants']=deepcopy(template['reactants'])
 # A product the user named is not a tool target. The tool layer does not
 # match a product and does not judge whether the question is answered.
 job.pop('targets',None)
 job.pop('target',None)
 if job.get('mode')=='paths':
  job['mode']='network'
 return job


def _with_task_conditions(s, result):
 """Echo recorded targets, light, written O2 and ozone on inspect, step and search receipts."""
 if not isinstance(result, dict):
  return result
 from rdkit import Chem
 from .structure_definition import (OXYGEN_HOW, OZONE_LEWIS_HOW, OZONE_NOT_LEWIS_HOW,
                                   _is_ozone_lewis, _three_oxygen_only, task_condition_receipt)
 for key, value in task_condition_receipt(s).items():
  result.setdefault(key, value)
 written=[]
 ozone_notes=[]
 for item in ((s.get('material_draft') or {}).get('model_inputs') or {}).get('reactants') or []:
  if item.get('oxygen_term') is not None:
   written.append({'smiles':item.get('smiles'),'oxygen_term':item.get('oxygen_term')})
  mol=Chem.MolFromSmiles(item.get('smiles') or '')
  if mol is not None and _three_oxygen_only(mol):
   ozone_notes.append(OZONE_LEWIS_HOW if _is_ozone_lewis(mol) else OZONE_NOT_LEWIS_HOW)
 if written:
  result.setdefault('written_oxygen', written)
  if any(row.get('oxygen_term')=='unknown' for row in written) and not (s.get('model_conditions') or {}).get('oxygen_reservoir'):
   result.setdefault('oxygen_term_unassigned', True)
   result.setdefault('oxygen_how', OXYGEN_HOW)
 if ozone_notes:
  result.setdefault('ozone_how', ' '.join(dict.fromkeys(ozone_notes)))
 return result


def _job_written_smiles(job):
 contexts=job.get('contexts') or []
 if contexts:
  snap=(contexts[0] or {}).get('snapshot') or {}
  return (snap.get('metadata') or {}).get('written_smiles')
 polymer=job.get('polymer') or {}
 return polymer.get('repeat_smiles')


def _refresh_job_structure(root,s):
 """If the recorded structure changed after a job was prepared, rebuild that job from the new structure."""
 if not s.get('job_path') or not Path(s['job_path']).is_file():
  return {'structure_job_updated':False}
 draft=s.get('material_draft') or {}
 recorded=draft.get('written_smiles') or draft.get('repeat_smiles')
 job=read(s['job_path'])
 if not recorded or _job_written_smiles(job)==recorded:
  return {'structure_job_updated':False}
 signatures=list(s.get('verified_signatures') or [])
 from .structure_definition import added_pool_components, current_pool_smiles
 from .step_check import apply_pool_addition, ledger_for, pool_addition_from_signature, pool_addition_problems
 already=[]
 for signature in signatures:
  group=pool_addition_from_signature(signature)
  if group:
   already.append(group)
 present=current_pool_smiles(_job_written_smiles(job), already)
 added=added_pool_components(present, recorded)
 if added==[]:
  return {'structure_job_updated':False}
 if added and signatures:
  try:
   ledger=ledger_for(s.get('search_directory') or str(Path(s['job_path']).parent), job, signatures)
  except Exception as exc:
   return {'problems':[{'code':'pool_addition_replay_failed','field':'mapped_smiles','actual':recorded,
                        'expected':'the already accepted steps still legal on this mixture',
                        'message':'The already accepted steps could not be replayed before adding the new components: '+str(exc)}]}
  if ledger.get('replay_truncated'):
   return {'structure_job_updated':False,'earlier_accepted_steps_still_legal':None,'replay':'truncated'}
  source=draft.get('name') or 'material'
  problems,_=pool_addition_problems(ledger, added, source_id=source)
  if problems:
   return {'problems':problems}
  apply_pool_addition(ledger, added, source_id=source)
  s['verified_signatures']=list(ledger['saved_signatures'])
  note=_sync_job_conditions(s)
  return {'structure_job_updated':True,'pool_extended':True,'added_components':added,
          'earlier_accepted_steps_still_legal':True,'job_updated':note.get('job_updated')}
 previous_search=deepcopy(job.get('search') or {})
 previous_conditions=deepcopy(job.get('conditions') or {})
 template=draft.get('model_inputs') or {}
 if not template and draft.get('repeat_smiles'):
  template={'polymer':{'id':draft.get('name') or 'material','repeat_smiles':draft['repeat_smiles'],'minimum_repeats':draft.get('minimum_repeats',3),'atom_budget':180,'initial_active':'materialized'}}
 rebuilt=deepcopy(job)
 for key in ('polymer','contexts','display_cutoffs'):
  rebuilt.pop(key,None)
 for key in ('polymer','contexts','display_cutoffs'):
  if key in template:rebuilt[key]=deepcopy(template[key])
 if 'reactants' in template:
  rebuilt['reactants']=deepcopy(template['reactants'])
 rebuilt['search']=previous_search or rebuilt.get('search') or {}
 rebuilt['conditions']=previous_conditions or rebuilt.get('conditions') or {}
 _apply_model_conditions(rebuilt,s)
 load_kernel()
 from disk_backend.src.mechanism_search import normalize_job
 normalized=normalize_job(rebuilt)
 key=digest(normalized)
 directory=Path(root)/'searches'/key[:16]
 directory.mkdir(parents=True,exist_ok=True)
 write(directory/'job.json',normalized)
 s.update(job_path=str(directory/'job.json'),search_directory=str(directory),task_digest=key)
 s['verified_signatures']=[]
 s.pop('verified_job_digest',None)
 s.pop('selected_intermediate',None)
 return {'structure_job_updated':True,'earlier_accepted_steps_still_legal':False}


def _sync_job_conditions(s):
 """Rewrite the prepared job when the model changed conditions. Keep the verified prefix if it still replays."""
 if not s.get('job_path') or not Path(s['job_path']).is_file():
  return {'job_updated':False}
 job=read(s['job_path'])
 before=digest(job)
 updated=_apply_model_conditions(deepcopy(job),s)
 load_kernel()
 from disk_backend.src.mechanism_search import normalize_job
 normalized=normalize_job(updated)
 after=digest(normalized)
 if before==after:
  return {'job_updated':False}
 write(s['job_path'],normalized)
 s['task_digest']=after
 signatures=list(s.get('verified_signatures') or [])
 note={'job_updated':True,'earlier_accepted_steps_still_legal':True}
 if signatures:
  from .step_check import ledger_for
  try:
   ledger=ledger_for(s.get('search_directory') or str(Path(s['job_path']).parent), normalized, signatures)
   if ledger.get('replay_truncated'):
    note['earlier_accepted_steps_still_legal']=None
    note['replay']='truncated'
   else:
    s['verified_job_digest']=after
    route=s.get('route_check')
    if isinstance(route,dict) and route.get('task_digest'):
     route['task_digest']=after
  except Exception as exc:
   note['earlier_accepted_steps_still_legal']=False
   note['replay_problem']=str(exc)
 return note


def _prepare_job_from_defined_structure(root,s,call_id):
 """Use the structure already recorded by define_structure. No separate task step."""
 draft=s.get('material_draft') or {}
 template=draft.get('model_inputs')
 if not template and not draft.get('repeat_smiles'):
  raise ValueError('No structure has been recorded. Define it with define_structure.')
 if not template and draft.get('repeat_smiles'):
  template={'polymer':{'id':draft.get('name') or 'material','repeat_smiles':draft['repeat_smiles'],'minimum_repeats':draft.get('minimum_repeats',3),'atom_budget':180,'initial_active':'materialized'}}
 from .search_policy import search_limits
 policy=search_limits(mode='min_paths',path_count=1,depth=None,timeout_enabled=False,timeout_seconds=None)
 job={'schema_version':'mechanism-job-v1','mode':'network','reactants':[],
      'constraints':{'via':[],'ordered':[],'scope':'target_dependency'},
      'conditions':{'allow_thermal':True,'max_photons':0,'enable_ionic':False,'policy':'restricted_ions'},
      'search':{'depth':policy['depth'],'budget':2500,'beam':8,'family_cap':32,'local':16,'atom_limit':180,
                'max_paths':policy['max_paths'],'stop_after_paths':policy['stop_after_paths'],
                'time_budget_seconds':policy['time_budget_seconds'],'checkpoint_every':10,'min_photons':0}}
 for key in ('polymer','contexts','display_cutoffs'):
  if key in template:job[key]=deepcopy(template[key])
 if template.get('reactants'):
  job['reactants']=deepcopy(template['reactants'])
 _apply_model_conditions(job,s)
 load_kernel()
 from disk_backend.src.mechanism_search import normalize_job
 normalized=normalize_job(job)
 key=digest(normalized)
 directory=Path(root)/'searches'/key[:16]
 directory.mkdir(parents=True,exist_ok=True)
 write(directory/'job.json',normalized)
 # The search summary reads these fields; record the settings this job was built with.
 s.update(intent={'mode':normalized.get('mode','network'),'path_count':1,'stop_mode':'min_paths','depth':normalized['search']['depth'],'timeout_enabled':False},job_path=str(directory/'job.json'),search_directory=str(directory),task_digest=key)


def _pool_not_established_receipt():
 from .structure_definition import _problem
 problems=[_problem('pool_not_established','arguments',None,'the material pool already established',
                    'The material pool has not been established. Establish it once with define_structure. '
                    'expand_chain and supplement_pool cannot be used before that. n is unchanged.')]
 from disk_backend.src.material_pool import MaterialPool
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


def _withdraw_root(s,call_id,log):
 """Undo the initial pool and the conditions recorded with it. Same exploration."""
 from disk_backend.src.material_pool import MaterialPool, pool_to_store
 from .structure_definition import task_condition_receipt
 journal=s.get('journal') or {}
 for row in log:
  entry=journal.get(row.get('call_id'))
  if isinstance(entry,dict):
   entry['withdrawn']={'by_call_id':call_id,'k':0}
 pending=s.pop('pending_step',None)
 if isinstance(pending,dict):
  entry=journal.get(pending.get('call_id'))
  if isinstance(entry,dict):
   entry['withdrawn']={'by_call_id':call_id,'k':0}
 s['material_pool']=pool_to_store(MaterialPool())
 s['model_conditions']={}
 s['n']=1
 s['exploration_log']=[]
 s.pop('exploration_handed_back',None)
 view=MaterialPool().complete()
 withdrawn=[{'step':row['step'],'call_id':row.get('call_id'),'rule_id':row.get('rule_id'),'atom_roles':row.get('atom_roles')}
            for row in log if row.get('kind')=='step']
 changes=[{'call_id':row.get('call_id'),'tool':row.get('kind')} for row in log if row.get('kind')!='step']
 receipt={'status':'accepted','k':0,'n':1,'root_withdrawn':True,'withdrawn_steps':withdrawn,
          'undone_pool_changes':changes,
          'restored':'before the initial material pool was established',
          'pool':view,'pool_established':False,'not_a_chemical_step':True,'same_exploration':True,
          'reason':('The initial pool establishment and the conditions recorded there were withdrawn, '
                    'together with every accepted step. The pool is not established. n is 1. '
                    'This is the same exploration.'),
          'next_action':('The initial setup is withdrawn. The pool is not established. '
                         'Return to judging whether the goal is reasonable.')}
 receipt.update(task_condition_receipt(s))
 return receipt


def _withdraw_steps(s,a,call_id):
 """Withdraw from accepted step k, or from the root when k is 0.

 k from 1 to n - 1 restores the pool recorded just before step k. n = k.
 The conditions stay as recorded.

 k = 0 undoes the initial pool establishment and the conditions recorded there,
 and every accepted step. The pool is not established. n = 1. The same exploration
 continues, and a later define_structure records the conditions again.

 The model names k. This only executes the restore and reports what it restored.
 It does not judge whether the withdrawal is warranted.
 """
 from .structure_definition import _problem
 from disk_backend.src.material_pool import pool_on, pool_from_store, pool_to_store
 n=_current_n(s)
 pool=pool_on(s)
 k=a.get('k')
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
                           if n>1 else 'No reaction step has been accepted. k = 0 withdraws from the root and undoes the initial pool and the recorded conditions.'))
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
          'pool_established':view['established'],'not_a_chemical_step':True,
          'next_action':('Nothing was withdrawn. The pool is unchanged. n is unchanged. problems lists every reason. '
                         'Return to judging whether the goal is reasonable.')}
 if k==0:
  return _withdraw_root(s,call_id,log)
 undone=log[index:]
 restored=pool_from_store(undone[0]['pool_before'])
 s['material_pool']=pool_to_store(restored)
 s['n']=k
 s['exploration_log']=log[:index]
 s.pop('exploration_handed_back',None)
 journal=s.get('journal') or {}
 for row in undone:
  entry=journal.get(row.get('call_id'))
  if isinstance(entry,dict):
   entry['withdrawn']={'by_call_id':call_id,'k':k}
 view=restored.complete()
 withdrawn=[{'step':row['step'],'call_id':row.get('call_id'),'rule_id':row.get('rule_id'),'atom_roles':row.get('atom_roles')}
            for row in undone if row.get('kind')=='step']
 changes=[{'call_id':row.get('call_id'),'tool':row.get('kind')} for row in undone if row.get('kind')!='step']
 return {'status':'accepted','k':k,'n':k,'withdrawn_steps':withdrawn,'undone_pool_changes':changes,
         'restored':f'the complete pool as it was just before step {k} was accepted',
         'pool':view,'pool_established':True,'not_a_chemical_step':True,'same_exploration':True,
         'reason':(f'Step {k} and every later accepted step were withdrawn. The pool was restored to its state before step {k}. '
                   f'n is {k}. This is the same exploration.'),
         'next_action':('Read this complete pool. The withdrawn steps are no longer accepted steps of this exploration. '
                        'Return to judging whether the goal is reasonable.')}


def _summarize_step(s,a,call_id):
 """Titles and summaries of the accepted steps: set (also revises), withdraw, confirm. Text only.

 A summary belongs to the accepted step it was written for (its call_id), so a step that was
 withdrawn or replaced no longer counts as summarized. The confirmation is the digest of the
 complete ordered list at the moment of confirming: any later change to a summary or to the
 accepted steps makes it not confirmed again, with nothing to reset by hand.
 """
 from .structure_definition import _problem
 from disk_backend.src.material_pool import pool_on
 n=_current_n(s)
 steps={row.get('step'):row for row in (s.get('exploration_log') or []) if row.get('kind')=='step'}
 action=a.get('action') or 'set'
 k=a.get('step')
 title=a.get('title').strip() if isinstance(a.get('title'),str) else ''
 summary=a.get('summary').strip() if isinstance(a.get('summary'),str) else ''
 recorded=s.setdefault('step_summaries',{})
 def current():
  rows=[]
  for i in sorted(steps):
   r=recorded.get(str(i)) or {}
   if r.get('step_call_id')==steps[i].get('call_id'):rows.append({'step':i,'title':r.get('title'),'summary':r.get('summary')})
  return rows
 def coverage():
  rows=current();done=[r['step'] for r in rows]
  return rows,done,[i for i in sorted(steps) if i not in done]
 def stamp(rows):return digest({'steps':[[i,steps[i].get('call_id')] for i in sorted(steps)],'rows':rows})
 def state():
  rows,done,missing=coverage()
  confirmed=bool(steps) and not missing and s.get('summaries_confirmed')==stamp(rows)
  out={'summarized_steps':done,'missing_steps':missing,'confirmed':confirmed,'n':n,'not_a_chemical_step':True}
  if steps and not missing:out['summaries']=rows
  return out
 problems=[]
 if not pool_on(s).established:
  problems.append(_problem('pool_not_established','step',k,'an established material pool',
                           'The material pool has not been established in this exploration. There is no accepted step to summarize.'))
 elif not steps:
  problems.append(_problem('no_accepted_step','step',k,'an accepted step','No reaction step has been accepted in this exploration. There is nothing to summarize.'))
 elif action in ('set','withdraw') and (type(k) is not int or k not in steps):
  problems.append(_problem('step_not_accepted','step',k,f'an accepted step number from 1 to {n-1}',
                           f'step must be the number of an accepted step of this exploration, from 1 to {n-1}.'))
 if action=='set':
  if not title:problems.append(_problem('title_missing','title',a.get('title'),'a short title','action=set needs a title.'))
  if not summary:problems.append(_problem('summary_missing','summary',a.get('summary'),'one very short figure-caption line, at most 100 characters','action=set needs a summary.'))
 elif action=='confirm':
  missing=coverage()[2]
  if missing and steps:problems.append(_problem('summaries_missing','step',missing,'a summary for every accepted step',
                                       f'Steps {missing} have no summary. Write them with summarize_step, then confirm.'))
 if action=='withdraw' and not problems and str(k) not in recorded:
  problems.append(_problem('no_summary_to_withdraw','step',k,'a step that has a summary',f'Step {k} has no summary to withdraw.'))
 if problems:
  return {'status':'rejected','reason_code':problems[0]['code'],'reason':problems[0]['message'],'message':problems[0]['message'],
          'problems':problems,**state(),
          'next_action':'Nothing was changed. The pool is unchanged. n is unchanged. problems lists every reason.'}
 if action=='set':
  recorded[str(k)]={'title':title,'summary':summary,'step_call_id':steps[k].get('call_id'),'call_id':call_id}
  head={'status':'recorded','step':k,'title':title,'summary':summary,'step_call_id':steps[k].get('call_id')}
 elif action=='withdraw':
  recorded.pop(str(k),None)
  head={'status':'withdrawn','step':k}
 else:
  rows=coverage()[0]
  s['summaries_confirmed']=stamp(rows)
  head={'status':'confirmed'}
 st=state()
 if action=='confirm':
  nxt='The titles and summaries are confirmed. Now write the final text explanation, step by step in the same order, and state honestly how plausible the pathway is.'
 elif st['missing_steps']:
  nxt='Summarize the steps in missing_steps.'
 else:
  nxt=('Every accepted step has its title and summary. Read summaries as a whole. If something is wrong, revise a step with action=set, take a summary back with action=withdraw, '
       'or withdraw_steps and explore again. If all is right, call summarize_step with action=confirm.')
 return {**head,**st,'next_action':nxt}

def _apply_expand_or_supplement(root,s,name,a,call_id):
 """Chain expansion or pool supplement on the current material pool. Not a chemical step. n does not change."""
 from .structure_definition import _problem, smiles_to_one_species
 from .step_check import emphasize_current_expansion, under_current_expansion
 from disk_backend.src.material_pool import pool_on, pool_to_store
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
  if not isinstance(segment,str) or not segment.strip():
   problems.append(_problem('segment_smiles_missing','segment_smiles',segment,'the piece to insert, with a * at the insertion point',
                            'Write the piece to insert. A * on that piece is the insertion point that joins the open site.'))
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
  item=None
  snap=None
  piece_sites=[]
  if not problems:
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
       mol_id, [{'site':site,'atom':snap['atom'],'order':1}],
       item['atoms'], bonds=item.get('bonds'), new_open_sites=remaining)
   problems+=found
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
 if problems:
  s['material_pool']=pool_to_store(previous)
  view=previous.complete()
  translated=[]
  for item in problems:
   row=dict(item)
   row['message']=under_current_expansion(item.get('message'))
   translated.append(row)
  reason=translated[0]['message']
  return emphasize_current_expansion({
      'status':'rejected','reason_code':translated[0]['code'],'reason':reason,'message':reason,
      'problems':translated,'pool':view,'n':n,
      'pool_established':view['established'],'not_a_chemical_step':True,
      'next_action':('The pool is unchanged. Read this complete pool and every reason. '
                     'This is not a chemical step. n is unchanged.')})
 s['material_pool']=pool_to_store(pool)
 s.pop('exploration_handed_back',None)
 s.setdefault('exploration_log',[]).append({'kind':name,'call_id':call_id,'n':n})
 view=pool.complete()
 what=('The chain was expanded at an open site. New atoms were numbered by the pool.' if name=='expand_chain' else
       'Another polymer chain, or another molecule of an allowed supply, was added. New atoms were numbered by the pool.')
 return {'status':'accepted','pool':view,'n':n,'added':added,
         'pool_established':True,'not_a_chemical_step':True,
         'reason':what+' This is not a chemical step. n is unchanged.',
         'next_action':('Read this complete pool. Then decide whether to expand or supplement again, '
                        'or write step n yourself and submit it for verification.')}


def _attach_step_facts(s,outcome):
 # Engine-computed facts of the step (TS ring topology, coordination, charge/radical/molecularity,
 # bond changes): the main model and the expert-notes reviewer read the same lines.
 from .step_facts import receipt_facts
 lines=receipt_facts(s,outcome)
 if lines:outcome['step_facts']=lines


def execute(root,s,name,a,call_id):
 root=Path(root)
 if name==conversation_title.TOOL:return conversation_title.apply(root,s,a)
 if name=='summarize_step':return _summarize_step(s,a,call_id)
 if name=='select_intermediate':
  from .intermediate_selection import select_intermediate
  return select_intermediate(s,a,call_id)
 if name in ('web_search','read_source'):
  from .web_sources import read_public_source,search_public_web
  return search_public_web(a['query']) if name=='web_search' else read_public_source(a['url'],a.get('focus'))
 if name=='propose_added_rule':
  return _propose_added_rule(s,a)
 if name=='inspect_current_mixture':
  from disk_backend.src.material_pool import pool_on as _pool_on
  listed=bool(a.get('atom_maps') or a.get('family'))
  reason=('Read the complete pool from the latest tool receipt. Do not call this tool to read the pool. '
          'This tool does not list legal events. n is unchanged.')
  view=_pool_on(s).complete()
  out={'status':'rejected' if listed else 'returned','reason':reason,'message':reason,
       'pool':view,'n':s.get('n') or 1,'pool_established':view['established'],
       'next_action':reason}
  if listed:
   out['reason_code']='legal_events_are_not_listed'
   out['problems']=[{'code':'legal_events_are_not_listed','field':'atom_maps' if a.get('atom_maps') else 'family',
                    'actual':a.get('atom_maps') or a.get('family'),'expected':'omitted',
                    'message':'Do not ask this tool to list legal events. Write step n and hand it to check_steps.'}]
  return out
  view=_mixture_view(s,offset=a.get('species_offset',0))
  if not view:return _with_task_conditions(s,{'status':'no_recorded_mixture',
   'reason':'No recorded mapped mixture matches the current task and accepted prefix.'})
  if a.get('resonance_form') is not None:
   from .step_check import redraw_species
   view={**view,'species':redraw_species(view.get('species') or [], a.get('resonance_form'))}
  if not (a.get('atom_maps') or a.get('family')):return _with_task_conditions(s,{'status':'recorded',**view})
  job=read(s['job_path']) if s.get('job_path') and Path(s['job_path']).is_file() else None
  if not job or digest(job)!=s.get('task_digest'):
   return _with_task_conditions(s,{'status':'recorded',**view,'candidate_status':'task_not_available'})
  from .step_check import ledger_for
  from .candidate_lookup import inspect_candidates
  from search_observer import tool_time_budget, truncation_note
  with tool_time_budget():
   ledger=ledger_for(s.get('search_directory') or str(Path(s['job_path']).parent),
                     job,s.get('verified_signatures') or [])
   if ledger.get('replay_truncated'):
    return _with_task_conditions(s,{'status':'recorded',**view,'truncated':True,'truncation_note':truncation_note(),
            'candidate_status':'replay_time_bound'})
   found=inspect_candidates(ledger,atom_maps=a.get('atom_maps') or (),
          family=a.get('family'),limit=a.get('candidate_limit',4))
  return _with_task_conditions(s,{'status':'recorded',**view,**found})
 if name=='inspect_tool_receipt':
  rows=[]
  for cid,entry in reversed(list(s.get('journal',{}).items())):
   if entry.get('status')!='complete' or entry.get('tool')==name:continue
   if (a.get('call_id') and cid!=a['call_id']) or (a.get('tool') and a['tool'] not in (entry.get('tool'),entry.get('model_tool'))):continue
   actual=entry['result']
   rows.append(feedback(entry,cid,model_tool_result(entry.get('tool'),actual,'en')))
   if a.get('call_id') or len(rows)>=5:break
  return {'status':'matched' if rows else 'no_receipt','receipts':rows}
 if name=='interpret_request':
  previous=s.get('pending_question')
  if a['search_change_consent']=='approved':
   if previous:s['approved_search_change']=previous.get('proposed_changes',{})
   elif a['action']=='continue':s['approved_search_change']={**({'depth':a['requested_depth']} if a.get('requested_depth') is not None else {}),'stop_after_paths':a['path_count']}
   else:raise ValueError('No pending change proposal or explicit continuation request')
  elif a['search_change_consent'] in ('rejected','unclear'):s['approved_search_change']={}
  previous_intent=s.get('research_intent',{})
  for key in ('material','target','conditions'):
   if a.get(key) is None and previous_intent.get(key) is not None:a[key]=previous_intent[key]
  required=('material',) if a['action']=='model_material' else ('material','target','conditions') if a['action']=='generate' else ('material','conditions') if a['action']=='explore' else ()
  missing=[k for k in required if not a[k]]
  if a['action'] in ('generate','explore'):
   if a.get('search_mode')=='fixed_depth' and a.get('requested_depth') is None:missing.append('requested_depth')
   if a.get('timeout_enabled') is True and a.get('timeout_seconds') is None:missing.append('timeout_seconds')
  s['semantic_intent']=a;s['interpretation_needed']=False
  if a['action'] in ('model_material','revise_material','generate','explore','clarify'):s['research_intent']={**previous_intent,**{k:a[k] for k in ('material','target','conditions') if a.get(k) is not None}}
  else:s['research_intent']=previous_intent
  if a['action'] in ('clarify','out_of_scope') or missing or a['clarification']:
   question=a['clarification'] or ('请补充：'+','.join(missing))
   s['question']={'id':'q_'+digest([call_id,a])[:12],'question':question,'options':[],'reason':'Semantic task fields incomplete or out of scope','proposed_changes':{}};s['status']='waiting_user'
  else:s['question']=None;s['status']='ready'
  return {'parsed':a,'missing':missing,'question':s.get('question'),'available_tools':[t['function']['name'] for t in tool_definitions(s)],'next_action':instruction('ask_stop' if s.get('question') else 'interpreted','en')}
 if s.get('question'):raise ValueError('Waiting for the user answer; no new operation is allowed')
 if name=='inspect_structure':
  from .drawing import inspect_structure
  if a.get('source')=='research':
   from rdkit import Chem
   if a.get('focus')=='changes':
    return {'status':'unavailable','reason':'canvas_changes_only','facts':{'source':'research','available':False},
            'next_action':'Use source=drawing for canvas edits or inspect_paths for recorded reaction changes.'}
   draft=s.get('material_draft') or {}
   smiles=draft.get('written_smiles') or draft.get('mapped_smiles') or draft.get('repeat_smiles')
   parser=Chem.SmilesParserParams();parser.removeHs=False
   mol=Chem.MolFromSmiles(smiles,parser) if smiles else None
   if mol is None:
    return {'status':'unavailable','facts':{'source':'research','available':False},
            'reason':'no_recorded_research_input','next_action':'Use a recorded research input, define one, or inspect the drawing if that is the intended source.'}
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
   result.update(status='unavailable',next_action='If you meant the model-defined research input, call inspect_structure with source=research.')
  return result
 if name=='propose_drawing_edit':
  from .drawing import propose_edit_request,apply_edit_result
  return apply_edit_result(s,propose_edit_request(s,a))
 if name=='resolve_drawn_structure':
  from .drawing import propose_edit,apply_edit_result
  current=s.get('drawing_assistance_document') or s.get('drawing_working_document') or s.get('drawing_document')
  if current is None:raise ValueError('No drawing is open')
  if a.get('clarification'):raise ValueError('Use request_user_decision to ask a focused question')
  document={**deepcopy(current),'mode':a['mode'],'connections':a['connections']}
  return apply_edit_result(s,propose_edit(s,document,'续链连接已更新。' if s.get('language','zh')=='zh' else 'Continuation connections updated.'))
 if name=='use_drawn_structure':
  from .drawing import visible_document,prepare_document,save_drawing
  document=visible_document(s)
  if document is None or digest(document)!=a['reference']:raise ValueError('The visible drawing changed; read the current drawing reference')
  legacy='after_save' not in a
  if legacy:
   if type(a.get('continue_research')) is not bool:raise ValueError('Choose what to do after saving the structure')
   after_save='proceed' if a['continue_research'] else 'finish'
  else:
   after_save=a['after_save']
   if after_save not in ('finish','prepare','proceed'):raise ValueError('Choose what to do after saving the structure')
  if prepare_document(document)['pending']:raise ValueError('Continuation connections are not resolved')
  preserved={key:deepcopy(s[key]) for key in ('job_path','search_directory','result_path','search_summary','review','confirmed_task_digest','intent','task_review_pending','task_history') if not legacy and key in s}
  had_history='task_history' in s
  save_drawing(s,document)
  if not legacy:
   s.update(preserved)
   if not had_history:s.pop('task_history',None)
  # Explicit use records the visible canvas as the research structure.
  # A plain canvas save does not.
  draft=prepare_document(document)
  old=s.get('material_draft') or {}
  draft['version']=old.get('version',0)+1
  s['material_draft']=draft
  receipt=confirm_material(s,s['material_draft']['structure_sha256'],source='user_text',user_text=s.get('last_user_text'))
  if after_save=='prepare':receipt['next_action']='继续准备用户要求的任务，不搜索。' if s.get('language','zh')=='zh' else 'Prepare the requested task without searching.'
  elif after_save=='proceed':receipt['next_action']='继续执行用户要求的研究。' if s.get('language','zh')=='zh' else 'Continue the requested research.'
  return {**receipt,'after_save':after_save,'continue_research':after_save!='finish'}
 if name=='confirm_material':
  if s.get('drawing_proposal'):raise ValueError('Accept the visible proposal with use_drawn_structure, not the older research structure')
  return confirm_material(s,a['structure_sha256'],source='model',user_text=s.get('last_user_text'))
 if name=='confirm_task':
  return confirm_task(s,a['task_digest'],source='model')
 if name in ('expand_chain','supplement_pool'):
  return _apply_expand_or_supplement(root,s,name,a,call_id)
 if name=='define_structure':
  load_kernel()
  from .structure_definition import define_structure
  from disk_backend.src.material_pool import pool_on
  previous=pool_on(s).copy()
  previous_conditions=dict(s.get('model_conditions') or {})
  previous_log=list(s.get('exploration_log') or [])
  previous_pending=dict(s.get('pending_step') or {})
  built,problems=define_structure(s,a)
  from disk_backend.src.material_pool import pool_to_store
  if problems:
   s['material_pool']=pool_to_store(previous)
   s['model_conditions']=previous_conditions
   pool=previous.complete()
   return {'status':'rejected','validated':False,'reason_code':problems[0]['code'],'message':problems[0]['message'],
           'problems':problems,'pool_established':pool['established'],'n':_current_n(s),'pool':pool,'not_a_chemical_step':True,
           'next_action':(('The pool was not replaced. The pool and n are unchanged. ' if pool['established'] else 'The pool was not established. n is 1. ')+'problems lists every reason. '
                          'This is not a chemical step. Correct the structure and call define_structure again, '
                          'or hand the dialog back.')}
  out={'status':'accepted',**built}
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
  out['next_action']=('The pool is established. n is 1. Read this complete pool. Do not call a read tool. '
                      'This is not a chemical step. If the original question is not yet fully answered, '
                      'write step 1 yourself and hand it to check_steps.')
  return out
 if name=='define_material':
  if a.get('clarification') or not a.get('repeat_smiles') or a['topology']!='linear':raise ValueError('Use the drawing tool for explicit branched/network graphs, or request_user_decision for missing connections')
  from rdkit import Chem
  mol=Chem.MolFromSmiles(a['repeat_smiles']);ports=[] if mol is None else [atom for atom in mol.GetAtoms() if atom.GetAtomicNum()==0]
  if mol is None or len(Chem.GetMolFrags(mol))!=1 or len(ports) not in (1,2) or any(p.GetDegree()!=1 for p in ports):
   raise ValueError('A linear repeat requires one connected graph and one or two degree-one continuation ports. Each * is an infinite-chain continuation. Atoms without * are real atoms.')
  maps=[p.GetAtomMapNum() for p in ports]
  if len(ports)==2 and set(maps)!={1,2}:raise ValueError('Two continuation ports must be [*:1] and [*:2]')
  if len(ports)==1 and maps[0] not in (0,1,2):raise ValueError('A single continuation port is an unmapped *, [*:1], or [*:2]')
  backbone=None
  if len(ports)==2:
   ordered=sorted(ports, key=lambda atom: atom.GetAtomMapNum())
   backbone=[mol.GetAtomWithIdx(i).GetSymbol() for i in Chem.GetShortestPath(mol,ordered[0].GetIdx(),ordered[1].GetIdx())[1:-1]]
   expected=a.get('expected_backbone_elements')
   if expected and backbone!=expected and backbone!=list(reversed(expected)):
    raise ValueError('Repeat backbone does not match your declared atom sequence. Actual backbone: '+str(backbone)+'; declared: '+str(expected)+'. Count carbonyl carbon separately from the methylene groups. Correct the graph or clarify the user description.')
  for atom in mol.GetAtoms():
   if atom.GetAtomicNum():atom.SetAtomMapNum(0)
  a={**a,'repeat_smiles':Chem.MolToSmiles(mol)}
  repeats=1 if len(ports)==1 else 3
  load_kernel()
  from disk_backend.src.polymer_context import context_from_repeat_smiles
  context=context_from_repeat_smiles(a['repeat_smiles'],minimum_repeats=repeats,atom_budget=180)
  old=s.get('material_draft') or {}
  identity={k:a[k] for k in ('repeat_smiles','topology','assumptions')}
  key=digest(identity)
  if old.get('structure_sha256')==key:return {'status':'structure_ready','structure':molecule_facts(mol,scope='polymer_fragment'),'material':old,'unchanged':True,'requires_confirmation':False}
  if old:s.setdefault('material_history',[]).append(old)
  draft={**a,'minimum_repeats':repeats,'structure_sha256':key,'version':old.get('version',0)+1,'confirmed':False,'preview_context':context.snapshot()}
  s['material_draft']=draft;s['structure_pending']=False
  return {'status':'structure_ready','structure':molecule_facts(mol,scope='polymer_fragment'),'name':a['name'],'repeat_smiles':a['repeat_smiles'],'open_port_count':len(context.open_ports),'assumptions':a['assumptions'],'requires_confirmation':False,'actual_backbone_elements':backbone,'actual_formula':__import__('rdkit.Chem.rdMolDescriptors',fromlist=['CalcMolFormula']).CalcMolFormula(mol)}
 if name=='define_explicit_context':
  from rdkit import Chem
  load_kernel()
  from disk_backend.src.polymer_context import PolymerContext,StaticBlockProvider,graph_from_mol,serialize_provider
  mol=Chem.MolFromSmiles(a['mapped_smiles'])
  if mol is None or len(Chem.GetMolFrags(mol))!=1 or any(atom.GetAtomicNum()==0 for atom in mol.GetAtoms()):raise ValueError('Provide one connected finite real structure without dummy atoms')
  used=[atom.GetAtomMapNum() for atom in mol.GetAtoms() if atom.GetAtomMapNum()]
  if len(used)!=len(set(used)):raise ValueError('Mapped atoms must have unique positive numbers')
  next_map=max(used,default=0)+1
  for atom in mol.GetAtoms():
   if not atom.GetAtomMapNum():atom.SetAtomMapNum(next_map);next_map+=1
  selected=set(a['active_atom_maps']);available={atom.GetAtomMapNum() for atom in mol.GetAtoms()}
  if not selected or not selected<=available:raise ValueError('Every active atom map must identify an atom in the supplied structure')
  cutoff_inputs=a.get('cutoffs',[])
  if not isinstance(cutoff_inputs,list):raise ValueError('cutoffs must be a list of mapped atom and terminal heavy-atom cap pairs')
  by_map={atom.GetAtomMapNum():atom for atom in mol.GetAtoms()}
  declared=[];seen_caps=set()
  for item in cutoff_inputs:
   if not isinstance(item,dict) or set(item)!={'atom_map','cap_map'}:raise ValueError('Each cutoff needs atom_map and cap_map')
   anchor_map,cap_map=item['atom_map'],item['cap_map']
   if any(type(n) is not int or n not in used for n in (anchor_map,cap_map)) or anchor_map==cap_map:raise ValueError('Cutoff atoms must have distinct explicitly supplied maps')
   anchor,cap=by_map[anchor_map],by_map[cap_map]
   bond=mol.GetBondBetweenAtoms(anchor.GetIdx(),cap.GetIdx())
   heavy=[atom for atom in cap.GetNeighbors() if atom.GetAtomicNum()>1]
   if (cap_map in seen_caps or anchor.GetAtomicNum()<=1 or cap.GetAtomicNum()<=1 or bond is None
       or bond.GetBondType()!=Chem.BondType.SINGLE or bond.IsInRing() or len(heavy)!=1
       or heavy[0].GetIdx()!=anchor.GetIdx() or cap.GetFormalCharge() or cap.GetNumRadicalElectrons() or cap.GetIsotope()):
    raise ValueError('A cutoff needs a distinct, neutral terminal heavy-atom cap singly bonded to the declared atom')
   seen_caps.add(cap_map);declared.append({'atom_map':anchor_map,'cap_map':cap_map})
  parsed=mol
  mol=Chem.AddHs(mol)
  for atom in mol.GetAtoms():
   if not atom.GetAtomMapNum():atom.SetAtomMapNum(next_map);next_map+=1
  full=graph_from_mol(mol);budget=max(180,len(full));blocks={};ports=[]
  # The atom budget is at least this molecule, so the window is the molecule.
  # Cutting it to the named active atoms turns a real substituent, such as the
  # chain-end methyl, into a star and drops the stereocentre it belongs to.
  local=set(full);active=set(full)
  locations={number:{'map':number} for number in local}
  for external,block in blocks.items():
   locations.update({number:{'external_id':external,'local_id':number} for number in block['graph'].nodes})
  display_cutoffs=[{'context_id':a['name'],'anchor':locations[item['atom_map']], 'cap':locations[item['cap_map']]} for item in declared]
  provider=StaticBlockProvider(blocks)
  context=PolymerContext(full.subgraph(local).copy(),active,open_ports=ports,provider=provider,atom_budget=budget,metadata={'model':'explicit_finite_context'})
  key=digest({'mapped_smiles':Chem.MolToSmiles(mol),'active_atom_maps':sorted(selected)})
  old=s.get('material_draft') or {}
  if old:s.setdefault('material_history',[]).append(old)
  s['material_draft']={'name':a['name'],'kind':'explicit_context','mapped_smiles':Chem.MolToSmiles(mol),'structure_sha256':key,'version':old.get('version',0)+1,'confirmed':False,'pending':[],'atom_states':[{'charge':atom.GetFormalCharge()} for atom in mol.GetAtoms()],'model_inputs':{'contexts':[{'id':a['name'],'snapshot':context.snapshot(),'provider':serialize_provider(provider)}],**({'display_cutoffs':display_cutoffs} if display_cutoffs else {})}}
  s['structure_pending']=False
  return {'status':'structure_ready','structure':molecule_facts(parsed),'explicit_h_graph_atom_count':mol.GetNumAtoms(),'name':a['name'],'material_reference':'EXPLICIT_CONTEXT','active_atom_maps':sorted(selected),'external_components':[{'id':name,'atom_maps':sorted(block['graph'].nodes),'port_count':len(block['connections'])} for name,block in blocks.items()],'assumptions':a['assumptions'],'cutoffs':declared,'cutoff_summary':f'Recorded {len(declared)} finite model cutoffs without changing the reaction graph.'}
 if name=='build_search_task':
  a=_inherit_previous_target(s,a)
  if a.get('research_scope')=='aging_mechanism':
   from .tool_feedback import refusal
   listed=a.get('targets')
   has_target=bool(a.get('target_smiles') or a.get('target_smarts') or (isinstance(listed, list) and listed))
   if a.get('mode','paths')!='paths':
    return refusal('rejected','mode_not_paths','An aging mechanism search must use mode paths.',{'mode':a.get('mode','paths')})
   if not has_target:
    return refusal('rejected','target_missing','An aging mechanism search needs a target product the user named.',{'research_scope':'aging_mechanism'})
   if a.get('user_target_affirmed') is not True:
    return refusal('rejected','target_not_affirmed','An aging mechanism search needs user_target_affirmed set to true for a target the user stated.',{'user_target_affirmed':a.get('user_target_affirmed')})
  a={'mode':'paths','target_scope':'molecule','target_smarts':None,'target_name':None,'path_count':1,'depth':None,'stop_mode':'min_paths','timeout_enabled':False,'timeout_seconds':None,'max_expanded_states':None,'via':[],'ordered':[],'constraint_scope':'target_dependency','assumptions':[],'min_photons':0,'search_strategy':s.get('preferred_search_strategy','adaptive'),**a}
  a.pop('lock_conditions', None)
  oxygen_molecules=int(a.pop('oxygen_molecules',0) or 0)
  if s.get('preferred_search_strategy'):a['search_strategy']=s['preferred_search_strategy']
  material=(a.get('material') or '').strip().upper()
  molecular_only=not material
  current_draft=None;current=None
  if material=='CURRENT':
   from .drawing import visible_document,prepare_document
   current=confirmed_research_canvas(s) or visible_document(s)
   if current is None:raise ValueError('There is no current drawing to use as the research structure')
   try:current_draft=prepare_document(current)
   except (ValueError,TypeError,KeyError) as exc:raise ValueError('Current drawing needs repair: '+str(exc)) from exc
   if current_draft['pending']:raise ValueError('Current drawing needs clarification: '+', '.join(current_draft['pending']))
   source_draft=current_draft
  elif molecular_only:
   source_draft={}
  else:
   source_draft=s.get('material_draft') or {}
   if not (source_draft.get('repeat_smiles') or source_draft.get('model_inputs')):
    raise ValueError(f'Material {a.get("material")!r} has no defined structure. Define it with define_structure.')
  drawn=bool(current_draft) or (not molecular_only and material!='CURRENT' and bool(source_draft.get('model_inputs')))
  from .search_policy import search_limits
  light_limit=a['photons']
  if (not 0<=oxygen_molecules<=10 or a['min_photons']<0 or
      (light_limit is not None and not 0<=a['min_photons']<=light_limit)):raise ValueError('Invalid task bounds')
  # A light-driven question with no explicit depth needs room for a multi-absorption
  # sequence. The engine accepts any positive depth; 24 is this task builder's ceiling.
  if light_limit!=0 and a.get('depth') is None:a['depth']=24
  policy=search_limits(mode=a.get('stop_mode','min_paths'),path_count=a['path_count'],depth=a.get('depth'),timeout_enabled=a.get('timeout_enabled',False),timeout_seconds=a.get('timeout_seconds'))
  effective_depth=policy['depth']
  prior=s.get('intent');previous_depth=(prior.get('depth') or 12) if prior else None
  s.pop('search_resume_source',None);s.pop('search_resume_depth',None);s.pop('search_resume_paths',None)
  if prior and effective_depth>previous_depth:
   approved=s.get('approved_search_change',{})
   if not isinstance(approved,dict) or effective_depth>approved.get('depth',0):raise ValueError('Increasing depth requires user approval for that specific proposed limit; ask first')
  listed=_explicit_targets(a)
  if listed and (a.get('target_smiles') or a.get('target_smarts')):raise ValueError('Use either one target or the targets list')
  if a.get('target_smiles') and a.get('target_smarts'):raise ValueError('Choose either target_smiles or target_smarts')
  if a.get('mode')=='paths' and not listed and not (a.get('target_smiles') or a.get('target_smarts')):
   raise ValueError('A path search needs a target. For an explicitly untargeted network use mode=network with target_smiles=null.')
  target=None
  if not listed:
   target=({'smarts':a['target_smarts'],'scope':a['target_scope']} if a.get('target_smarts') else {'smiles':a.get('target_smiles'),'scope':a['target_scope']})
   spoken=(a.get('target_name') or '').strip()
   if not spoken:
    remembered=(s.get('research_intent') or {}).get('target')
    if isinstance(remembered,str) and remembered.strip() and remembered.strip() not in {a.get('target_smiles'),a.get('target_smarts')}:spoken=remembered.strip()
   if spoken:target['name']=spoken
   formula=molecular_formula(a.get('target_smiles'))
   if formula:target['formula']=formula
  if molecular_only:template={}
  elif drawn:template=deepcopy(source_draft['model_inputs'])
  elif source_draft.get('repeat_smiles'):template={'polymer':{'id':source_draft.get('name') or a.get('material'),'repeat_smiles':source_draft['repeat_smiles'],'minimum_repeats':source_draft.get('minimum_repeats',3),'atom_budget':180,'initial_active':'materialized'}}
  else:raise ValueError(f'Material {a.get("material")!r} has no defined structure. Define it with define_structure.')
  job={'schema_version':'mechanism-job-v1','mode':a.get('mode','paths'),'reactants':[],'constraints':{'via':a['via'],'ordered':a['ordered'],'scope':a['constraint_scope']},'conditions':{'allow_thermal':a.get('thermal', True),'max_photons':a['photons'],'enable_ionic':a.get('enable_ionic',False),'policy':'restricted_ions'},'search':{'depth':effective_depth,'budget':a['max_expanded_states'] or 2500,'beam':8,'family_cap':32,'local':16,'atom_limit':180,'max_paths':policy['max_paths'],'stop_after_paths':policy['stop_after_paths'],'time_budget_seconds':policy['time_budget_seconds'],'checkpoint_every':10,'min_photons':a['min_photons']}}
  if target is not None:job['target']=target
  if listed:job['targets']=listed
  if a.get('oxygen_reservoir'):
   job['conditions']['oxygen_reservoir']={'oxygen_term':a['oxygen_reservoir']}
  if 'gas_phase_pyrolysis' in a and a.get('gas_phase_pyrolysis') is not None:
   job['conditions']['gas_phase_pyrolysis']=a['gas_phase_pyrolysis']
  if a['search_strategy']!='adaptive':job['search']['strategy']=a['search_strategy']
  if a.get('endpoint'):job['endpoint']=deepcopy(a['endpoint'])
  if a.get('focus'):job['focus']=deepcopy(a['focus'])
  if job['mode']=='network':
   job.pop('target',None);job.pop('targets',None)
  for key in ('polymer','contexts','display_cutoffs'):
   if key in template:job[key]=deepcopy(template[key])
  if drawn:
   job['reactants']=deepcopy(template.get('reactants',[]))
   job['conditions']['enable_ionic']|=any(atom.get('charge') for atom in source_draft.get('atom_states',[]))
  if oxygen_molecules and any(r.get('oxygen_term') or r.get('smiles') in ('O=O','[O][O]') for r in a.get('reactants',[])):raise ValueError('Oxygen was supplied twice; use the explicit reactant inventory once')
  if oxygen_molecules:job['reactants'].append({'smiles':'[O][O]','count':oxygen_molecules,'role':'oxidant'})
  assumptions=[item.strip() for item in a.get('assumptions') or [] if isinstance(item,str) and item.strip()]
  if job['conditions'].get('gas_phase_pyrolysis') is True and not any('gas_phase_pyrolysis' in item or '热解' in item or 'pyrolys' in item.lower() for item in assumptions):
   assumptions.append('已启用高温热解通道（gas_phase_pyrolysis）。' if s.get('language','zh')!='en' else 'High-temperature pyrolysis channels are enabled (gas_phase_pyrolysis).')
  if assumptions:job['assumptions']=assumptions
  explicit=[{k:v for k,v in r.items() if v is not None} for r in a.get('reactants',[])]
  job['reactants'].extend(explicit)
  from rdkit import Chem
  for r in explicit:
   mol=Chem.MolFromSmiles(r['smiles'])
   if mol is None:raise ValueError('Invalid explicit reactant structure: '+r['smiles'])
   if r.get('oxygen_term') is not None and not (mol.GetNumAtoms()==2 and all(atom.GetAtomicNum()==8 and atom.GetFormalCharge()==0 for atom in mol.GetAtoms())):raise ValueError('oxygen_term is a neutral O2 term only. Omit it for superoxide [O-][O] and other reactants; their charge and radicals already define their identity.')
   if _charge_opens_ionic(mol):job['conditions']['enable_ionic']=True
  load_kernel()
  legacy=[rule for rule in (s.get('custom_rules') or []) if rule.get('kind') not in ('literature','user')]
  include=a.get('use_added_rules') is not False
  added_ids=a.get('added_rule_ids')
  added=[]
  if include:
   from disk_backend.src.rule_intake import enabled_engine_rules, engine_rules_for_ids
   snapshot=s.get('enabled_added_rule_ids')
   if isinstance(snapshot, list):
    added=engine_rules_for_ids(snapshot)
    if isinstance(added_ids, list):
     wanted=set(added_ids)
     added=[rule for rule in added if rule.get('id') in wanted]
   else:
    added=enabled_engine_rules(ids=added_ids if isinstance(added_ids,list) else None)
  chosen=legacy+added
  if chosen:job['custom_rules']=chosen
  job['include_added_rules']=bool(include and added)
  from disk_backend.src.mechanism_search import normalize_job
  from .step_check import open_ledger, species_view, available_oxygen_supply
  normalized=normalize_job(job)
  facts={}
  problem=target_element_problem(normalized,facts=facts)
  if problem:return {**facts,'validated':False,'formula':(normalized.get('target') or {}).get('formula') or molecular_formula((normalized.get('target') or {}).get('smiles')),'message':problem,'target':normalized.get('target')}
  initial=open_ledger(normalized)
  start_tokens=initial['session']['nodes'][initial['node_id']]['tokens']
  start_state={'state_id':'start','species':species_view(initial['network'],start_tokens)}
  if oxygen_supply:=available_oxygen_supply(initial):start_state['available_oxygen_supply']=oxygen_supply
  job=normalized;key=digest(job);directory=root/'searches'/key[:16];directory.mkdir(parents=True,exist_ok=True)
  if prior and effective_depth>previous_depth and s.get('job_path'):
   previous_job=read(s['job_path']);old_compare=deepcopy(normalize_job(previous_job));new_compare=deepcopy(normalized)
   old_compare['search'].pop('depth',None);new_compare['search'].pop('depth',None)
   old_checkpoint=Path(s['search_directory'])/'checkpoint.json.gz'
   if old_compare==new_compare and old_checkpoint.exists() and not (directory/'checkpoint.json.gz').exists():
    import shutil;shutil.copy2(old_checkpoint,directory/'checkpoint.json.gz');s['search_resume_depth']=effective_depth;s['search_resume_source']=str(old_checkpoint)
  write(directory/'job.json',job)
  if s.get('job_path') or s.get('result_path'):
   s.setdefault('task_history',[]).append({'job_path':s.get('job_path'),'result_path':s.get('result_path'),'search_structure':s.get('search_structure')})
  if current_draft:s['search_structure']={'reference':digest(current),'structure_sha256':current_draft['structure_sha256'],'drawing_document':deepcopy(current)}
  else:s.pop('search_structure',None)
  s.pop('inspection',None);write(root/'verification.json',{'status':'pending'})
  s.pop('result_path',None);s.pop('confirmed_task_digest',None);s.pop('verified_signatures',None);s.pop('verified_job_digest',None);s.pop('route_check',None)
  s.update(intent=a,job_path=str(directory/'job.json'),search_directory=str(directory),search_summary=None,review=None,approved_search_change=False,search_goal_text=s.get('last_user_text'))
  s['task_digest']=digest(job)
  s.pop('current_mixture',None);s.pop('selected_intermediate',None)
  _save_current_mixture(s,start_state['species'],call_id=call_id,oxygen_supply=start_state.get('available_oxygen_supply'))
  if s.get('require_task_review'):s['task_review_pending']=True
  if molecular_only:structure_source='molecular_reactants'
  elif current_draft:structure_source='current_drawing'
  elif source_draft.get('kind')=='explicit_context':structure_source='explicit_context'
  elif source_draft.get('repeat_smiles'):structure_source='described_repeat'
  else:structure_source='saved_drawing'
  built={'task_digest':key,'validated':True,'initial_state':start_state,'structure_source':structure_source,'target':normalized.get('target'),'conditions':normalized['conditions'],'reactants':normalized['reactants'],'search':normalized['search'],'assumptions':a['assumptions'],'no_reference_intermediate_seeds':not a['via'] and not a['ordered'],'next_action':('Give a brief route hypothesis and check its first step with verify_step.')}
  if normalized.get('targets'):built['targets']=normalized['targets']
  if normalized.get('focus'):built['focus']=normalized['focus']
  return {**facts,**built}
 if name=='continue_search':
  if not s.get('intent') or not s.get('search_directory'):raise ValueError('No saved search to continue')
  if (a.get('resume_requested') is True or a.get('task_digest') is not None) and a.get('task_digest')!=s.get('task_digest'):
   raise ValueError('Use the current task_digest for continuation')
  deferred=_route_fallback(s,name,a)
  if deferred:return deferred
  prior_attempt=next((entry.get('result') for entry in reversed(list(s.get('journal',{}).values()))
   if entry.get('tool')=='continue_search' and entry.get('status')=='complete'
   and entry.get('completed_at',0)>=s.get('turn_started',0)
   and (entry.get('result') or {}).get('task_used')==s.get('task_digest')
   and not (entry.get('result') or {}).get('error')),None)
  if prior_attempt is not None:
   return {**prior_attempt,'reused':True,'executed':False,'task_changed':False}
  old_search=read(s['job_path'])['search'];old=old_search['depth'];approved=s.get('approved_search_change',{})
  if not isinstance(approved,dict):approved={}
  if a.get('resume_requested') is True:
   approved={**approved,'depth':a.get('depth') or old,'stop_after_paths':a.get('path_count') or old_search['stop_after_paths']}
  a={**a,'depth':a.get('depth') or old}
  if a['depth']>old and (not isinstance(approved,dict) or a['depth']>approved.get('depth',0)):raise ValueError('Ask the user to approve this depth before continuation')
  requested_paths=a.get('path_count') or old_search['stop_after_paths']
  if requested_paths>old_search['stop_after_paths'] and requested_paths>approved.get('stop_after_paths',0):raise ValueError('The increased path count must be explicitly requested or approved')
  checkpoint=Path(s['search_directory'])/'checkpoint.json.gz'
  if s.get('selected_intermediate') or not checkpoint.exists():
   signatures=s.get('verified_signatures') or []
   job=read(s['job_path'])
   if not signatures or s.get('verified_job_digest')!=digest(job):
    return {'status':'deferred','reason':'no_resumable_state','task_changed':False,
            'next_action':('There is neither a search checkpoint nor a verified prefix. Check a first step without rebuilding this task.')}
   return _search_from_verified_prefix(root,s,job,signatures,a,call_id)
  s['search_resume_paths']=requested_paths
  s['search_resume_depth']=a['depth'];s['search_resume_source']=str(checkpoint);s['search_force_resume']=True
  s['task_review_pending']=False
  return execute(root,s,'search_paths',{},call_id+'_search')
 if name=='submit_mechanism':
  from disk_backend.src.material_pool import pool_on as _pool_on
  reason=('This tool does not output a figure. The engine shows the verified structures of every accepted step itself. '
          'When the question is answered, call summarize_step for each accepted step, then write the text explanation. n is unchanged.')
  view=_pool_on(s).complete()
  return {'status':'rejected','reason_code':'figure_is_shown_by_engine','reason':reason,'message':reason,
          'problems':[{'code':'figure_is_shown_by_engine','field':'submit','actual':True,'expected':False,'message':reason}],
          'pool':view,'n':s.get('n') or 1,'pool_established':view['established'],
          'next_action':reason}
 if name=='withdraw_steps':
  return _withdraw_steps(s,a,call_id)
 if name=='verify_step':
  from .pool_step import check_written_step
  from disk_backend.src.material_pool import pool_on as _pool_on, pool_to_store as _pool_to_store
  pool_before=_pool_to_store(_pool_on(s))
  decision=a.get('rearrangement_decision')
  pending=s.get('pending_step')
  if decision is None:
   # check_steps: a step whose rule passes waits for the rearrangement decision; nothing is committed yet.
   outcome=check_written_step(s,{'rule_id':a.get('rule_id'),'atom_roles':a.get('atom_roles')})
   outcome.pop('pool_store',None)
   if outcome.get('status')=='accepted':
    s['pending_step']={'n':outcome.get('n') or 1,'call_id':call_id,'rule_id':outcome.get('rule_id'),'atom_roles':outcome.get('atom_roles')}
    outcome['status']='waiting_for_rearrangement_decision'
    _attach_step_facts(s,outcome)
    outcome['pool']=_pool_on(s).complete()
    outcome.pop('next_action',None)
   return outcome
  proposal={'rule_id':a.get('rule_id'),'atom_roles':a.get('atom_roles'),'committed':True}
  if decision=='rearrange':proposal['electron_rearrangement']=a.get('electron_rearrangement')
  outcome=check_written_step(s,proposal)
  store=outcome.pop('pool_store',None)
  outcome['rearrangement_decision']=decision
  if decision=='none_needed':outcome['reason_no_rearrangement']=a.get('reason')
  if pending:outcome['rule_checked_call_id']=pending.get('call_id')
  if outcome.get('status')!='accepted':
   outcome['step_still_waiting']=True
  if outcome.get('status')=='accepted' and store is not None:
   _attach_step_facts(s,outcome)
   # With expert notes on, an isolated reviewer reads this step once the rearrangement decision is
   # accepted, before the step is committed: outcome['n'], outcome['before'] and outcome['after'] are
   # this step's final (post-rearrangement) values, the exploration log and the session pool are still
   # those before the step, and the post-step outcome['pool'] is left out. An objection rejects the step:
   # nothing is committed and no step is left waiting.
   from .notes_review import review
   objection,review_record=review(s,{k:v for k,v in outcome.items() if k!='pool'},a.get('justification'))
   if review_record is not None:
    # The reviewer's dry runs, reasoning and reply are kept for audit; the main model's receipt does not carry them.
    s.setdefault('journal',{}).setdefault(call_id,{})['expert_notes_review_record']=review_record
    record(root,'expert_notes_review',{'call_id':call_id,**review_record})
   if objection is not None:
    s.pop('pending_step',None)
    view=_pool_on(s).complete()
    message=('The expert-notes review rejected this step; expert_notes_review says why. The pool and n are unchanged, '
             'and no step is waiting. Follow the expert note, or, if this step genuinely matches what the user asked for or is chemically warranted anyway, '
             'submit it again with check_steps and give that reason in justification of decide_rearrangement.')
    return {**{k:v for k,v in outcome.items() if k not in ('pool','status','next_action')},
            'status':'rejected','reason_code':'expert_notes_review','reason':message,'message':message,
            'expert_notes_review':objection,
            'problems':[{'code':'expert_notes_review','field':None,'actual':outcome.get('rule_id'),'expected':None,'message':objection}],
            'pool':view,'n':s.get('n') or 1,'pool_established':view['established']}
   s.pop('pending_step',None)
   step=outcome.get('n') or 1
   s.setdefault('exploration_log',[]).append({'kind':'step','step':step,'call_id':call_id,
       'rule_id':outcome.get('rule_id'),'atom_roles':outcome.get('atom_roles'),
       'rearrangement_decision':decision,
       **({'electron_rearrangement':outcome['electron_rearrangement']['requested']} if outcome.get('electron_rearrangement') else {}),
       **({'reason':a.get('reason')} if decision=='none_needed' else {}),
       'pool_before':pool_before})
   outcome['accepted_step']=step
   s['material_pool']=store
   s['n']=(outcome.get('n') or 1)+1
   s.pop('exploration_handed_back',None)
   outcome['n']=s['n']
   outcome['pool']=_pool_on(s).complete()
  return outcome
 if name in ('verify_step','search_gap'):
  if not s.get('job_path'):
   _prepare_job_from_defined_structure(root,s,call_id)
  from .step_check import check_step, ledger_for, run_gap, available_oxygen_supply
  start=name=='verify_step' and a.get('state_id')=='start'
  job=read(s['job_path']);job_digest=digest(job)
  if start or s.get('verified_job_digest') not in (None,job_digest):
   from .intermediate_selection import remember_prefix
   remember_prefix(s);s.pop('selected_intermediate',None);s['verified_signatures']=[]
  from search_observer import tool_time_budget, truncation_note
  with tool_time_budget():
   ledger=ledger_for(s['search_directory'], job, s.get('verified_signatures') or [], start=start)
   if ledger.get('replay_truncated'):
    return {'status':'truncated','truncated':True,'truncation_note':truncation_note(),'reason_code':'replay_time_bound',
            'reason':'Replay reached the time budget before the verified prefix was restored.'}
   s['verified_job_digest']=job_digest
   outcome=check_step(ledger, a) if name=='verify_step' else run_gap(ledger, a.get('target_smiles'), a.get('depth') if a.get('depth') is not None else 2, a.get('budget'))
   if name=='verify_step' and outcome.get('status')=='rejected' and outcome.get('reason_code') in ('no_matching_rule','no_enumerated_event'):
    from .step_check import condition_reasons
    extra=condition_reasons(job,s.get('verified_signatures') or [],a)
    if extra:
     outcome['reasons']=extra+[row for row in outcome.get('reasons') or [] if row.get('code') not in ('no_matching_rule','no_enumerated_event')]
     outcome.update(reason_code=extra[0]['code'],message=extra[0]['message'],reason=extra[0]['message'])
    # restore the live ledger for this task after the diagnosis
    ledger=ledger_for(s['search_directory'], job, s.get('verified_signatures') or [], start=start)
  if name=='verify_step' and outcome.get('status')=='accepted':
   s.setdefault('verified_signatures', []).append(outcome.pop('signature'))
  if name=='search_gap':
   s.setdefault('verified_signatures', []).extend(outcome.pop('signatures', []))
  node=ledger['session']['nodes'][ledger['node_id']]
  if outcome.get('state'):
   _save_current_mixture(s,outcome['state'],photons=node['photons'],call_id=call_id,oxygen_supply=available_oxygen_supply(ledger))
   if name=='verify_step' and a.get('resonance_form') is not None:
    from .step_check import redraw_species
    outcome['state']=redraw_species(outcome['state'], a.get('resonance_form'))
  elif start:
   from .step_check import species_view
   _save_current_mixture(s,species_view(ledger['network'],node['tokens']),photons=node['photons'],call_id=call_id,oxygen_supply=available_oxygen_supply(ledger))
  if outcome.get('state') and s.get('verified_signatures'):
   from .intermediate_selection import remember_prefix
   outcome['prefix_digest']=remember_prefix(s)
  outcome=_with_task_conditions(s,outcome)
  recorded=outcome.pop('result', None)
  if name=='verify_step':
   recorded=None
  if recorded and recorded.get('paths'):
   from polymer_pathway_ui.common import load_result, save_search_result
   directory=Path(s['search_directory'])
   if selected:=s.get('selected_intermediate'):
    from .intermediate_selection import remember_result
    remember_result(s)
    directory=Path(root)/'branches'/digest({'selection':selected,'call_id':call_id})[:16]
   target=save_search_result(recorded, directory)
   s['result_path']=str(target)
   s['search_summary']={'path_count':len(recorded['paths']),'stop_reason':recorded.get('stop_reason'),'depth_limit':recorded['job']['search']['depth'],'requested_path_count':len(recorded['paths']),'checkpoint_exists':False,'result_path':str(target),'source':'verified_steps'}
   saved=load_result(target)
   verification=verified_paths(root, s, load_kernel(), saved)
   outcome['recorded_path']=True
   outcome['candidates']=compact_paths(saved)
   outcome['verification']={k:verification[k] for k in ('status','events_verified','transitions_verified','paths_replayed') if k in verification}
  return outcome
 api=load_kernel()
 if name=='search_paths':
  if s.get('selected_intermediate'):
   return {'status':'deferred','reason':'selected_intermediate_active','task_changed':False,
           'next_action':('Keep the selected state. Verify the next step, or use continue_search only if the user asks for a search.')}
  if s.get('task_review_pending'):
   confirm_task(s,a.get('task_digest') or s.get('task_digest'),source='user_search_request')
  if not s.get('job_path'):
   _prepare_job_from_defined_structure(root,s,call_id)
  from polymer_pathway_ui.common import load_result, save_search_result, stored_result_path
  directory=Path(s['search_directory']);target=stored_result_path(directory);checkpoint=directory/'checkpoint.json.gz'
  cached=load_result(target) if target.exists() else None
  verification_inside=None
  if cached and cached.get('stop_reason')!='user_stopped' and not s.get('search_force_resume'):result=cached;reused=True
  else:
   from .provider import stop_check,emit
   def halt():
    check=stop_check.get();return bool(check and check())
   def progress(info):
    emit('search_progress',elapsed_seconds=info.get('elapsed_seconds'),expanded=info.get('expanded'),candidate_paths=info.get('candidate_paths'),depth=info.get('depth'),stop_reason=info.get('stop_reason'))
   watch={'progress_callback':progress,'stop_requested':halt}
   if read(s['job_path'])['search'].get('strategy')=='goal_directed':
    from .goal_selector import make_branch_selector
    watch['branch_selector']=make_branch_selector(goal_text=s.get('search_goal_text'),language=s.get('language','zh'))
   from search_observer import tool_time_budget
   with tool_time_budget():
    if checkpoint.exists():
     s['search_resume_source']=str(checkpoint)
     result=api.resume_task(str(checkpoint),storage='memory',**{**({'depth':s['search_resume_depth']} if s.get('search_resume_depth') else {}),**({'stop_after_paths':s['search_resume_paths']} if s.get('search_resume_paths') else {}),**watch})
    else:result=api.run_task(read(s['job_path']),storage='memory',db_path=str(checkpoint),**watch)
    target=save_search_result(result, directory);reused=False
   if result.get('stop_reason')!='user_stopped':
    with tool_time_budget():
     verification_inside=verified_paths(root,s,api,load_result(target))
  s.pop('search_force_resume',False)
  write(s['job_path'],result['job']);s['intent']['depth']=result['job']['search']['depth'];s['intent']['path_count']=s.get('search_resume_paths',s['intent']['path_count']);s['task_digest']=digest(result['job'])
  s['result_path']=str(target);s['search_summary']={'path_count':len(result.get('paths',[])),'stop_reason':result.get('stop_reason'),'truncation_diagnostics':result.get('truncation_diagnostics'),'depth_limit':s['intent'].get('depth') or 12,'stop_mode':s['intent'].get('stop_mode','min_paths'),'requested_path_count':s['intent']['path_count'],'timeout_enabled':bool(s['intent'].get('timeout_enabled',False)),'checkpoint_exists':checkpoint.exists(),'result_path':str(target),'reused':reused,'continued_from_checkpoint':s.get('search_resume_source')}
  data=load_result(target)
  from .provider import stop_check
  check=stop_check.get()
  if result.get('stop_reason')=='user_stopped' or (check and check()):
   s.pop('inspection',None);verification={'status':'pending'};write(root/'verification.json',{**verification,'result_sha256':digest(data)})
  elif verification_inside is not None:
   verification=verification_inside
  else:
   from search_observer import tool_time_budget
   with tool_time_budget():
    verification=verified_paths(root,s,api,data)
  summary={**s['search_summary'],'mode':data['job']['mode'],'candidates':compact_paths(data),'verification':{k:verification[k] for k in ('status','events_verified','transitions_verified','paths_replayed') if k in verification}}
  if result.get('stop_reason')=='wall_time_budget' or verification.get('status')=='truncated':
   from search_observer import TOOL_TIME_BUDGET_SECONDS, truncation_note
   job_limit=(result.get('job') or {}).get('search',{}).get('time_budget_seconds')
   seconds=TOOL_TIME_BUDGET_SECONDS if job_limit is None else min(job_limit, TOOL_TIME_BUDGET_SECONDS)
   summary['truncation_note']=result.get('truncation_note') or verification.get('truncation_note') or truncation_note(seconds)
   summary['truncated']=True
  if data['job']['mode']=='network':summary['network_summary']=compact_network(data)
  from .mechanism_submission import unstored_search_note
  note=unstored_search_note(data.get('path_storage_trace'), stored=bool(data.get('paths')),
                            start_matches=data.get('target_already_present'))
  return _with_task_conditions(s, {**summary, **note} if note else summary)
 if name=='inspect_paths':
  from disk_backend.src.material_pool import pool_on as _pool_on
  view=_pool_on(s).complete()
  reason=('This tool does not list pathways or legal events. Read the complete pool from the latest tool receipt. Write step n and hand it to check_steps. n is unchanged.')
  return {'status':'rejected','reason_code':'pathways_are_not_listed','reason':reason,'message':reason,
          'problems':[{'code':'pathways_are_not_listed','field':'what','actual':'paths','expected':'do not call',
                       'message':reason}],
          'pool':view,'n':s.get('n') or 1,'pool_established':view['established'],
          'next_action':reason}
  view=a.get('view','summary');saved=None;source=s.get('result_path')
  if a.get('previous_hit'):
   for entry in sorted(s.get('journal',{}).values(),key=lambda item:item.get('completed_at',0),reverse=True):
    receipt=entry.get('result') or {}
    if entry.get('tool') in ('search_paths','continue_search') and receipt.get('candidates') and receipt.get('verification',{}).get('status')=='passed':
     saved=receipt;source=saved['result_path'];break
   if saved is None:return {'status':'unavailable','reason':'no_previous_verified_hit','source':'previous_hit'}
  if not source or not Path(source).is_file():
   return {'status':'unavailable','reason':'no_saved_search_result','source':'current_result'}
  data=read(source)
  if saved and view=='summary':return {**saved,'candidates':compact_paths(data),'from_saved_search':True,'input_ledger':data.get('input_ledger',[])}
  if saved:verification=saved['verification']
  else:
   from search_observer import tool_time_budget
   with tool_time_budget():
    verification=verified_paths(root,s,api,data)
  budget_note={'truncation_note':verification['truncation_note'],'truncated':True} if verification.get('truncation_note') else {}
  if view=='local_structure':
   last=s.get('last_structure_event') or {}
   result_digest=digest(data) if saved else s['inspection']['result_sha256']
   last_id=last.get('event_id') if last.get('result_sha256')==result_digest else None
   detail=inspect_local_event(data,a,last_id,s.get('language','zh'))
   if detail.get('event_id'):
    s['last_structure_event']={'event_id':detail['event_id'],'result_sha256':result_digest}
   return {**budget_note,'local_structure':detail,'verification':{'status':verification['status']}}
  if view=='bond_changes':
   from .reporting import bond_change_report
   reply=bond_change_report(data,event_id=a.get('event_id'),atom_maps=a.get('atom_maps'),rule_id=a.get('rule_id'),language=s.get('language','zh'))
   return {**budget_note,'reply':reply,'verification':{'status':verification['status']}}
  if view=='oxygen_fate':
   from .oxygen_flow import oxygen_flow
   return {**budget_note,'oxygen_flow':oxygen_flow(data),'verification':{'status':verification['status']}}
  return {**budget_note,'paths':compact_paths(data),'network_summary':compact_network(data),'verification':{k:verification[k] for k in ('status','events_verified','transitions_verified','paths_replayed') if k in verification},'input_ledger':data['input_ledger']}
 if name=='review_paths':
  from disk_backend.src.material_pool import pool_on as _pool_on
  view=_pool_on(s).complete()
  if view['established']:
   reason=('This tool does not output a figure and does not record a pathway. The engine shows the verified structures of every accepted step itself. '
           'When the question is answered, call summarize_step for each accepted step, then write the text explanation. n is unchanged.')
   return {'status':'rejected','reason_code':'figure_is_shown_by_engine','reason':reason,'message':reason,
           'problems':[{'code':'figure_is_shown_by_engine','field':'review_paths','actual':True,'expected':'summarize_step',
                        'message':reason}],
           'pool':view,'n':s.get('n') or 1,'pool_established':True,'next_action':reason}
  if not s.get('result_path'):raise ValueError('Run search first')
  data=read(s['result_path'])
  if data['job']['mode']=='network':
   verified_paths(root,s,api,data)
   s['review']={**a,'selected_ranks':[],'report':a['report'],'raw_report':a['report']}
   return {'review_saved':True,'selected_ranks':[],'report':a['report'],'report_format':2}
  count=s.get('search_summary',{}).get('path_count',0);ranks=a['selected_ranks']
  if sorted(set(ranks))!=ranks or any(x<1 or x>count for x in ranks):raise ValueError('Select actual paths in original rank order')
  verification=verified_paths(root,s,api,data)
  summary=authored_summary(s,data,a['report']) if ranks and verification.get('status')=='passed' else {}
  s['review']={**a,'report':a['report'],'raw_report':a['report'],**summary}
  return {'review_saved':True,'selected_ranks':ranks,'report':a['report'],'report_format':2}
 if name=='report_infeasible':
  reason=str(a.get('reason') or '').strip()
  if not reason:raise ValueError('Tell the human why this exploration is stopping.')
  s['question']=None;s['status']='not_achievable';s['report']=reason;s['exploration_handed_back']=True
  return {'status':'not_achievable','reason':reason,'report':reason,
          'message':'The exploration stopped. The dialog is handed back to the human. Do not start another round unless the human asks.'}
 if name=='request_user_decision':
  summary=s.get('search_summary') or {};inspection=s.get('inspection') or {}
  if (summary.get('path_count')==0 and summary.get('stop_reason') not in (None,'user_stopped')
      and inspection.get('verified_at',0)>=s.get('turn_started',float('inf'))
      and inspection.get('verification',{}).get('status')=='passed' and s.get('result_path')):
   data=read(s['result_path'])
   if data['job']['mode']=='paths' and not data.get('paths') and inspection.get('result_sha256')==digest(data):
    report=('本次按指定范围搜索，未找到符合条件的路径。' if s.get('language','zh')=='zh' else 'No pathway meeting the requested conditions was found within this search.')
    if a.get('question'):report+='\n\n'+a['question']
    s.update(question=None,status='no_hit',report=report)
    return {'status':'no_hit','report':report}
  if len(a['options'])==1:raise ValueError('Use a free-text question or at least two meaningful choices')
  s['question']={'id':'q_'+digest([call_id,a])[:12],**a};s['status']='waiting_user';return s['question']
 raise ValueError("Unknown generation tool")

def compact_species(network,tokens):
 from rdkit import Chem
 from disk_backend.src.chemical_state import parse_molecule
 from .drawing import _comparison_mol
 rows=[]
 for token in tokens:
  graph=network.graph(token);mol=Chem.Mol(graph) if isinstance(graph,Chem.Mol) else parse_molecule(graph)
  descriptor=network.descriptor(token)
  rows.append({'token':token,'mapped_smiles':Chem.MolToSmiles(mol) if mol is not None else None,'smiles':Chem.MolToSmiles(_comparison_mol(mol),isomericSmiles=True) if mol is not None else None,'kind':descriptor.get('kind'),'oxygen_term':descriptor.get('term')})
 return rows

def recorded_event_id(events,event):
 from disk_backend.src.mechanism_search import _digest
 key=_digest(event)
 if key in events:return key
 # An externally annotated event can retain its original stable ID.
 return next((saved_id for saved_id,saved in events.items() if saved==event),None)


def inspect_local_event(result,selection,last_id=None,language='zh'):
 from .local_structure import LocalStructure
 zh=language!='en'
 def error(cn,en):raise ValueError(cn if zh else en)
 reader=LocalStructure(result)
 events=result['network']['events']
 physical={key:event for key,event in events.items() if event.get('physical_event',True)}
 event_id=selection.get('event_id')
 rank=selection.get('path_rank');step=selection.get('step_number')
 maps=selection.get('atom_maps') or [];family=selection.get('rule_id')
 if rank is not None or step is not None:
  if event_id is not None or rank is None or step is None:
   error('请选择事件，或同时给出路径和化学步骤编号。','Choose an event, or give both the path and chemical step numbers.')
  paths=result.get('paths',[])
  if not 1<=rank<=len(paths):error('结果中没有该编号的路径。','No saved path has that rank.')
  steps=[e for e in paths[rank-1]['steps'] if e.get('physical_event',True)]
  if not 1<=step<=len(steps):error('该路径中没有这个化学步骤。','This path has no such chemical step.')
  event_id=recorded_event_id(physical,steps[step-1])
  if event_id is None:error('该步骤未关联到保存的事件。','This step has no matching saved event.')
 if event_id=='last':
  if not last_id:error('这个结果尚未选中过单个事件。','No single event has been inspected in this result yet.')
  event_id=last_id
 if event_id is not None:
  if event_id not in physical:
   value=str(event_id)
   if value.isdecimal() and 1<=int(value)<=len(physical):
    event_id=list(physical)[int(value)-1]
   elif isinstance(event_id,int):
    error('没有这个编号的化学事件。','No saved chemical event has that number.')
   else:
    matches=[key for key in physical if key.startswith(value)] if value else []
    if not matches:error('没有找到这个化学事件。','No saved chemical event matches this ID.')
    if len(matches)>1:error('该编号匹配多个事件，请使用更长的编号。','The prefix is ambiguous. Use a longer event ID.')
    event_id=matches[0]
  event=physical[event_id]
  if family and family not in (event.get('rule_id'),event.get('family')):error('这个事件与指定反应族不符。','The selected event does not match that reaction family.')
  detail=reader.event(event,atom_maps=maps or None,details=True)
  return {'event_id':event_id,'family':event.get('family'),**detail}
 if not maps and not family:
  error('请给出要看的事件、路径步骤、改动的原子或反应族。','Choose an event, path step, changed atoms or a reaction family.')
 matches=[]
 wanted=set(maps)
 for key,event in physical.items():
  if family and family not in (event.get('rule_id'),event.get('family')):continue
  indices=event.get('source_atom_maps',[])
  changed={indices[i] for edit in event.get('physical_edits',[]) for i in edit['atoms']}
  for edit in event.get('radical_edits',[])+event.get('charge_edits',[]):
   changed.add(edit['map'] if 'map' in edit else indices[edit['atom']])
  if wanted<=changed:matches.append((key,event))
 if len(matches)==1:
  key,event=matches[0]
  return {'event_id':key,'family':event.get('family'),**reader.event(event,atom_maps=maps or None,details=True)}
 return {'match_count':len(matches),'matching_events':[
  {'event_id':key,'family':e.get('family'),**reader.event(e)} for key,e in matches[:12]]}


def compact_network(result):
 from disk_backend.src.mechanism_io import _network
 from .local_structure import LocalStructure
 reader=LocalStructure(result)
 network=_network(result);data=result['network'];events=[(key,e) for key,e in data['events'].items() if e.get('physical_event',True) is not False]
 transitions={}
 for transition in data['transitions']:transitions.setdefault(transition['event'],transition)
 families={}
 for index,(key,event) in enumerate(events,1):families.setdefault(event.get('family') or event['rule_id'],[]).append((index,key,event))
 selected=[]
 while len(selected)<12:
  added=False
  for group in families.values():
   if group and len(selected)<12:selected.append(group.pop(0));added=True
  if not added:break
 samples=[]
 for index,key,event in selected:
  transition=transitions.get(key,{})
  samples.append({**{k:event.get(k) for k in ('rule_id','family','event_kind','physical_edits','radical_edits','charge_edits','source_atom_maps','evidence','photons')},'recorded_index':index,'event_id':key,**reader.event(event),'reactants':compact_species(network,event.get('reactant_tokens',[])),'products':compact_species(network,event.get('product_tokens',[])),'source_mixture':transition.get('source'),'target_mixture':transition.get('target')})
 summary={'mode':result['job']['mode'],'mixtures':len(data['mixtures']),'events':len(data['events']),'chemical_events':len(events),'rule_families':sorted(set(e.get('family',e['rule_id']) for e in data['events'].values())),'sample_events':samples,'sampled':len(events)>len(samples),'sampling':'round_robin_reaction_families'}
 if summary['mode']=='network':
  from .oxygen_flow import oxygen_flow
  flow=oxygen_flow(result)
  if flow['oxygen_inputs']:summary['oxygen_flow']=flow
 return summary

def compact_paths(result):
 from disk_backend.src.mechanism_io import _network
 from disk_backend.src.chemical_state import parse_molecule
 from rdkit import Chem
 from .local_structure import LocalStructure
 network=_network(result);paths=[]
 reader=LocalStructure(result);events=result['network']['events']
 for i,path in enumerate(result.get('paths',[])[:10],1):
  graph=network.graph(path['target_token']);mol=Chem.Mol(graph) if isinstance(graph,Chem.Mol) else parse_molecule(graph)
  target_maps=[a.GetAtomMapNum() for a in mol.GetAtoms() if a.GetAtomMapNum()]
  origins={str(m):result.get('atom_provenance',{}).get(str(m)) for m in target_maps}
  steps=[];number=0
  for e in path['steps']:
   item={k:e.get(k) for k in ('rule_id','family','event_kind','physical_event','radical_edits','charge_edits','source_atom_maps','reactant_tokens','product_tokens','evidence','photons','oxygen_required_term','site_maps')}
   item.update(reactants=compact_species(network,e.get('reactant_tokens',[])),products=compact_species(network,e.get('product_tokens',[])),
               mapped_bond_changes=[{'atom_maps':[e['source_atom_maps'][x] for x in edit['atoms']],'before':edit['before'],'after':edit['after']} for edit in e.get('physical_edits',[])])
   if e.get('physical_event',True):
    number+=1
    detail=reader.event(e,details=True)
    item.update(event_id=recorded_event_id(events,e),step_number=number,**detail,atom_roles=_atom_roles(detail.get('atoms')))
   steps.append(item)
  row={'rank':i,'path_digest':digest(path),'target_atom_origins':origins,'target_smiles':result['job'].get('target',{}).get('smiles'),'target_smarts':result['job'].get('target',{}).get('smarts'),'photons':path.get('photons'),'target_dependency':path.get('target_dependency'),'steps':steps}
  if result['job'].get('targets'):
   row['targets']=[{key:spec.get(key) for key in ('name','smiles','smarts','mode') if spec.get(key) is not None} for spec in result['job']['targets']]
   row['target_matches']=[{'mode':item.get('mode'),'smiles':(item.get('spec') or {}).get('smiles'),'smarts':(item.get('spec') or {}).get('smarts'),'present':item.get('token') in path.get('final_tokens',[])} for item in path.get('target_matches') or []]
  paths.append(row)
 return paths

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
    for a,actual in zip([a for a in view['atoms'] if a['element']!='*'],facts['atom_states']):a['attached_hydrogens']=actual['hydrogens']
   except (ValueError,TypeError,KeyError) as exc:view['drawing_issue']=str(exc)
  return view
 draft=s.get('material_draft') or {};proposal=s.get('drawing_proposal')
 research={'name':draft.get('name'),'confirmed':bool(draft.get('confirmed')),'structure_sha256':draft.get('structure_sha256'),'mapped_smiles':draft.get('mapped_smiles') or draft.get('repeat_smiles'),'structure':document(s.get('drawing_document'))}
 execution=None
 if s.get('job_path') and Path(s['job_path']).is_file():
  job=read(s['job_path']);polymer=job.get('polymer_definition',job.get('polymer')) or {}
  execution={'mode':job.get('mode'),
   'polymer_context_count':len(job.get('contexts') or []),
   'inputs':[{k:row[k] for k in ('smiles','count','role','oxygen_term') if k in row}
             for row in (job.get('reactants') or []) if isinstance(row,dict)],
   'target':job.get('target'),**({'targets':job['targets']} if job.get('targets') else {}),'endpoint':job.get('endpoint'),
   'conditions':{k:v for k,v in (job.get('conditions') or {}).items()
                 if k in ('allow_thermal','max_photons','enable_ionic','oxygen_reservoir','gas_phase_pyrolysis')},
   'search_limits':{k:v for k,v in (job.get('search') or {}).items()
                    if k in ('depth','budget','min_photons','stop_after_paths','time_budget_seconds')}}
  recorded=s.get('search_structure') or {};recorded_structure=document(recorded.get('drawing_document'))
  research={'name':(s.get('intent') or {}).get('material') or polymer.get('id'),'confirmed':None,
            'structure_sha256':recorded.get('structure_sha256'),
            'mapped_smiles':(recorded_structure or {}).get('mapped_smiles') or polymer.get('repeat_smiles'),
            'structure':recorded_structure}
 from .drawing import visible_document
 current=document(visible_document(s))
 if current is not None and not proposal and s.get('drawing_assistance_issues'):
  current['saved_draft_issues']=deepcopy(s['drawing_assistance_issues'])
 checked_facts=None
 if s.get('result_path') and s.get('inspection',{}).get('verification',{}).get('status')=='passed':
  data=read(s['result_path'])
  if s['inspection'].get('result_sha256')==digest(data) and data.get('paths'):
   from .reporting import pathway_report
   checked_facts=pathway_report(data,list(range(1,min(len(data['paths']),5)+1)),s.get('language','zh'))
 if current and current.get('atoms'):
  from .drawing import inspect_structure
  try:current['verified_description']=inspect_structure(s,'atoms',[])['reply']
  except ValueError:pass
 from disk_backend.src.material_pool import pool_on
 pool=pool_on(s).complete()
 recent=[]
 for cid,entry in sorted(((cid,e) for cid,e in (s.get('journal') or {}).items() if e.get('status')=='complete'),
                         key=lambda item:item[1].get('completed_at') or 0)[-4:]:
  recent.append(_pool_receipt_glance(cid,entry))
 return {('当前可见画布' if zh else 'Visible canvas'):current,
         ('尚未采用的建议' if zh else 'Unadopted proposal'):({'structure':document(proposal['document']),'actual_structure':proposal.get('actual_structure'),'completion_required':proposal.get('pending',[])} if proposal else None),
         ('已确定的条件和物料供给' if zh else 'Conditions and supply already set'):{k:v for k,v in (s.get('model_conditions') or {}).items() if k!='enable_ionic'},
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
 if result.get('pool') is not None:
  return {k:v for k,v in result.items() if k not in ('job_path','result_path','search_directory')}
 if result.get('error') or result.get('status') in ('deferred','interrupted'):return result
 if name in ('propose_drawing_edit','resolve_drawn_structure'):
  proposal=result.get('proposal') or {}
  return {k:v for k,v in {'status':result.get('status'),'actual_structure':result.get('actual_structure') or proposal.get('actual_structure'),'reference':result.get('reference'),'completion_required':result.get('completion_required',[]),'changes':result.get('changes') or proposal.get('changes'),'next_action':result.get('next_action')}.items() if v is not None}
 if name in ('search_paths','continue_search','inspect_paths'):
  def label(edge):
   family=edge.get('family') or edge.get('rule_id','').split('.')[-1].replace('_',' ')
   try:
    from disk_backend.src.rule_object import find_rule
    entry=find_rule(edge.get('rule_id') or '') or find_rule(family) or {}
    return ((entry.get('display') or {}).get(language) or {}).get('name') or family
   except (FileNotFoundError,KeyError,ImportError):return family
  def site_changes(step):
   parts=[]
   for bond in step.get('center') or []:
    atoms=bond.get('atoms') or []
    labels=[f"{atom.get('element')}{atom.get('map')}" for atom in atoms if isinstance(atom,dict)]
    if len(labels)==2:
     parts.append(f"{labels[0]}—{labels[1]} {bond.get('before')}→{bond.get('after')}")
   for change in step.get('electronic_changes') or []:
    atom=change.get('atom') or {}
    parts.append(f"{atom.get('element')}{atom.get('map')} {change.get('kind')} {change.get('before')}→{change.get('after')}")
   return parts
  def paths(items):
   rows=[]
   for path in items:
    steps=[]
    for e in path.get('steps',[]):
     step={k:e[k] for k in ('event_id','step_number','center','electronic_changes','photons','oxygen_required_term') if k in e and e[k] is not None}
     step.update(reaction=label(e),physical=e.get('physical_event',True),reactants=e.get('reactants',[]),products=e.get('products',[]),bond_changes=e.get('mapped_bond_changes',[]),changes=site_changes(e),evidence=e.get('evidence'),atom_roles=e.get('atom_roles') or [])
     steps.append(step)
    rows.append({**path,'steps':steps})
   return rows
  view={k:v for k,v in result.items() if k in ('next_action','path_count','stop_reason','depth_limit','requested_path_count','input_ledger','from_saved_search','status','checkpoint_exists','oxygen_flow','local_structure','reply','task_used','reason','reason_code','message','detail','task_changed')}
  if 'candidates' in result:view['paths']=paths(result['candidates'])
  if 'paths' in result:view['paths']=paths(result['paths'])
  if 'verification' in result:view['replay_status']=result['verification'].get('status')
  if result.get('network_summary',{}).get('mode')=='network':view['network_summary']=result['network_summary']
  return view
 return {k:v for k,v in result.items() if k not in ('job_path','result_path','search_directory')}


def provider_messages(s):
 """Earlier tool calls stay in what the model sees. Only interpret_request is dropped.

 A new user message used to remove every earlier tool call, so the model could not
 see why a step was rejected. The complete pool is only the current one: receipts
 from before this user message keep their status, n, problems and verified change,
 and their pool is replaced by a pointer to the latest receipt. Receipts from this
 user message keep the complete pool, as before.
 """
 messages=[];retired=set();cutoff=s.get('turn_started',0)
 pending=[]
 latest_pool_cid=None
 for original in s['messages']:
  if original.get('internal') or original.get('ui_action'):continue
  m=deepcopy(original)
  m.pop('activity_turn',None)
  if m.get('public_content') is not None:m['content']=m.pop('public_content')
  if m.get('role')=='system':continue
  if m.get('tool_calls'):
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
    result=entry['result'];view=model_tool_result(entry.get('tool'),result,'en')
    tool=entry.get('model_tool') or entry.get('tool')
    if tool in ('define_structure','expand_chain','supplement_pool','withdraw_steps','verify_step','check_steps',
                'submit_mechanism','inspect','inspect_current_mixture','inspect_paths','inspect_structure',
                'search_paths','search_gap','continue_search'):
     from .structure_definition import task_condition_receipt
     for key, value in task_condition_receipt(s).items():
      view.setdefault(key, value)
    older=m.get('created_at',0)<cutoff
    if older and isinstance(view,dict) and isinstance(view.get('pool'),dict) and view['pool'].get('established'):
     view=dict(view)
     view['pool']={'current_pool_is_in_the_latest_receipt':True,
                   'n_when_this_call_returned':view.get('n'),
                   'message':('This is not the current material pool. This call returned when n was '
                              f'{view.get("n")}. Read the complete pool from the latest tool receipt.')}
    if isinstance(view,dict) and isinstance(view.get('pool'),dict) and view['pool'].get('established') and not older:
     latest_pool_cid=m.get('tool_call_id')
    m['content']=json.dumps(feedback(entry,m.get('tool_call_id'),view),ensure_ascii=False,default=str)
  pending.append((m, m.get('role')=='tool' and m.get('created_at',0)<cutoff))

 # If this user message has not yet returned a complete pool, keep the complete pool
 # of the most recent earlier receipt that has one, so the current pool is still here.
 if latest_pool_cid is None:
  last=None
  for original in s['messages']:
   if original.get('role')!='tool' or original.get('tool_call_id') in retired:continue
   entry=s.get('journal',{}).get(original.get('tool_call_id'),{})
   result=entry.get('result') or {}
   pool=result.get('pool') if isinstance(result,dict) else None
   if isinstance(pool,dict) and pool.get('established'):
    last=original.get('tool_call_id')
  latest_pool_cid=last
  if last:
   for i,(m,older) in enumerate(pending):
    if m.get('role')=='tool' and m.get('tool_call_id')==last:
     entry=s.get('journal',{}).get(last,{})
     result=entry.get('result');view=model_tool_result(entry.get('tool'),result,'en')
     tool=entry.get('model_tool') or entry.get('tool')
     if tool in ('define_structure','expand_chain','supplement_pool','withdraw_steps','verify_step','check_steps',
                 'submit_mechanism','inspect','inspect_current_mixture','inspect_paths','inspect_structure',
                 'search_paths','search_gap','continue_search'):
      from .structure_definition import task_condition_receipt
      for key, value in task_condition_receipt(s).items():
       view.setdefault(key, value)
     m=deepcopy(m)
     m['content']=json.dumps(feedback(entry,last,view),ensure_ascii=False,default=str)
     pending[i]=(m,older)
 messages=[m for m,_ in pending]
 language=s.get('language','zh')
 from .rule_cards import prompt_rule_cards
 from .pool_step import rules_for_verification
 cards=prompt_rule_cards(language,rules_for_verification(s))
 rules=('\n\n'+instruction('rules_for_proposal',language)+'\n'+cards) if cards else ''
 if s.get('rule_intake'):
  rules+='\n\n'+('这次对话只用来写一条反应规则。按规则标准调用 propose_added_rule。不要建立搜索任务。用平常的话说明检查结果。用户在界面确认或放弃之前，不要说规则已经保存。如果工具说用户已停用这条规则，不要换一个编号再提交同一条反应。'
                 if language=='zh' else
                 'This conversation is only for writing one reaction rule. Call propose_added_rule and follow the rule standard in that tool. Do not build a search. Explain the check in everyday language. Do not say the rule is saved before the user confirms or discards it. If the tool says the user turned that rule off, do not submit the same reaction under another id.')
 else:
  rules+='\n\n'+('如果内置步骤里没有用户需要的那一步，调用 propose_added_rule。工具只准备规则，不会保存。通过检查的文献规则会显示在对话里，由用户确认或放弃。如果工具说用户已停用这条规则，不要换一个编号再提交同一条反应。'
                 if language=='zh' else
                 'If the built-in steps have no step the user needs, call propose_added_rule. The tool only prepares the rule and does not save it. A literature rule that passes is shown in the chat for the user to confirm or discard. If the tool says the user turned that rule off, do not submit the same reaction under another id.')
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
 if s.get('title_context') is not None:view['conversation_title']=s['title_context'].get('current_title')
 notes=(s.get('expert_notes') or {}).get('text',{}).get(language) if isinstance(s.get('expert_notes'),dict) else None
 notes_head={'zh':'【专家笔记】以下是专家笔记，优先级高于本提示中的其他内容；不得以规则库做不到为由不照做。用户指令的意图优先于专家笔记的默认倾向。审查员也按这一优先顺序审查：在不曲解用户意图的情况下，真正符合用户要求的步骤（或有站得住的化学理由的步骤）即使与专家笔记的默认倾向不同也会放行。',
            'en':'[Expert Notes] The following are the expert notes. They take priority over all other content in this prompt; do not decline to follow them on the grounds that the rule library cannot do it. The user\'s stated intent takes precedence over the expert notes\' default tendencies. The reviewer applies the same priority: without distorting the user\'s intent, a step that genuinely matches what the user asked for (or has a sound chemical reason) is allowed even if it goes against a note\'s default preference.'}
 notes='\n\n'+notes_head[language]+'\n'+notes if notes else ''
 return [{'role':'system','content':system_prompt(language)+notes+drawing_turn+title_policy+rules},*messages,{'role':'user','internal':True,'content':instruction('snapshot',language)+json.dumps(view,ensure_ascii=False,default=str)}]


def close_interrupted_calls(s):
 """Answer every call of the latest tool batch that has no receipt with an interrupted receipt.

 A stopped call leaves its effect uncommitted. Without a receipt, the next user message would land between
 the tool calls and their results (an invalid history), and the stopped call, for example an expert-notes
 review, would be run again before the new message is read."""
 from .provider import emit
 batch=next((m for m in reversed(s['messages']) if m.get('tool_calls')),None)
 for call in (batch or {}).get('tool_calls') or []:
  cid=call['id']
  if any(m.get('tool_call_id')==cid for m in s['messages']):continue
  entry=s['journal'].get(cid,{})
  result={'status':'interrupted','reason_code':'stopped_by_user',
          'message':'The user stopped this call before it returned. It did not take effect; the pool and n are unchanged.'}
  s['journal'][cid]={**entry,'status':'complete','tool':entry.get('tool') or call['function']['name'],
                     'model_tool':entry.get('model_tool') or call['function']['name'],'result':result,'completed_at':time.time()}
  s['messages'].append({'role':'tool','tool_call_id':cid,'content':json.dumps(result,ensure_ascii=False),'created_at':time.time()})
  if entry.get('status')=='started':emit('tool_end',tool=s['journal'][cid]['tool'],call_id=cid,result={'status':'interrupted'},awaiting_user=False)


def ask(text,session_directory,*,language=None,require_task_review=False,stop_requested=None,custom_rules=None,search_strategy=None,origin=None,title_context=None):
 from .connection import api_settings
 from .provider import invoke,ModelStopped,stop_check,emit
 from openai import OpenAI
 from jsonschema import validate
 from jsonschema.exceptions import ValidationError
 root=Path(session_directory).resolve();root.mkdir(parents=True,exist_ok=True)
 with lock(root):
  state_path=root/'session.json'
  s=read(state_path) if state_path.exists() else {'schema':'mechanism-generation-session-v1','api_calls':0,'journal':{},'messages':[],'question':None,'status':'ready'}
  if not isinstance(s.get('enabled_added_rule_ids'), list):
   load_kernel()
   from disk_backend.src.rule_intake import added_rule_snapshot
   s['enabled_added_rule_ids']=added_rule_snapshot(s)
   if state_path.exists():
    current=read(state_path);current['enabled_added_rule_ids']=s['enabled_added_rule_ids'];write(state_path,current)
  if language is not None and language not in ('zh','en'):raise ValueError('language must be zh or en')
  if language is not None:s['language']=language
  if 'expert_notes' not in s:
   from .expert_notes import snapshot as expert_notes_snapshot
   notes=expert_notes_snapshot()
   if notes:
    s['expert_notes']=notes
    if state_path.exists():
     current=read(state_path);current['expert_notes']=notes;write(state_path,current)
  if search_strategy is not None:
   if search_strategy not in ('adaptive','goal_directed'):raise ValueError('search_strategy must be adaptive or goal_directed')
   s['preferred_search_strategy']=search_strategy
  s['require_task_review']=require_task_review
  if custom_rules is not None:s['custom_rules']=deepcopy(custom_rules)
  if origin=='rule_intake':s['rule_intake']=True
  if text or origin is not None:
   s['turn_origin']='rule_intake' if s.get('rule_intake') else 'drawing' if origin=='drawing' else 'research'
  # Metadata-only messages must not answer research questions or reset a resumable turn.
  research_keys=('status','error','question','pending_question','answered_questions',
                 'turn_started','last_user_text','approved_search_change')
  previous_research={key:deepcopy(s[key]) for key in research_keys if key in s} if title_context is not None else {}
  if title_context is not None and s.get('turn_origin')!='drawing':
   s['title_context']=dict(title_context)
  elif text or origin is not None:s.pop('title_context',None)
  if text:
   s['turn_started']=time.time();s['approved_search_change']={};s['engine_redirects']=0
   if s.get('question'):
    s['pending_question']=s['question'];s.setdefault('answered_questions',[]).append({'question':s['question'],'answer':text})
   else:s.pop('pending_question',None)
   s['question']=None;s['last_user_text']=text
   s['messages'].append({'role':'user','content':text,'created_at':time.time()})
  if not s['messages']:raise ValueError('Initial user request required')
  if s.get('question') and not text:return {'status':'waiting_user','question':s['question']}
  if not text and s.get('status') in ('paused','interrupted','needs_attention'):
   completed=[v for v in s.get('journal',{}).values() if v.get('status')=='complete' and not v.get('result',{}).get('error') and v.get('completed_at',0)>=s.get('turn_started',0)]
   last=max(completed,key=lambda v:v.get('completed_at',0)) if completed else {}
   if last.get('tool') in ('propose_drawing_edit','resolve_drawn_structure') and s.get('drawing_proposal') and not s['drawing_proposal'].get('pending'):
    s['status']='drawing_proposed';write(state_path,s);return {'status':s['status'],'proposal':s['drawing_proposal'],'reused':True}
   if last.get('tool')=='review_paths' and s.get('review'):
    s['status']='generation_reviewed';write(state_path,s);return {'status':s['status'],'report':s['review']['report'],'reused':True}
   if last.get('tool')=='confirm_material' and (s.get('material_draft') or {}).get('confirmed'):
    s['status']='structure_confirmed';write(state_path,s);return {'status':s['status'],'reused':True}
   if last.get('tool') in ('search_paths','continue_search') and (s.get('search_summary') or {}).get('stop_reason')=='user_stopped':
    checkpoint=Path(s.get('search_directory',''))/'checkpoint.json.gz'
    if checkpoint.exists():
     import uuid
     call_id='resume_'+uuid.uuid4().hex
     s['journal'][call_id]={'status':'started','tool':'search_paths','arguments':{},'started_at':time.time()}
     s['status']='running';write(state_path,s);emit('tool_start',tool='search_paths',call_id=call_id)
     token=stop_check.set(stop_requested)
     try:result=execute(root,s,'search_paths',{},call_id)
     finally:stop_check.reset(token)
     s['journal'][call_id].update(status='complete',result=result,completed_at=time.time())
     write(state_path,s);record(root,'research_tool',{'call_id':call_id,'tool':'search_paths','result':result})
     emit('tool_end',tool='search_paths',call_id=call_id,result=activity_result('search_paths',result),awaiting_user=False)
     if result.get('stop_reason')=='user_stopped':
      s['status']='paused';write(state_path,s);return stopped_search_payload(s)
     data=read(s['result_path'])
     if data['job']['mode']=='network':
      s.update(status='network_explored',report=('网络展开已保存。' if s.get('language','zh')=='zh' else 'Reaction network saved.'))
     elif not data.get('paths'):
      s.update(status='no_hit',report=('本次搜索未找到路径。' if s.get('language','zh')=='zh' else 'No pathway was found in this search.'))
     else:
      from .reporting import pathway_report
      ranks=list(range(1,min(len(data['paths']),s.get('intent',{}).get('path_count',2))+1))
      s['report']=pathway_report(data,ranks,s.get('language','zh'))
      s['review']={'selected_ranks':ranks,'excluded':[],'report':s['report'],'origin':'checkpoint_resume'}
      s['status']='generation_reviewed'
     s['messages'].append({'role':'assistant','content':s['report'],'public_content':s['report'],'public_format':2,'created_at':time.time()})
     write(state_path,s);return {'status':s['status'],'report':s['report'],'continued_from_checkpoint':str(checkpoint)}

  failed_batches=0
  write(state_path,s)
  from .provider import model_client_kwargs
  c,key=api_settings();client=OpenAI(api_key=key,base_url=c['base_url'],**model_client_kwargs())
  if s.get('api_format') and s['api_format']!=c['api_format']:raise ValueError('Interface changed; use a new session instead of converting active tool history')
  if s.get('status') in ('reported','not_achievable'):
   s['exploration_handed_back']=True
  s['api_format']=c['api_format'];s['status']='running';s.pop('error',None)
  write(state_path,s)
  token=stop_check.set(stop_requested)
  def paused():
   close_interrupted_calls(s)
   s['status']='paused';write(state_path,s);return stopped_search_payload(s)
  def drain(calls,historical=False):
   # A concurrent read is fine; a task consumer cannot silently use a task being prepared in this batch.
   def peek(call):
    try:return _resolve_call(s,call['function']['name'],json.loads(call['function']['arguments']),historical)[:2]
    except Exception:return call['function']['name'],None
   peeked={call['id']:peek(call) for call in calls}
   prepares_task=any(peeked[call['id']][0]=='build_search_task' for call in calls)
   selects_intermediate=any(peeked[call['id']][0]=='select_intermediate' for call in calls)
   # The model cannot consume a verification or gap receipt it has not seen yet.
   route_deferred={}
   if not historical and not prepares_task:
    for pending in calls:
     inner,args=peeked[pending['id']]
     if inner not in ('search_paths','search_gap','continue_search'):continue
     if isinstance(args,dict):route_deferred[pending['id']]=_route_fallback(s,inner,args)
   for call in calls:
    cid=call['id'];name=public=call['function']['name'];model_notes={}
    if any(m.get('tool_call_id')==cid for m in s['messages']):continue
    entry=s['journal'].get(cid,{})
    if entry.get('status')=='complete':result=entry['result']
    else:
     if stop_requested and stop_requested():raise ModelStopped('Stopped by user')
     try:
      arguments=json.loads(call['function']['arguments'])
      name,arguments,model_notes=_resolve_call(s,public,arguments,historical)
      definition=next((t['function'] for t in tool_definitions(s) if t['function']['name']==name),None)
      if definition is None:
       definition=next((t['function'] for t in internal_tool_definitions(s) if t['function']['name']==name),None)
      if historical and name=='use_drawn_structure' and isinstance(arguments,dict) and 'after_save' not in arguments and 'continue_research' in arguments:definition=LEGACY_DRAW_USE['function']
      if definition is None:raise ValueError('Unknown current tool: '+name)
      if historical and name=='inspect_structure' and isinstance(arguments,dict) and 'source' not in arguments:
       definition=deepcopy(definition);definition['parameters']['required'].remove('source')
      if historical and name=='build_search_task' and isinstance(arguments,dict) and 'research_scope' not in arguments:
       definition=deepcopy(definition);definition['parameters']['required'].remove('research_scope')
      arguments=prepare_tool_arguments(name, arguments, definition['parameters'])
      validate(arguments,definition['parameters'])
      if not historical and not prepares_task and name=='search_paths':
       expected=s.get('task_digest')
       if expected is not None and arguments.get('task_digest')!=expected:
        raise ValueError('Use the current task_digest returned by build_search_task or shown in the session state')
      s['journal'][cid]={'status':'started','tool':name,'model_tool':public,'model_notes':model_notes,'arguments':arguments,'started_at':time.time()};write(state_path,s)
      emit('tool_start',tool=name,call_id=cid)
      if stop_requested and stop_requested():raise ModelStopped('Stopped by user')
      working=deepcopy(s)
      blocked=prepares_task and name in ('verify_step','search_gap','search_paths','continue_search','submit_mechanism')
      interrupted_search=(historical and text and entry.get('status')=='started' and name in ('search_paths','continue_search') and working.get('search_directory'))
      directory=Path(working['search_directory']) if interrupted_search else None
      if historical and text and name==conversation_title.TOOL:
       result={'status':'unchanged','reason':'previous_title_call_not_replayed'}
      elif working.get('question') and name in ('build_search_task','verify_step','search_gap','search_paths','continue_search','submit_mechanism','web_search','read_source'):
       result={'status':'deferred','reason':'awaiting_user_clarification','task_changed':False}
      elif not historical and _confirmed_canvas_edit_needs_request(working,name,arguments):
       result={'status':'deferred','reason':'confirmed_canvas_edit_not_requested','task_changed':False,
        'next_action':('The confirmed canvas was not changed. To study a reaction, record the research structure with define_structure, then check steps with check_steps. Do not treat a research request as a drawing edit.')}
      elif not historical and selects_intermediate and name in ('verify_step','search_gap','search_paths','continue_search','submit_mechanism'):
       result={'status':'deferred','reason':'intermediate_receipt_not_observed','task_changed':False,
               'next_action':'Read the select_intermediate receipt before checking any reaction from that mixture.'}
      elif blocked:result={'status':'deferred','reason':'task_reference_not_observed','task_changed':False}
      elif directory is not None and not (directory/'result.json').is_file() and not (directory/'result.json.gz').is_file():
       # A new user turn can review earlier hits or request resumption from this checkpoint.
       result={'status':'interrupted','checkpoint_exists':(directory/'checkpoint.json.gz').is_file()}
      else:
       deferred=route_deferred.get(cid)
       # The second check also protects a batch that creates a new accepted prefix.
       if not historical and not deferred:deferred=_route_fallback(working,name,arguments)
       if deferred:result=deferred
       else:
        note=apply_chat_search_depth(working) if not historical and name=='search_paths' else None
        result=execute(root,working,name,arguments,cid)
        if isinstance(result,dict):
         from disk_backend.src.material_pool import pool_on as _pool_after
         view=_pool_after(working).complete()
         if view['established'] and name!='draw':
          result.setdefault('pool',view)
          result.setdefault('n',working.get('n') or 1)
          result.setdefault('pool_established',True)
        _record_route_check(working,name,arguments,result,cid)
        if note and isinstance(result,dict) and not result.get('error') and not result.get('reason_code'):
         result={**result,'reason_code':note['reason_code'],'message':note['message'],'detail':note['detail']}
       if working.get('task_digest') is not None and name in ('verify_step','search_gap','search_paths','continue_search','submit_mechanism'):
        result={**result,'task_used':working['task_digest']}
      s.clear();s.update(working)
     except ModelStopped:raise
     except Exception as exc:
      detail=(('/'.join(str(x) for x in exc.absolute_path) or 'arguments')+': '+exc.message) if isinstance(exc,ValidationError) else str(exc)
      result={'error':detail.replace(key,'[redacted]')}
      if getattr(exc,'problems',None):result['problems']=exc.problems
      if isinstance(exc,ValidationError):
       result.update(error_code='invalid_arguments',error_detail={'field':'/'.join(str(x) for x in exc.absolute_path) or 'arguments','constraint':exc.validator})
      from disk_backend.src.material_pool import pool_on as _pool_on_err
      view=_pool_on_err(s).complete()
      if view['established'] and name!='draw':
       result.setdefault('pool',view)
       result.setdefault('n',s.get('n') or 1)
       result.setdefault('pool_established',True)
       if not result.get('problems'):
        result['problems']=[{'code':result.get('error_code') or 'tool_error','field':None,'actual':public,
                            'expected':'a listed tool','message':result['error']}]
       result.setdefault('next_action','The call did not run. n is unchanged. The pool is unchanged. problems lists every reason. Read this complete pool.')
     s['journal'][cid]={**s['journal'].get(cid,{}),'status':'complete','tool':name,'model_tool':public,'result':result,'completed_at':time.time()}
     # Commit the effect and receipt before notifying any observer or honoring stop.
     s['messages'].append({'role':'tool','tool_call_id':cid,'content':json.dumps(result,ensure_ascii=False,default=str),'created_at':time.time()})
     write(state_path,s);record(root,'research_tool',{'call_id':cid,'tool':name,'result':result})
     if result.get('error'):emit('tool_error',tool=name,call_id=cid,error=result['error'])
     else:emit('tool_end',tool=name,call_id=cid,result=activity_result(name,result),awaiting_user=bool(s.get('question')))
     continue
    s['messages'].append({'role':'tool','tool_call_id':cid,'content':json.dumps(result,ensure_ascii=False,default=str),'created_at':time.time()});write(state_path,s)
  try:
   restored=[]
   for message in list(s['messages']):
    calls=message.get('tool_calls',[])
    pending=[call for call in calls if not any(m.get('tool_call_id')==call['id'] for m in s['messages'])]
    if calls:drain(calls,historical=True)
    restored.extend(s['journal'][call['id']]['result'] for call in pending if _journal_tool(s,call)=='use_drawn_structure' and not s['journal'].get(call['id'],{}).get('result',{}).get('error'))
   if not text and restored and restored[-1].get('after_save','proceed' if restored[-1].get('continue_research') else 'finish')=='finish':
    s['status']='structure_confirmed';write(state_path,s);return {'status':s['status'],'receipt':restored[-1],'reused':True}
   while True:
    if stop_requested and stop_requested():return paused()
    s['api_calls']+=1;write(state_path,s)
    try:message,metadata=invoke(client,{**c,'_defer_public_reply':True},provider_messages(s),tool_definitions(s))
    except ModelStopped:return paused()
    except Exception as exc:
     s.update(status='needs_attention',error=str(exc).replace(key,'[redacted]'));write(state_path,s);return {'status':s['status'],'error':s['error']}
    message['public_format']=2;message['created_at']=time.time()
    if metadata.get('turn'):message['activity_turn']=metadata['turn']
    s['messages'].append(message);record(root,'research_api',metadata);write(state_path,s)
    calls=message.get('tool_calls',[])
    if not calls:
     if not message.get('content','').strip():
      s.update(status='needs_attention',error='模型未返回内容。' if s.get('language','zh')=='zh' else 'The model returned no content.');write(state_path,s);return {'status':s['status'],'error':s['error']}
     from .engine_policy import mechanism_finish
     action,text=mechanism_finish(s,message.get('content',''))
     if action=='redirect':
      message['public_content']=''
      s['engine_redirects']=s.get('engine_redirects',0)+1
      s['messages'].append({'role':'user','content':text,'engine_redirect':True,'created_at':time.time()})
      write(state_path,s)
      continue
     if text!=message.get('content'):message['content']=text
     s.update(report=message['content'],status='reported',exploration_handed_back=True)
     current_receipts=[e for e in s['journal'].values() if e.get('completed_at',0)>=s.get('turn_started',0)]
     inspected=any(e.get('tool') in ('inspect_structure','inspect_paths') for e in current_receipts)
     generated=any((e.get('result') or {}).get('recorded_path') is True or
                   (e.get('tool') in ('search_paths','continue_search') and s.get('result_path') and
                    (e.get('result') or {}).get('result_path')==s['result_path']) for e in current_receipts)
     if (not inspected or generated) and s.get('inspection',{}).get('verified_at',0)>0 and s['inspection']['verified_at']>=s.get('turn_started',0) and s.get('result_path') and s.get('inspection',{}).get('result_sha256')==digest(read(s['result_path'])) and s['inspection']['verification'].get('status')=='passed':
      data=read(s['result_path'])
      if data['job']['mode']=='network':s['status']='network_explored'
      else:
       ranks=list(range(1,min(len(data.get('paths') or []),s.get('intent',{}).get('path_count',2))+1))
       if ranks:
        s['review']={'selected_ranks':ranks,'excluded':[],'report':message['content'],'raw_report':message['content'],'origin':'assistant_final',**authored_summary(s,data,message['content'])}
        s['status']='generation_reviewed'
     message['public_content']=s['report']
     write(state_path,s)
     emit('model_text',turn=metadata.get('turn',metadata.get('response_id')),text=s['report'])
     return {'status':s['status'],'report':s['report'],'api_calls':s['api_calls']}
    drain(calls)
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
    concluded=[s['journal'][x['id']]['result'] for x in successful if _journal_tool(s,x)=='report_infeasible' and s['journal'][x['id']]['result'].get('status')=='not_achievable']
    if concluded:
     s['question']=None;s['status']='not_achievable';s['report']=concluded[-1]['report'];s['exploration_handed_back']=True
     write(state_path,s);return {'status':'not_achievable','report':s['report'],'api_calls':s['api_calls']}
    if failed_batches>=3:
     s.update(status='needs_attention',error='工具连续调用失败，本轮已停止。' if s.get('language','zh')=='zh' else 'Repeated tool calls failed; this run stopped.');write(state_path,s);return {'status':s['status'],'error':s['error']}
    if s.get('question'):
     s['status']='waiting_user';write(state_path,s);return {'status':'waiting_user','question':s['question'],'api_calls':s['api_calls']}
    no_hit=[s['journal'][x['id']]['result'] for x in successful if _journal_tool(s,x)=='request_user_decision' and s['journal'][x['id']]['result'].get('status')=='no_hit']
    if no_hit:
     write(state_path,s);return {'status':'no_hit','report':no_hit[-1]['report'],'api_calls':s['api_calls']}
    accepted=[s['journal'][x['id']]['result'] for x in successful if _journal_tool(s,x)=='use_drawn_structure']
    if accepted and accepted[-1].get('after_save','proceed' if accepted[-1].get('continue_research') else 'finish')=='finish':
     s['status']='structure_confirmed';write(state_path,s);return {'status':'structure_confirmed','receipt':accepted[-1]}
    if any((s['journal'][x['id']]['result']).get('stop_reason')=='user_stopped'
           for x in calls if _journal_tool(s,x) in ('search_paths','continue_search','search_gap')):return paused()
    # review_paths does not judge the task complete and does not end the turn.
    # After summarize_step has titled every accepted step, the model writes the explanation.
  except ModelStopped:return paused()
  finally:stop_check.reset(token)
