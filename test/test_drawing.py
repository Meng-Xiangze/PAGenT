import json,os,sys,tempfile,unittest
from copy import deepcopy
from pathlib import Path
from unittest.mock import patch
sys.path[:0]=[str(Path(__file__).resolve().parents[1]/'mechanism_agent'),str(Path(__file__).resolve().parents[1]/'mechanism_kernel')]
from rdkit import Chem
from rdkit.Chem import rdDepictor
from polymer_mechanism_agent.drawing import prepare_document,save_drawing,propose_edit,adopt_proposal,stage_assistance
from polymer_mechanism_agent.session import execute

def document(smiles,mode='periodic',pairs=None):
    m=Chem.MolFromSmiles(smiles);rdDepictor.Compute2DCoords(m);con=m.GetConformer()
    atoms=[{'id':'a'+str(a.GetIdx()+1),'element':a.GetSymbol(),'x':float(con.GetAtomPosition(a.GetIdx()).x*40+400),'y':float(con.GetAtomPosition(a.GetIdx()).y*40+220),'charge':a.GetFormalCharge(),'radical':a.GetNumRadicalElectrons(),'hydrogens':a.GetTotalNumHs() if a.GetNumRadicalElectrons() else 0,'isotope':a.GetIsotope()} for a in m.GetAtoms()]
    ports=[a['id'] for a in atoms if a['element']=='*']
    connections=([{'a':ports[0],'b':ports[1],'offset':[1,0,0]}] if len(ports)==2 else []) if pairs is None else pairs
    return {'version':'pagent-drawing-v1','name':'User drawing','mode':mode,'notes':'','atoms':atoms,'bonds':[{'a':'a'+str(b.GetBeginAtomIdx()+1),'b':'a'+str(b.GetEndAtomIdx()+1),'order':int(b.GetBondTypeAsDouble())} for b in m.GetBonds()],'connections':connections}

