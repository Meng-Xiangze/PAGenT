"""Reader-facing first answer and pathway, derived only from the public case record."""
from html import escape
from functools import cache
import json
import re
import sys

from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'workbench'))
from polymer_pathway_ui.species_svg import O2_TERM_LABELS, species_svg, step_sites


def structure(smiles, term, unpaired):
    svg = species_svg(smiles, (), term or '', unpaired)
    view = re.search(r"""viewBox=['"]([^'"]+)""",svg).group(1)
    _, _, width, height = map(float,view.split())
    return width, height, view, svg.split('<svg',1)[1].split('>',1)[1].split('</svg>')[0]


def diagram(steps, state=None):
    """Reuse the GUI depiction (including electronic terms). Every row fits a single viewBox."""
    from polymer_pathway_ui.transition_state import TS_RULES, accepted_step_scheme
    width, row_height = 1100, 230
    height = len(steps)*row_height
    body = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}" font-family="Arial, sans-serif">',
            '<rect width="100%" height="100%" fill="white"/>']
    for i, step in enumerate(steps):
        top = i*row_height
        name = escape(step['title'] or step['rule'])
        body.append(f'<path d="M20 {top}h1060" stroke="#dedede"/><text x="20" y="{top+29}" font-size="18" fill="#222" font-weight="bold">{i+1:02d}   {name}</text>')
        centre = top+129
        photo, view = step.get('photo'), step['view']
        receipt = state['journal'][step['call']]['result'] if state else {}
        scheme = accepted_step_scheme(receipt) if state else None
        labels = []
        if photo:
            labels.append(step['summary'].split(' · ')[0] if photo['event'] == 'reaction' else step['summary'])
        if scheme and view:
            for side, role in (('before', 'Reactant'), ('after', 'Product')):
                labels.extend(f'{role} {O2_TERM_LABELS[t]}' for t in view.get(side+'_terms', ()) if t)
        if labels:
            label = escape(' · '.join(labels))
            body.append(f'<text x="1080" y="{top+29}" text-anchor="end" font-size="16" fill="#414141">{label}</text>')
        if state and step['rule'].split('.')[-1] in TS_RULES and not scheme:
            raise ValueError(f"Missing transition structure at step {step['step']}")
        if scheme:
            # Embed the exact workbench drawing once. The public reader reuses this node.
            w, h = map(float, re.search(r'width="([\d.]+)" height="([\d.]+)"', scheme).groups())
            scale = min(1.15, (width-36)/w, 186/h)
            x, y = (width-w*scale)/2, centre-h*scale/2
            body.append(f'<g transform="translate({x:.3f} {y:.3f}) scale({scale:.6f})">')
            body.append(scheme.replace('<svg ', f'<svg data-ts="{step["step"]}" ', 1))
            body.append('</g>')
            continue
        if not view:
            body.append(f'<text x="20" y="{centre}" font-size="16">Structure unavailable. See recorded bond changes.</text>')
            continue
        sites = step_sites(receipt)
        # The interactive reader uses the same atom numbers without reinterpreting SMILES.
        body.append(f'<g data-event="{step["step"]}" data-unpaired="{escape(json.dumps(sites))}">')
        body.append(f'<path d="M520 {centre}h60m-10 -6l10 6 -10 6" fill="none" stroke="#202020" stroke-width="2"/>')
        if step.get('electron'):
            sign = 'out' if step['electron']['delta'] == 1 else 'in'
            body.append(f'<text x="550" y="{centre-14}" font-size="18" text-anchor="middle">e⁻ {sign}</text>')
        if photo and photo['event'] != 'reaction':
            symbol = {'photo.absorb': 'hν', 'radiation.excite': 'rad.', 'photo.isc': 'ISC', 'photo.relax': 'relax'}[photo['event']]
            body.append(f'<text x="550" y="{centre-14}" font-size="18" text-anchor="middle">{symbol}</text>')
        for side, left in (('before',16),('after',596)):
            terms = view.get(side+'_terms') or [None]*len(view[side])
            drawings = [structure(s, t, sites[side]) for s,t in zip(view[side],terms,strict=True)]
            space = 488
            total = sum(d[0] for d in drawings)+22*(len(drawings)-1)
            scale = min(1.05, space/max(1,total), 144/max((d[1] for d in drawings), default=1))
            x = left+(space-scale*total)/2
            for j,(w,h,box,content) in enumerate(drawings):
                if j:
                    body.append(f'<text x="{x+11*scale:.2f}" y="{centre+5}" font-size="18" text-anchor="middle">+</text>')
                    x += 22*scale
                w,h = w*scale,h*scale
                body.append(f'<svg x="{x:.2f}" y="{centre-h/2:.2f}" width="{w:.2f}" height="{h:.2f}" viewBox="{box}">{content}</svg>')
                x += w
        body.append('</g>')
    return ''.join(body)+'</svg>\n'


def checked(r):
    p = r['path']
    if not p['confirmed']:
        return 'unconfirmed' if p['steps'] or r['start']['pool'] else 'no path'
    return 'declared target matched' if r['verification'].get('endpoint_verified') else 'path only'


def computation(r):
    actions = [c for t in r['turns'] for c in t['calls'] if c['name']=='evidence']
    if not r['dft']:
        return 'no new calculation' if not actions else 'evidence tools only'
    return ', '.join(f"[{d['state']}{' · late' if d['late'] else ''}]({d['file']})" for d in r['dft'])


