"""Explicit ambient O2 supply changes boundary inventory, never chemistry."""
from copy import deepcopy
from pathlib import Path
import json
import sys
import tempfile
import unittest

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'mechanism'))

from mechanism_api import run_task, verify_result as verify_api
from disk_backend.src.mechanism_search import (
    Selector, _digest, _initial_session, _make_network, _photo_oxidation,
    enumerate_legal_events, follow_edge, normalize_job, publish_chain, run_job,
)
from disk_backend.src.mechanism_io import verify_result, slim_stored_result
from disk_backend.src.oxygen_reservoir import KIND, MAP_FLOOR, supply_edge
from rdkit import Chem


class AmbientOxygenReservoir(unittest.TestCase):
    conditions={'oxygen_reservoir':{'oxygen_term':'X3Sigma_g-'}}

    def job(self, **fields):
        return normalize_job({'mode':'network','reactants':['[CH3]'],
                              'conditions':self.conditions,
                              'search':{'depth':2,'budget':12},**fields})

    def test_absence_finite_stock_and_unknown_spin(self):
        for conditions, reactants in (
            ({'max_photons':0}, ['[CH3]']),
            ({'max_photons':3}, ['[CH3]']),
            ({'max_photons':0}, ['[CH3]', {'smiles':'O=O','count':2}]),
            (self.conditions, ['[CH3]', {'smiles':'O=O','oxygen_term':'X3Sigma_g-'}]),
        ):
            job=self.job(conditions=conditions,reactants=reactants)
            network=_make_network(job); session=_initial_session(job,network)
            self.assertIsNone(supply_edge(job,network,session['start']))
        job=self.job(reactants=['[CH3]',{'smiles':'O=O','oxygen_term':'unknown'}])
        network=_make_network(job); session=_initial_session(job,network)
        unknown=next(t for t in session['start'] if t.startswith('O|'))
        edge=supply_edge(job,network,session['start'])
        self.assertEqual(network.descriptor(unknown)['term'],'unknown')
        self.assertEqual(network.descriptor(edge['product_tokens'][0])['term'],'X3Sigma_g-')
        self.assertEqual(edge['reservoir']['atom_maps'],[MAP_FLOOR,MAP_FLOOR+1])
        job=self.job(conditions={**self.conditions,'max_photons':7})
        self.assertTrue(_photo_oxidation(job))

    def test_replenishment_after_real_mapped_consumption_and_chain_replay(self):
        job=self.job(); network=_make_network(job); initial=_initial_session(job,network)
        session=deepcopy(initial); root=session['root_id']; selector=Selector(network)
        def advance(node, edge):
            return follow_edge(session,network,selector,node,edge)
        first=supply_edge(job,network,session['start']); stocked=advance(root,first)
        self.assertEqual(session['nodes'][stocked]['depth'],0)
        self.assertEqual(session['nodes'][stocked]['photons'],0)
        self.assertIsNone(supply_edge(job,network,session['nodes'][stocked]['tokens']))
        events=enumerate_legal_events(network,job,session['nodes'][stocked]['tokens'],0)
        step=next(e for e in events if e.get('family')=='triplet O2 radical capture')
        consumed=advance(stocked,step)
        second=supply_edge(job,network,session['nodes'][consumed]['tokens']); refreshed=advance(consumed,second)
        self.assertEqual(session['nodes'][refreshed]['depth'],1)
        self.assertEqual(second['reservoir']['occurrence'],2)
        self.assertEqual(second['reservoir']['atom_maps'],[MAP_FLOOR+2,MAP_FLOOR+3])
        for atom_map in second['reservoir']['atom_maps']:
            self.assertEqual(session['atom_provenance'][str(atom_map)]['source_id'],'ambient_dioxygen')
        env=publish_chain(network,initial,[first,step,second])
        self.assertEqual(verify_result(env)['events_verified'],3)

    def test_full_and_slim_targeted_results_and_tamper_rejection(self):
        job=self.job(mode='paths',target={'smiles':'CO[O]','scope':'molecule'},
                     search={'depth':1,'budget':8,'stop_after_paths':1})
        result=run_job(job)
        route=result['paths'][0]
        self.assertEqual([x['event_kind'] for x in route['steps']],[KIND,'chemical_reaction'])
        feed=[x for x in route['condition_participation']['full']
              if x['source_id']=='ambient_dioxygen']
        self.assertEqual(feed[0]['supply_event_index'],0)
        self.assertTrue(feed[0]['participated_in_chemical_edits'])
        for version in (result,slim_stored_result(result)):
            self.assertEqual(verify_result(version)['paths_replayed'],1)
        altered=deepcopy(result)
        event_id,edge=next((key,value) for key,value in altered['network']['events'].items()
                           if value['event_kind']==KIND)
        edge=deepcopy(edge);edge['reservoir']['oxygen_term']='a1Delta_g'
        forged=_digest(edge)
        del altered['network']['events'][event_id]
        altered['network']['events'][forged]=edge
        for trans in altered['network']['transitions']:
            if trans['event']==event_id:trans['event']=forged
        # A compromised provenance table must not be allowed to self-certify a term.
        for m in edge['reservoir']['atom_maps']:
            altered['atom_provenance'][str(m)]['oxygen_term']='a1Delta_g'
        with self.assertRaisesRegex(ValueError,'ambient supply differs'):
            verify_result(altered)

    def test_typed_context_allocator_leaves_reservoir_maps_untouched(self):
        poly=json.loads((ROOT/'mechanism/examples/pe_thermal_alkene.json').read_text())
        job=self.job(contexts=poly['contexts'],reactants=[])
        network=_make_network(job);initial=_initial_session(job,network)
        session=deepcopy(initial);root=session['root_id']
        first=supply_edge(job,network,session['start'])
        stocked=follow_edge(session,network,Selector(network),root,first)
        context=next(t for t in session['nodes'][stocked]['tokens'] if t.startswith('C|'))
        ports=network.descriptor(context)['snapshot']['open_ports']
        anchor=ports[0]['anchor_map']
        expansion=network.expansion(context,reserved_maps=first['reservoir']['atom_maps'],
                                    required={anchor},radius=1)
        self.assertIsNotNone(expansion)
        origins=network.descriptor(expansion['product_tokens'][0])['snapshot']['nodes']
        self.assertTrue(all(row['map']<MAP_FLOOR for row in origins))
        env=publish_chain(network,initial,[first,expansion])
        self.assertEqual(verify_result(env)['events_verified'],2)

    def test_sqlite_network_verified_and_targeted_rejected_explicitly(self):
        with tempfile.TemporaryDirectory() as temporary:
            path=str(Path(temporary)/'ambient.sqlite3')
            run_task(self.job(),storage='sqlite',db_path=path)
            self.assertGreater(verify_api(path)['events_verified'],0)
            with self.assertRaisesRegex(ValueError,'requires in-memory'):
                run_task(self.job(mode='paths',target={'smiles':'CO[O]','scope':'molecule'}),
                         storage='sqlite',db_path=str(Path(temporary)/'target.sqlite3'))

if __name__=='__main__':
    unittest.main()
