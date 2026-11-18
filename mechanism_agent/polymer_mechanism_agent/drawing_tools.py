"""Compact model-facing drawing operations; documents remain the UI format."""
from copy import deepcopy
import re

from rdkit import Chem, rdBase
from rdkit.Chem import rdDepictor
from rdkit.Geometry import Point2D

from .drawing import ELEMENTS, propose_edit, visible_document


def drawing_tool_schema():
    string={'type':'string'}
    connection={'type':'object','properties':{'a':string,'b':string,'offset':{
        'type':'array','items':{'type':'integer'},'minItems':3,'maxItems':3}},
        'required':['a','b','offset'],'additionalProperties':False}
    atom={'type':'object','properties':{
        'op':{'type':'string','enum':['add','update','remove']},'id':string,
        'element':{'type':'string','enum':sorted(ELEMENTS)},'charge':{'type':'integer','minimum':-3,'maximum':3},
        'radical':{'type':'integer','minimum':0,'maximum':2},'isotope':{'type':'integer','minimum':0,'maximum':300},
        'hydrogens':{'type':'integer','minimum':0,'maximum':8},
        'hydrogen_mode':{'type':'string','enum':['auto','manual']}},
        'required':['op','id'],'additionalProperties':False}
    bond={'type':'object','properties':{'op':{'type':'string','enum':['add','set','remove']},
        'a':string,'b':string,'order':{'type':'number','enum':[1,1.5,2,3]}},
        'required':['op','a','b'],'additionalProperties':False}
    return {'type':'function','function':{'name':'propose_drawing_edit',
        'description':('Update the working canvas for a requested drawing or edit; applied edits can be undone without changing an existing research result. Use replace with mapped_smiles '
            'for a whole structure, edit with atom_edits and bond_edits for local changes, or assemble '
            'with ordered units to join verified catalog repeats or explicitly supplied two-port repeats into one periodic linear structure. '
            'Adding a functional group means adding its atoms and bonds; do not replace a backbone element to imitate addition. '
            'If the user names a complete target molecule, independently supply its full expected_smiles so the actual graph can be checked. '
            'A SMILES map :N becomes atom ID aN; mapped continuation markers can be named aN, *:N or [*:N] in connections. '
            'For one connected linear repeat with exactly two degree-one * ports, omit connections to use the unique neighbouring-repeat pair. '
            'Draw the local backbone and side groups fully; * is a single-bonded continuation endpoint, not an R group, radical or cap. '
            'For a request to make both ends infinite, preserve the existing backbone and replace only the actual cut endpoints and their connections. '
            'Omit connections and mode on edits to preserve them. Coordinates are generated automatically.'),
        'parameters':{'type':'object','properties':{
            'kind':{'type':'string','enum':['replace','edit','assemble']},'explanation':string,
            'units':{'type':'array','minItems':2,'description':'For assemble, supply repeats in chain order. Each item has exactly one catalog_name or repeat_smiles; a supplied repeat uses [*:1] for its left port and [*:2] for its right port. The program joins units and pairs the two outer ports.',
                'items':{'type':'object','properties':{'catalog_name':string,'repeat_smiles':string},'additionalProperties':False}},
            'mapped_smiles':{'type':['string','null']},
            'expected_smiles':{'type':['string','null'],'description':'Full independently specified target SMILES when the user names a complete target molecule; the actual connectivity, charge, radicals and isotopes must match.'},
            'mode':{'type':['string','null'],'enum':['finite','periodic','unspecified',None]},
            'connections':{'type':['array','null'],'items':connection,
                'description':'For a connected periodic graph with exactly two degree-one * ports, omit or use null to connect them as one linear repeat. An explicit array is used as supplied; multiple ports require explicit connectivity.'},
            'atom_edits':{'type':'array','items':atom},'bond_edits':{'type':'array','items':bond}},
            'required':['kind','explanation'],'additionalProperties':False}}}


