"""Deterministic local acceptance; no model API or quantum execution."""
import io,json,gzip,re,tempfile,unittest,zipfile,sys
from pathlib import Path
sys.path.insert(0,str((Path(__file__).resolve().parents[1] / 'workbench')))
from polymer_pathway_ui.common import load_result,KERNEL
from polymer_pathway_ui.presentation import view,mapped_edits
from polymer_pathway_ui.exporter import bundle,path_svg,network_svg,history_svg
import mechanism_api as api
EXAMPLES=(Path(__file__).resolve().parents[1] / 'workbench')/'examples'

class Workbench(unittest.TestCase):
 @classmethod
 def setUpClass(cls):cls.result=load_result(EXAMPLES/'PMMA.json.gz');cls.view=view(cls.result)
 def test_examples_replay_and_draw(self):
  for file in EXAMPLES.glob('*.json.gz'):
   with self.subTest(file=file.name):
    from polymer_pathway_ui.server import historical_verification
    r=load_result(file);self.assertIn(historical_verification(r)['status'],('passed','historical_version'));v=view(r)
    self.assertTrue(v['paths']);self.assertTrue(all(s['event_id'] for p in v['paths'] for s in p['steps']))
    # Repeating substrates keep a visible continuation. A finite shared ring is drawn in full.
    drawings=[d for p in v['paths'] for s in p['steps'] for d in s['reactants']+s['products']]
    if any(d['polymer'] for d in drawings):
     self.assertTrue(any(d['connections'] for d in drawings if d['polymer']))
 def test_maps_resolve_local_indices(self):
  edge=self.result['paths'][0]['steps'][0];edit=mapped_edits(edge)[0]
  self.assertEqual(edit['maps'],[edge['source_atom_maps'][i] for i in edit['atoms']])
 def test_stop_resume_equivalent(self):
  j={'mode':'network','reactants':['CC','O'],'conditions':{'enable_ionic':False},'search':{'budget':6,'depth':2,'beam':4,'family_cap':8,'local':4,'time_budget_seconds':None}}
  with tempfile.TemporaryDirectory() as td:
   file=Path(td)/'checkpoint.json.gz';seen=[]
   paused=api.run_task(j,db_path=file,progress_callback=seen.append,stop_requested=lambda:len(seen)>0)
   self.assertEqual(paused['stop_reason'],'user_stopped');self.assertTrue(file.exists())
   resumed=api.resume_task(file,storage='memory');continuous=api.run_task(j)
   self.assertEqual(resumed['paths'],continuous['paths']);self.assertEqual(api.verify_result(resumed)['status'],'passed')
 def test_publication_and_handoff(self):
  verification=api.verify_result(self.result)
  raw=bundle(self.result,verification,[],{'language':'both','width_mm':85,'font_size':9,'ranks':[1]},{'rank':1})
  with zipfile.ZipFile(io.BytesIO(raw)) as z:
   names=z.namelist();self.assertIn('report.zh.html',names);self.assertIn('report.en.md',names)
   manifest=json.loads(z.read('manifest.json'));self.assertTrue(manifest['files'])
   qm=json.loads(z.read('handoff/requests.json'));self.assertTrue(qm['requests']);self.assertTrue(qm['path_inventory']);self.assertTrue(qm['states']);self.assertTrue(qm['no_calculation_performed'])
   self.assertNotIn('api_key',','.join(names));self.assertNotIn('session.json',','.join(names))
   for r in qm['requests']:self.assertIsNone(r['coordinates'])
   figure=z.read('figures/path-1.zh.svg').decode();self.assertLessEqual(float(re.search(r'width="([\d.]+)mm"',figure)[1]),85)
   self.assertIn('<text',z.read('figures/path-1.zh.svg').decode())
   self.assertIn('未记录',z.read('figures/search-history.zh.svg').decode())
 def test_drawn_steps_are_chemical_and_omit_energy(self):
  p=self.view['paths'][0]
  self.assertTrue(p['steps'])
  self.assertTrue(all(s['physical'] and s['chemical_index'] for s in p['steps']))
  self.assertNotIn('polymer.materialize_real_continuation',[s['rule'] for s in p['steps']])
  self.assertTrue(all('energy' not in s and 'cumulative_energy' not in s for s in p['steps']))
  self.assertIn('data-mixture',network_svg(self.view['network']));self.assertIn('data-event',network_svg(self.view['network']))
 def test_history_does_not_invent_times(self):
  self.assertIn('未记录时间轨迹',history_svg([]));self.assertNotIn('data-series',history_svg([]))

if __name__=='__main__':unittest.main()
