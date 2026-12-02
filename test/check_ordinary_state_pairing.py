"""Current ordinary-state policy: pairing, rejected zwitterions and exceptions."""
import json,sys
from pathlib import Path
from collections import Counter
ROOT=(Path(__file__).resolve().parents[1] / 'mechanism');sys.path.insert(0,str(ROOT));from acceptance import setup
setup()
from rdkit import Chem
from disk_backend.src.chemical_state import (normalize_ordinary_pairs,validate_molecule,parse_molecule,assign_global_maps,ChemicalStateError,validate_context_molecule)
from disk_backend.src.reaction_engine import UnifiedReactionNetwork
from disk_backend.src.context_event_bridge import ContextEventBridge
from disk_backend.src.polymer_context import context_from_repeat_smiles
from disk_backend.src.generic_radical_rules import generate
from disk_backend.src.event_policy import validate_event
checks=[]
def rejected(call):
 try:call()
 except (ChemicalStateError,ValueError):return
 raise AssertionError('Forbidden ordinary state was admitted')
def inventory(m):return Counter((a.GetAtomicNum(),a.GetIsotope(),a.GetAtomMapNum()) for a in m.GetAtoms())
for raw in ['C[CH][CH]C','[13CH2][CH2]','C[C+]([O-])C','C[S+](C)[O-]','CC([O-])=[OH+]']:
 m=parse_molecule(assign_global_maps([raw])[0]);out=normalize_ordinary_pairs(m)
 assert out['adjustments'] and inventory(m)==inventory(out['mol'])
 assert sum(a.GetFormalCharge() for a in m.GetAtoms())==sum(a.GetFormalCharge() for a in out['mol'].GetAtoms())
 validate_molecule(out['mol']);rejected(lambda:validate_molecule(m))
 checks.append({'paired_input':raw,'adjustments':len(out['adjustments'])})
amino='[NH3+]CC(=O)[O-]'
mol=parse_molecule(amino)
charge=sum(a.GetFormalCharge() for a in mol.GetAtoms())
validate_molecule(amino);validate_molecule(amino,state_scope='excited');UnifiedReactionNetwork().initial(amino)
assert charge==sum(a.GetFormalCharge() for a in parse_molecule(amino).GetAtoms())
checks.append({'nonadjacent_zwitterion_admitted':amino,'charge':charge})
for raw in ['COC([O-])([O-])[OH+]C','C([O-])([OH2+])OC']:
 mol=parse_molecule(raw)
 charge=sum(a.GetFormalCharge() for a in mol.GetAtoms())
 validate_molecule(raw);validate_molecule(raw,state_scope='excited')
 assert charge==sum(a.GetFormalCharge() for a in parse_molecule(raw).GetAtoms())
 mapped=parse_molecule(assign_global_maps([raw])[0])
 out=normalize_ordinary_pairs(mapped)
 assert inventory(mapped)==inventory(out['mol'])
 assert sum(a.GetFormalCharge() for a in mapped.GetAtoms())==sum(a.GetFormalCharge() for a in out['mol'].GetAtoms())
checks.append({'zwitterion_without_adjacent_pair_adjustment':raw,'charge':charge})
for raw in ['[C-]#[O+]','[OH3+].[OH-]','[NH4+].[Cl-]','[O][O]']:
 m=parse_molecule(raw);out=normalize_ordinary_pairs(m);assert not out['adjustments'];validate_molecule(out['mol'])
 assert len(Chem.GetMolFrags(m))==len(Chem.GetMolFrags(out['mol']))
checks.append({'CO_O2_and_separate_ions_preserved':True})
for term in ['X3Sigma_g-','a1Delta_g']:
 n=UnifiedReactionNetwork();t=n.initial('O=O',oxygen_term=term)
 assert n.descriptor(t)['term']==term and not n.excitation(t)
# Ordinary pair closure is merged into a nontrivial event and independently replayed.
raw=assign_global_maps(['[CH2]CC=C[CH2]'])[0]
closed=[e for e in generate([raw]) if e.get('ordinary_pairing_adjustments')]
assert closed
for e in closed:
 validate_event(e)
 for product in e['products']:validate_molecule(product)
n=UnifiedReactionNetwork(limit=128,atom_limit=180,enable_ionic=False);t=n.initial('[CH2]CC=C[CH2]')
closed_unified=[e for e in n.candidates((t,)) if e.get('ordinary_pairing_adjustments')]
assert closed_unified
for e in closed_unified:n.validate_event(e)
checks.append({'merged_closure_events':len(closed),'unified_legacy_closure_events':len(closed_unified)})
for nucleophile,carbonyl in [('O','CC(=O)OC'),('[OH-]','CC(=O)OC'),('O','CC(=[OH+])OC')]:
 n=UnifiedReactionNetwork(limit=128,atom_limit=180);a=n.initial(nucleophile);b=n.initial(carbonyl)
 add=[e for e in n.candidates((a,b)) if e['family']=='nucleophilic carbonyl addition']
 assert add,(nucleophile,carbonyl)
 for e in add:n.validate_event(e)
checks.append({'carbonyl_additions_validate':True})
b=ContextEventBridge(UnifiedReactionNetwork(limit=128,atom_limit=180))
t=b.initial(context_from_repeat_smiles('[*:1]O[C+]([O-])CC[*:2]',minimum_repeats=3,atom_budget=180))
validate_context_molecule(b.graph(t),list(b.context(t).open_ports.values()))
assert b.context(t).metadata.get('initial_pairing_normalizations')
a=next(e for e in b.excitation(t) if e.get('photons'));exc=a['product_tokens'][0]
assert sum(x.GetNumRadicalElectrons() for x in b.graph(exc).GetAtoms())==2
validate_context_molecule(b.graph(exc),list(b.context(exc).open_ports.values()),state_scope='excited')
rejected(lambda:validate_context_molecule(b.graph(exc),list(b.context(exc).open_ports.values())))
assert b.validate_event(a)['valid'] and not b.excitation(exc)
alpha=[e for e in b.candidates((exc,)) if e['rule_id']=='photo.excited_carbonyl_alpha_cleavage'];assert alpha
for e in alpha:b.validate_event(e)
checks.append({'typed_polymer_pairing_and_explicit_excitation_exception':True})
# An isolated CO released inside a polymer product ensemble keeps the same
# exception as a free molecular feed; it must not be mistaken for a zwitterion.
b=ContextEventBridge(UnifiedReactionNetwork(limit=128,atom_limit=180,enable_ionic=False))
t=b.initial(context_from_repeat_smiles('[*:1]CCCC([C]=O)CCCC[*:2]',minimum_repeats=1,atom_budget=180))
co=[e for e in b.candidates((t,)) if e['family']=='acyl radical decarbonylation']
assert co
for e in co:
 assert b.validate_event(e)['valid']
 assert any(not p.startswith('C|') and len(parse_molecule(b.network.graph(p)).GetAtoms())==2 for p in e['product_tokens'])
checks.append({'CO_exception_in_polymer_decarbonylation':True})

print(json.dumps({'status':'passed','checks':checks,'no_DFT':True},ensure_ascii=False))
