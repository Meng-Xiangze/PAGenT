"""Chemical data and rendered figures must describe the same local event."""
import re,unittest,xml.etree.ElementTree as ET
from pathlib import Path
from polymer_pathway_ui.common import load_result
from polymer_pathway_ui.presentation import view
from polymer_pathway_ui.exporter import path_svg,step_svg

class MechanismDisplay(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  cls.result=load_result((Path(__file__).resolve().parents[1] / 'workbench')/'examples/PMMA.json.gz')
  cls.path=view(cls.result)['paths'][0]
 def test_every_reactant_and_product_is_rendered(self):
  shown={step['index']:step for step in self.path['steps']}
  raw=self.result['paths'][0]['steps']
  self.assertIn('polymer.materialize_real_continuation',[edge.get('rule_id') for edge in raw])
  self.assertNotIn('polymer.materialize_real_continuation',[step['rule'] for step in self.path['steps']])
  for index,edge in enumerate(raw):
   step=shown.get(index)
   if step is None:continue
   self.assertEqual([d['token'] for d in step['reactants']],edge['reactant_tokens'])
   self.assertEqual([d['token'] for d in step['products']],edge['product_tokens'])
   self.assertTrue(step['chemical_index'])
 def test_chemical_numbering_excludes_expansion(self):
  chemical=[s['chemical_index'] for s in self.path['steps']]
  self.assertEqual(chemical,list(range(1,len(chemical)+1)))
  self.assertTrue(all(s['physical'] for s in self.path['steps']))
  self.assertNotIn('polymer.materialize_real_continuation',[s['rule'] for s in self.path['steps']])
 def test_clean_structures_show_each_hydrogen_without_highlights(self):
  for step in self.path['steps']:
   for drawing in step['reactants']+step['products']+[s['drawing'] for s in step['spectators']]:
    self.assertEqual(drawing['highlighted_bonds'],[])
    # Skeletal carbons omit ordinary hydrogen text. A dash belongs only to an infinite continuation.
    self.assertEqual(drawing['svg'].count('stroke-dasharray'),drawing['svg'].count('dashed-continuation'))
 def test_continuations_and_cropped_coordinates_are_preserved(self):
  for step in self.path['steps']:
   for d in step['reactants']+step['products']:
    ET.fromstring(d['svg'])
    box=list(map(float,d['view_box'].split()));self.assertGreater(box[2],0);self.assertGreater(box[3],0)
    if d['polymer']:
     self.assertIn('dashed-continuation',d['svg']);self.assertNotIn('∞',d['svg'])
     self.assertTrue(all(len(c['ports'])==1 for c in d['connections']))
    for x,y in re.findall(r'class="map-hit[^>]+cx="([\d.]+)" cy="([\d.]+)"',d['svg']):
     self.assertLessEqual(box[0],float(x)+.1);self.assertLessEqual(float(x),box[0]+box[2]+.1)
     self.assertLessEqual(box[1],float(y)+.1);self.assertLessEqual(float(y),box[1]+box[3]+.1)
 def test_export_header_names_the_task_and_draws_dioxygen_as_a_double_bond(self):
  from polymer_pathway_ui.exporter import display_formula, export_identity, path_svg, report
  self.assertEqual(display_formula('[O][O]'), 'O=O')
  self.assertEqual(display_formula('O2'), 'O=O')
  label, date = export_identity({'title': 'PMMA pyrolysis', 'created': 1764115200}, {}, {'polymer': {'id': 'PMMA'}})
  self.assertIn('PMMA', label)
  self.assertRegex(date, r'\d{4}-\d{2}-\d{2}')
  svg = path_svg(self.path, 'en', {'width_mm': 180, 'document_title': label, 'document_date': date})
  self.assertIn(label, svg)
  self.assertIn(date, svg)
  self.assertIn('PAGenT', svg)
  self.assertNotIn('<polyline data-series="energy"', svg)
  _, document = report(view(self.result), {'status': 'passed'}, 'en', {'document_title': 'PMMA', 'document_date': date})
  self.assertIn('class="report-banner"', document)
  self.assertIn('PMMA', document)
  self.assertIn(date, document)
 def test_publication_svg_keeps_vectors_and_one_font_copy(self):
  svg=path_svg(self.path,'zh',{'width_mm':85,'font_size':9})
  ET.fromstring(svg);self.assertLessEqual(float(re.search(r'width="([\d.]+)mm"',svg)[1]),85);self.assertIn('<path',svg)
  self.assertLessEqual(svg.count('@font-face'),1)
  self.assertNotIn('断键 / 成键 / 键级变化',svg)
 def test_clean_wide_step_uses_one_row_with_plus_and_no_duplicate_equation(self):
  step=next(s for s in self.path['steps'] if len(s['products'])>1)
  svg=step_svg(step,'en')
  root=ET.fromstring(svg);ns={'s':'http://www.w3.org/2000/svg'}
  self.assertTrue(any(node.text=='+' for node in root.findall('s:text',ns)))
  self.assertEqual(len(root.findall('s:svg',ns)),len(step['reactants'])+len(step['products']))
  self.assertNotIn('Mechanism equation',svg)
 def test_single_column_stacks_structures_and_does_not_number_representation(self):
  svg=step_svg(self.path['steps'][0],'zh',{'width_mm':85})
  root=ET.fromstring(svg);ns={'s':'http://www.w3.org/2000/svg'}
  molecules=root.findall('s:svg',ns)
  self.assertGreater(len({float(m.attrib['y']) for m in molecules}),1)
  mid=float(root.attrib['viewBox'].split()[2])/2
  left=min(float(molecule.attrib['x']) for molecule in molecules)
  right=max(float(molecule.attrib['x'])+float(molecule.attrib['width']) for molecule in molecules)
  self.assertAlmostEqual((left+right)/2, mid, delta=1.5)
  self.assertIn('步骤 ',svg)
  self.assertNotIn('表示展开',svg)
  self.assertTrue(all(s['chemical_index'] for s in self.path['steps']))
 def test_family_filter_keeps_matching_network_endpoints(self):
  from polymer_pathway_ui.exporter import network_svg
  nodes=[{'id':str(i),'depth':i,'selected':False,'phase':None} for i in range(30)]
  graph={'nodes':nodes,'links':[{'source':'28','target':'29','event':'late-event','family':'rare','rule':'fixture','selected':False}]}
  svg=network_svg(graph,settings={'family':'rare','network_limit':10})
  self.assertIn('data-event="late-event"',svg)
 def test_composite_repeat_continuations_remain_infinite(self):
  from polymer_pathway_ui.presentation import continuation_info
  original={'snapshot':{'metadata':{'map_namespace':'chain-A'}},'provider':{'content':{'kind':'repeating_chain'}}}
  merged={'snapshot':{'metadata':{'map_namespace':'merged'}},'provider':{'content':{'kind':'composite','members':[{'namespace':'chain-A','provider':{'content':{'kind':'repeating_chain'}}}]}}}
  a=continuation_info(original,{'external_id':'polymer:3'})
  b=continuation_info(merged,{'external_id':'chain-A::polymer:3'})
  self.assertEqual(a,b);self.assertTrue(a['infinite'])
  for name in ('PBAT_AA','PBAT_AT','PBAT_TT'):
   r=load_result((Path(__file__).resolve().parents[1] / 'workbench')/'examples'/(name+'.json.gz'))
   for path in view(r)['paths']:
    for step in path['steps']:
     self.assertTrue(all(d['infinite'] for d in step['reactants']+step['products'] if d['polymer']))
 def test_shared_finite_exterior_is_not_labelled_infinite(self):
  r=load_result((Path(__file__).resolve().parents[1] / 'workbench')/'examples/Shared_network.json.gz')
  drawings=[d for p in view(r)['paths'] for s in p['steps'] for d in s['reactants']+s['products']]
  self.assertTrue(drawings)
  self.assertTrue(all(not d['infinite'] for d in drawings))
  self.assertTrue(any('⟨1⟩' in d['condensed']['text'] for d in drawings))
  for d in drawings:
   self.assertNotIn('dashed-continuation',d['svg'])
   self.assertNotIn('∞',d['svg'])
   if d['polymer']:
    self.assertIn('cut-continuation',d['svg'])
    self.assertEqual(len(set(c['label'] for c in d['connections'])),1)
 def test_reports_preserve_normalized_intermediate_selectors(self):
  from copy import deepcopy
  from polymer_pathway_ui.exporter import report
  display=view(self.result);display['job']=deepcopy(display['job'])
  display['job']['constraints']={'via':[{'smarts':'[CX3](=O)O','scope':'polymer_fragment'}],'ordered':[{'smiles':'CO','scope':'molecule'}],'scope':'target_dependency'}
  for language in ('zh','en'):
   md,document=report(display,{'status':'passed'},language,{'width_mm':85})
   self.assertIn('[CX3](=O)O',md);self.assertIn('CO',document)
   self.assertIn('仍连接高分子的片段' if language=='zh' else 'Polymer-connected fragment',md)
   self.assertIn('独立游离分子' if language=='zh' else 'Separate molecule',md)
 def test_infinite_stub_is_a_connected_wavy_tail(self):
  ns={'s':'http://www.w3.org/2000/svg'}
  for step in self.path['steps']:
   for d in step['reactants']+step['products']:
    if not d['infinite']:continue
    root=ET.fromstring(d['svg']);paths=root.findall('.//s:path[@data-boundary="infinite"]',ns)
    self.assertEqual(len(paths),len(d['open_ports']))
    coordinates={int(m):(float(x),float(y)) for m,x,y in re.findall(r'class="map-hit map-(\d+)" data-map="\d+" cx="([\d.]+)" cy="([\d.]+)"',d['svg'])}
    for port in d['open_ports']:
     x,y=coordinates[port['anchor_map']]
     self.assertTrue(any(p.attrib['d'].startswith(f'M{x:.2f} {y:.2f}') for p in paths))
    self.assertTrue(all('dashed-continuation' in p.attrib.get('class','') and p.attrib.get('stroke-dasharray') for p in paths))
 def test_condensed_equations_preserve_composition_in_all_examples(self):
  from collections import Counter
  from rdkit import Chem
  for name in ('PMMA','PBAT_AA','PBAT_AT','PBAT_TT','Shared_network'):
   r=load_result((Path(__file__).resolve().parents[1] / 'workbench')/'examples'/(name+'.json.gz'))
   for p in view(r)['paths']:
    for step in p['steps']:
     self.assertEqual(step['equation'] is not None,step['physical'])
     for d in step['reactants']+step['products']:
      text=d['condensed']['text'];text=re.sub(r'J[0-9A-F]{3}','',text).translate(str.maketrans('₀₁₂₃₄₅₆₇₈₉','0123456789'))
      actual=Counter()
      for element,count in re.findall(r'([A-Z][a-z]?)(\d*)',text):actual[element]+=int(count or 1)
      params=Chem.SmilesParserParams();params.removeHs=False
      m=Chem.MolFromSmiles(d['mapped_smiles'],params);expected=Counter(a.GetSymbol() for a in m.GetAtoms() if a.GetAtomicNum())
      expected['H']+=sum(a.GetTotalNumHs() for a in m.GetAtoms() if a.GetAtomicNum()!=1)
      self.assertEqual(+actual,+expected,(name,d['condensed']['text']))
  mma=next(d for d in self.path['steps'][-1]['products'] if not d['polymer'])
  self.assertEqual(mma['condensed']['text'],'CH2=C(CH3)–C(=O)–O–CH3')
 def test_local_equations_preserve_centres_and_track_omitted_atoms(self):
  from collections import Counter
  from rdkit import Chem
  for name in ('PMMA','PBAT_AA','PBAT_AT','PBAT_TT','Shared_network'):
   r=load_result((Path(__file__).resolve().parents[1] / 'workbench')/'examples'/(name+'.json.gz'))
   for p in view(r)['paths']:
    for step in p['steps']:
     if not step['physical']:continue
     eq=step['equation'];centres={m for e in step['edits'] for m in e['maps']}
     before=Counter();after=Counter()
     for d in step['reactants']+step['products']:
      projection=eq['projection'][d['token']]
      if not projection['omitted']:continue
      params=Chem.SmilesParserParams();params.removeHs=False;mol=Chem.MolFromSmiles(d['mapped_smiles'],params)
      real={a.GetAtomMapNum() for a in mol.GetAtoms() if a.GetAtomicNum()}
      retained=set(projection['retained_maps']);omitted=set(m for o in projection['omitted'] for m in o['atom_maps'])
      self.assertFalse(retained&omitted);self.assertEqual(retained|omitted,real)
      self.assertTrue(centres&real<=retained)
      for o in projection['omitted']:
       self.assertFalse(centres&set(o['atom_maps']))
       (before if d in step['reactants'] else after)[o['label']]+=1
     self.assertEqual(before,after,name)
  eq=self.path['steps'][0]['equation']
  self.assertLess(max(len(x['text']) for x in eq['lines']),60)
  self.assertIn('…',eq['text']);self.assertNotRegex(eq['text'],r'P[0-9]+');self.assertNotIn(r'\mathrm{P}',eq['latex'])
  self.assertEqual(eq['latex'].count('\\\\'),len(eq['lines'])-1)
 def test_no_infinity_in_graphs_or_exported_figures(self):
  self.assertNotIn('∞',path_svg(self.path,'zh',{'width_mm':85}))
  self.assertIn('省略号',self.path['steps'][0]['equation']['legend']['zh']);self.assertNotIn('\\sim',self.path['steps'][0]['equation']['latex'])
 def test_oxygen_state_is_not_inferred_from_lewis_drawing(self):
  from disk_backend.src.reaction_engine import UnifiedReactionNetwork
  from polymer_pathway_ui.presentation import draw
  network=UnifiedReactionNetwork(16,64)
  triplet=draw(network,network.ordinary('[O][O]',oxygen_term='X3Sigma_g-'),{})
  singlet=draw(network,network.ordinary('O=O',oxygen_term='a1Delta_g'),{})
  self.assertIn('³O₂',triplet['electronic_label']['zh'])
  self.assertIn('¹O₂',singlet['electronic_label']['zh'])
  unknown=draw(network,network.ordinary('O=O'),{})
  self.assertIn('待定',unknown['electronic_label']['zh'])
 def test_oxygen_state_draws_double_bond_without_radical_dots(self):
  """Every isolated O2 state is drawn as O=O. The stored diradical count stays."""
  import os
  from unittest.mock import patch
  from disk_backend.src.reaction_engine import UnifiedReactionNetwork
  from polymer_pathway_ui.notation import equation
  from polymer_pathway_ui.presentation import draw
  network=UnifiedReactionNetwork(16,64)
  token=network.ordinary('[O:7][O:8]')
  drawn=draw(network,token,{})
  self.assertEqual(drawn['radical_count'],2)
  self.assertIn('[O',drawn['mapped_smiles'])
  self.assertNotIn('=',drawn['mapped_smiles'])
  self.assertEqual(drawn['condensed']['text'],'O=O')
  self.assertNotIn('•',drawn['condensed']['text'])
  self.assertNotIn('radical-dot',drawn['svg'])
  self.assertNotIn('•',drawn['svg'])
  self.assertIn('Electronic state pending',drawn['electronic_label']['en'])
  step={'photons':0,'edits':[],'title':{'zh':'氢原子转移','en':'H atom abstraction'},'reactants':[drawn],'products':[drawn]}
  text=equation(step)['text']
  self.assertIn('O=O',text)
  self.assertNotIn('•',text)
  with patch.dict(os.environ,{'PAGENT_EMBEDDED_ANDROID':'1'}):
   mobile=draw(network,token,{})
  self.assertEqual(mobile['svg'].count('bond-0'),2)
  self.assertNotIn('•',mobile['svg'])
  self.assertIn('data-formal-radicals="0"',mobile['svg'])
  triplet=draw(network,network.ordinary('[O][O]',oxygen_term='X3Sigma_g-'),{})
  self.assertEqual(triplet['radical_count'],2)
  self.assertEqual(triplet['condensed']['text'],'³O₂')
  self.assertNotIn('radical-dot',triplet['svg'])
  self.assertNotIn('•',triplet['svg'])

if __name__=='__main__':unittest.main()
