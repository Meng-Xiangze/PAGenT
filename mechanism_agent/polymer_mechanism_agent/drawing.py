from .prompts import instruction
"""Hand-drawn chemistry and explicit continuation connections, without inferred caps."""
from copy import deepcopy
import math,re
from rdkit import Chem
from rdkit.Chem import rdMolDescriptors
from .store import digest

ELEMENTS={'C','H','O','N','S','F','Cl','Br','Si','*'}


def prepare_document(document):
    if not isinstance(document,dict) or document.get('version')!='pagent-drawing-v1':
        raise ValueError('Unsupported drawing document')
    if document.get('editor_issue'):
        raise ValueError(str(document['editor_issue']))
    d=deepcopy(document);atoms=d.get('atoms',[]);bonds=d.get('bonds',[])
    if not isinstance(atoms,list) or not 1<=len(atoms)<=150:raise ValueError('Draw between 1 and 150 atoms')
    if d.get('mode') not in ('finite','periodic','unspecified'):raise ValueError('Choose a structure type')
    ids={};rw=Chem.RWMol()
    for record in atoms:
        key=record.get('id');element=record.get('element')
        if not isinstance(key,str) or not key or len(key)>40 or key in ids:raise ValueError('Each atom needs a unique identifier')
        if element not in ELEMENTS:raise ValueError('Unsupported element: '+str(element))
        for k in ('x','y'):
            if not isinstance(record.get(k),(int,float)) or not math.isfinite(record[k]):raise ValueError('Invalid drawing position')
        charge=record.get('charge',0);radical=record.get('radical',0);isotope=record.get('isotope',0)
        if (type(charge)!=int or not -3<=charge<=3 or type(radical)!=int or not 0<=radical<=2
            or type(isotope)!=int or not 0<=isotope<=300):raise ValueError('Invalid charge, radical or isotope')
        atom=Chem.Atom(element);atom.SetFormalCharge(charge);atom.SetNumRadicalElectrons(radical);atom.SetIsotope(isotope)
        hmode=record.get('hydrogen_mode','auto')
        hydrogens=record.get('hydrogens',0)
        if hmode not in ('auto','manual') or type(hydrogens)!=int or not 0<=hydrogens<=8:raise ValueError('Atom '+key+': invalid hydrogen setting')
        if hmode=='manual':atom.SetNoImplicit(True);atom.SetNumExplicitHs(hydrogens)
        if element=='*' and (charge or radical or isotope):raise ValueError('A continuation marker has no charge, radical or isotope')
        ids[key]=rw.AddAtom(atom)
    seen=set()
    for record in bonds:
        a,b=record.get('a'),record.get('b');order=record.get('order',1)
        if a not in ids or b not in ids or a==b or frozenset((a,b)) in seen or order not in (1,1.5,2,3):raise ValueError('Invalid or duplicate bond')
        seen.add(frozenset((a,b)));rw.AddBond(ids[a],ids[b],{1:Chem.BondType.SINGLE,1.5:Chem.BondType.AROMATIC,2:Chem.BondType.DOUBLE,3:Chem.BondType.TRIPLE}[order])
    if d.get('molfile'):
        raw=Chem.MolFromMolBlock(d['molfile'],sanitize=False,removeHs=False,strictParsing=True)
        if raw is not None and len(Chem.GetMolSubstanceGroups(raw)):raise ValueError('Use explicit continuation markers for polymer repeats; S-group repetition is not a finite reactant')
        if raw is None or raw.GetNumAtoms()!=len(atoms):raise ValueError('The editor structure and atom records differ')
        for index,record in enumerate(atoms):
            a=raw.GetAtomWithIdx(index)
            if record['element']=='*' and a.GetAtomicNum()==0 and a.HasProp('dummyLabel'):a.ClearProp('dummyLabel')
            if (a.GetSymbol()!=record['element'] or a.GetFormalCharge()!=record.get('charge',0)
                or a.GetNumRadicalElectrons()!=record.get('radical',0) or a.GetIsotope()!=record.get('isotope',0)):
                raise ValueError('Editor atom records differ from the drawing at '+record['id'])
            a.SetNoImplicit(record.get('hydrogen_mode','auto')=='manual')
            a.SetNumExplicitHs(record.get('hydrogens',0) if record.get('hydrogen_mode')=='manual' else 0)
        actual={frozenset((b.GetBeginAtomIdx(),b.GetEndAtomIdx())):b.GetBondTypeAsDouble() for b in raw.GetBonds()}
        expected={frozenset((ids[b['a']],ids[b['b']])):b['order'] for b in bonds}
        if actual!=expected:raise ValueError('Editor bonds differ from the drawing')
        rw=Chem.RWMol(raw)
    mol=rw.GetMol()
    try:Chem.SanitizeMol(mol)
    except Exception as exc:
        match=re.search(r'atom\s*#\s*(\d+)',str(exc),re.IGNORECASE)
        atom_id=atoms[int(match.group(1))]['id'] if match and int(match.group(1))<len(atoms) else None
        raise ValueError(('Atom '+atom_id+': ' if atom_id else '')+'check the drawn valence and hydrogens: '+str(exc)) from exc
    for record in atoms:
        actual=mol.GetAtomWithIdx(ids[record['id']])
        if actual.GetFormalCharge()!=record.get('charge',0) or actual.GetNumRadicalElectrons()!=record.get('radical',0):
            raise ValueError('Atom '+record['id']+': the hydrogen count is inconsistent with the specified charge/radical. Set the intended hydrogens and unpaired electrons explicitly.')
    atom_states=[{'id':a['id'],'element':a['element'],'charge':mol.GetAtomWithIdx(ids[a['id']]).GetFormalCharge(),
        'radical':mol.GetAtomWithIdx(ids[a['id']]).GetNumRadicalElectrons(),
        'hydrogens':mol.GetAtomWithIdx(ids[a['id']]).GetTotalNumHs(includeNeighbors=True),
        'hydrogen_mode':a.get('hydrogen_mode','auto')} for a in atoms if a['element']!='*']
    markers={key:mol.GetAtomWithIdx(index) for key,index in ids.items() if atoms[index]['element']=='*'}
    for marker in markers.values():
        if marker.GetDegree()!=1 or marker.GetNeighbors()[0].GetAtomicNum()==0 or marker.GetBonds()[0].GetBondTypeAsDouble()!=1:
            raise ValueError('A continuation marker must have one single bond to a real atom')
    if any(m.GetNeighbors()[0].GetChiralTag()!=Chem.ChiralType.CHI_UNSPECIFIED for m in markers.values()):
        raise ValueError('Draw the stereocentre and its full neighbouring connectivity before placing a continuation boundary')
    if markers and d['mode']=='finite':raise ValueError('Finite molecules cannot contain unassigned continuation markers')
    supplied=d.get('connections',[])
    if not isinstance(supplied,list):raise ValueError('Invalid continuation connections')
    used={};connections=[];canonical=set()
    for c in supplied:
        a,b=c.get('a'),c.get('b');offset=c.get('offset')
        if a not in markers or b not in markers or a==b:
            raise ValueError('Invalid continuation ports: '+str(a)+' and '+str(b)+'. Available port IDs: '+(', '.join(sorted(markers)) or '(none)'))
        if not isinstance(offset,list) or len(offset)!=3 or any(type(x)!=int or abs(x)>5 for x in offset) or not any(offset):
            raise ValueError('Specify the neighbouring unit for ports '+str(a)+' and '+str(b))
        forward=(a,b,tuple(offset));reverse=(b,a,tuple(-x for x in offset));key=min(forward,reverse)
        if key in canonical:continue
        for port in (a,b):
            if port in used:
                old=used[port]
                raise ValueError('Continuation port '+port+' is already paired with '+old+'; it cannot also connect '+a+' to '+b)
        canonical.add(key);used[a]=b;used[b]=a;connections.append({'a':key[0],'b':key[1],'offset':list(key[2])})
    connections.sort(key=lambda c:(c['a'],c['b'],c['offset']))
    d['connections']=connections
    # H is assigned while markers still supply the real external valence.
    for key,index in ids.items():mol.GetAtomWithIdx(index).SetAtomMapNum(index+1)
    mol=Chem.AddHs(mol)
    for i,atom in enumerate(mol.GetAtoms()):atom.SetAtomMapNum(i+1)
    labelled_smiles=Chem.MolToSmiles(mol)
    pending=[]
    if d['mode']=='unspecified':pending.append('structure_type')
    if markers and set(markers)!=set(used):pending.append('continuation_connections')
    if d['mode']=='periodic' and not markers:pending.append('continuation_positions')
    structure_key=digest({'atoms':[{k:a.get(k,0) for k in ('id','element','charge','radical','isotope','hydrogens','hydrogen_mode')} for a in atoms],
                          'bonds':bonds,'mode':d['mode'],'connections':connections,'stereo':Chem.MolToSmiles(mol)})
    result={'name':str(d.get('name') or 'Drawn material')[:100],'description':str(d.get('notes',''))[:12000],
        'structure_sha256':structure_key,'source':'hand_drawing','version':1,'confirmed':False,
        'assumptions':[],'repeat_smiles':None,'topology':'network' if len(markers)>2 else 'linear' if markers else 'finite',
        'drawing_document':d,'drawing_sha256':digest(d),'mapped_smiles':labelled_smiles,'atom_states':atom_states,
        'pending':pending,'ports':[{'id':key,'anchor':atoms[marker.GetNeighbors()[0].GetIdx()]['id']} for key,marker in markers.items()]}
    if pending:return result
    if not markers:
        from .session import load_kernel
        load_kernel()
        from disk_backend.src.chemical_state import validate_molecule
        validate_molecule(mol,policy='restricted_ions')
        result['model_inputs']={'reactants':[{'smiles':Chem.MolToSmiles(part),'count':1,'role':'reactant'} for part in Chem.GetMolFrags(mol,asMols=True)]}
        return result
    from .session import load_kernel
    load_kernel()
    from disk_backend.src.polymer_context import PeriodicNetworkProvider,graph_from_mol,serialize_provider,graph_to_mol
    from disk_backend.src.chemical_state import validate_context_molecule
    ports={key:{'anchor':mol.GetAtomWithIdx(ids[key]).GetNeighbors()[0].GetAtomMapNum(),'order':1} for key in markers}
    real=Chem.RWMol(mol)
    for index in sorted((ids[key] for key in markers),reverse=True):real.RemoveAtom(index)
    for atom in real.GetAtoms():atom.SetNoImplicit(True)
    graph=graph_from_mol(real.GetMol())
    provider=PeriodicNetworkProvider(graph,ports,connections)
    context=provider.seed(atom_budget=180,metadata={'model':'hand_drawn_periodic_cell','drawing_sha256':result['drawing_sha256']})
    validate_context_molecule(graph_to_mol(context,include_boundary_stubs=True),list(context.open_ports.values()),policy='restricted_ions')
    result['preview_context']=context.snapshot()
    result['model_inputs']={'contexts':[{'id':result['name'],'snapshot':context.snapshot(),'provider':serialize_provider(provider)}]}
    return result