class DrawingTests(unittest.TestCase):
    def test_automatic_hydrogen_respects_radicals_and_ions(self):
        for element,charge,radical,expected in [('C',0,0,4),('C',0,1,3),('C',0,2,2),('C',1,0,3),('C',-1,0,3),('N',1,0,4),('O',0,1,1),('O',-1,0,1)]:
            doc=document('C','finite');doc['atoms'][0].update(element=element,charge=charge,radical=radical)
            d=prepare_document(doc);state=d['atom_states'][0]
            self.assertEqual((state['charge'],state['radical'],state['hydrogens']),(charge,radical,expected))
    def test_manual_hydrogen_is_not_overwritten(self):
        doc=document('C','finite');doc['atoms'][0].update(radical=1,hydrogen_mode='manual',hydrogens=3)
        self.assertEqual(prepare_document(doc)['atom_states'][0]['hydrogens'],3)
        doc['atoms'][0]['hydrogens']=0
        with self.assertRaises(ValueError):prepare_document(doc)
    def test_radical_and_ion_structures_enter_real_search(self):
        # The research structure is recorded by define_structure; search then runs on it.
        for smiles,target,ionic in [('[CH3:1].[O:2]=[O:3]','CO[O]',False),('[OH-:1].[CH3:2][CH2:3][Cl:4]','CCO',True)]:
            s={'language':'en','journal':{},'messages':[]}
            with tempfile.TemporaryDirectory() as temp:
                defined=execute(temp,s,'define_structure',{'name':'pool','mapped_smiles':smiles,'assumptions':[],'targets':[{'mode':'formed','smiles':target}],'photons':0},'define')
                self.assertEqual(defined['status'],'structure_ready',defined)
                searched=execute(temp,s,'search_paths',{'task_digest':s.get('task_digest')},'search')
                job=json.loads(Path(s['job_path']).read_text(encoding='utf-8'))
                self.assertEqual(job['conditions']['enable_ionic'],ionic)
                self.assertGreater(s['search_summary']['path_count'],0,(smiles,s['search_summary']['stop_reason']))
                self.assertEqual(searched['verification']['status'],'passed')

    def test_native_molfile_preserves_state_and_stereochemistry(self):
        for smiles in ('[CH3]','[NH4+]','[2H]OC','C[C@H](F)Cl','F/C=C/F'):
            d=document(smiles,'finite');d['molfile']=Chem.MolToMolBlock(Chem.MolFromSmiles(smiles))
            result=prepare_document(d)
            self.assertFalse(result['pending'])
            combined=Chem.CombineMols(Chem.MolFromSmiles(result['model_inputs']['reactants'][0]['smiles']),Chem.MolFromSmiles(''))
            for a in combined.GetAtoms():a.SetAtomMapNum(0)
            actual=Chem.MolToSmiles(Chem.RemoveHs(combined))
            self.assertEqual(actual,Chem.MolToSmiles(Chem.MolFromSmiles(smiles)))
    def test_native_molfile_mismatch_is_not_silently_used(self):
        d=document('CC','finite');d['molfile']=Chem.MolToMolBlock(Chem.MolFromSmiles('CO'))
        with self.assertRaises(ValueError):prepare_document(d)

    def test_finite_drawing_preserves_molecule(self):
        d=prepare_document(document('CCO','finite'));self.assertFalse(d['pending']);self.assertIn('reactants',d['model_inputs'])
        m=Chem.MolFromSmiles(d['model_inputs']['reactants'][0]['smiles']);self.assertEqual(sum(a.GetAtomicNum()==6 for a in m.GetAtoms()),2)
    def test_unpaired_continuation_marks_are_accepted(self):
        d=prepare_document(document('[*:1]CC[*:2]',pairs=[]))
        self.assertFalse(d['pending']);self.assertIn('model_inputs',d)
        s={};self.assertEqual(save_drawing(s,d['drawing_document'])['status'],'drawing_saved')
        self.assertNotIn('material_draft',s)
    def test_provider_roundtrip_and_no_cap_hydrogens(self):
        from disk_backend.src.polymer_context import PolymerContext,deserialize_provider,serialize_provider
        d=prepare_document(document('[*:1]CC[*:2]'));item=d['model_inputs']['contexts'][0]
        p=deserialize_provider(item['provider']);self.assertEqual(serialize_provider(p),item['provider'])
        ctx=PolymerContext.from_snapshot(item['snapshot'],provider=p)
        self.assertEqual(sum(a['element']=='H' for _,a in ctx.graph.nodes(data=True)),4)
        expanded=ctx.materialize(list(ctx.graph),radius=1)['context'];self.assertEqual(len(expanded.instances),3)
        self.assertEqual(sum(a['element']=='H' for _,a in expanded.graph.nodes(data=True)),12)
    def test_shared_crosslinked_exterior_expands_once(self):
        from disk_backend.src.polymer_context import PolymerContext,deserialize_provider
        doc=document('[*:1]CC([*:2])CC([*:3])C[*:4]',pairs=[]);ports=[a['id'] for a in doc['atoms'] if a['element']=='*']
        doc['connections']=[{'a':ports[0],'b':ports[3],'offset':[1,0,0]},{'a':ports[1],'b':ports[2],'offset':[1,0,0]}]
        item=prepare_document(doc)['model_inputs']['contexts'][0];ctx=PolymerContext.from_snapshot(item['snapshot'],provider=deserialize_provider(item['provider']))
        n=len(ctx.graph);r=ctx.materialize(list(ctx.graph),radius=1)
        self.assertEqual(r['status'],'ready');expanded=r['context'];self.assertEqual(len(expanded.instances),3);self.assertEqual(len(expanded.graph),n*3)
        exterior_bonds=[(a,b) for a,b in expanded.graph.edges() if expanded.graph.nodes[a]['polymer_origin']['external_id']!=expanded.graph.nodes[b]['polymer_origin']['external_id']]
        self.assertEqual(len(exterior_bonds),4)
    def test_saved_drawing_is_context_and_survives_save(self):
        from polymer_mechanism_agent.store import write,read
        s={};save_drawing(s,document('[*:1]CC(=O)OCC[*:2]'))
        self.assertNotIn('material_draft',s)
        with tempfile.TemporaryDirectory() as temp:
            write(Path(temp)/'session.json',s);restored=read(Path(temp)/'session.json')
            self.assertEqual(restored['drawing_document'],s['drawing_document'])
    def test_model_can_ask_then_resolve_but_not_guess_in_python(self):
        s={};doc=document('[*:1]CC[*:2]',pairs=[]);save_drawing(s,doc);s['interpretation_needed']=False;s['semantic_intent']={'action':'model_material'}
        with tempfile.TemporaryDirectory() as temp:
            r=execute(temp,s,'request_user_decision',{'question':'两个端口是否连接相邻的同类单元？','options':[],'reason':'Missing continuation','proposed_changes':{}},'ask')
            self.assertEqual(r['question'],'两个端口是否连接相邻的同类单元？');self.assertNotIn('job_path',s)
            s['question']=None
            r=execute(temp,s,'resolve_drawn_structure',{'mode':'periodic','connections':[{'a':doc['atoms'][0]['id'],'b':doc['atoms'][-1]['id'],'offset':[1,0,0]}],'clarification':None},'resolve')
            self.assertFalse(s['drawing_pending']);self.assertFalse(prepare_document(s['drawing_working_document'])['pending'])
            self.assertEqual(s['drawing_document'],doc)
    def test_ai_edit_requires_adoption_and_detects_stale_canvas(self):
        doc=document('CC','finite');edited=document('CCO','finite');s={};save_drawing(s,doc)
        r=propose_edit(s,edited,'添加羟基')['proposal'];self.assertEqual(s['drawing_document'],doc)
        stale=deepcopy(doc);stale['name']='Changed locally'
        with self.assertRaises(ValueError):adopt_proposal(s,r['proposal_sha256'],stale)
        roundtrip=deepcopy(doc)
        for a in roundtrip['atoms']:
            a['x']=int(a['x']) if float(a['x']).is_integer() else a['x']
            a['y']=int(a['y']) if float(a['y']).is_integer() else a['y']
        adopt_proposal(s,r['proposal_sha256'],roundtrip)
        self.assertEqual(s['drawing_document'],doc);self.assertEqual(s['drawing_working_document'],edited)
    def test_invalid_ai_proposal_preserves_original(self):
        doc=document('C','finite');s={};save_drawing(s,doc);bad=deepcopy(doc);bad['bonds']=[{'a':'a1','b':'a1','order':1}]
        with self.assertRaises(ValueError):propose_edit(s,bad,'bad')
        self.assertEqual(s['drawing_document'],doc)
    def test_empty_canvas_can_request_ai_assistance(self):
        s={};doc={'version':'pagent-drawing-v1','name':'','mode':'unspecified','atoms':[],'bonds':[],'connections':[],'notes':''}
        stage_assistance(s,doc);self.assertEqual(s['drawing_working_document'],doc);self.assertNotIn('drawing_document',s)
    def test_workbench_api_persists_and_reopens_drawing(self):
        from fastapi.testclient import TestClient
        from polymer_pathway_ui import server
        from polymer_pathway_ui.common import read
        doc=document('[*:1]CC(=O)OCC[*:2]')
        with tempfile.TemporaryDirectory() as tmp,patch.object(server,'DATA',Path(tmp)),patch.object(server,'launch',lambda p,a,r:{'id':p.name,'status':'prepared'}),patch.dict(os.environ,{'DEEPSEEK_API_KEY':'fixture-key'}):
            client=TestClient(server.app)
            response=client.post('/api/tasks',json={'text':'研究绘制链段的无光无氧热解，生成烯烃。','drawing_document':doc})
            self.assertEqual(response.status_code,200,response.text);task_id=response.json()['id']
            reopened=client.get('/api/tasks/'+task_id)
            self.assertEqual(reopened.status_code,200,reopened.text);self.assertEqual(reopened.json()['drawing_document'],doc)
            self.assertFalse(reopened.json().get('material_preview'))
            changed=deepcopy(doc);changed['notes']='用户补充的连接说明'
            saved=client.put('/api/tasks/'+task_id+'/drawing',json={'document':changed})
            self.assertEqual(saved.status_code,200,saved.text)
            self.assertEqual(client.get('/api/tasks/'+task_id).json()['drawing_document'],changed)
    def test_drawing_tools_remain_available_for_semantic_action(self):
        from polymer_mechanism_agent.session import tool_definitions
        s={'drawing_document':document('CC','finite'),'semantic_intent':{'action':'revise_material'}}
        names={t['function']['name'] for t in tool_definitions(s)}
        self.assertIn('draw',names);self.assertIn('define_structure',names);self.assertIn('search',names)

    def test_real_search_on_defined_polymer(self):
        s={'language':'en','journal':{},'messages':[]}
        with tempfile.TemporaryDirectory() as temp:
            defined=execute(temp,s,'define_structure',{'name':'polyester','mapped_smiles':'[*:1][CH2:3][C:4](=[O:5])[O:6][CH2:7][CH2:8][*:2]','assumptions':[],
                                                     'targets':[{'mode':'formed','smarts':'C=C','scope':'polymer_fragment'}],'photons':0},'define')
            self.assertEqual(defined['status'],'structure_ready',defined)
            searched=execute(temp,s,'search_paths',{'task_digest':s.get('task_digest')},'search')
            job=json.loads(Path(s['job_path']).read_text(encoding='utf-8'))
            self.assertIn('contexts',job);self.assertEqual(job['conditions']['max_photons'],0)
            self.assertGreater(s['search_summary']['path_count'],0);self.assertEqual(searched['verification']['status'],'passed')

if __name__=='__main__':unittest.main(verbosity=2)
