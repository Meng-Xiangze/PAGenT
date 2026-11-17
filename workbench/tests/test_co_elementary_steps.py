import unittest
from rdkit import Chem
from disk_backend.src.reaction_engine import UnifiedReactionNetwork
from disk_backend.src.concerted_event_rules import generate_context_specs
from disk_backend.src.event_policy import validate_event

class COElementarySteps(unittest.TestCase):
 def model(self,donor):
  network=UnifiedReactionNetwork(96,192,enable_ionic=False);mols=[];offset=1
  for text in ('[C-]#[O+]',donor):
   m=Chem.AddHs(Chem.MolFromSmiles(text))
   for a in m.GetAtoms():a.SetAtomMapNum(offset);offset+=1
   mols.append(m)
  tokens=tuple(network.ordinary(Chem.MolToSmiles(m)) for m in mols)
  return network,mols,tokens
 def check_two_steps(self,donor):
  n,mols,tokens=self.model(donor)
  events=n.candidates(tokens)
  self.assertFalse(any('CO_peroxide_oxygen_transfer' in e['rule_id'] or e['family']=='CO peroxide oxygen transfer' for e in events))
  addition=next(e for e in events if e['rule_id']=='radical.CO_peroxy_addition');validate_event(addition)
  self.assertEqual(len(addition['products']),1)
  adduct=Chem.MolFromSmiles(addition['products'][0]);self.assertEqual(sum(a.GetNumRadicalElectrons() for a in adduct.GetAtoms()),1)
  self.assertTrue(any(b.GetBeginAtom().GetSymbol()==b.GetEndAtom().GetSymbol()=='O' for b in adduct.GetBonds()))
  terminal=next(a for a in mols[1].GetAtoms() if a.GetNumRadicalElectrons())
  oxygen_map=terminal.GetAtomMapNum()
  second=next(e for e in n.candidates(tuple(addition['product_tokens'])) if e['family']=='beta scission' and any(Chem.MolFromSmiles(p).GetNumAtoms()==3 and {a.GetSymbol() for a in Chem.MolFromSmiles(p).GetAtoms()}=={'C','O'} for p in e['products']))
  validate_event(second)
  co2=next(Chem.MolFromSmiles(p) for p in second['products'] if Chem.MolFromSmiles(p).GetNumAtoms()==3 and {a.GetSymbol() for a in Chem.MolFromSmiles(p).GetAtoms()}=={'C','O'})
  self.assertIn(oxygen_map,[a.GetAtomMapNum() for a in co2.GetAtoms()])
  self.assertEqual(addition.get('photons',0)+second.get('photons',0),0)
  return n,mols,tokens,addition
 def test_hydroperoxyl(self):self.check_two_steps('[O]O')
 def test_methylperoxy(self):self.check_two_steps('CO[O]')
 def test_isotope(self):self.check_two_steps('CO[18O]')
 def test_context_uses_same_addition(self):
  n,mols,tokens=self.model('CO[O]')
  spec=next(s for s in generate_context_specs(mols) if s['rule_id']=='radical.CO_peroxy_addition')
  event=n._local_chemical_event(tokens,spec);self.assertIsNotNone(event);validate_event(event)
  self.assertEqual(len(event['products']),1)
 def test_closed_shell_peroxide_does_not_use_addition(self):
  n,mols,tokens=self.model('COO')
  self.assertFalse(any(e['rule_id']=='radical.CO_peroxy_addition' for e in n.candidates(tokens)))