def save_drawing(state,document):
    draft=prepare_document(document);old=state.get('material_draft') or {}
    document=draft['drawing_document']
    if state.get('drawing_document')!=document:state.pop('drawing_proposal',None)
    state['drawing_document']=deepcopy(document);state['drawing_pending']=bool(draft['pending'])
    state['drawing_working_document']=deepcopy(document);state['drawing_assistance_document']=deepcopy(document)
    state.pop('drawing_assistance_issues',None)
    state['drawing_summary']={k:v for k,v in draft.items() if k not in ('preview_context','model_inputs','drawing_document')}
    if not draft['pending'] and old.get('structure_sha256')==draft['structure_sha256']:
        old['drawing_document']=deepcopy(document);old['drawing_sha256']=draft['drawing_sha256']
        return {'status':'structure_ready','unchanged':True,'requires_confirmation':not old.get('confirmed')}
    if old:state.setdefault('material_history',[]).append(deepcopy(old))
    draft['version']=old.get('version',0)+1
    state['material_draft']=draft;state['structure_pending']=not bool(draft['pending']);state['task_review_pending']=False
    if state.get('job_path'):state.setdefault('task_history',[]).append({'job_path':state['job_path'],'result_path':state.get('result_path')})
    for key in ('job_path','search_directory','result_path','search_summary','review','confirmed_task_digest','intent'):state.pop(key,None)
    state['interpretation_needed']=True
    return {'status':'needs_connectivity' if draft['pending'] else 'structure_ready','material':state['drawing_summary'],
            'requires_confirmation':not bool(draft['pending'])}


