import sys
from pathlib import Path
sys.path.insert(0,str((Path(__file__).resolve().parents[1] / 'mechanism')))
from rdkit import Chem
from disk_backend.src import ionic_event_rules as rules

def events(smiles):
 m=Chem.AddHs(Chem.MolFromSmiles(smiles))
 for i,a in enumerate(m.GetAtoms(),1):a.SetAtomMapNum(i)
 try:return rules.generate([Chem.MolToSmiles(p) for p in Chem.GetMolFrags(m,asMols=True)])
 except ValueError:return []  # Unsupported ordinary source, including a forbidden zwitterion.
def cuts_alkoxy(e):
 # Inspect source edits, not the family label or a sulfur/oxygen product motif.
 m=Chem.MolFromSmiles('.'.join(e['reactants']))
 maps={a.GetAtomMapNum():a for a in m.GetAtoms()}
 for x in e['physical_edits']:
  if x['before']==1 and x['after']==0:
   a,b=[maps[z] for z in x['atom_maps']]
   if {a.GetSymbol(),b.GetSymbol()}=={'C','O'}:
    o=a if a.GetSymbol()=='O' else b
    if any(n.GetSymbol()=='C' and n.GetAtomMapNum() not in x['atom_maps'] for n in o.GetNeighbors()):return True
 return False
# Local tetrahedral models, not named-polymer exceptions.
for smi in ('COC([O-])([OH2+])NC','COC([O-])([OH2+])C','COC(O)(O)C'):
 assert not any(e['family']=='tetrahedral carbonyl elimination' and cuts_alkoxy(e) for e in events(smi)),smi
for smi in ('COC([O-])(O)NC','COC(O)(O)[OH+]C','COC([O-])(O)C'):
 es=events(smi)
 assert any(e['family']=='tetrahedral carbonyl elimination' and cuts_alkoxy(e) for e in es),smi
# A locally conjugated phenoxy leaving group is not treated as plain alkoxy.
assert any(e['family']=='tetrahedral carbonyl elimination' for e in events('c1ccccc1OC([O-])(O)C'))
print('PASS generic acyl leaving-group regressions: oxonium/poor group, base collapse, activated alcohol and aryl exception')

from disk_backend.src.mechanism_search import _target_distance
from disk_backend.src.reaction_engine import UnifiedReactionNetwork
n=UnifiedReactionNetwork()
def score(smi,query):
 m=Chem.AddHs(Chem.MolFromSmiles(smi))
 for i,a in enumerate(m.GetAtoms(),1):a.SetAtomMapNum(i)
 t=n.ordinary(Chem.MolToSmiles(m))
 return _target_distance(n,[t],query)
acid={'smarts':'[CX3](=[OX1])[O;+0;H1]','scope':'fragment'}
assert score('CC(O)=[OH+]',acid)<score('CC(=[OH+])OC',acid)
alcohol={'smarts':'[O;+0;H1]-[CX4;H2]','scope':'fragment'}
assert score('CC[OH+]C(=O)NC',alcohol)>=0.5
print('PASS carbonyl completion credit does not reward an uncleaved protonated ether')