def _atom_record(atom, atom_id, x, y):
    manual=atom.GetNoImplicit() and atom.GetSymbol()!='*'
    return {'id':atom_id,'element':atom.GetSymbol(),'x':x,'y':y,
        'charge':atom.GetFormalCharge(),'radical':atom.GetNumRadicalElectrons(),
        'isotope':atom.GetIsotope(),'hydrogen_mode':'manual' if manual else 'auto',
        'hydrogens':atom.GetNumExplicitHs() if manual else 0}


def _make_document(mol, ids, current, mode, connections, old_records=None):
    old_records=old_records or {}
    coords={i:Point2D((old_records[k]['x']-450)/40,(250-old_records[k]['y'])/40)
            for i,k in enumerate(ids) if k in old_records and 'x' in old_records[k] and 'y' in old_records[k]}
    try:
        Chem.SanitizeMol(mol)
        rdDepictor.Compute2DCoords(mol,coordMap=coords)
    except Exception as exc:
        import re
        match=re.search(r'atom\s*#\s*(\d+)',str(exc),re.IGNORECASE)
        atom_id=ids[int(match.group(1))] if match and int(match.group(1))<len(ids) else None
        raise ValueError(('Atom '+atom_id+': ' if atom_id else '')+'check valence and hydrogens: '+str(exc)) from exc
    conf=mol.GetConformer()
    atoms=[]
    for i,atom in enumerate(mol.GetAtoms()):
        pos=conf.GetAtomPosition(i)
        record=_atom_record(atom,ids[i],450+pos.x*40,250-pos.y*40)
        if ids[i] in old_records:
            old=old_records[ids[i]]
            if (record['charge']!=old.get('charge',0) or record['radical']!=old.get('radical',0)
                    or record['isotope']!=old.get('isotope',0)):
                raise ValueError('Atom '+ids[i]+': the requested charge, radical or isotope is inconsistent with its hydrogens and bonds')
            if 'x' in old and 'y' in old:record.update(x=old['x'],y=old['y'])
            record.update(hydrogen_mode=old.get('hydrogen_mode','auto'),hydrogens=old.get('hydrogens',0))
        atoms.append(record)
    bonds=[{'a':ids[b.GetBeginAtomIdx()],'b':ids[b.GetEndAtomIdx()],
            'order':b.GetBondTypeAsDouble()} for b in mol.GetBonds()]
    return {'version':'pagent-drawing-v1','name':current.get('name',''),'notes':current.get('notes',''),
        'mode':mode,'atoms':atoms,'bonds':bonds,'connections':deepcopy(connections),
        'molfile':Chem.MolToMolBlock(mol,kekulize=False)}


def _replace(current, args):
    smiles=args.get('mapped_smiles')
    if not isinstance(smiles,str) or not smiles.strip():raise ValueError('replace requires mapped_smiles')
    mode=args.get('mode')
    if mode not in ('finite','periodic','unspecified'):raise ValueError('replace requires a structure mode')
    mol=Chem.MolFromSmiles(smiles)
    if mol is None:raise ValueError('Invalid mapped SMILES or valence')
    maps=[a.GetAtomMapNum() for a in mol.GetAtoms() if a.GetAtomMapNum()]
    if len(maps)!=len(set(maps)):raise ValueError('Each SMILES atom map must be unique')
    used=set(maps);ids=[];cursor=1
    for atom in mol.GetAtoms():
        number=atom.GetAtomMapNum()
        if not number:
            while cursor in used:cursor+=1
            number=cursor;used.add(number);cursor+=1
        ids.append('a'+str(number))
    ports={atom_id for atom_id,atom in zip(ids,mol.GetAtoms()) if atom.GetAtomicNum()==0}
    mapped_ports={atom_id for atom_id,atom in zip(ids,mol.GetAtoms()) if atom.GetAtomicNum()==0 and atom.GetAtomMapNum()}
    raw_connections=args.get('connections')
    connections=deepcopy(raw_connections or [])
    if (raw_connections is None and mode=='periodic' and len(ports)==2
            and len(Chem.GetMolFrags(mol))==1
            and all(atom.GetDegree()==1 for atom in mol.GetAtoms() if atom.GetAtomicNum()==0)):
        a,b=sorted(ports,key=lambda value:int(value[1:]))
        connections=[{'a':a,'b':b,'offset':[1,0,0]}]
    for connection in connections:
        for field in ('a','b'):
            value=connection.get(field)
            match=re.fullmatch(r'(?:\*:(\d+)|\[\*:(\d+)\])',value) if isinstance(value,str) else None
            if match:
                number=match.group(1) or match.group(2);normalized='a'+str(int(number))
                if normalized not in mapped_ports:
                    raise ValueError('Continuation '+str(value)+' does not identify a mapped * port. Available port IDs: '+(', '.join(sorted(ports)) or '(none)'))
                connection[field]=normalized
            elif value not in ports:
                raise ValueError('Unknown continuation port '+str(value)+'. Available port IDs: '+(', '.join(sorted(ports)) or '(none)'))
    return _make_document(mol,ids,current,mode,connections)