def validate_draft_shape(document):
    """Accept editable sketches while rejecting malformed drawing data."""
    if not isinstance(document,dict) or document.get('version')!='pagent-drawing-v1':
        raise ValueError('Unsupported drawing document')
    if document.get('mode') not in ('finite','periodic','unspecified'):
        raise ValueError('Choose a structure type')
    atoms=document.get('atoms');bonds=document.get('bonds');connections=document.get('connections')
    if not isinstance(atoms,list) or len(atoms)>150 or not isinstance(bonds,list) or len(bonds)>1000 or not isinstance(connections,list) or len(connections)>1000:
        raise ValueError('Invalid drawing lists or size')
    for key in ('name','notes','molfile','editor_issue'):
        if key in document and document[key] is not None and not isinstance(document[key],str):
            raise ValueError('Invalid drawing '+key)
    ids=set()
    for atom in atoms:
        if not isinstance(atom,dict):raise ValueError('Invalid atom record')
        key=atom.get('id');element=atom.get('element')
        if not isinstance(key,str) or not key or len(key)>40 or key in ids or not isinstance(element,str) or not element:
            raise ValueError('Invalid atom identifier or element')
        if any(type(atom.get(k)) not in (int,float) or not math.isfinite(atom[k]) for k in ('x','y')):
            raise ValueError('Invalid drawing position')
        if any(k in atom and type(atom[k]) is not int for k in ('charge','radical','isotope','hydrogens')):
            raise ValueError('Invalid atom state')
        if atom.get('hydrogen_mode','auto') not in ('auto','manual'):raise ValueError('Invalid hydrogen setting')
        ids.add(key)
    for bond in bonds:
        if not isinstance(bond,dict) or bond.get('a') not in ids or bond.get('b') not in ids:
            raise ValueError('Invalid bond record')
        order=bond.get('order',1)
        if type(order) not in (int,float) or not math.isfinite(order):raise ValueError('Invalid bond order')
    for connection in connections:
        if not isinstance(connection,dict) or not isinstance(connection.get('a'),str) or not isinstance(connection.get('b'),str):
            raise ValueError('Invalid connection record')
        offset=connection.get('offset')
        if not isinstance(offset,list) or len(offset)!=3 or any(type(x) is not int for x in offset):
            raise ValueError('Invalid connection offset')


