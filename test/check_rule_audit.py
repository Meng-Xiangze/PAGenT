import sys,unittest,json
from pathlib import Path
sys.path.insert(0,str((Path(__file__).resolve().parents[1] / 'mechanism')))
from rdkit import Chem,RDLogger
RDLogger.DisableLog('rdApp.warning')
from disk_backend.src.ester_rules import EsterRules
from disk_backend.src.concerted_event_rules import _TypedRules
from disk_backend.src.thermal_pi_rules import generate
from disk_backend.src.activation_reference import annotate_activation
from disk_backend.src.hetero_event_rules import generate as hetero_generate

class AuditChecks(unittest.TestCase):
    def thermal(self,s,typed):
        m=Chem.AddHs(Chem.MolFromSmiles(s))
        for a in m.GetAtoms():a.SetAtomMapNum(a.GetIdx()+1)
        r=_TypedRules(m) if typed else EsterRules(Chem.MolToSmiles(m))
        return [e for _,_,e in generate(r,r.initial,r.info(r.initial))]
    def test_explicit_trans_diene_excluded_both_backends(self):
        for typed in (False,True):
            self.assertFalse(any(e['family']=='thermal 1,5 hydrogen sigmatropic shift' for e in self.thermal('C=C/C=C/C',typed)))
            self.assertTrue(any(e['family']=='thermal 1,5 hydrogen sigmatropic shift' for e in self.thermal('C=C/C=C\\C',typed)))
    def test_explicit_trans_triene_excluded_both_backends(self):
        for typed in (False,True):
            self.assertFalse(any(e['family']=='thermal 6pi electrocyclic' for e in self.thermal('C=C/C=C/C=C',typed)))
            self.assertTrue(any(e['family']=='thermal 6pi electrocyclic' for e in self.thermal('C=C/C=C\\C=C',typed)))
    def test_unspecified_geometry_kept(self):
        self.assertFalse(any(e['family']=='thermal 6pi electrocyclic' for e in self.thermal('C=CC=CC=C',True)))
    def test_chemical_charge_change_is_pending(self):
        a=annotate_activation({'event_kind':'chemical_reaction','physical_edits':[], 'charge_edits':[{'before':0,'after':1}]})['activation']
        self.assertEqual(a['status'],'pending');self.assertIsNone(a['value_kJ_mol'])
    def test_ester_local_constraint(self):
        for s,expected in [('CCOC(C)=O',True),('COC(C)=O',False),('CCOCC',False)]:
            r=EsterRules(s)
            found=[e for _,_,e in r.generate(r.initial,r.info(r.initial)) if e['family']=='closed-shell six-center elimination']
            self.assertEqual(bool(found),expected,s)
    def test_sulfur_evidence_scope(self):
        for accept,grade in [('CSC','model_quantum_chemistry_partial'),('CSSC','structural_extension_surface_unresolved')]:
            m=Chem.AddHs(Chem.MolFromSmiles(accept+'.OO'))
            for a in m.GetAtoms():a.SetAtomMapNum(a.GetIdx()+1)
            reactants=[Chem.MolToSmiles(x) for x in Chem.GetMolFrags(m,asMols=True)]
            events=[e for e in hetero_generate(reactants) if 'peroxide oxygen transfer' in e['family']]
            self.assertTrue(events,accept)
            for e in events:
                self.assertEqual(e['evidence']['grade'],grade)
                if 'net_transformation' in grade:self.assertEqual(e['evidence']['url'],[])
    def test_sulfur_events_public_replay(self):
        from disk_backend.src.reaction_engine import UnifiedReactionNetwork
        for accept in ('CSC','CSSC'):
            n=UnifiedReactionNetwork(limit=128,atom_limit=100)
            tokens=(n.initial(accept),n.initial('OO'))
            events=[e for e in n.candidates(tokens) if 'peroxide oxygen transfer' in e['family']]
            self.assertTrue(events,accept)
            for e in events:n.validate_event(e)
        n=UnifiedReactionNetwork(limit=128,atom_limit=100)
        sulfoxide=(n.initial('CS(=O)C'),n.initial('OO'))
        self.assertFalse([e for e in n.candidates(sulfoxide) if 'sulfoxide' in e['family']])
    def test_library_references_resolve(self):
        lib=Path(__file__).resolve().parents[1]/'workbench/polymer_pathway_ui/rule_library.json'
        d=json.loads(lib.read_text(encoding='utf-8'))
        for e in d['entries']:
            for doi in e['sources']:self.assertIn(doi.lower(),d['references'])
        for ref in d['references'].values():
            self.assertNotIn('review_level',ref)
            for key in ('title','authors','doi'):self.assertTrue(ref.get(key),ref.get('doi'))

if __name__=='__main__':unittest.main(verbosity=2)
