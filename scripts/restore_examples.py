"""Restore compressed examples without overwriting unrelated results."""
import argparse
import gzip
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--force', action='store_true', help='replace existing files with a different hash')
    args = parser.parse_args()
    source = ROOT / 'examples'
    output = ROOT / 'outputs'
    output.mkdir(exist_ok=True)
    manifest = json.loads((source / 'manifest.json').read_text(encoding='utf-8'))
    pending = []
    for entry in manifest:
        # Manifest entries are simple basenames; never extract archive paths.
        if Path(entry['name']).name != entry['name'] or Path(entry['archive']).name != entry['archive']:
            raise ValueError('Example manifest contains an invalid file name')
        packed = (source / entry['archive']).read_bytes()
        if hashlib.sha256(packed).hexdigest() != entry['archive_sha256']:
            raise ValueError(f"Corrupt example archive: {entry['archive']}")
        content = gzip.decompress(packed)
        if len(content) != entry['bytes'] or hashlib.sha256(content).hexdigest() != entry['sha256']:
            raise ValueError(f"Corrupt example data: {entry['name']}")
        dest = output / entry['name']
        if dest.exists() and hashlib.sha256(dest.read_bytes()).hexdigest() != entry['sha256'] and not args.force:
            raise FileExistsError(f'{dest} differs; pass --force to replace it')
        pending.append((dest, content))
    for dest, content in pending:
        dest.write_bytes(content)
    print(f'PASS restored {len(pending)} verified examples into {output}')


if __name__ == '__main__':
    main()