def stage_assistance(state, document):
    """Stage an editable sketch without changing the confirmed material or task."""
    validate_draft_shape(document)
    state.pop('drawing_assistance_issues',None)
    proposal=state.get('drawing_proposal') or {}
    if proposal.get('document')!=document:
        state['drawing_working_document']=deepcopy(document)
    elif 'drawing_working_document' not in state:
        state['drawing_working_document']=deepcopy(state.get('drawing_document') or document)
    state['drawing_assistance_document']=deepcopy(document)


def visible_document(state):
    """Return the drawing currently shown to the user, if one exists."""
    proposal=state.get('drawing_proposal') or {}
    if proposal.get('document') is not None:return deepcopy(proposal['document'])
    for key in ('drawing_assistance_document','drawing_working_document','drawing_document'):
        if state.get(key) is not None:return deepcopy(state[key])
    return None


def _graph_facts(mol, *, ports=None):
    mol=Chem.Mol(mol)
    for atom in mol.GetAtoms():atom.SetAtomMapNum(0)
    mol=Chem.RemoveHs(mol)
    return {'canonical_smiles':Chem.MolToSmiles(mol,isomericSmiles=True),
            'formula':rdMolDescriptors.CalcMolFormula(mol),
            'charge':sum(atom.GetFormalCharge() for atom in mol.GetAtoms()),
            'radical':sum(atom.GetNumRadicalElectrons() for atom in mol.GetAtoms()),
            'ports':sum(atom.GetAtomicNum()==0 for atom in mol.GetAtoms()) if ports is None else ports}


def _comparison_mol(mol):
    mol=Chem.Mol(mol)
    for atom in mol.GetAtoms():atom.SetAtomMapNum(0)
    return Chem.RemoveHs(mol)


def _comparison_graph(mol):
    mol=_comparison_mol(mol)
    Chem.RemoveStereochemistry(mol)
    return Chem.MolToSmiles(mol,isomericSmiles=True)


def propose_edit(state, document, explanation, *, expected_smiles=None):
    working=state.get('drawing_working_document',state.get('drawing_document'))
    current=visible_document(state)
    if current and current.get('molfile') and not document.get('molfile'):
        source=Chem.MolFromMolBlock(current['molfile'],removeHs=False)
        if source is not None and (any(a.GetChiralTag()!=Chem.ChiralType.CHI_UNSPECIFIED for a in source.GetAtoms()) or any(b.GetStereo()!=Chem.BondStereo.STEREONONE for b in source.GetBonds())):
            raise ValueError('Preserve the specified stereochemistry in the proposed edit; use the native editor for a stereochemistry-preserving modification')
    draft=prepare_document(document);document=draft['drawing_document']
    if current is None:raise ValueError('Open a drawing before requesting an edit')
    actual=Chem.MolFromSmiles(draft['mapped_smiles'])
    facts=_graph_facts(actual,ports=len(draft['ports']))
    if expected_smiles is not None:
        if not isinstance(expected_smiles,str) or not expected_smiles.strip():raise ValueError('expected_smiles must be a complete SMILES when supplied')
        expected=Chem.MolFromSmiles(expected_smiles)
        if expected is None:raise ValueError('Invalid expected_smiles: supply a valid complete molecular structure')
        expected_has_stereo=(any(a.GetChiralTag()!=Chem.ChiralType.CHI_UNSPECIFIED for a in expected.GetAtoms()) or
                             any(b.GetStereo()!=Chem.BondStereo.STEREONONE for b in expected.GetBonds()))
        matching_graph=_comparison_graph(actual)==_comparison_graph(expected)
        matching_stereo=(not expected_has_stereo or
                         _comparison_mol(actual).HasSubstructMatch(_comparison_mol(expected),useChirality=True))
        if not matching_graph or not matching_stereo:
            target=_graph_facts(expected)
            raise ValueError('Proposed graph does not match the expected structure: actual '+facts['canonical_smiles']+
                ' (formula '+facts['formula']+'); expected '+target['canonical_smiles']+' (formula '+target['formula']+'). Correct the edit or clarify the target.')
    baseline=working if working is not None else current
    old_atoms={a['id']:a for a in baseline.get('atoms',[])};new_atoms={a['id']:a for a in document['atoms']}
    def bond_set(d):return {(tuple(sorted((b['a'],b['b']))),b['order']) for b in d.get('bonds',[])}
    changes={'added_atoms':sorted(set(new_atoms)-set(old_atoms)), 'removed_atoms':sorted(set(old_atoms)-set(new_atoms)),
             'changed_atoms':sorted(k for k in old_atoms.keys()&new_atoms.keys() if old_atoms[k]!=new_atoms[k]),
             'removed_bonds':[list(x[0])+[x[1]] for x in sorted(bond_set(baseline)-bond_set(document))],
             'added_bonds':[list(x[0])+[x[1]] for x in sorted(bond_set(document)-bond_set(baseline))],
             'connections_changed':baseline.get('connections')!=document.get('connections')}
    proposal={'document':deepcopy(document),'base_drawing_sha256':digest(working),'structure_sha256':draft['structure_sha256'],
              'actual_structure':facts,
              'agent_explanation':explanation,'explanation':('局部结构已显示，续链连接尚待补齐。' if draft['pending'] else '结构草稿已显示在画布中，原结构保持保留。') if state.get('language','zh')=='zh' else ('The local draft is displayed; continuation connections remain incomplete.' if draft['pending'] else 'The structure draft is displayed on the canvas; the original structure is retained.'),'changes':changes,'pending':draft['pending']}
    proposal['proposal_sha256']=digest(proposal);state['drawing_proposal']=proposal
    return {'status':'drawing_incomplete' if proposal.get('pending') else 'drawing_proposed','proposal':proposal,**facts,'completion_required':proposal.get('pending',[]),'next_action':(('续链连接尚未补齐。用户明确要线性两端口时用connections=null自动配对；只有缺少科学连接信息才问用户。' if state.get('language','zh')=='zh' else 'Connections remain incomplete. For an explicitly requested two-port linear repeat use connections=null; ask only for genuinely missing scientific connectivity.') if proposal.get('pending') else instruction('drawing_proposed',state.get('language','zh')))}