def _catalog_repeat_smiles(name):
    # Reuse the actual catalog input templates, never a stored task goal or pathway.
    from .session import CATALOG, root_kernel
    from .store import read
    if not isinstance(name,str) or name not in CATALOG:
        raise ValueError('Unknown catalog repeat '+str(name)+'. Available names: '+', '.join(sorted(CATALOG)))
    template=read(root_kernel()/'examples'/CATALOG[name])
    repeat=template.get('polymer',{}).get('repeat_smiles')
    if not repeat:
        repeats={item.get('source_repeat_smiles') for context in template.get('contexts',[])
                 for item in context.get('provider',{}).get('content',{}).get('templates',[])
                 if item.get('source_repeat_smiles')}
        if len(repeats)!=1:raise ValueError('Catalog material '+name+' does not have one unambiguous repeat structure')
        repeat=repeats.pop()
    return repeat


def _assemble(current, args):
    units=args.get('units')
    if not isinstance(units,list) or len(units)<2:raise ValueError('assemble requires at least two ordered repeat units')
    if args.get('mode') not in (None,'periodic') or args.get('connections') is not None:
        raise ValueError('assemble builds one periodic linear repeat and automatically pairs its two outer ports')
    molecules=[]
    for index,unit in enumerate(units):
        if not isinstance(unit,dict) or set(unit) not in ({'catalog_name'},{'repeat_smiles'}):
            raise ValueError('Unit '+str(index+1)+' requires exactly one catalog_name or repeat_smiles')
        smiles=_catalog_repeat_smiles(unit['catalog_name']) if 'catalog_name' in unit else unit['repeat_smiles']
        if not isinstance(smiles,str) or not smiles.strip():raise ValueError('Unit '+str(index+1)+' requires a repeat SMILES')
        mol=Chem.MolFromSmiles(smiles)
        if mol is None or len(Chem.GetMolFrags(mol))!=1:
            raise ValueError('Unit '+str(index+1)+' must be a valid connected repeat structure')
        ports=[a for a in mol.GetAtoms() if a.GetAtomicNum()==0]
        if (len(ports)!=2 or {a.GetAtomMapNum() for a in ports}!={1,2}
                or any(a.GetDegree()!=1 or a.GetNeighbors()[0].GetAtomicNum()==0
                       or a.GetBonds()[0].GetBondType()!=Chem.BondType.SINGLE
                       or a.GetFormalCharge() or a.GetNumRadicalElectrons() or a.GetIsotope() for a in ports)):
            raise ValueError('Unit '+str(index+1)+' needs exactly two singly bonded continuation markers [*:1] and [*:2]')
        for atom in mol.GetAtoms():
            if atom.GetAtomicNum()!=0:atom.SetAtomMapNum(0)
            elif atom.GetAtomMapNum()==1:atom.SetAtomMapNum(1 if index==0 else index+2)
            else:atom.SetAtomMapNum(2 if index==len(units)-1 else index+3)
        molecules.append(mol)
    merged=molecules[0]
    for mol in molecules[1:]:merged=Chem.CombineMols(merged,mol)
    try:
        with rdBase.BlockLogs():merged=Chem.molzip(merged)
        Chem.SanitizeMol(merged)
    except Exception as exc:
        raise ValueError('Cannot join the supplied repeat units: '+str(exc)) from exc
    ports=[a.GetAtomMapNum() for a in merged.GetAtoms() if a.GetAtomicNum()==0]
    if sorted(ports)!=[1,2] or len(Chem.GetMolFrags(merged))!=1:
        raise ValueError('The supplied repeat units could not be joined into one linear structure')
    smiles=Chem.MolToSmiles(merged,isomericSmiles=True)
    return _replace(current,{'mapped_smiles':smiles,'mode':'periodic','connections':None})


