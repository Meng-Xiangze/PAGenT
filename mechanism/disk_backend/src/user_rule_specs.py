"""Declarative, versioned local edits. No generated Python is executed."""
import itertools,re
from rdkit import Chem

def validate_rule(rule):
 if rule.get('kind') in ('literature','user'):
  from .rule_intake import validate_engine_rule
  return validate_engine_rule(rule)
 if not re.fullmatch(r'user\.[a-zA-Z0-9_]+',rule.get('id','')):raise ValueError('Custom rule id must start with user.')
 queries=rule.get('reactant_smarts',[])
 if not 1<=len(queries)<=2:raise ValueError('One or two explicit local reactant patterns are supported')
 labels=[]
 for text in queries:
  query=Chem.MolFromSmarts(text)
  if query is None or len(Chem.GetMolFrags(query))!=1:raise ValueError('Each reactant pattern must be one connected valid SMARTS')
  maps=[a.GetAtomMapNum() for a in query.GetAtoms()]
  if not all(maps):raise ValueError('Every pattern atom requires a unique local label')
  labels+=maps
 if len(labels)!=len(set(labels)):raise ValueError('Pattern labels must be distinct')
 if not rule.get('bond_edits') and not rule.get('atom_edits'):raise ValueError('A chemical rule requires actual edits')
 for edit in rule.get('bond_edits',[]):
  if len(edit['labels'])!=2 or not set(edit['labels'])<=set(labels) or edit['before'] not in (0,1,2,3) or edit['after'] not in (0,1,2,3):raise ValueError('Invalid bond edit')
 for edit in rule.get('atom_edits',[]):
  if edit['label'] not in labels or edit['field'] not in ('charge','radicals') or type(edit['before']) is not int or type(edit['after']) is not int:raise ValueError('Invalid electron/charge edit')
  if edit['field']=='radicals' and not 0<=edit['after']<=2:raise ValueError('Unsupported radical count')
 if sum(e['after']-e['before'] for e in rule.get('atom_edits',[]) if e['field']=='charge')!=0:raise ValueError('A rule cannot change total charge')
 if rule.get('condition') not in ('thermal','ionic'):raise ValueError('Custom templates currently support ordinary thermal or ionic steps')
 if not rule.get('references'):raise ValueError('Provide reference metadata; unverified evidence must be marked explicitly')
 for ref in rule['references']:
  if not ref.get('citation') or ref.get('status') not in ('user_provided','pending','verified'):raise ValueError('Each reference needs citation and evidence status')
 if not rule.get('tests') or not any(t.get('expected')=='match' for t in rule['tests']) or not any(t.get('expected')=='no_match' for t in rule['tests']):raise ValueError('Provide a positive and negative model test')
 return rule

def generate(mols,rules,*,allow_thermal=True,enable_ionic=True):
 if not mols or len(mols)>2:return []
 source=Chem.Mol(mols[0]);offsets=[0]
 for mol in mols[1:]:offsets.append(source.GetNumAtoms());source=Chem.CombineMols(source,mol)
 maps=[a.GetAtomMapNum() for a in source.GetAtoms()];specs=[]
 for rule in rules:
  if len(rule['reactant_smarts'])!=len(mols) or not (allow_thermal if rule['condition']=='thermal' else enable_ionic):continue
  queries=[Chem.MolFromSmarts(s) for s in rule['reactant_smarts']]
  for permutation in itertools.permutations(range(len(mols))):
   matches=[mols[owner].GetSubstructMatches(query,uniquify=True,maxMatches=64) for query,owner in zip(queries,permutation)]
   for combination in itertools.islice(itertools.product(*matches),64):
    labels={a.GetAtomMapNum():offsets[owner]+match[a.GetIdx()] for query,owner,match in zip(queries,permutation,combination) for a in query.GetAtoms()}
    if any(source.GetAtomWithIdx(i).GetAtomicNum()==0 for i in labels.values()):continue
    bonds=[];atoms=[];ok=True
    for e in rule.get('bond_edits',[]):
     a,b=[labels[x] for x in e['labels']];bond=source.GetBondBetweenAtoms(a,b);before=bond.GetBondTypeAsDouble() if bond else 0
     if before!=e['before']:ok=False;break
     bonds.append({'atoms':[a,b],'before':before,'after':e['after']})
    for e in rule.get('atom_edits',[]):
     i=labels[e['label']];a=source.GetAtomWithIdx(i);before=a.GetFormalCharge() if e['field']=='charge' else a.GetNumRadicalElectrons()
     if before!=e['before']:ok=False;break
     atoms.append((e['field'],{'atom':i,'map':maps[i],'before':before,'after':e['after']}))
    if not ok:continue
    kind=rule.get('kind')
    evidence={'grade':'literature_sourced' if kind=='literature' else 'user_asserted' if kind=='user' else 'user_defined_candidate','scope':rule.get('scope',''),'references':rule.get('references') or rule.get('citations') or []}
    spec={'family':rule['name'],'rule_id':rule['id'],'rule_version':rule['version'],'event_kind':'bond_reaction','physical_event':True,'photons':0,'source_atom_maps':maps,'physical_edits':bonds,'charge_edits':[e for f,e in atoms if f=='charge'],'radical_edits':[e for f,e in atoms if f=='radicals'],'event_operations':['user_declared_local_edit'],'elementary_status':'user-defined candidate; evidence scope applies','evidence':evidence,'user_rule_snapshot':rule}
    if kind in ('literature','user'):spec['added_rule_kind']=kind
    if kind=='user':spec['provenance_label']=rule.get('provenance_label') or 'user-asserted, not literature-verified'
    specs.append(spec)
 return specs
