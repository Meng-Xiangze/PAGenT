import unittest
from unittest.mock import patch
from polymer_pathway_ui.bibliography import normalize_reference

class BibliographyTests(unittest.TestCase):
 def test_builtin_and_ai_share_format(self):
  ref=normalize_reference({'citation':'Reference https://doi.org/10.1021/jp067597a','url':'','status':'user_provided'},resolve=True)
  self.assertIn('2007',ref['formatted_citation']);self.assertIn('DOI: 10.1021/jp067597a.',ref['formatted_citation'])
  self.assertEqual(ref['status'],'user_provided');self.assertEqual(ref['citation_style'],'pagen-v1')
 def test_review_level_is_omitted(self):
  ref=normalize_reference({'citation':'Reference https://doi.org/10.1021/jp067597a','url':'','review_level':'abstract'})
  self.assertNotIn('review_level',ref)
  self.assertIn('DOI: 10.1021/jp067597a.',ref['formatted_citation'])
 def test_unresolved_source_preserved(self):
  ref=normalize_reference({'citation':'Research notes, 2020','url':''})
  self.assertEqual(ref['formatted_citation'],'Research notes, 2020');self.assertEqual(ref['bibliography_status'],'unresolved')
 def test_crossref_failure_preserves_original(self):
  with patch('urllib.request.urlopen',side_effect=OSError('offline')):
   ref=normalize_reference({'citation':'Original source 10.1234/example','url':''},resolve=True)
  self.assertEqual(ref['citation'],'Original source 10.1234/example');self.assertEqual(ref['bibliography_status'],'unresolved')
