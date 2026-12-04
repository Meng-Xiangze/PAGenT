"""Write the rule library page's copy of the recorded rule literature.

The page reads static/assets/rule_citations.json when /api/rules sends a builtin
rule without references (for example a running service started before the
catalog applied catalog_rule_sources). The file is a copy of
rule_library.json's catalog_rule_sources and references, with the same
formatted citation the catalog gives. It is not a rule object. Run after
rule_library.json changes:  python scripts/write_rule_citations.py
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'workbench'))
from polymer_pathway_ui.bibliography import normalize_reference  # noqa: E402

library_path = ROOT / 'workbench' / 'polymer_pathway_ui' / 'rule_library.json'
out_path = ROOT / 'workbench' / 'polymer_pathway_ui' / 'static' / 'assets' / 'rule_citations.json'
library = json.loads(library_path.read_text(encoding='utf-8'))
out = {'note': 'Copy of rule_library.json catalog_rule_sources and references, for the rule library page. Reading layer only; not rule objects.',
       'checked_on': library.get('checked_on'), 'catalog_rule_sources': library['catalog_rule_sources'],
       'references': {doi: {**record, 'formatted_citation': normalize_reference({'doi': doi})['formatted_citation']}
                      for doi, record in library['references'].items()}}
out_path.write_text(json.dumps(out, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')
print(out_path)
