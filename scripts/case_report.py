"""Reader-facing first answer and pathway, derived only from the public case record."""
from html import escape
import re
import sys

from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'workbench'))
from polymer_pathway_ui.species_svg import species_svg


def structure(smiles, term):
    svg = species_svg(smiles, (), term or '')
    view = re.search(r"""viewBox=['"]([^'"]+)""",svg).group(1)
    _, _, width, height = map(float,view.split())
    return width, height, view, svg.split('<svg',1)[1].split('>',1)[1].split('</svg>')[0]


def diagram(steps):
    """Reuse the GUI depiction (including electronic terms). Every row fits a single viewBox."""
    width, row_height = 1100, 200
    height = len(steps)*row_height
    body = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}" font-family="Arial, sans-serif">',
            '<rect width="100%" height="100%" fill="white"/>']
    for i, step in enumerate(steps):
        top = i*row_height
        name = escape(step['title'] or step['rule'])
        body.append(f'<path d="M20 {top}h1060" stroke="#dedede"/><text x="20" y="{top+29}" font-size="18" fill="#222" font-weight="bold">{i+1:02d}   {name}</text>')
        centre = top+108
        view = step['view']
        if not view:
            body.append(f'<text x="20" y="{centre}" font-size="16">Structure unavailable. See recorded bond changes.</text>')
            continue
        body.append(f'<path d="M520 {centre}h60m-10 -6l10 6 -10 6" fill="none" stroke="#202020" stroke-width="2"/>')
        for side, left in (('before',16),('after',596)):
            terms = view.get(side+'_terms') or [None]*len(view[side])
            drawings = [structure(s,t) for s,t in zip(view[side],terms,strict=True)]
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


# A bracket atom and its branch can be parsed as a Markdown link, hiding
# the substituent. Escape the opening parenthesis only in ordinary prose.
_BRANCH = re.compile(r'(`+).*?\1|(\[[A-Za-z0-9@#*;:&!+,\-]+\])\((?=[-=#~]?(?:\[[^\[\]\s]+\]|[A-Z][a-z]?|[bcnops*])\))', re.S)


def chemical_prose(text):
    return _BRANCH.sub(lambda m: m.group() if m[1] else m[2] + r'\(', text)


def report(r,q,live):
    files = {}
    prefix = '' if live else 'Offline rehearsal · '
    parts=[f"# {prefix}Case {r['id']}", '[All questions](../README.md) · [Operation record](record.json)',
           f"**{r['status']}** · {checked(r)} · {len(r['turns'])} requests",
           '## Original question',chemical_prose(q),'## Starting pool']
    if not r['start']['pool']:
        parts.append('No accepted starting structure.')
    if written := r['start'].get('written_smiles'):
        parts += [f'Submitted SMILES · `{written}`', 'Mapped structures in the initial material pool']
    for row in r['start']['species']:
        smiles = row.get('smiles') or 'Unavailable'
        parts.append(f"`{smiles}`"+(' · '+row['term'] if row.get('term') else ''))
    if r['start'].get('assumptions'):
        parts += ['### Modelling assumptions', *(chemical_prose(str(a)) for a in r['start']['assumptions'])]
    p=r['path']
    if p['steps']:
        files['path.svg']=diagram(p['steps'])
        parts += ['## Retained pathway','![Retained steps](path.svg)',
                  'Each row shows the participating species. The engine checked these edits against the material pool. It did not establish kinetics, chemical preference or agreement with the original question.']
        parts += [f"{step['step']}. **{step['title']}** · {step['summary']}" for step in p['steps']]
    else:
        parts.append('No reaction steps retained.')
    if p.get('endpoint'):
        parts += ['### Declared endpoint','\n'.join(f"- {kind} · `{item}`" for kind,items in p['endpoint'].items() for item in (items if isinstance(items,list) else [items]))]
    parts += ['## Computation',computation(r)]
    for d in r['dft']:
        duration = d['finished_s']-d['started_s']
        trace = f" · [Trajectory]({d['trace']})" if d.get('trace') else ''
        parts.append(f"`{d['job']}` · {duration:.1f} s{trace}")
    if r['error']:
        parts.append('**Run ended** · '+r['error'])
    parts += ['## First answer' if r['answer'] else '## Unconfirmed response',
              chemical_prose(r['answer'] or r.get('unconfirmed_text') or 'No final text was returned.')]
    # Markdown hard breaks can be expressed with a backslash. Keep verbatim text in record.json.
    lines = '\n\n'.join(parts).split('\n')
    files['README.md'] = '\n'.join(line.rstrip() + ('\\' if line.endswith('  ') and line.strip() else '')
                                   for line in lines).rstrip() + '\n'
    return files


def index(config, records, questions):
    label = 'Flash low · First answers' if config['live'] else 'Offline rehearsal'
    parts=[f"# PAGenT {config['snapshot']['version']} · {label}", '',
           f"Execution commit `{config['commit']}` · [Reproducibility manifest](manifest.json)",'',
           'One session per question, run in order with separate databases. The model saw shared illustrations of the primitives. Prior answers and evaluation targets were withheld. The endpoint column concerns the declared structure only. Chemical plausibility requires separate assessment.','',
           '| Case | Original question | Outcome | Retained steps | Endpoint | DFT attempts |',
           '| --- | --- | --- | ---: | --- | ---: |']
    for n,r in records.items():
        q = questions[n].replace('|','&#124;').replace('\n',' ')
        label = q[:115].rsplit(' ',1)[0]+'…' if len(q)>115 else q
        parts.append(f"| [{n}]({n}/README.md) | {label} | {r['status']} | {len(r['path']['steps'])} | {checked(r)} | {len(r['dft'])} |")
    return '\n'.join(parts)+'\n'