# Keep code literal. GitHub can otherwise parse [atom](branch) as a link.
_PROSE = re.compile(
    r'(?P<code>`+).*?(?P=code)'
    r'|\\\[(?P<block>.*?)\\\]|\\\((?P<inline>[^`\n]+?)\\\)'
    r'|(?P<atom>\[[A-Za-z0-9@#*;:&!+,\-]+\])\((?=[-=#~]?(?:\[[^\[\]\s]+\]|[A-Z][a-z]?|[bcnops*])\))', re.S)


def chemical_prose(text):
    """Use GitHub math delimiters in the reading view. Preserve the answer in record.json."""
    def format_token(m):
        if m['code']:
            return m.group()
        if m['atom']:
            return m['atom'] + r'\('
        if m['block'] is not None:
            return '$$' + m['block'] + '$$'
        return '$`' + m['inline'] + '`$'
    return _PROSE.sub(format_token, text)


@cache
def titles():
    # Reader metadata only. The benchmark passes the original question alone.
    path = Path(__file__).resolve().parents[1] / 'cases/criteria.json'
    return {n: row['title'] for n, row in json.loads(path.read_text('utf8')).items()}


def status(r):
    return {'reported':'Answered', 'needs_attention':'Incomplete',
            'not_achievable':'Deemed infeasible'}.get(r['status'], r['status'])


def report(r, q, live, state=None):
    files = {}
    prefix = '' if live else 'Offline rehearsal · '
    n = int(r['id'])
    links = ['[All cases](../README.md)', '[Operation record](record.json)']
    if n > 1:
        links.append(f'[← {n-1:02}](../{n-1:02}/README.md)')
    if n < len(titles()):
        links.append(f'[{n+1:02} →](../{n+1:02}/README.md)')
    parts = [f"# {prefix}{n:02} · {titles()[r['id']]}", '  ·  '.join(links),
             f"**{status(r)}** · {checked(r)} · {len(r['turns'])} requests",
             '## Original question', chemical_prose(q)]
    p = r['path']
    if p['steps']:
        files['path.svg'] = diagram(p['steps'], state)
        parts += ['## Retained pathway', '![Retained events in sequence](path.svg)',
                  'Brackets with ‡ show proposed bond changes. Electronic labels describe the proposed states.']
    else:
        parts.append('No reaction steps retained.')
    parts += ['## First answer' if r['answer'] else '## Unconfirmed response',
              chemical_prose(r['answer'] or r.get('unconfirmed_text') or 'No final text was returned.'),
              '<details>\n<summary>Starting pool, declared endpoint and event ledger</summary>', '### Starting pool']
    if not r['start']['pool']:
        parts.append('No accepted starting structure.')
    if written := r['start'].get('written_smiles'):
        parts += [f'Submitted SMILES · `{written}`', 'Mapped structures in the initial material pool']
    for row in r['start']['species']:
        smiles = row.get('smiles') or 'Unavailable'
        parts.append(f"`{smiles}`"+(' · '+row['term'] if row.get('term') else ''))
    if r['start'].get('assumptions'):
        parts += ['### Modelling assumptions', *(chemical_prose(str(a)) for a in r['start']['assumptions'])]
    if p.get('endpoint'):
        parts += ['### Declared endpoint', '\n'.join(f"- {kind} · `{item}`" for kind, items in p['endpoint'].items()
                                                  for item in (items if isinstance(items, list) else [items]))]
    if p['steps']:
        parts += ['### Event ledger', '\n'.join(f"{step['step']}. **{step['title']}** · {step['summary']}" for step in p['steps'])]
    parts.append('</details>')
    if r['dft'] or any(c['name']=='evidence' for t in r['turns'] for c in t['calls']):
        parts += ['## Computation', computation(r)]
    for d in r['dft']:
        duration = d['finished_s']-d['started_s']
        trace = f" · [Trajectory]({d['trace']})" if d.get('trace') else ''
        parts.append(f"`{d['job']}` · {duration:.1f} s{trace}")
    if r['error']:
        parts.append('**Run ended** · '+r['error'])
    # Markdown hard breaks can be expressed with a backslash. Keep verbatim text in record.json.
    lines = '\n\n'.join(parts).split('\n')
    files['README.md'] = '\n'.join(line.rstrip() + ('\\' if line.endswith('  ') and line.strip() else '')
                                   for line in lines).rstrip() + '\n'
    return files


def index(config, records):
    snapshot = config['snapshot']
    model = {'deepseek-flash': 'Flash', 'gpt-6.3-astra': 'GPT-6.3-Astra'}[snapshot['model']]
    label = f"{model} {snapshot['effort']} · First answers" if config['live'] else 'Offline rehearsal'
    sources = ' · '.join(f"{r['cases'][0]}–{r['cases'][-1]} `{r['commit'][:7]}`" for r in config['runs'])
    parts=[f"# PAGenT {config['snapshot']['version']} · {label}", '',
           f"Execution commits · {sources} · [Reproducibility manifest](manifest.json)",'',
           'One session per question, run in order with separate databases. The model saw shared illustrations of the primitives. Prior answers and evaluation targets were withheld. The endpoint column concerns the declared structure only. Chemical plausibility requires separate assessment.','',
           '| Case | System and objective | Outcome | Events | Endpoint | DFT attempts |',
           '| --- | --- | --- | ---: | --- | ---: |']
    for n,r in records.items():
        label = titles()[n].replace('|','&#124;')
        parts.append(f"| [{n}]({n}/README.md) | {label} | {status(r)} | {len(r['path']['steps'])} | {checked(r)} | {len(r['dft'])} |")
    return '\n'.join(parts)+'\n'
