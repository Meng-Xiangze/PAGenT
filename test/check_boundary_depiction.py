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
        self.assertRegex(rendered['svg'],r'data-boundary="infinite"[^>]*stroke-dasharray')
        self.assertNotRegex(rendered['svg'],r'data-boundary="finite"[^>]*stroke-dasharray')
        self.assertIn('class="cut-continuation"',rendered['svg'])
        self.assertNotIn('J',rendered['condensed']['text'])
        self.assertFalse(rendered['infinite'])
        for marker in [a for a in f.mol.GetAtoms() if a.HasProp('_PolymerBoundaryPort')]:
            marker.ClearProp('_PolymerBoundaryPort')
        self.assertEqual(list(resolved_boundary_ports(f.mol,f.ports)),[])
    def test_static_terminal_methyl_is_real_bond_not_a_cut(self):
        from copy import deepcopy
        f=Fixture()
        desc=f.descriptor('C|mixed')
        block=desc['provider']['content']['members'][0]['provider']['content']['blocks'][0]
        block.update(graph={'nodes':[{'id':i,'attrs':{'element':'C' if i==3 else 'H'}}
            for i in (3,4,5,6)],'bonds':[{'a':i,'b':3,'attrs':{'order':1}} for i in (4,5,6)]},
            connections=[{'port_id':'end-f','local_id':3}])
        f.ports[0]['bond_order']=1
        f.descriptor=lambda token:desc
        before=Chem.MolToSmiles(f.mol)
        rendered=draw(f,'C|mixed',{},clean=True)
        self.assertIn('CH3',rendered['condensed']['text'])
        self.assertNotIn('data-boundary="finite"',rendered['svg'])
        self.assertIn('data-boundary="infinite"',rendered['svg'])
        self.assertEqual(rendered['mapped_smiles'],before)
        self.assertEqual(Chem.MolToSmiles(f.mol),before)
        # Isotopic or multiply-connected external groups are not plain methyl.
        for extra in ({'isotope':13},{'radical_electrons':1},{'formal_charge':1}):
            special=deepcopy(block['graph']['nodes'][0]['attrs'])
            block['graph']['nodes'][0]['attrs'].update(extra)
            self.assertIn('data-boundary="finite"',draw(f,'C|mixed',{},clean=True)['svg'])
            block['graph']['nodes'][0]['attrs']=special
        block['new_ports']=[{'id':'continues'}]
        self.assertIn('data-boundary="finite"',draw(f,'C|mixed',{},clean=True)['svg'])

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
class ExplicitCutoffRegression(unittest.TestCase):
    """Real offline enumeration and replay, with a synthetic finite model."""
    args = {'name':'synthetic-heptane',
            'mapped_smiles':'[CH3:1][CH2:2][CH2:3][CH2:4][CH2:5][CH2:6][CH3:7]',
            'active_atom_maps':[3,4], 'assumptions':[],
            'cutoffs':[{'atom_map':2,'cap_map':1},{'atom_map':6,'cap_map':7}]}

    def prepared(self, cutoffs=True):
        from copy import deepcopy
        from pathlib import Path
        from polymer_mechanism_agent.session import execute
        args=deepcopy(self.args)
        if not cutoffs:args.pop('cutoffs')
        state={'language':'en'}
        receipt=execute(Path('/unused'),state,'define_explicit_context',args,'offline')
        return state,receipt

    def started(self, cutoffs=True):
        from polymer_mechanism_agent.step_check import open_ledger
        state,_=self.prepared(cutoffs)
        job={'mode':'paths','target':{'smiles':'[CH2]CC','scope':'molecule'},
             'conditions':{'max_photons':0},'search':{'depth':4},
             'reactants':[{'smiles':'O','role':'reactant'}],**state['material_draft']['model_inputs']}
        return open_ledger(job)

    def expand(self, ledger):
        from polymer_mechanism_agent.step_check import _events_for,check_step
        # Support radius materializes one shell at a time. A finite explicit
        # context is closed only after every static exterior has been pasted.
        receipt=None
        for _ in range(8):
            token=next(t for t in ledger['session']['nodes'][ledger['node_id']]['tokens'] if t.startswith('C|'))
            if not ledger['network'].context(token).open_ports:
                break
            events=_events_for(ledger)
            choices=[(identity,edge) for identity,edge in events.items()
                     if edge.get('event_kind')=='context_expansion' and edge.get('expansion_delta')]
            self.assertTrue(choices)
            identity,_edge=max(choices, key=lambda item: len(item[1].get('expansion_ledger') or []))
            receipt=check_step(ledger,{'event_id':identity})
            self.assertEqual(receipt['status'],'accepted')
        token=next(t for t in ledger['session']['nodes'][ledger['node_id']]['tokens'] if t.startswith('C|'))
        self.assertEqual(len(ledger['network'].context(token).open_ports),0)
        return receipt

    def center_cleavage(self, ledger):
        from polymer_mechanism_agent.step_check import _events_for,_bond_key,check_step
        events=_events_for(ledger)
        choice=next(identity for identity,edge in events.items()
                    if edge.get('family')=='sigma homolysis' and
                    ((3,4),1.0,0.0) in _bond_key(edge))
        return check_step(ledger,{'event_id':choice})

    def test_expansion_accepted_split_replay_and_old_data(self):
        from polymer_mechanism_agent.step_check import (open_ledger,replay,verified_mechanism,
                                                        _plain_smiles,_mol,_boundary_drawing)
        from polymer_mechanism_agent.cutoff_depiction import resolved_cutoffs,cutoff_cap_indices
        from copy import deepcopy
        from disk_backend.src.mechanism_search import event_signature
        state,receipt=self.prepared()
        legacy,_=self.prepared(False)
        self.assertEqual(receipt['cutoffs'],self.args['cutoffs'])
        self.assertEqual(state['material_draft']['model_inputs']['contexts'],
                         legacy['material_draft']['model_inputs']['contexts'])
        ledger=self.started(); plain=self.started(False)
        self.expand(ledger);self.expand(plain)
        result=self.center_cleavage(ledger); baseline=self.center_cleavage(plain)
        self.assertEqual(result['status'],'accepted')
        self.assertTrue(result['target_reached'])
        self.assertEqual(result['target_reached'],baseline['target_reached'])
        self.assertEqual(event_signature(ledger['edges'][-1]),event_signature(plain['edges'][-1]))
        self.assertEqual(result['reaction_view']['before'],baseline['reaction_view']['before'])
        self.assertEqual(result['reaction_view']['after'],baseline['reaction_view']['after'])
        self.assertNotIn('after_depictions',baseline['reaction_view'])
        self.assertEqual([t.split('|')[0] for t in ledger['edges'][-1]['product_tokens']],['G','G'])
        rows=result['reaction_view']['after_depictions']
        self.assertEqual(len(rows),2)
        self.assertTrue(all(len(row['boundaries'])==1 for row in rows))
        self.assertEqual(len(set(result['reaction_view']['after'])),2)
        cutoffs=resolved_cutoffs(ledger['job'],ledger['edges'])
        self.assertEqual(len(cutoffs),2)
        for token in ledger['edges'][-1]['product_tokens']:
            mol=_mol(ledger['network'],token)
            before=Chem.MolToSmiles(mol)
            present={a.GetAtomMapNum() for a in mol.GetAtoms() if a.GetAtomicNum()}
            expected_pair=cutoffs[0] if 3 in present else cutoffs[1]
            self.assertTrue(set(expected_pair)<=present)
            self.assertFalse(set(cutoffs[1] if 3 in present else cutoffs[0]) & present)
            self.assertEqual(len(cutoff_cap_indices(mol,cutoffs)),1)
            view=_boundary_drawing(ledger['network'],token,mol,cutoffs)
            expected=Chem.Mol(mol)
            for atom in expected.GetAtoms():atom.SetAtomMapNum(1 if atom.GetAtomMapNum()==expected_pair[1] else 0)
            self.assertEqual(view['smiles'],Chem.MolToSmiles(Chem.RemoveHs(expected)))
            svg=species_svg(view['smiles'],tuple(map(tuple,view['boundaries'])))
            self.assertEqual(svg.count('data-boundary="finite"'),1)
            self.assertEqual(Chem.MolToSmiles(mol),before)
        spectator=next(t for t in ledger['session']['nodes'][ledger['node_id']]['tokens'] if _plain_smiles(_mol(ledger['network'],t))=='O')
        self.assertIsNone(_boundary_drawing(ledger['network'],spectator,_mol(ledger['network'],spectator),cutoffs))
        rebuilt=open_ledger(deepcopy(ledger['job']))
        replay(rebuilt,deepcopy(ledger['saved_signatures']))
        self.assertEqual(verified_mechanism(rebuilt),verified_mechanism(ledger))
        self.assertEqual(verified_mechanism(rebuilt)[-1]['reaction_view'],result['reaction_view'])
        from mechanism_api import verify_result
        from polymer_pathway_ui.presentation import view
        from polymer_pathway_ui.exporter import standalone_html
        verified=verify_result(result['result'])
        baseline_verified=verify_result(baseline['result'])
        self.assertEqual((verified['status'],verified['paths_replayed']),('passed',1))
        self.assertEqual((verified['status'],verified['paths_replayed']),
                         (baseline_verified['status'],baseline_verified['paths_replayed']))
        projection=view(result['result'])
        legacy_projection=view(baseline['result'])
        self.assertTrue(all('data-boundary=' not in row['svg'] for row in legacy_projection['paths'][0]['steps'][-1]['products']))
        reaction=projection['paths'][0]['steps'][-1]
        self.assertEqual([v['svg'].count('data-boundary="finite"') for v in reaction['products']],[1,1])
        page=standalone_html(result['result'],verified,{'language':'both','ranks':[1]})
        self.assertIn('data-boundary="finite"',page)
        self.assertIn('pagent-handoff',page)

    def test_fully_materialized_fragment_matches_its_declared_chain_only(self):
        from polymer_mechanism_agent.step_check import open_ledger
        for marked in (False, True):
            base = self.started(marked)
            job = dict(base['job'], target={'smarts':'[CH2]CC','scope':'polymer_fragment'})
            ledger = open_ledger(job)
            self.expand(ledger)
            result = self.center_cleavage(ledger)
            self.assertEqual(result['status'], 'accepted')
            # The cleaved molecules are the same either way. A declared cutoff
            # whose bond is still in the product is what marks that product as
            # the finite chain; without one, the product is an ordinary molecule.
            self.assertEqual(result['target_reached'], marked)
            self.assertIn('[CH2]CC', result['reaction_view']['after'])

    def test_cutting_declared_bond_drops_only_that_mark_and_byproduct(self):
        from polymer_mechanism_agent.step_check import _events_for,_bond_key,check_step
        from polymer_mechanism_agent.cutoff_depiction import resolved_cutoffs
        ledger=self.started();self.expand(ledger)
        pair=tuple(sorted(resolved_cutoffs(ledger['job'],ledger['edges'])[0]))
        events=_events_for(ledger)
        cleavage=next(identity for identity,edge in events.items() if edge.get('family')=='sigma homolysis'
                      and (pair,1.0,0.0) in _bond_key(edge))
        result=check_step(ledger,{'event_id':cleavage})
        self.assertEqual(result['status'],'accepted')
        view=result['reaction_view']
        self.assertEqual(len(view['before_depictions'][0]['boundaries']),2)
        self.assertEqual(sum(row is not None for row in view['after_depictions']),1)
        byproduct=view['after'].index('[CH3]')
        self.assertIsNone(view['after_depictions'][byproduct])
        self.assertEqual(len(next(row for row in view['after_depictions'] if row)['boundaries']),1)

    def test_explicit_heteroatom_cap(self):
        from pathlib import Path
        from polymer_mechanism_agent.session import execute
        from polymer_mechanism_agent.cutoff_depiction import cutoff_cap_indices
        args={'name':'hetero-cap','mapped_smiles':'[OH:1][CH2:2][CH2:3][CH2:4][CH3:5]',
              'active_atom_maps':[2,3], 'assumptions':[], 'cutoffs':[{'atom_map':2,'cap_map':1}]}
        state={'language':'en'}
        self.assertEqual(execute(Path('/unused'),state,'define_explicit_context',args,'offline')['cutoffs'],args['cutoffs'])
        mol=Chem.MolFromSmiles(args['mapped_smiles'])
        self.assertEqual(len(cutoff_cap_indices(mol,[(2,1)])),1)
        drawing=Chem.Mol(mol)
        for atom in drawing.GetAtoms():atom.SetAtomMapNum(1 if atom.GetAtomMapNum()==1 else 0)
        svg=species_svg(Chem.MolToSmiles(drawing),((1,'finite'),))
        self.assertEqual(svg.count('data-boundary="finite"'),1)

    def test_build_task_preserves_display_metadata(self):
        from tempfile import TemporaryDirectory
        from polymer_mechanism_agent.session import execute
        from polymer_mechanism_agent.store import read
        state,_=self.prepared()
        args={'material':'EXPLICIT_CONTEXT','target_smiles':'[CH2]CC','thermal':True,
              'photons':0,'reactants':[],'research_scope':'other'}
        with TemporaryDirectory() as directory:
            result=execute(Path(directory),state,'build_search_task',args,'offline')
            self.assertTrue(result['validated'])
            job=read(state['job_path'])
            self.assertEqual(job['display_cutoffs'],state['material_draft']['model_inputs']['display_cutoffs'])
            self.assertEqual(len(job['display_cutoffs']),2)

    def test_validation_and_language(self):
        from copy import deepcopy
        from pathlib import Path
        from polymer_mechanism_agent.session import execute,tool_definitions
        from polymer_mechanism_agent.prompts import localized_tools
        from polymer_mechanism_agent.tool_feedback import feedback
        descriptions=[]
        for lang in ('zh','en'):
            tools=localized_tools(tool_definitions({'language':lang}),lang)
            spec=next(t['function'] for t in tools if t['function']['name']=='define_explicit_context')
            prop=spec['parameters']['properties']['cutoffs']
            descriptions.append(prop['description'])
            self.assertNotIn('cutoffs',spec['parameters']['required'])
            state={'language':lang}; args=deepcopy(self.args)
            receipt=execute(Path('/unused'),state,'define_explicit_context',args,'offline')
            self.assertIn('Recorded',receipt['cutoff_summary'])
            fb=feedback({'tool':'define_explicit_context','result':receipt},'offline',language=lang)
            self.assertIn('cutoff_summary',fb['evidence'])
            for invalid in ([{'atom_map':2,'cap_map':7}], [{'atom_map':3,'cap_map':2}],
                            [{'atom_map':2,'cap_map':99}], [{'atom_map':2,'cap_map':1}]*2):
                args=deepcopy(self.args);args['cutoffs']=invalid
                old=deepcopy(state['material_draft'])
                with self.assertRaises(ValueError) as error:execute(Path('/unused'),state,'define_explicit_context',args,'bad')
                self.assertTrue(str(error.exception).isascii())
                self.assertEqual(state['material_draft'],old)
        self.assertIn('截断',descriptions[0]);self.assertIn('cutoffs',descriptions[1])

if __name__=='__main__':
    unittest.main()
