"""Expert Notes: general mechanistic experience written as soft preferred orders.

The notes live in <data>/expert_notes.json. Until the user writes them, the
default shipped next to this module is used. When the notes are switched on,
one fixed block (the summary text, never the evidence) is appended to the
exploration system prompt, and session.json records the version and hash used.
When they are off, nothing is appended and nothing is recorded.
"""
import hashlib
import json
import os
from pathlib import Path

DEFAULT = Path(__file__).with_name('expert_notes_default.json')


def notes_file(data_dir=None):
    if data_dir is not None:
        return Path(data_dir) / 'expert_notes.json'
    override = os.environ.get('POLYMER_UI_DATA')
    if override:
        return Path(override) / 'expert_notes.json'
    root = Path(__file__).resolve().parents[2]
    import sys
    kernel = root / 'mechanism'
    if str(kernel) not in sys.path:
        sys.path.insert(0, str(kernel))
    from data_home import default_data_dir
    return default_data_dir(root) / 'expert_notes.json'


def load(data_dir=None):
    path = notes_file(data_dir)
    source = path if path.is_file() else DEFAULT
    notes = json.loads(source.read_text(encoding='utf-8-sig'))
    notes.setdefault('enabled', True)
    notes.setdefault('version', 0)
    notes.setdefault('secs', [])
    notes.setdefault('state', {})
    notes.setdefault('sentences', {})
    return notes


def injected_text(notes, language):
    """Sections in fixed order: '## heading', then the section's sentences."""
    out = []
    for sec in notes.get('secs', []):
        ids = notes.get('state', {}).get(sec.get('id'), [])
        if not ids:
            continue
        out.append('## ' + sec['h'][language])
        out.append(('' if language == 'zh' else ' ').join(notes['sentences'][i]['txt'][language] for i in ids))
    return '\n'.join(out)


def digest(notes):
    text = injected_text(notes, 'zh') + '\u0001' + injected_text(notes, 'en')
    return hashlib.sha256(text.encode('utf-8')).hexdigest()[:12]


def snapshot(data_dir=None):
    """What a session records when the notes are on; None when they are off or empty."""
    try:
        notes = load(data_dir)
    except (OSError, ValueError, KeyError, TypeError):
        return None
    if not notes.get('enabled'):
        return None
    text = {'zh': injected_text(notes, 'zh'), 'en': injected_text(notes, 'en')}
    if not text['zh'] and not text['en']:
        return None
    return {'version': notes.get('version', 0), 'hash': digest(notes), 'text': text}