def adopt_proposal(state, expected, current_document):
    proposal=state.get('drawing_proposal')
    if not proposal or expected!=proposal['proposal_sha256']:raise ValueError('This drawing proposal has changed')
    working=state.get('drawing_working_document',state.get('drawing_document'))
    if digest(working)!=proposal['base_drawing_sha256'] or current_document!=working:
        raise ValueError('The drawing has changed. Ask PAGenT to work from the latest drawing before adopting this proposal.')
    state.setdefault('drawing_edit_history',[]).append({**deepcopy(proposal),'previous_document':deepcopy(working),'previous_issues':deepcopy(state.get('drawing_assistance_issues',[])),'applied':True})
    state['drawing_working_document']=deepcopy(proposal['document'])
    state['drawing_assistance_document']=deepcopy(proposal['document']);state.pop('drawing_proposal',None)
    return {'status':'drawing_working','adopted':True,'document':deepcopy(proposal['document'])}


def apply_edit_result(state,result):
    """Apply an agent drawing operation to the working canvas and retain its undo source."""
    proposal=result['proposal'];working=deepcopy(state.get('drawing_working_document',state.get('drawing_document')))
    receipt=adopt_proposal(state,proposal['proposal_sha256'],working)
    pending=proposal.get('pending',[])
    if pending:state['drawing_assistance_issues']=[{'kind':'incomplete','detail':item} for item in pending]
    else:state.pop('drawing_assistance_issues',None)
    return {'status':'drawing_working','document':receipt['document'],
            'reference':digest(receipt['document']),'actual_structure':proposal.get('actual_structure'),
            'changes':proposal['changes'],'completion_required':pending,
            'explanation':proposal.get('agent_explanation') or ('已更新画布。' if state.get('language','zh')=='zh' else 'Canvas updated.')}


def undo_applied_edit(state,current_document):
    history=state.get('drawing_edit_history',[])
    entry=next((item for item in reversed(history) if item.get('applied') and not item.get('undone')),None)
    working=state.get('drawing_working_document')
    if not entry or entry.get('previous_document') is None:raise ValueError('No AI drawing edit to undo')
    if current_document!=working or working!=entry.get('document'):
        raise ValueError('Canvas changed since the AI edit; undo the newer drawing changes first')
    document=deepcopy(entry['previous_document']);entry['undone']=True
    state['drawing_working_document']=deepcopy(document);state['drawing_assistance_document']=deepcopy(document)
    state.pop('drawing_proposal',None)
    if entry.get('previous_issues'):state['drawing_assistance_issues']=deepcopy(entry['previous_issues'])
    else:state.pop('drawing_assistance_issues',None)
    return {'status':'drawing_working','document':document,'undone':True}


def reject_proposal(state, expected):
    proposal=state.get('drawing_proposal')
    if not proposal or expected!=proposal['proposal_sha256']:raise ValueError('This drawing proposal has changed')
    state.setdefault('drawing_edit_history',[]).append({**deepcopy(proposal),'rejected':True})
    state.pop('drawing_proposal',None)
    working=state.get('drawing_working_document',state.get('drawing_document'))
    state['drawing_assistance_document']=deepcopy(working)
    return {'rejected':True,'document':deepcopy(working)}


