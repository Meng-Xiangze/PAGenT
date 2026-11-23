"""Offline report layout contract; no model or external provider."""
import re
import json
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

from polymer_pathway_ui.common import load_result
from polymer_pathway_ui.exporter import _report_step, step_svg, standalone_html

NS={'svg':'http://www.w3.org/2000/svg'}
SVG='<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 70"><text x="20" y="30">O</text></svg>'
SMALL={'svg':SVG,'view_box':'0 0 100 70','natural_width':100,'natural_height':70,'bond_px':20}
LARGE={**SMALL,'svg':SVG.replace('100 70','390 156'),'view_box':'0 0 390 156','natural_width':390,'natural_height':156,'bond_px':26}

class MobileReportLayout(unittest.TestCase):
 def step(self,**changes):
  return {'index':0,'chemical_index':1,'rule':'fixture.chemical','physical':True,'photons':1,
   'reactants':[LARGE],'products':[SMALL,SMALL],**changes}

 def test_scale_is_common_across_reactants_and_products(self):
  for width in (85,180):
   root=ET.fromstring(step_svg(self.step(),'en',{'width_mm':width,'embed_font':False}))
   l,a,b=root.findall('svg:svg',NS)
   def bond(node,p):return float(node.get('width'))/float(node.get('viewBox').split()[2])*p
   self.assertAlmostEqual(bond(l,26),bond(a,20),places=2)
   self.assertAlmostEqual(bond(a,20),bond(b,20),places=2)
   self.assertEqual(len(root.findall('svg:path[@class="reaction-direction"]',NS)),1)

 def test_open_supply_is_not_a_reaction_in_two_languages(self):
  step=self.step(physical=False,kind='oxygen_reservoir_supply',photons=0,reactants=[],products=[SMALL])
  for lang,label in (('zh','外部氧气供给'),('en','External oxygen supply')):
   report=_report_step(step,lang);svg=step_svg(step,lang,{'embed_font':False})
   self.assertIn(label,report);self.assertIn(label,svg)
   self.assertNotIn('report-direction',report);self.assertNotIn('reaction-direction',svg)
   self.assertNotIn('Before expansion',report)

 def test_standalone_has_semantic_mobile_layout_and_full_inert_handoff(self):
  result=load_result(Path(__file__).parents[1]/'workbench/examples/PMMA.json.gz')
  document=standalone_html(result,{'status':'historical_version'},{'language':'both','width_mm':180,'ranks':[1]})
  self.assertIn('<meta name="viewport"',document)
  self.assertIn('@media(max-width:620px)',document)
  self.assertIn('<section class="report-step report-reaction"><h3>步骤 1',document)
  self.assertIn('<section class="report-step report-reaction"><h3>Step 1',document)
  handoff=json.loads(re.search(r'<script type="application/json" id="pagent-handoff">(.*?)</script>',document,re.S)[1])
  drawn=[index for index,edge in enumerate(result['paths'][0]['steps']) if edge.get('rule_id')!='polymer.materialize_real_continuation']
  self.assertEqual([step['index']-1 for step in handoff['paths'][0]['steps']],drawn)
  self.assertTrue(handoff['states'])
  self.assertTrue(handoff['no_calculation_performed'])

if __name__=='__main__':unittest.main()
