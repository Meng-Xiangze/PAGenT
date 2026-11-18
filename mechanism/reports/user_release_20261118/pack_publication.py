"""Compact generated publication assets and check saved path projections."""
import gzip
import hashlib
import json
from pathlib import Path
import re
import sys
import xml.etree.ElementTree as ET

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / 'validation')]
from run_typical_acceptance import setup
setup()
from rdkit import RDLogger
RDLogger.DisableLog('rdApp.warning')
from disk_backend.src.mechanism_io import verify_result


def main():
    folder = Path(sys.argv[1]).resolve()
    results = []
    for path in sorted(folder.glob('*.result.json.gz')):
        with gzip.open(path, 'rt', encoding='utf-8') as stream: result = json.load(stream)
        result.pop('checkpoint', None)
        with gzip.open(path, 'wt', encoding='utf-8') as stream: json.dump(result, stream, ensure_ascii=False, separators=(',', ':'))
        results.append({'file': path.name, 'verification': verify_result(result)})
    for pattern in ('*.qm.json', '*.layout.json'):
        for path in folder.glob(pattern):
            with path.open('rb') as source, gzip.open(str(path) + '.gz', 'wb') as target:
                while chunk := source.read(1024 * 1024): target.write(chunk)
            path.unlink()
    figures = []
    for path in sorted(folder.glob('*.svg')):
        root = ET.fromstring(path.read_text(encoding='utf-8'))
        visible = ' '.join(''.join(element.itertext()) for element in root.iter() if element.tag.endswith('text'))
        figures.append({'file': path.name, 'visible_energy_label': bool(re.search(r'kJ\s*mol|kcal\s*mol|ΔH', visible, re.I))})
    assets = [{'file': str(path.relative_to(folder)).replace('\\', '/'), 'bytes': path.stat().st_size,
               'sha256': hashlib.sha256(path.read_bytes()).hexdigest()} for path in sorted(folder.rglob('*'))
              if path.is_file() and not path.name.endswith('.search-network.json.gz')]
    receipt = {'results': results, 'figures': figures, 'assets': assets}
    (folder.parent / 'publication_receipt.json').write_text(json.dumps(receipt, ensure_ascii=False, indent=2), encoding='utf-8')
    print(json.dumps({'results': len(results), 'verified': sum(r['verification']['status'] == 'passed' for r in results),
                      'figures': len(figures), 'energy_labels': sum(f['visible_energy_label'] for f in figures)}))


if __name__ == '__main__': main()