def _inspection_graph(document):
    if not document.get('atoms'):
        return {'empty':True,'mode':document.get('mode','unspecified'),'atoms':[],'bonds':[],
                'ports':[],'connections':[],'pending':[],'formula':None,'canonical_smiles':None,
                'element_counts':{},'charge':0,'radical':0}
    draft=prepare_document(document)
    source=draft['drawing_document'];records={a['id']:a for a in source['atoms']}
    atom_states={a['id']:a for a in draft['atom_states']}
    atoms=[]
    for a in source['atoms']:
        if a['element']=='*':continue
        state=atom_states[a['id']]
        neighbors=[]
        for bond in source['bonds']:
            other=bond['b'] if bond['a']==a['id'] else bond['a'] if bond['b']==a['id'] else None
            if other is not None:
                neighbors.append({'id':other,'element':records[other]['element'],'order':bond['order']})
        atoms.append({'id':a['id'],'element':a['element'],'isotope':a.get('isotope',0),
                      'hydrogens':state['hydrogens'],'charge':state['charge'],
                      'radical':state['radical'],'neighbors':neighbors})
    mol=Chem.MolFromSmiles(draft['mapped_smiles'])
    facts=_graph_facts(mol,ports=len(draft['ports']))
    counts={}
    for atom in Chem.AddHs(mol).GetAtoms():
        if atom.GetAtomicNum():counts[atom.GetSymbol()]=counts.get(atom.GetSymbol(),0)+1
    return {'empty':False,'mode':source['mode'],'atoms':atoms,'bonds':deepcopy(source['bonds']),
            'ports':deepcopy(draft['ports']),'connections':deepcopy(source['connections']),
            'pending':list(draft['pending']),'formula':re.sub(r'\*(?:\d+)?','',facts['formula']),
            'canonical_smiles':facts['canonical_smiles'],'element_counts':counts,
            'charge':facts['charge'],'radical':facts['radical']}


def _inspection_changes(before,after):
    old={a['id']:a for a in before['atoms']};new={a['id']:a for a in after['atoms']}
    added=[new[k] for k in new if k not in old];removed=[old[k] for k in old if k not in new]
    changed=[]
    for key in sorted(old.keys() & new.keys()):
        fields={name:{'before':old[key][name],'after':new[key][name]}
                for name in ('element','isotope','hydrogens','charge','radical') if old[key][name]!=new[key][name]}
        if fields:changed.append({'id':key,**fields})
    def bonds(graph):return {tuple(sorted((b['a'],b['b']))):b['order'] for b in graph['bonds']}
    old_bonds,new_bonds=bonds(before),bonds(after)
    added_bonds=[{'a':a,'b':b,'order':new_bonds[(a,b)]} for a,b in sorted(new_bonds.keys()-old_bonds.keys())]
    removed_bonds=[{'a':a,'b':b,'order':old_bonds[(a,b)]} for a,b in sorted(old_bonds.keys()-new_bonds.keys())]
    changed_bonds=[{'a':a,'b':b,'before':old_bonds[(a,b)],'after':new_bonds[(a,b)]}
                   for a,b in sorted(old_bonds.keys()&new_bonds.keys()) if old_bonds[(a,b)]!=new_bonds[(a,b)]]
    return {'added_atoms':added,'removed_atoms':removed,'changed_atoms':changed,
            'added_bonds':added_bonds,'removed_bonds':removed_bonds,'changed_bonds':changed_bonds}