def _load_graph(document):
    atoms=document.get('atoms',[]);bonds=document.get('bonds',[])
    ids=[a['id'] for a in atoms]
    if len(set(ids))!=len(ids):raise ValueError('Each atom needs a unique identifier')
    if document.get('molfile'):
        raw=Chem.MolFromMolBlock(document['molfile'],sanitize=False,removeHs=False,strictParsing=True)
        if raw is None or raw.GetNumAtoms()!=len(atoms):raise ValueError('Editor molfile does not match the working drawing')
        for i,record in enumerate(atoms):
            atom=raw.GetAtomWithIdx(i)
            if record['element']=='*' and atom.GetAtomicNum()==0 and atom.HasProp('dummyLabel'):atom.ClearProp('dummyLabel')
            if (atom.GetSymbol()!=record['element'] or atom.GetFormalCharge()!=record.get('charge',0)
                or atom.GetNumRadicalElectrons()!=record.get('radical',0) or atom.GetIsotope()!=record.get('isotope',0)):
                raise ValueError('Atom '+record['id']+': editor state differs from the working drawing')
        expected={frozenset((ids.index(b['a']),ids.index(b['b']))):b['order'] for b in bonds}
        actual={frozenset((b.GetBeginAtomIdx(),b.GetEndAtomIdx())):b.GetBondTypeAsDouble() for b in raw.GetBonds()}
        if actual!=expected:raise ValueError('Editor bonds differ from the working drawing')
        rw=Chem.RWMol(raw)
    else:
        rw=Chem.RWMol()
        for record in atoms:rw.AddAtom(Chem.Atom(record['element']))
        for bond in bonds:
            if bond['a'] not in ids or bond['b'] not in ids:raise ValueError('Bond references an unknown atom')
            rw.AddBond(ids.index(bond['a']),ids.index(bond['b']),_bond_type(bond['order']))
    for index,record in enumerate(atoms):_set_atom(rw.GetAtomWithIdx(index),record)
    return rw,ids


def _bond_type(order):
    try:return {1:Chem.BondType.SINGLE,1.5:Chem.BondType.AROMATIC,2:Chem.BondType.DOUBLE,3:Chem.BondType.TRIPLE}[order]
    except (KeyError,TypeError):raise ValueError('Bond order must be 1, 1.5, 2 or 3')


def _set_atom(atom, record):
    element=record.get('element')
    if element not in ELEMENTS:raise ValueError('Atom '+record['id']+': unsupported element '+str(element))
    atom.SetAtomicNum(Chem.GetPeriodicTable().GetAtomicNumber(element) if element!='*' else 0)
    atom.SetFormalCharge(record.get('charge',0));atom.SetNumRadicalElectrons(record.get('radical',0))
    atom.SetIsotope(record.get('isotope',0))
    manual=record.get('hydrogen_mode','auto')=='manual'
    atom.SetNoImplicit(manual);atom.SetNumExplicitHs(record.get('hydrogens',0) if manual else 0)


