"""Copy study receipts for publication with machine-specific paths removed."""
import hashlib
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
REPOSITORY = HERE.parents[2]
WORKSPACE = REPOSITORY.parent.parent
OUT = HERE / 'public_receipts'
prefixes = [(str(REPOSITORY), '<repository>'), (str(WORKSPACE), '<workspace>'),
            (sys.base_prefix, '<python>'), (str(Path.home()), '<user>')]


def clean(value):
    if isinstance(value, dict): return {k: clean(v) for k, v in value.items()}
    if isinstance(value, list): return [clean(v) for v in value]
    if isinstance(value, str):
        for old, new in prefixes:
            value = value.replace(old, new).replace(old.replace('\\', '/'), new)
        return value
    return value


def publish_json(source, target):
    if source.is_file():
        target.parent.mkdir(parents=True, exist_ok=True)
        value = clean(json.loads(source.read_text(encoding='utf-8')))
        target.write_text(json.dumps(value, ensure_ascii=False, indent=2), encoding='utf-8')


def publish_log(source, target):
    if source.is_file():
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(clean(source.read_text(encoding='utf-8', errors='replace')), encoding='utf-8')


def main():
    for version, base in [('initial', HERE), ('revised', HERE / 'retest')]:
        destination = OUT / version
        for name in ('study_manifest.json', 'study_summary.json', 'summary.json', 'targeted_progress.json'):
            publish_json(base / name, destination / name)
        for group in ('baseline', 'deep', 'intermediate_constraints'):
            folder = base / 'regression' / group
            publish_json(folder / 'summary.json', destination / 'regression' / group / 'summary.json')
            for source in folder.glob('*.assessment.json'):
                publish_json(source, destination / 'regression' / group / source.name)
        for group in ('ordinary', 'extra'):
            for source in (base / group).glob('*.assessment.json'):
                publish_json(source, destination / group / source.name)
        publish_log(base / 'regression.process.log', destination / 'regression.process.log')
    for name in ('ordinary/ps_thermal_styrene', 'extra/new_exterior_shared', 'extra/new_exterior_split'):
        publish_log(HERE / (name + '.process.log'), OUT / 'initial' / (name + '.process.log'))
    manifest = []
    for path in sorted(OUT.rglob('*')):
        if path.is_file() and path.name != 'manifest.json':
            manifest.append({'path': str(path.relative_to(OUT)).replace('\\', '/'),
                             'sha256': hashlib.sha256(path.read_bytes()).hexdigest(), 'bytes': path.stat().st_size})
    (OUT / 'manifest.json').write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding='utf-8')
    print('Published', len(manifest), 'sanitized receipts')


if __name__ == '__main__': main()
