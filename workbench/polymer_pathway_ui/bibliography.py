"""One bibliography format for built-in, imported and AI-drafted rules."""
import html,json,re,urllib.parse,urllib.request
from pathlib import Path

STYLE='PAGenT bibliography v1: Authors. Title. Journal, Year, Volume: Pages. DOI.'

def clean(value):
 return re.sub(r'\s+',' ',re.sub('<[^>]*>','',html.unescape(str(value or '')))).strip()

def normalize_reference(reference, *, resolve=False):
 ref=dict(reference);ref['citation']=clean(ref.get('citation'));ref['url']=str(ref.get('url') or '').strip()
 match=re.search(r'10\.\d{4,9}/[^\s\"<>]+',urllib.parse.unquote(' '.join(str(ref.get(k) or '') for k in ('doi','url','citation'))),re.I)
 doi=match.group(0).rstrip('.,;') if match else ''
 if doi:
  library=json.loads(Path(__file__).with_name('rule_library.json').read_text(encoding='utf-8'))
  known=library['references'].get(doi.lower())
  if known:
   ref={**known,**{k:v for k,v in ref.items() if v and k not in ('citation','url')}}
  elif resolve:
   try:
    request=urllib.request.Request('https://api.crossref.org/works/'+urllib.parse.quote(doi,safe=''),headers={'User-Agent':'PAGenT-rule-bibliography/1.0'})
    with urllib.request.urlopen(request,timeout=8) as response:record=json.load(response)['message']
    ref.update(title=clean(record.get('title',[''])[0]),authors='; '.join(clean(' '.join([a.get('given',''),a.get('family','')])) for a in record.get('author',[])),journal=clean(record.get('container-title',[''])[0]),year=record.get('published',record.get('issued',{})).get('date-parts',[[None]])[0][0],volume=clean(record.get('volume')),pages=clean(record.get('page')),metadata_source='Crossref')
   except (OSError,ValueError,KeyError,IndexError,TypeError):
    ref['bibliography_status']='unresolved'
  ref['doi']=doi;ref['url']='https://doi.org/'+doi
 for key in ('title','authors','journal','volume','pages'):ref[key]=clean(ref.get(key))
 if ref['title']:
  parts=[v.rstrip('.')+'.' for v in (ref['authors'],ref['title']) if v]
  publication=', '.join(str(v) for v in (ref['journal'],ref.get('year'),ref['volume']) if v)
  if ref['pages']:publication+=(': ' if publication else '')+ref['pages']
  if publication:parts.append(publication.rstrip('.')+'.')
  if doi:parts.append('DOI: '+doi+'.')
  ref['formatted_citation']=' '.join(parts)
  ref['bibliography_status']='complete' if all(ref.get(k) for k in ('authors','title','year')) else 'partial'
 else:
  ref['formatted_citation']=ref['citation'] or ref['url'];ref.setdefault('bibliography_status','unresolved')
 if not ref.get('citation'):ref['citation']=clean(reference.get('citation')) or ref['formatted_citation']
 ref['citation_style']='pagen-v1'
 ref.pop('review_level', None)
 return ref
