import sys,json
from pathlib import Path
sys.path.insert(0,str((Path(__file__).resolve().parents[1] / 'mechanism')))
from rdkit import Chem
from disk_backend.src import ionic_event_rules as r
from disk_backend.src.chemical_state import canonical_key

def mapped(s):
 m=Chem.AddHs(Chem.MolFromSmiles(s))
 for i,a in enumerate(m.GetAtoms(),1):a.SetAtomMapNum(i)
 return m

def events(s):
 m=mapped(s)
 try:return r.generate([Chem.MolToSmiles(p) for p in Chem.GetMolFrags(m,asMols=True)])
 except ValueError:return []  # Unsupported ordinary source, including a forbidden zwitterion.
# Reproduce remote transfer and legitimate local/intermolecular controls.
m=mapped('O=C(O)CCCCOC');oxygen=set()
raw=list(r._proton_transfers(m,oxygen))
assert raw
# Ring size is not a cutoff for a single proton transfer.
assert any(Chem.GetShortestPath(m,x['center'][0],x['center'][2]) for x in raw)
assert any(e['family']=='proton transfer' for e in events('CC(=O)O.[O-]C'))
protonated=events('C(O)([OH2+])OC')
assert any(e['family']=='proton transfer' for e in protonated)
assert any(e['rule_id']=='protonated_acetal_heterolysis' for e in protonated)
assert not any(e['family']=='nucleophilic substitution' for e in events('C([O-])(O)(OC)OC.[OH-]'))
assert any(e['family']=='nucleophilic substitution' for e in events('CCl.[OH-]'))
# Same mapped O-H remains attached: no proton relocation in identity service.
a=mapped('CC([O-])=[OH+]');b=Chem.RWMol(a)
c=next(x for x in a.GetAtoms() if x.GetSymbol()=='C' and any(n.GetSymbol()=='O' for n in x.GetNeighbors()))
for o in c.GetNeighbors():
 if o.GetSymbol()=='O':
  b.GetBondBetweenAtoms(c.GetIdx(),o.GetIdx()).SetBondType(Chem.BondType.DOUBLE if o.GetFormalCharge()==-1 else Chem.BondType.SINGLE)
  b.GetAtomWithIdx(o.GetIdx()).SetFormalCharge(0)
assert canonical_key(a)['mapped_key']==canonical_key(b.GetMol())['mapped_key']
for e in events('CC([O-])(O)OC'):
 if e['family']=='tetrahedral carbonyl elimination':
  assert not any('[OH+' in p and '[O-' in p for p in e['products'])
print('local rule regressions passed')
