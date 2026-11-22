"""Check display-only finite/infinite boundaries and verified receipt round trip."""
from pathlib import Path
import sys
import unittest
from rdkit import Chem

ROOT=Path(__file__).resolve().parents[1]
for folder in ('mechanism','mechanism_agent','workbench'):
    sys.path.insert(0,str(ROOT/folder))
from polymer_mechanism_agent.step_check import verified_reaction_view
from polymer_pathway_ui.presentation import draw
from polymer_pathway_ui.species_svg import species_svg
from disk_backend.src.polymer_context import resolved_boundary_ports

class Fixture:
    def __init__(self):
        self.mol=Chem.MolFromSmiles('[*:1][CH:7](C)[*:2]')
        self.ports=[{'id':'end-f','anchor_map':7,'external_id':'ext::block'},
                    {'id':'end-i','anchor_map':7,'external_id':'rep::next'}]
        for a in self.mol.GetAtoms():
            if not a.GetAtomicNum():
                a.SetProp('_PolymerBoundaryPort',self.ports[a.GetAtomMapNum()-1]['id'])
    def graph(self,token):
        return self.mol if token=='C|mixed' else Chem.MolFromSmiles('CC(=O)C')
    def descriptor(self,token):
        if token!='C|mixed':return {}
        return {'snapshot':{'open_ports':list(reversed(self.ports))},
                'provider':{'content':{'kind':'composite','members':[
                    {'namespace':'ext','provider':{'content':{'kind':'static','blocks':[{'external_id':'block'}]}}},
                    {'namespace':'rep','provider':{'content':{'kind':'repeating_chain'}}},
                ]}}}
class BoundaryDepiction(unittest.TestCase):
    def test_full_renderer_preserves_port_identity_at_same_anchor(self):
        f=Fixture()
        rendered=draw(f,'C|mixed',{},clean=True)
        self.assertEqual(rendered['svg'].count('data-boundary="finite"'),1)
        self.assertEqual(rendered['svg'].count('data-boundary="infinite"'),1)
        self.assertIn('stroke-dasharray="4 3"',rendered['svg'])
        self.assertNotIn('J',rendered['condensed']['text'])
        self.assertFalse(rendered['infinite'])
        for marker in [a for a in f.mol.GetAtoms() if a.HasProp('_PolymerBoundaryPort')]:
            marker.ClearProp('_PolymerBoundaryPort')
        self.assertEqual(list(resolved_boundary_ports(f.mol,f.ports)),[])
    def test_receipt_marker_does_not_change_chemical_smiles(self):
        f=Fixture()
        receipt=verified_reaction_view(f,{'reactant_tokens':['C|mixed','G|ketone'],'product_tokens':['G|ketone','C|mixed']})
        self.assertNotIn(':',receipt['before'][0])
        for side in ('before','after'):
            index=receipt[side].index('*C(*)C')
            row=receipt[side+'_depictions'][index]
            svg=species_svg(row['smiles'],tuple(tuple(v) for v in row['boundaries']))
            self.assertEqual(svg.count('data-boundary="finite"'),1)
            self.assertEqual(svg.count('data-boundary="infinite"'),1)
        self.assertNotIn('data-boundary=',species_svg('CC(=O)C'))
        self.assertNotIn('data-boundary=',species_svg('*CC'))
if __name__=='__main__':
    unittest.main()
