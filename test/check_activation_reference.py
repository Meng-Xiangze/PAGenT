import sys,unittest
import tempfile,json
from pathlib import Path
sys.path.insert(0,str((Path(__file__).resolve().parents[1] / 'mechanism')))
from rdkit import RDLogger
RDLogger.DisableLog('rdApp.warning')
from disk_backend.src.reaction_engine import UnifiedReactionNetwork
from disk_backend.src.activation_reference import annotate_activation,activation_rank
from disk_backend.src.context_event_bridge import ContextEventBridge
from disk_backend.src.polymer_context import context_from_repeat_smiles

FAMILY='thermal 1,4 molecular H2 elimination'

class ActivationChecks(unittest.TestCase):
    def events(self,graph):
        n=UnifiedReactionNetwork(limit=128,atom_limit=180)
        t=n.initial(graph)
        return n,[e for e in n.candidates((t,)) if e['family']==FAMILY]

    def test_acyclic_and_wrong_ring_excluded(self):
        for graph in ('CC=CC','CC=CCC=CC','C1=CCCCC1','C1=CC=CCC1'):
            self.assertFalse(self.events(graph)[1],graph)

    def test_parent_reference_and_replay(self):
        n,events=self.events('C1=CCC=CC1')
        self.assertTrue(events)
        for e in events:
            n.validate_event(e)
            a=e['activation']
            self.assertEqual(a['status'],'reference')
            self.assertAlmostEqual(a['value_kJ_mol'],183.2592)
            self.assertEqual(a['quantity'],'Arrhenius_Ea')
            self.assertNotEqual(a['value_kJ_mol'],e['energy']['dH_bond_kJ_mol'])

    def test_substituted_family_estimate_has_no_borrowed_precision(self):
        _,events=self.events('CC1C=CCC=C1')
        self.assertTrue(events)
        for e in events:
            self.assertEqual(e['activation']['status'],'family_estimate')
            self.assertIsNone(e['activation']['uncertainty_kJ_mol'])

    def test_unknown_is_not_zero_or_reaction_enthalpy(self):
        e=annotate_activation({'family':'unparameterized','physical_edits':[{'atoms':[0,1],'before':1,'after':0}],
            'energy':{'dH_bond_kJ_mol':0}})
        self.assertEqual(e['activation']['status'],'pending')
        self.assertIsNone(e['activation']['value_kJ_mol'])
        self.assertIsNone(activation_rank(e)[-1])
        zero={**e,'activation':{**e['activation'],'status':'reference','quantity':'Arrhenius_Ea','value_kJ_mol':0}}
        self.assertFalse(activation_rank(zero)[0])
        self.assertEqual(activation_rank(zero)[-1],0)

    def test_representation_not_assigned_barrier(self):
        a=annotate_activation({'family':'expansion','event_kind':'context_expansion','physical_edits':[]})['activation']
        self.assertEqual(a['status'],'not_applicable')
        self.assertIsNone(a['value_kJ_mol'])

    def test_polymer_acyclic_excluded_and_cyclic_retained(self):
        for repeat,expected in [('[*:1]CC=CCC=CC[*:2]',False),('[*:1]CC1C=CCC=C1C[*:2]',True)]:
            b=ContextEventBridge(UnifiedReactionNetwork(limit=128,atom_limit=180))
            t=b.initial(context_from_repeat_smiles(repeat,minimum_repeats=3,atom_budget=180))
            es=[e for e in b.candidates((t,)) if e['family']==FAMILY]
            self.assertEqual(bool(es),expected)
            for e in es:
                b.validate_event(e)
                self.assertEqual(e['activation']['status'],'family_estimate')

    def test_annotated_expansion_replays_without_chemical_barrier(self):
        b=ContextEventBridge(UnifiedReactionNetwork(limit=128,atom_limit=180))
        t=b.initial(context_from_repeat_smiles('[*:1]CC[*:2]',minimum_repeats=1,atom_budget=180))
        anchor=next(iter(b.context(t).open_ports.values()))['anchor_map']
        edge=annotate_activation(b.expansion(t,required={anchor}))
        self.assertEqual(edge['activation']['status'],'not_applicable')
        b.validate_event(edge)

    def test_search_resume_preserves_activation_classes(self):
        from mechanism_api import run_task,resume_task,verify_result
        job={'mode':'network','reactants':['C1=CCC=CC1'],
             'conditions':{'allow_thermal':True,'enable_ionic':False,'max_photons':0},
             'search':{'depth':1,'budget':10,'beam':8,'family_cap':32,'local':16,'time_budget_seconds':120}}
        full=run_task(job)
        with tempfile.TemporaryDirectory() as d:
            path=Path(d)/'checkpoint.json'
            run_task(job,db_path=path,stop_after_combinations=1)
            resumed=resume_task(path)
        self.assertEqual(json.dumps(full['network'],sort_keys=True),json.dumps(resumed['network'],sort_keys=True))
        self.assertEqual(verify_result(resumed)['status'],'passed')
        states={e['activation']['status'] for e in full['network']['events'].values()}
        self.assertIn('reference',states)
        self.assertIn('pending',states)

if __name__=='__main__':unittest.main(verbosity=2)