def _edit(current, args):
    rw,ids=_load_graph(current)
    records={a['id']:deepcopy(a) for a in current.get('atoms',[])}
    edits=args.get('atom_edits') or [];seen=set();removed=[]
    for edit in edits:
        atom_id=edit['id'];op=edit['op']
        if atom_id in seen:raise ValueError('Atom '+atom_id+' is edited more than once')
        seen.add(atom_id)
        if op=='add':
            if atom_id in records:raise ValueError('Atom '+atom_id+' already exists')
            if 'element' not in edit:raise ValueError('Atom '+atom_id+': add requires an element')
            record={'id':atom_id,'element':edit['element'],'charge':0,'radical':0,'isotope':0,
                    'hydrogens':0,'hydrogen_mode':'auto'}
            record.update({k:v for k,v in edit.items() if k not in ('op','id')})
            if record['hydrogen_mode']=='manual' and 'hydrogens' not in edit:raise ValueError('Atom '+atom_id+': manual hydrogen mode requires hydrogens')
            atom=Chem.Atom(record['element']);_set_atom(atom,record);rw.AddAtom(atom);ids.append(atom_id);records[atom_id]=record
        elif op=='update':
            if atom_id not in records:raise ValueError('Unknown atom '+atom_id)
            record=records[atom_id]
            if edit.get('hydrogen_mode')=='manual' and record.get('hydrogen_mode','auto')!='manual' and 'hydrogens' not in edit:
                raise ValueError('Atom '+atom_id+': manual hydrogen mode requires hydrogens')
            record.update({k:v for k,v in edit.items() if k not in ('op','id')})
            _set_atom(rw.GetAtomWithIdx(ids.index(atom_id)),record)
        elif op=='remove':
            if atom_id not in records:raise ValueError('Unknown atom '+atom_id)
            removed.append(atom_id)
        else:raise ValueError('Unknown atom edit operation')
    for edit in args.get('bond_edits') or []:
        a,b=edit['a'],edit['b'];op=edit['op']
        if a not in ids or b not in ids or a==b:raise ValueError('Invalid bond atoms '+str(a)+' and '+str(b))
        ia,ib=ids.index(a),ids.index(b);bond=rw.GetBondBetweenAtoms(ia,ib)
        if op=='add':
            if bond:raise ValueError('Bond '+a+'–'+b+' already exists')
            if 'order' not in edit:raise ValueError('Bond '+a+'–'+b+' needs an order')
            rw.AddBond(ia,ib,_bond_type(edit['order']))
        elif op=='set':
            if not bond:raise ValueError('Bond '+a+'–'+b+' does not exist')
            if 'order' not in edit:raise ValueError('Bond '+a+'–'+b+' needs an order')
            bond.SetBondType(_bond_type(edit['order']))
        elif op=='remove':
            if not bond:raise ValueError('Bond '+a+'–'+b+' does not exist')
            rw.RemoveBond(ia,ib)
        else:raise ValueError('Unknown bond edit operation')
    for index in sorted((ids.index(k) for k in removed),reverse=True):
        rw.RemoveAtom(index);ids.pop(index)
    mode=args.get('mode') if args.get('mode') is not None else current.get('mode','unspecified')
    connections=args.get('connections') if args.get('connections') is not None else current.get('connections',[])
    old={k:v for k,v in records.items() if k in ids}
    return _make_document(rw.GetMol(),ids,current,mode,connections,old)


def propose_edit_request(state, args):
    current=visible_document(state)
    kind=args.get('kind')
    if current is None:
        if kind not in ('replace','assemble'):raise ValueError('Use replace or assemble to create a drawing before applying edits')
        current={'version':'pagent-drawing-v1','name':'','mode':'unspecified','notes':'',
                 'atoms':[],'bonds':[],'connections':[]}
        document=_replace(current,args) if kind=='replace' else _assemble(current,args)
        staged={**state,'drawing_working_document':deepcopy(current),'drawing_assistance_document':deepcopy(current)}
        result=propose_edit(staged,document,args['explanation'],expected_smiles=args.get('expected_smiles'))
        state['drawing_working_document']=deepcopy(current)
        state['drawing_assistance_document']=deepcopy(current)
        state['drawing_proposal']=staged['drawing_proposal']
        return result
    if kind=='replace':document=_replace(current,args)
    elif kind=='edit':document=_edit(current,args)
    elif kind=='assemble':document=_assemble(current,args)
    else:raise ValueError('Choose replace, edit or assemble')
    return propose_edit(state,document,args['explanation'],expected_smiles=args.get('expected_smiles'))
