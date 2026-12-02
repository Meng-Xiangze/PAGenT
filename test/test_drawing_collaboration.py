import sys, unittest
from copy import deepcopy
from pathlib import Path

sys.path[:0]=[str(Path(__file__).resolve().parents[1]/'mechanism_agent'),
              str(Path(__file__).resolve().parents[1]/'mechanism_kernel')]
from rdkit import Chem
from rdkit.Chem import rdDepictor
from jsonschema import validate
from polymer_mechanism_agent.drawing import (
    adopt_proposal, drawing_tool_schema, inspect_structure, prepare_document, propose_edit_request,
    reject_proposal, save_drawing, stage_assistance, visible_document)


def drawing(smiles):
    mol=Chem.MolFromSmiles(smiles);rdDepictor.Compute2DCoords(mol);conf=mol.GetConformer()
    atoms=[]
    for i,a in enumerate(mol.GetAtoms()):
        p=conf.GetAtomPosition(i);manual=a.GetNoImplicit() and a.GetSymbol()!='*'
        atoms.append({'id':'a'+str(i+1),'element':a.GetSymbol(),'x':450+p.x*40,'y':250-p.y*40,
            'charge':a.GetFormalCharge(),'radical':a.GetNumRadicalElectrons(),'isotope':a.GetIsotope(),
            'hydrogen_mode':'manual' if manual else 'auto','hydrogens':a.GetNumExplicitHs() if manual else 0})
    return {'version':'pagent-drawing-v1','name':'fixture','mode':'finite','notes':'',
        'atoms':atoms,'bonds':[{'a':'a'+str(b.GetBeginAtomIdx()+1),'b':'a'+str(b.GetEndAtomIdx()+1),
        'order':b.GetBondTypeAsDouble()} for b in mol.GetBonds()],'connections':[],
        'molfile':Chem.MolToMolBlock(mol,kekulize=False)}


def blank():
    return {'version':'pagent-drawing-v1','name':'','mode':'unspecified','notes':'',
            'atoms':[],'bonds':[],'connections':[]}


def replace(smiles, mode='finite', connections=None):
    return {'kind':'replace','mapped_smiles':smiles,'mode':mode,
            'connections':connections or [],'explanation':'Requested structure.'}