def inspect_structure(state, focus='summary', atom_ids=None):
    """Read the actually visible graph without adopting or changing it."""
    if focus not in ('summary','atoms','changes','continuation'):raise ValueError('Unknown structure inspection focus')
    if atom_ids is None:atom_ids=[]
    if not isinstance(atom_ids,list) or any(not isinstance(item,str) for item in atom_ids):
        raise ValueError('Atom identifiers must be a list of strings')
    zh=state.get('language','zh')!='en'
    proposal=state.get('drawing_proposal') or {}
    if proposal.get('document') is not None:source='proposal'
    elif state.get('drawing_assistance_document') is not None:source='visible'
    elif state.get('drawing_working_document') is not None:source='working'
    else:source='saved'
    document=visible_document(state)
    if document is None:
        return {'reply':'当前没有可核对的结构图。' if zh else 'There is no structure drawing to inspect.',
                'facts':{'source':None,'available':False},'read_only':True}
    try:graph=_inspection_graph(document)
    except (ValueError,TypeError,KeyError) as exc:
        return {'reply':('当前结构的价态或连接尚需核对，暂时无法确定完整图。' if zh else
                         'The drawing still needs its valence or connectivity resolved before it can be inspected.'),
                'facts':{'source':source,'available':False,'error':str(exc)},'read_only':True}
    facts={'source':source,'available':True,**graph}
    if graph['empty']:
        return {'reply':'当前画布为空，没有可核对的原子或连接。' if zh else 'The current canvas is empty; there are no atoms or connections to inspect.',
                'facts':facts,'read_only':True}
    by_id={a['id']:a for a in graph['atoms']}
    ports_by_id={p['id']:p for p in graph['ports']}
    unknown=[item for item in atom_ids if item not in by_id and item not in ports_by_id]
    if unknown:
        raise ValueError('Unknown atom identifier: '+', '.join(unknown)+'. Available atoms and continuation ports: '+', '.join([*by_id,*ports_by_id]))
    order_names=({1:'单键',1.5:'芳香键',2:'双键',3:'三键'} if zh else
                 {1:'single',1.5:'aromatic',2:'double',3:'triple'})
    def bond_name(order):return order_names.get(order,str(order))
    def atom_line(atom):
        neighbors=', '.join('`'+n['id']+'` ('+('续连接口' if n['element']=='*' and zh else 'continuation' if n['element']=='*' else n['element'])+', '+bond_name(n['order'])+')' for n in atom['neighbors'])
        if not neighbors:neighbors='无画出的相邻原子' if zh else 'no drawn neighbors'
        return ('- `'+atom['id']+'`（'+atom['element']+'）：相邻 '+neighbors+'；连接氢 '+str(atom['hydrogens'])+
                '；电荷 '+str(atom['charge'])+'；未成对电子 '+str(atom['radical'])+'。' if zh else
                '- `'+atom['id']+'` ('+atom['element']+'): neighbors '+neighbors+'; attached H '+str(atom['hydrogens'])+
                '; charge '+str(atom['charge'])+'; unpaired electrons '+str(atom['radical'])+'.')
    def port_line(port,include_partner=True):
        anchor=by_id[port['anchor']]
        partner=next((c['b'] if c['a']==port['id'] else c['a'] for c in graph['connections'] if port['id'] in (c['a'],c['b'])),None)
        if zh:
            line='- 续连接口 `'+port['id']+'` 接在 '+anchor['element']+' 原子 `'+anchor['id']+'` 上（该原子连接 '+str(anchor['hydrogens'])+' 个氢）'
            if not include_partner:return line+'。'
            return line+('，与接口 `'+partner+'` 配对。' if partner else '，尚未配对。')
        line='- Continuation port `'+port['id']+'` attaches to '+anchor['element']+' atom `'+anchor['id']+'` (attached H '+str(anchor['hydrogens'])+')'
        if not include_partner:return line+'.'
        return line+(' and is paired with port `'+partner+'`.' if partner else ' and is unpaired.')
    def bond_line(b):return '`'+b['a']+'`–`'+b['b']+'`（'+bond_name(b['order'])+'）' if zh else '`'+b['a']+'`–`'+b['b']+'` ('+bond_name(b['order'])+')'
    if focus=='atoms':
        selected=[a for a in graph['atoms'] if not atom_ids or a['id'] in atom_ids]
        selected_ports=[p for p in graph['ports'] if atom_ids and p['id'] in atom_ids]
        facts['selected_atom_ids']=[a['id'] for a in selected];facts['selected_port_ids']=[p['id'] for p in selected_ports]
        heading=('当前可见结构的原子（`'+graph['canonical_smiles']+'`，分子式 `'+graph['formula']+'`）：' if zh else
                 'Atoms in the visible structure (`'+graph['canonical_smiles']+'`, formula `'+graph['formula']+'`):')
        reply=heading+'\n\n'+'\n'.join([*(atom_line(atom) for atom in selected),*(port_line(port) for port in selected_ports)])
    elif focus=='changes':
        baseline=state.get('drawing_working_document',state.get('drawing_document'))
        if not proposal or baseline is None:
            facts['changes']=None
            reply='当前没有可与工作图比较的未采用建议。' if zh else 'There is no unadopted proposal to compare with the working drawing.'
        else:
            try:before=_inspection_graph(baseline)
            except (ValueError,TypeError,KeyError):
                return {'reply':'原工作图尚无法解析，不能可靠比较修改。' if zh else 'The working drawing cannot yet be parsed for a reliable comparison.',
                        'facts':{**facts,'changes':None},'read_only':True}
            changes=_inspection_changes(before,graph);facts['changes']=changes;lines=[]
            for a in changes['added_atoms']:
                lines.append(('- 新增原子 `'+a['id']+'`（'+a['element']+'，连接氢 '+str(a['hydrogens'])+'）。') if zh else
                             ('- Added atom `'+a['id']+'` ('+a['element']+', attached H '+str(a['hydrogens'])+').'))
            for a in changes['removed_atoms']:
                lines.append(('- 移除原子 `'+a['id']+'`（'+a['element']+'）。') if zh else
                             ('- Removed atom `'+a['id']+'` ('+a['element']+').'))
            labels=({'element':'元素','isotope':'同位素','hydrogens':'连接氢','charge':'电荷','radical':'未成对电子'} if zh else
                    {'element':'element','isotope':'isotope','hydrogens':'attached H','charge':'charge','radical':'unpaired electrons'})
            for change in changes['changed_atoms']:
                for field,label in labels.items():
                    if field in change:
                        value=change[field];lines.append(('- 原子 ' if zh else '- Atom ')+'`'+change['id']+'` '+label+
                            ('由 '+str(value['before'])+' 变为 '+str(value['after'])+'。' if zh else ' changed from '+str(value['before'])+' to '+str(value['after'])+'.'))
            for b in changes['added_bonds']:lines.append(('- 新增连接 ' if zh else '- Added bond ')+bond_line(b)+('。' if zh else '.'))
            for b in changes['removed_bonds']:lines.append(('- 移除连接 ' if zh else '- Removed bond ')+bond_line(b)+('。' if zh else '.'))
            for b in changes['changed_bonds']:
                lines.append(('- 连接 ' if zh else '- Bond ')+'`'+b['a']+'`–`'+b['b']+'` '+
                             (('由 '+bond_name(b['before'])+' 变为 '+bond_name(b['after'])+'。') if zh else
                              ('changed from '+bond_name(b['before'])+' to '+bond_name(b['after'])+'.')))
            reply=((('可见结构为 `'+graph['canonical_smiles']+'`，与未采用建议之前的工作图相比：') if zh else
                    ('The visible structure is `'+graph['canonical_smiles']+'`; compared with the working drawing before the proposal:'))+
                   '\n\n'+'\n'.join(lines)) if lines else ('建议与工作图的原子及键没有变化。' if zh else 'The proposal has no atom or bond changes relative to the working drawing.')
    elif focus=='continuation':
        lines=[]
        if graph['mode']=='finite':lines.append('这是完整分子，没有无限续链连接。' if zh else 'This is a complete molecule with no infinite continuation.')
        elif graph['mode']=='unspecified':lines.append('结构范围尚待确定。' if zh else 'The structure extent is not yet specified.')
        if graph['ports']:
            lines.append('图中的星号表示高分子在该处继续连接。' if zh else 'The stars mark where the polymer continues.')
            lines.extend(port_line(port,include_partner=False) for port in graph['ports'])
        for c in graph['connections']:
            lines.append(('续连接口 ' if zh else 'Continuation ports ')+'`'+c['a']+'` '+('与 ' if zh else 'and ')+
                         '`'+c['b']+'` '+('已配对，连接相邻重复单元。' if zh else 'are paired to adjacent repeat units.'))
        used={c[k] for c in graph['connections'] for k in ('a','b')}
        free=[p['id'] for p in graph['ports'] if p['id'] not in used]
        if free:lines.append(('尚未配对的续连接口：' if zh else 'Unpaired continuation ports: ')+', '.join('`'+item+'`' for item in free)+('。' if zh else '.'))
        if 'continuation_positions' in graph['pending']:lines.append('续链位置尚未指定。' if zh else 'Continuation positions have not been specified.')
        reply='\n\n'.join(lines) if lines else ('当前没有可确认的续链配对。' if zh else 'There is no established continuation pair.')
    else:
        if graph['mode']=='finite':kind='完整分子' if zh else 'a complete molecule'
        elif graph['mode']=='periodic':kind=('周期结构，续链已配对' if not graph['pending'] else '周期结构，部分续链信息待定') if zh else ('a periodic structure with paired continuation' if not graph['pending'] else 'a periodic structure with continuation details pending')
        else:kind='范围尚待确定的结构' if zh else 'a structure whose extent is not yet specified'
        bonds=', '.join(bond_line(b) for b in graph['bonds']) or ('没有画出的原子间键' if zh else 'no drawn inter-atom bonds')
        names={'C':'碳','H':'氢','O':'氧','N':'氮','S':'硫','F':'氟','Cl':'氯','Br':'溴','Si':'硅'}
        counts='、'.join((names.get(k,k)+' '+str(v)) if zh else (k+' '+str(v)) for k,v in graph['element_counts'].items())
        composition=('分子式' if graph['mode']=='finite' else '所示单元的组成' if graph['mode']=='periodic' else '所示结构的组成') if zh else ('molecular formula' if graph['mode']=='finite' else 'shown unit composition' if graph['mode']=='periodic' else 'shown structure composition')
        label=('当前可见的未采用建议是' if source=='proposal' else '当前可见的是') if zh else ('The visible unadopted proposal is ' if source=='proposal' else 'The visible drawing is ')
        reply=((label+kind+'；SMILES 为 `'+graph['canonical_smiles']+'`，'+composition+'为 `'+graph['formula']+'`。\n\n原子计数：'+counts+'；总电荷 '+str(graph['charge'])+'，未成对电子 '+str(graph['radical'])+'。\n\n画出的连接：'+bonds+'。') if zh else
               (label+kind+'; its SMILES is `'+graph['canonical_smiles']+'` and '+composition+' is `'+graph['formula']+'`.\n\nAtom counts: '+counts+'; total charge '+str(graph['charge'])+', unpaired electrons '+str(graph['radical'])+'.\n\nDrawn bonds: '+bonds+'.'))
    return {'reply':reply,'facts':facts,'read_only':True}


def drawing_tool_schema():
    from .drawing_tools import drawing_tool_schema as schema
    return schema()


def propose_edit_request(state,args):
    from .drawing_tools import propose_edit_request as propose
    return propose(state,args)
