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
  for edge,step in zip(self.result['paths'][0]['steps'],self.path['steps']):
   self.assertEqual([d['token'] for d in step['reactants']],edge['reactant_tokens'])
   self.assertEqual([d['token'] for d in step['products']],edge['product_tokens'])
 def test_chemical_numbering_excludes_expansion(self):
  chemical=[s['chemical_index'] for s in self.path['steps'] if s['physical']]
  self.assertEqual(chemical,list(range(1,len(chemical)+1)))
  self.assertTrue(all(s['chemical_index'] is None for s in self.path['steps'] if not s['physical']))
 def test_highlights_are_local_to_each_step(self):
  for step in self.path['steps']:
   expected=[{'maps':e['maps'],'before':e['before'],'after':e['after']} for e in step['edits']]
   for drawing in step['reactants']+step['products']:
    self.assertEqual(drawing['highlighted_bonds'],expected)
   for spectator in step['spectators']:
    self.assertEqual(spectator['drawing']['highlighted_bonds'],[])
 def test_continuations_and_cropped_coordinates_are_preserved(self):
  for step in self.path['steps']:
   for d in step['reactants']+step['products']:
    ET.fromstring(d['svg'])
    box=list(map(float,d['view_box'].split()));self.assertGreater(box[2],0);self.assertGreater(box[3],0)
    if d['polymer']:
     self.assertIn('wavy-continuation',d['svg']);self.assertNotIn('∞',d['svg'])
     self.assertTrue(all(len(c['ports'])==1 for c in d['connections']))
    for x,y in re.findall(r'class="map-hit[^>]+cx="([\d.]+)" cy="([\d.]+)"',d['svg']):
     self.assertLessEqual(box[0],float(x)+.1);self.assertLessEqual(float(x),box[0]+box[2]+.1)
     self.assertLessEqual(box[1],float(y)+.1);self.assertLessEqual(float(y),box[1]+box[3]+.1)
 def test_publication_svg_keeps_vectors_and_one_font_copy(self):
  svg=path_svg(self.path,'zh',{'width_mm':85,'font_size':9})
  ET.fromstring(svg);self.assertIn('width="85mm"',svg);self.assertIn('<path',svg)
  self.assertLessEqual(svg.count('@font-face'),1)
  self.assertIn('断键 / 成键 / 键级变化',svg)
 def test_surviving_backbone_does_not_fold_after_cleavage(self):
  import math,itertools
  def coordinates(d):
   return {int(m):(float(x),float(y)) for m,x,y in re.findall(r'class="map-hit map-(\d+)" data-map="\d+" cx="([\d.]+)" cy="([\d.]+)"',d['svg'])}
  checked=0
  for step in self.path['steps']:
   if not step['physical']:continue
   for product in step['products']:
    if not product['polymer']:continue
    p=coordinates(product)
    reactant=max(step['reactants'],key=lambda d:len(set(d['map_ids'])&set(product['map_ids'])));r=coordinates(reactant)
    shared=set(r)&set(p);ratios=[]
    for a,b in itertools.combinations(shared,2):
     before=math.dist(r[a],r[b]);after=math.dist(p[a],p[b])
     if before>20 and after>20:ratios.append(after/before)
    if len(ratios)>=3:
     self.assertLess(max(ratios)-min(ratios),.005);checked+=1
  self.assertGreater(checked,0)
 def test_single_column_stacks_structures_and_does_not_number_representation(self):
  svg=step_svg(self.path['steps'][0],'zh',{'width_mm':85})
  root=ET.fromstring(svg);ns={'s':'http://www.w3.org/2000/svg'}
  molecules=root.findall('s:svg',ns)
  self.assertGreater(len({float(m.attrib['y']) for m in molecules}),1)
  self.assertTrue(all(abs(float(m.attrib['x'])+float(m.attrib['width'])/2-600)<.1 for m in molecules))
  representation=next(s for s in self.path['steps'] if not s['physical'])
  svg=step_svg(representation,'zh',{'width_mm':85})
  self.assertNotIn('步骤 ',svg);self.assertIn('表示展开',svg)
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
  drawings=[d for p in view(r)['paths'] for s in p['steps'] for d in s['reactants']+s['products'] if d['polymer']]
  self.assertTrue(drawings);self.assertTrue(all(not d['infinite'] for d in drawings))
  for d in drawings:
   self.assertIn('↔',d['svg'])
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
    root=ET.fromstring(d['svg']);paths=root.findall('.//s:path[@data-boundary="true"]',ns)
    self.assertEqual(len(paths),len(d['open_ports']))
    coordinates={int(m):(float(x),float(y)) for m,x,y in re.findall(r'class="map-hit map-(\d+)" data-map="\d+" cx="([\d.]+)" cy="([\d.]+)"',d['svg'])}
    for port in d['open_ports']:
     x,y=coordinates[port['anchor_map']]
     self.assertTrue(any(p.attrib['d'].startswith(f'M{x:.2f} {y:.2f}') for p in paths))
    self.assertTrue(all('wavy-continuation' in p.attrib.get('class','') and not p.attrib.get('stroke-dasharray') for p in paths))
 def test_condensed_equations_preserve_composition_in_all_examples(self):
  from collections import Counter
  from rdkit import Chem
  for name in ('PMMA','PBAT_AA','PBAT_AT','PBAT_TT','Shared_network'):
   r=load_result((Path(__file__).resolve().parents[1] / 'workbench')/'examples'/(name+'.json.gz'))
   from disk_backend.src.mechanism_io import _network
   network=_network(r)
   for p in view(r)['paths']:
    for step in p['steps']:
     self.assertEqual(step['equation'] is not None,step['physical'])
     for d in step['reactants']+step['products']:
      text=d['condensed']['text'];text=re.sub(r'J[0-9A-F]{3}','',text).translate(str.maketrans('₀₁₂₃₄₅₆₇₈₉','0123456789'))
      actual=Counter()
      for element,count in re.findall(r'([A-Z][a-z]?)(\d*)',text):actual[element]+=int(count or 1)
      full=network.graph(d['token']);m=Chem.Mol(full) if isinstance(full,Chem.Mol) else Chem.MolFromSmiles(full);expected=Counter(a.GetSymbol() for a in m.GetAtoms() if a.GetAtomicNum())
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

if __name__=='__main__':unittest.main()