class DrawingCollaboration(unittest.TestCase):
    def test_schema_exposes_compact_graph_inputs(self):
        spec=drawing_tool_schema()['function'];fields=spec['parameters']['properties']
        self.assertNotIn('document',fields)
        self.assertEqual(set(fields['kind']['enum']),{'replace','edit','assemble'})
        validate(replace('[*:1]CC[*:2]','periodic',[{'a':'a1','b':'a2','offset':[1,0,0]}]),spec['parameters'])
        validate({'kind':'assemble','units':[{'repeat_smiles':'[*:1]CC[*:2]'},{'repeat_smiles':'[*:1]CO[*:2]'}],
                  'explanation':'Ordered repeats.'},spec['parameters'])

    def test_assemble_ordered_repeats_builds_the_joined_graph(self):
        state={'job_path':'old/job','result_path':'old/result'}
        original=drawing('[CH3]');stage_assistance(state,original)
        receipt=propose_edit_request(state,{'kind':'assemble',
            'units':[{'repeat_smiles':'[*:1]CC(C)(C(=O)OC)[*:2]'},{'repeat_smiles':'[*:1]CC(c1ccccc1)[*:2]'}],
            'explanation':'One repeat of each.'})
        expected=Chem.MolToSmiles(Chem.MolFromSmiles('*CC(C)(C(=O)OC)CC(c1ccccc1)*'))
        self.assertEqual(receipt['canonical_smiles'],expected)
        self.assertEqual((receipt['formula'],receipt['charge'],receipt['radical'],receipt['ports']),
                         ('C13H16*2O2',0,0,2))
        proposal=receipt['proposal'];self.assertFalse(proposal['pending'])
        self.assertEqual(proposal['document']['mode'],'periodic')
        self.assertEqual(proposal['document']['connections'],[{'a':'a1','b':'a2','offset':[1,0,0]}])
        self.assertEqual(state['drawing_working_document'],original)
        self.assertNotIn('drawing_document',state)
        self.assertEqual((state['job_path'],state['result_path']),('old/job','old/result'))

    def test_assemble_unknown_units_preserves_order_and_attributes(self):
        state={};receipt=propose_edit_request(state,{'kind':'assemble',
            'units':[{'repeat_smiles':'[*:1]CC(F)[*:2]'},
                     {'repeat_smiles':'[*:1]OC[*:2]'}],
            'explanation':'Join these repeats.'})
        expected=Chem.MolToSmiles(Chem.MolFromSmiles('*CC(F)OC*'))
        self.assertEqual(receipt['canonical_smiles'],expected)
        self.assertEqual(receipt['ports'],2);self.assertNotIn('drawing_document',state)
        state={};receipt=propose_edit_request(state,{'kind':'assemble',
            'units':[{'repeat_smiles':'[*:1]C([13CH3])([NH3+])C[*:2]'},
                     {'repeat_smiles':'[*:1]C([CH2])C[*:2]'}],
            'explanation':'Keep atom states.'})
        atoms=receipt['proposal']['document']['atoms']
        self.assertEqual((receipt['charge'],receipt['radical'],receipt['ports']),(1,1,2))
        self.assertEqual(sum(a['isotope']==13 for a in atoms),1)
        self.assertEqual(sum(a['charge']==1 for a in atoms),1)
        self.assertEqual(sum(a['radical']==1 for a in atoms),1)
        self.assertEqual(sum(a['hydrogens']==2 and a['radical']==1 for a in atoms),1)

    def test_assemble_preserves_outer_port_direction_and_internal_stereo(self):
        state={};receipt=propose_edit_request(state,{'kind':'assemble',
            'units':[{'repeat_smiles':'[*:1]NCC[*:2]'},
                     {'repeat_smiles':'[*:1]OCS[*:2]'}],
            'explanation':'Keep repeat order.'})
        doc=receipt['proposal']['document'];atoms={a['id']:a for a in doc['atoms']}
        def anchor(port):
            bond=next(b for b in doc['bonds'] if port in (b['a'],b['b']))
            return atoms[bond['b'] if bond['a']==port else bond['a']]['element']
        self.assertEqual((anchor('a1'),anchor('a2')),('N','S'))
        self.assertEqual(receipt['canonical_smiles'],Chem.MolToSmiles(Chem.MolFromSmiles('*NCCOCS*')))
        state={};receipt=propose_edit_request(state,{'kind':'assemble',
            'units':[{'repeat_smiles':'[*:1]C[C@H](F)CC[*:2]'},
                     {'repeat_smiles':'[*:1]OC[*:2]'}],
            'explanation':'Keep stereochemistry.'})
        mol=Chem.MolFromMolBlock(receipt['proposal']['document']['molfile'])
        for atom in mol.GetAtoms():atom.SetAtomMapNum(0)
        expected=Chem.MolFromSmiles('*C[C@H](F)CCOC*')
        self.assertEqual(Chem.MolToSmiles(mol,isomericSmiles=True),
                         Chem.MolToSmiles(expected,isomericSmiles=True))

    def test_assemble_accepts_more_than_two_repeats_in_order(self):
        state={};receipt=propose_edit_request(state,{'kind':'assemble',
            'units':[{'repeat_smiles':'[*:1]CC(C)(C(=O)OC)[*:2]'},{'repeat_smiles':'[*:1]CC(c1ccccc1)[*:2]'},{'repeat_smiles':'[*:1]CC(C)(C(=O)OC)[*:2]'}],
            'explanation':'Three ordered units.'})
        expected=Chem.MolToSmiles(Chem.MolFromSmiles('*CC(C)(C(=O)OC)CC(c1ccccc1)CC(C)(C(=O)OC)*'))
        self.assertEqual(receipt['canonical_smiles'],expected)
        self.assertEqual((receipt['ports'],receipt['charge'],receipt['radical']),(2,0,0))

    def test_assemble_rejects_ambiguous_units_without_mutation(self):
        base={'kind':'assemble','units':[{'repeat_smiles':'[*:1]CC[*:2]'},{'repeat_smiles':'[*:1]CO[*:2]'}],
              'explanation':'Join repeats.'}
        variants=[
            {**base,'units':[{'repeat_smiles':'[*:1]CC[*:2]'}]},
            {**base,'units':[{'catalog_name':'PMMA','repeat_smiles':'[*:1]CC[*:2]'}, {'repeat_smiles':'[*:1]CO[*:2]'}]},
            {**base,'units':[{'catalog_name':'unknown'},{'repeat_smiles':'[*:1]CO[*:2]'}]},
            {**base,'units':[{'repeat_smiles':'*CC*'},{'repeat_smiles':'[*:1]CO[*:2]'}]},
            {**base,'units':[{'repeat_smiles':'[*:1]C.[*:2]C'},{'repeat_smiles':'[*:1]CO[*:2]'}]},
            {**base,'units':[{'repeat_smiles':'[*:1]=CC[*:2]'},{'repeat_smiles':'[*:1]CO[*:2]'}]},
            {**base,'mode':'finite'}, {**base,'connections':[]}]
        for args in variants:
            state={'job_path':'old/job','result_path':'old/result'};before=deepcopy(state)
            with self.subTest(args=args),self.assertRaises(ValueError):propose_edit_request(state,args)
            self.assertEqual(state,before)

    def test_replace_on_blank_normalizes_inverse_connections(self):
        state={};stage_assistance(state,blank())
        args=replace('[*:1]CC[*:2]','periodic',[
            {'a':'a1','b':'a2','offset':[1,0,0]},
            {'a':'a2','b':'a1','offset':[-1,0,0]}])
        p=propose_edit_request(state,args)['proposal']
        self.assertEqual(state['drawing_working_document'],blank())
        self.assertNotIn('drawing_document',state)
        self.assertEqual(p['document']['connections'],[args['connections'][0]])
        self.assertEqual({a['id'] for a in p['document']['atoms']},{'a1','a2','a3','a4'})
        self.assertFalse(prepare_document(p['document'])['pending'])
        other={};stage_assistance(other,blank())
        reverse=propose_edit_request(other,replace('[*:1]CC[*:2]','periodic',[args['connections'][1]]))['proposal']
        self.assertEqual(reverse['document']['connections'],p['document']['connections'])
        self.assertEqual(reverse['structure_sha256'],p['structure_sha256'])

    def test_plain_task_can_create_unsaved_proposal_without_open_canvas(self):
        state={'job_path':'existing/job','result_path':'existing/result'}
        p=propose_edit_request(state,replace('C=C'))['proposal']
        self.assertEqual(state['drawing_working_document'],blank())
        self.assertNotIn('drawing_document',state)
        self.assertNotIn('material_draft',state)
        adopted=adopt_proposal(state,p['proposal_sha256'],blank())
        self.assertEqual(adopted['document'],p['document'])
        self.assertNotIn('drawing_document',state)
        self.assertEqual(state['job_path'],'existing/job');self.assertEqual(state['result_path'],'existing/result')

    def test_connection_conflict_names_port(self):
        state={};stage_assistance(state,blank())
        args=replace('[*:1]CC([*:3])C[*:2]','periodic',[
            {'a':'a1','b':'a2','offset':[1,0,0]},
            {'a':'a1','b':'a3','offset':[1,0,0]}])
        with self.assertRaisesRegex(ValueError,'a1'):
            propose_edit_request(state,args)
        self.assertNotIn('drawing_proposal',state)

    def test_mapped_port_aliases_are_exact_and_report_available_ids(self):
        state={};stage_assistance(state,blank())
        args=replace('[*:1]CC[*:2]','periodic',[{'a':'*:1','b':'[*:2]','offset':[1,0,0]}])
        proposal=propose_edit_request(state,args)['proposal']
        self.assertEqual(proposal['document']['connections'],[{'a':'a1','b':'a2','offset':[1,0,0]}])
        self.assertFalse(prepare_document(proposal['document'])['pending'])
        with self.assertRaisesRegex(ValueError,r'Available port IDs: a1, a2'):
            propose_edit_request(state,replace('[*:1]CC[*:2]','periodic',[{'a':'*:3','b':'a2','offset':[1,0,0]}]))
        with self.assertRaisesRegex(ValueError,r'Available port IDs: a1, a2'):
            propose_edit_request(state,replace('[*:1]CC[*:2]','periodic',[{'a':'1','b':'a2','offset':[1,0,0]}]))

    def test_only_unambiguous_linear_repeats_default_connections(self):
        base={'kind':'replace','mapped_smiles':'[*:1]CC[*:2]','mode':'periodic','explanation':'Linear repeat.'}
        for marker in ('omitted','null'):
            state={};stage_assistance(state,blank());args=deepcopy(base)
            if marker=='null':args['connections']=None
            proposal=propose_edit_request(state,args)['proposal']
            self.assertEqual(proposal['document']['connections'],[{'a':'a1','b':'a2','offset':[1,0,0]}])
            self.assertFalse(proposal['pending'])
        state={};stage_assistance(state,blank())
        explicit=propose_edit_request(state,{**base,'connections':[]})['proposal']
        self.assertEqual(explicit['document']['connections'],[])
        self.assertIn('continuation_connections',explicit['pending'])
        state={};stage_assistance(state,blank())
        multiple=propose_edit_request(state,{**base,'mapped_smiles':'[*:1]CC([*:3])C[*:2]'})['proposal']
        self.assertEqual(multiple['document']['connections'],[])
        self.assertIn('continuation_connections',multiple['pending'])
        state={};stage_assistance(state,blank())
        disconnected=propose_edit_request(state,{**base,'mapped_smiles':'[*:1]C.[*:2]C'})['proposal']
        self.assertEqual(disconnected['document']['connections'],[])
        self.assertIn('continuation_connections',disconnected['pending'])

    def test_radical_and_ion_start_keep_explicit_state(self):
        for smiles,charge,radical,hydrogens in [('[CH3]',0,1,3),('[NH4+]',1,0,4)]:
            doc=drawing(smiles);state={};stage_assistance(state,doc)
            result=propose_edit_request(state,{'kind':'edit','explanation':'Add a second molecule.',
                'atom_edits':[{'op':'add','id':'extra','element':'O'}],'bond_edits':[]})
            atom=next(a for a in result['proposal']['document']['atoms'] if a['id']=='a1')
            self.assertEqual((atom['charge'],atom['radical'],atom['hydrogen_mode'],atom['hydrogens']),
                             (charge,radical,'manual',hydrogens))
            self.assertEqual(state['drawing_working_document'],doc)

    def test_edit_can_explicitly_change_radical_and_form_bond(self):
        doc=drawing('[CH3]');state={};stage_assistance(state,doc)
        result=propose_edit_request(state,{'kind':'edit','explanation':'Form a C–O bond.',
            'atom_edits':[{'op':'update','id':'a1','radical':0},{'op':'add','id':'oxygen','element':'O'}],
            'bond_edits':[{'op':'add','a':'a1','b':'oxygen','order':1}]})
        d=result['proposal']['document'];self.assertEqual(len(d['bonds']),1)
        self.assertEqual(next(a for a in d['atoms'] if a['id']=='a1')['radical'],0)
        self.assertEqual(next(a for a in d['atoms'] if a['id']=='a1')['hydrogens'],3)

    def test_named_target_rejects_wrong_graph_without_mutation(self):
        original=drawing('CC');state={'job_path':'old/job','result_path':'old/result'}
        stage_assistance(state,original);before=deepcopy(state)
        wrong={'kind':'edit','expected_smiles':'CCO','explanation':'Add a hydroxyl group.',
            'atom_edits':[{'op':'update','id':'a1','element':'O','hydrogen_mode':'manual','hydrogens':1}]}
        with self.assertRaisesRegex(ValueError,r'actual CO \(formula CH4O\); expected CCO \(formula C2H6O\)'):
            propose_edit_request(state,wrong)
        self.assertEqual(state,before)
        right={'kind':'edit','expected_smiles':'CCO','explanation':'Add a hydroxyl group.',
            'atom_edits':[{'op':'add','id':'oxygen','element':'O'}],
            'bond_edits':[{'op':'add','a':'a2','b':'oxygen','order':1}]}
        receipt=propose_edit_request(state,right)
        self.assertEqual({k:receipt[k] for k in ('canonical_smiles','formula','charge','radical','ports')},
                         {'canonical_smiles':'CCO','formula':'C2H6O','charge':0,'radical':0,'ports':0})
        self.assertEqual(receipt['proposal']['actual_structure']['canonical_smiles'],'CCO')
        self.assertEqual(state['drawing_working_document'],original)
        self.assertEqual(state['job_path'],'old/job');self.assertEqual(state['result_path'],'old/result')

    def test_expected_graph_respects_isotope_charge_and_radical(self):
        for actual,expected in [('[13CH3]O','CO'),('[2H]O','O'),('[CH3]','C'),('[NH4+]','N')]:
            state={};stage_assistance(state,blank());args=replace(actual);args['expected_smiles']=expected
            with self.assertRaisesRegex(ValueError,'does not match the expected structure'):
                propose_edit_request(state,args)
            self.assertNotIn('drawing_proposal',state)

    def test_explicit_expected_stereo_must_match_but_unspecified_is_open(self):
        for actual,expected in [('C[C@H](F)Cl','C[C@@H](F)Cl'),('F/C=C/F','F/C=C\\F'),
                                ('F[C@H](Cl)[C@H](Br)O','F[C@@H](Cl)C(Br)O')]:
            state={};stage_assistance(state,blank());args=replace(actual);args['expected_smiles']=expected
            with self.assertRaisesRegex(ValueError,'does not match the expected structure'):
                propose_edit_request(state,args)
            self.assertNotIn('drawing_proposal',state)
        for actual,expected in [('C[C@H](F)Cl','C[C@H](F)Cl'),('C[C@H](F)Cl','CC(F)Cl'),
                                ('F/C=C/F','FC=CF'),
                                ('F[C@H](Cl)[C@H](Br)O','F[C@H](Cl)C(Br)O')]:
            state={};stage_assistance(state,blank());args=replace(actual);args['expected_smiles']=expected
            self.assertEqual(propose_edit_request(state,args)['status'],'drawing_proposed')

    def test_receipt_reports_actual_graph_without_an_expected_target(self):
        state={};stage_assistance(state,blank());receipt=propose_edit_request(state,replace('CO'))
        self.assertEqual({k:receipt[k] for k in ('canonical_smiles','formula','charge','radical','ports')},
                         {'canonical_smiles':'CO','formula':'CH4O','charge':0,'radical':0,'ports':0})

    def test_inspection_reports_real_implicit_hydrogen_changes_without_mutation(self):
        original=drawing('CC');state={};save_drawing(state,original);stage_assistance(state,original)
        propose_edit_request(state,{'kind':'edit','expected_smiles':'CCO','explanation':'Add OH.',
            'atom_edits':[{'op':'add','id':'a3','element':'O'}],
            'bond_edits':[{'op':'add','a':'a2','b':'a3','order':1}]})
        before=deepcopy(state)
        summary=inspect_structure(state,'summary')
        self.assertTrue(summary['read_only']);self.assertEqual(summary['facts']['formula'],'C2H6O')
        self.assertEqual(summary['facts']['element_counts'],{'C':2,'H':6,'O':1})
        self.assertIn('分子式',summary['reply']);self.assertIn('碳 2',summary['reply']);self.assertIn('氢 6',summary['reply'])
        self.assertIn('未采用',summary['reply']);self.assertIn('`a2`–`a3`',summary['reply'])
        atoms=inspect_structure(state,'atoms',['a2'])
        self.assertEqual(atoms['facts']['selected_atom_ids'],['a2'])
        middle=next(a for a in atoms['facts']['atoms'] if a['id']=='a2')
        self.assertEqual((middle['hydrogens'],middle['charge'],middle['radical']),(2,0,0))
        self.assertIn('`a3` (O, 单键)',atoms['reply'])
        changes=inspect_structure(state,'changes')
        self.assertIn('连接氢由 3 变为 2',changes['reply'])
        self.assertIn('新增原子 `a3`',changes['reply']);self.assertIn('新增连接 `a2`–`a3`',changes['reply'])
        change=next(a for a in changes['facts']['changes']['changed_atoms'] if a['id']=='a2')
        self.assertEqual(change['hydrogens'],{'before':3,'after':2})
        self.assertNotIn('hydrogen_mode',str(changes));self.assertEqual(state,before)

    def test_inspection_handles_methyl_radical_and_ammonium_in_both_languages(self):
        for smiles,charge,radical,hydrogens in [('[CH3]',0,1,3),('[NH4+]',1,0,4)]:
            state={'language':'en'};stage_assistance(state,drawing(smiles));before=deepcopy(state)
            result=inspect_structure(state,'atoms')
            atom=result['facts']['atoms'][0]
            self.assertEqual((atom['charge'],atom['radical'],atom['hydrogens']),(charge,radical,hydrogens))
            self.assertIn('attached H '+str(hydrogens),result['reply'])
            self.assertIn('charge '+str(charge),result['reply'])
            self.assertIn('unpaired electrons '+str(radical),result['reply'])
            self.assertNotIn('hydrogen_mode',str(result));self.assertEqual(state,before)

    def test_inspection_continuation_pair_and_pending_are_factual(self):
        args=replace('[*:1]CC[*:2]','periodic',[{'a':'a1','b':'a2','offset':[1,0,0]}])
        state={};stage_assistance(state,blank());propose_edit_request(state,args);before=deepcopy(state)
        result=inspect_structure(state,'continuation')
        self.assertIn('`a1`',result['reply']);self.assertIn('`a2`',result['reply'])
        self.assertIn('已配对',result['reply']);self.assertNotIn('[1, 0, 0]',result['reply'])
        self.assertEqual(result['facts']['formula'],'C2H4');self.assertEqual(state,before)
        selected=inspect_structure(state,'continuation',['a1','a2'])
        self.assertEqual({p['id'] for p in selected['facts']['ports']},{'a1','a2'})
        self.assertTrue(all(p['anchor'] in {a['id'] for a in selected['facts']['atoms']} for p in selected['facts']['ports']))
        self.assertNotIn('*',selected['facts']['element_counts']);self.assertEqual(state,before)
        queried=inspect_structure(state,'atoms',['a1','a2'])
        self.assertEqual(set(queried['facts']['selected_port_ids']),{'a1','a2'})
        self.assertEqual(queried['facts']['selected_atom_ids'],[])
        self.assertIn('配对',queried['reply']);self.assertEqual(state,before)
        english={**state,'language':'en'};english_before=deepcopy(english)
        english_result=inspect_structure(english,'continuation',['a1','a2'])
        self.assertIn('polymer continues',english_result['reply']);self.assertIn('attaches to',english_result['reply'])
        self.assertEqual(english,english_before)
        with self.assertRaisesRegex(ValueError,'Unknown atom identifier'):inspect_structure(state,'continuation',['missing'])
        self.assertEqual(state,before)
        self.assertIn('所示单元的组成',inspect_structure(state,'summary')['reply'])
        state={};stage_assistance(state,blank());args['connections']=[];propose_edit_request(state,args)
        before=deepcopy(state);pending=inspect_structure(state,'continuation')
        self.assertIn('尚未配对',pending['reply']);self.assertEqual(pending['facts']['connections'],[])
        self.assertEqual(state,before)

    def test_inspection_empty_and_unknown_identifiers_do_not_mutate(self):
        state={'language':'en'};stage_assistance(state,blank());before=deepcopy(state)
        self.assertIn('empty',inspect_structure(state)['reply'])
        self.assertEqual(state,before)
        stage_assistance(state,drawing('CC'));before=deepcopy(state)
        with self.assertRaisesRegex(ValueError,'Unknown atom identifier'):
            inspect_structure(state,'atoms',['missing'])
        self.assertEqual(state,before)

    def test_edit_periodic_graph_keeps_port_ids_and_connections(self):
        state={};stage_assistance(state,blank())
        first=propose_edit_request(state,replace('[*:1]CC[*:2]','periodic',
            [{'a':'a1','b':'a2','offset':[1,0,0]}]))['proposal']
        adopt_proposal(state,first['proposal_sha256'],blank())
        second=propose_edit_request(state,{'kind':'edit','explanation':'Add an oxygen side group.',
            'atom_edits':[{'op':'add','id':'side','element':'O'}],
            'bond_edits':[{'op':'add','a':'a3','b':'side','order':1}]})['proposal']
        self.assertEqual(second['document']['connections'],[{'a':'a1','b':'a2','offset':[1,0,0]}])
        self.assertFalse(prepare_document(second['document'])['pending'])

    def test_edit_preserves_untouched_stereochemistry_and_isotope(self):
        doc=drawing('[13CH3][C@H](F)Cl');state={};stage_assistance(state,doc)
        result=propose_edit_request(state,{'kind':'edit','explanation':'Add another molecule.',
            'atom_edits':[{'op':'add','id':'extra','element':'O'}]})
        out=result['proposal']['document']
        mol=Chem.MolFromMolBlock(out['molfile'],removeHs=False)
        parts=Chem.GetMolFrags(mol,asMols=True)
        self.assertIn(Chem.MolToSmiles(Chem.MolFromSmiles('[13CH3][C@H](F)Cl')),
                      [Chem.MolToSmiles(part) for part in parts])
        self.assertEqual(out['atoms'][0]['isotope'],13)

    def test_stage_propose_followup_reject_and_adopt_do_not_clear_task(self):
        original=drawing('C');state={};save_drawing(state,original)
        state.update(job_path='existing/job',result_path='existing/result',search_directory='existing/search')
        baseline=deepcopy(state['drawing_document']);material=deepcopy(state['material_draft'])
        stage_assistance(state,original)
        first=propose_edit_request(state,replace('CO'))['proposal']
        stage_assistance(state,first['document'])
        self.assertEqual(state['drawing_working_document'],original)
        self.assertEqual(state['drawing_proposal'],first)
        receipt=reject_proposal(state,first['proposal_sha256'])
        self.assertEqual(receipt['document'],original)
        self.assertEqual(state['drawing_assistance_document'],original)
        self.assertEqual(state['drawing_document'],baseline)
        self.assertEqual(state['material_draft'],material)
        self.assertEqual(state['job_path'],'existing/job');self.assertEqual(state['result_path'],'existing/result')
        second=propose_edit_request(state,replace('CO'))['proposal']
        stage_assistance(state,second['document'])
        third=propose_edit_request(state,{'kind':'edit','explanation':'Add another molecule.',
            'atom_edits':[{'op':'add','id':'extra','element':'N'}]})['proposal']
        adopted=adopt_proposal(state,third['proposal_sha256'],original)
        self.assertEqual(adopted['document'],third['document'])
        self.assertEqual(state['drawing_working_document'],third['document'])
        self.assertEqual(state['drawing_document'],baseline)
        self.assertEqual(state['material_draft'],material)
        self.assertEqual(state['job_path'],'existing/job');self.assertEqual(state['result_path'],'existing/result')
        save_drawing(state,adopted['document'])
        self.assertEqual(state['drawing_document'],adopted['document'])
        self.assertNotIn('job_path',state);self.assertNotIn('result_path',state)

    def test_main_chat_refines_visible_proposal_without_staging(self):
        original=drawing('CC');state={};save_drawing(state,original);stage_assistance(state,original)
        state.update(job_path='old/job',result_path='old/result')
        first=propose_edit_request(state,{'kind':'edit','expected_smiles':'CCO','explanation':'Add oxygen.',
            'atom_edits':[{'op':'add','id':'a3','element':'O'}],
            'bond_edits':[{'op':'add','a':'a2','b':'a3','order':1}]})['proposal']
        self.assertEqual(state['drawing_assistance_document'],original)
        self.assertEqual(visible_document(state),first['document'])
        inspected=inspect_structure(state,'atoms',['a2'])
        self.assertEqual(next(a for a in inspected['facts']['atoms'] if a['id']=='a2')['hydrogens'],2)
        second=propose_edit_request(state,{'kind':'edit','expected_smiles':'CCS','explanation':'Change O to S.',
            'atom_edits':[{'op':'update','id':'a3','element':'S'}]})['proposal']
        self.assertEqual(second['actual_structure']['canonical_smiles'],'CCS')
        self.assertEqual([a['element'] for a in second['document']['atoms']],['C','C','S'])
        self.assertIn('a3',second['changes']['added_atoms'])
        self.assertEqual(state['drawing_document'],original);self.assertEqual(state['drawing_working_document'],original)
        self.assertEqual(state['job_path'],'old/job');self.assertEqual(state['result_path'],'old/result')

    def test_visible_document_precedence_and_copy(self):
        formal=drawing('C');working=drawing('CC');assistance=drawing('CO');proposal=drawing('CCO')
        state={'drawing_document':formal,'drawing_working_document':working,
               'drawing_assistance_document':assistance,'drawing_proposal':{'document':proposal}}
        value=visible_document(state);self.assertEqual(value,proposal)
        value['atoms'].clear();self.assertEqual(state['drawing_proposal']['document'],proposal)
        state.pop('drawing_proposal');self.assertEqual(visible_document(state),assistance)
        state.pop('drawing_assistance_document');self.assertEqual(visible_document(state),working)
        state.pop('drawing_working_document');self.assertEqual(visible_document(state),formal)

    def test_failed_edit_identifies_atom_and_keeps_previous_proposal_and_task(self):
        state={'job_path':'existing/job','result_path':'existing/result'};stage_assistance(state,drawing('C'))
        previous=propose_edit_request(state,replace('CO'))['proposal']
        with self.assertRaisesRegex(ValueError,'a1'):
            propose_edit_request(state,{'kind':'edit','explanation':'Invalid hydrogen count.',
                'atom_edits':[{'op':'update','id':'a1','hydrogen_mode':'manual','hydrogens':8}]})
        self.assertEqual(state['drawing_proposal'],previous)
        self.assertEqual(state['job_path'],'existing/job');self.assertEqual(state['result_path'],'existing/result')


if __name__=='__main__':unittest.main(verbosity=2)
