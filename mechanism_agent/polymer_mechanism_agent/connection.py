"""Private local connection settings; API secrets never enter project records."""
import ctypes,json,os
from pathlib import Path
from urllib.parse import urlparse
DEFAULTS={'base_url':'https://api.deepseek.com','api_format':'chat','model':'deepseek-flash','reasoning_effort':'low','extra_body':'{"thinking": {"type": "enabled"}}'}
# Fields the request itself owns; extra_body may not replace them.
RESERVED=('model','messages','input','tools','stream','stream_options')
def settings_path():
 if os.environ.get('POLYMER_MECHANISM_CONNECTION'):return Path(os.environ['POLYMER_MECHANISM_CONNECTION']).resolve()
 return Path.cwd()/'work'/'mechanism_agent_private'/'connection.json'
def protect(data,decrypt=False):
 if os.name!='nt':raise RuntimeError('Windows encrypted credentials require Windows; use DEEPSEEK_API_KEY inside WSL')
 from ctypes import wintypes
 class Blob(ctypes.Structure):_fields_=[('size',wintypes.DWORD),('data',ctypes.POINTER(ctypes.c_ubyte))]
 buffer=ctypes.create_string_buffer(data);src=Blob(len(data),ctypes.cast(buffer,ctypes.POINTER(ctypes.c_ubyte)));out=Blob();crypto=ctypes.windll.crypt32
 if decrypt:ok=crypto.CryptUnprotectData(ctypes.byref(src),None,None,None,None,1,ctypes.byref(out))
 else:ok=crypto.CryptProtectData(ctypes.byref(src),ctypes.c_wchar_p('Polymer Mechanism Agent'),None,None,None,1,ctypes.byref(out))
 if not ok:raise ctypes.WinError()
 try:return ctypes.string_at(out.data,out.size)
 finally:
  free=ctypes.windll.kernel32.LocalFree;free.argtypes=[ctypes.c_void_p];free(ctypes.cast(out.data,ctypes.c_void_p))
def _saved():
 p=settings_path();saved=json.loads(p.read_text(encoding='utf-8')) if p.exists() else {}
 if 'extra_body' not in saved and 'thinking' in saved:
  # Files written before extra_body: the old switch sent this body and sent the effort only when on.
  saved['extra_body']=json.dumps({'thinking':{'type':'enabled' if saved['thinking'] else 'disabled'}})
  if not saved['thinking']:saved['reasoning_effort']=''
 saved.pop('thinking',None);return {**DEFAULTS,**saved}

def public_settings():
 saved=_saved()
 return {k:saved[k] for k in DEFAULTS}

def profiles():
 """The inactive connection stays local and never enters an inference request."""
 from .chatgpt_auth import RESOURCE
 saved=_saved()
 choices={'api':dict(DEFAULTS),'chatgpt':dict(DEFAULTS,api_format='chatgpt',base_url=RESOURCE,
          extra_body='',model='gpt-6.3-astra')}
 for item in (saved.get('inactive'),saved):
  if item:
   mode='chatgpt' if item['api_format']=='chatgpt' else 'api'
   choices[mode]={k:item[k] for k in DEFAULTS}
 return choices

def _key_url(saved):
 if 'key_url' in saved:return saved['key_url']
 api=saved.get('inactive') if saved['api_format']=='chatgpt' else saved
 if api and settings_path().exists():return api['base_url'].strip().rstrip('/')

def key_source(url):
 # Never reuse a key at a different base URL, including after changing providers.
 url=url.strip().rstrip('/')
 if _key_url(_saved())==url and settings_path().with_name('api_key.dpapi').exists():return 'saved'
 if url in (DEFAULTS['base_url'],DEFAULTS['base_url']+'/v1') and os.environ.get('DEEPSEEK_API_KEY'):return 'environment'
 return None
def extra_body(c):
 """The user's extra request parameters, typed as the vendor documents them."""
 if 'extra_body' not in c and 'thinking' in c:return {'thinking':{'type':'enabled' if c['thinking'] else 'disabled'}}
 text=c.get('extra_body') or ''
 if isinstance(text,dict):return dict(text)
 if not text.strip():return {}
 body=json.loads(text)
 if not isinstance(body,dict):raise ValueError('Extra request parameters must be a JSON object')
 return body
def reasoning_effort(c):
 """The reasoning_effort value as typed; blank sends no reasoning_effort."""
 if 'extra_body' not in c and 'thinking' in c and not c['thinking']:return None
 return str(c.get('reasoning_effort') or '').strip() or None
def thinking(c):
 """Whether the request asks for reasoning, for the activity display only."""
 if reasoning_effort(c) not in (None,'none'):return True
 def on(v):
  if isinstance(v,dict):return any(on(x) for x in v.values())
  return v is True or v=='enabled'
 try:return on(extra_body(c))
 except ValueError:return False
def validate(c):
 u=urlparse(c['base_url'])
 if u.scheme not in ('http','https') or not u.hostname or u.username or u.password or u.query or u.fragment:raise ValueError('Base URL must be an http or https URL without credentials, query or fragment')
 if u.path.rstrip('/').endswith(('/chat/completions','/responses')):raise ValueError('Base URL must stop before /chat/completions or /responses')
 if c['api_format'] not in ('chat','responses','chatgpt'):raise ValueError('Choose chat, responses or chatgpt')
 if not isinstance(c.get('reasoning_effort',''),str):raise ValueError('Reasoning effort must be text')
 try:body=extra_body(c)
 except json.JSONDecodeError:raise ValueError('Extra request parameters must be valid JSON') from None
 if any(k in body for k in RESERVED):raise ValueError('Extra request parameters may not set '+', '.join(RESERVED))
 if not c['model'].strip():raise ValueError('Model required')

def save(c,key):
 validate(c);p=settings_path();p.parent.mkdir(parents=True,exist_ok=True)
 plan=c['api_format']=='chatgpt'
 try:
  inactive=profiles()['api' if plan else 'chatgpt']
  key_url=_key_url(_saved())
 except (ValueError,KeyError,TypeError,OSError):inactive=key_url=None
 if plan:
  from .chatgpt_auth import RESOURCE
  c={**c,'base_url':RESOURCE,'extra_body':''}
 elif key:
  key_url=c['base_url'].strip().rstrip('/')
  p.with_name('api_key.dpapi').write_bytes(protect(key.encode('utf-8')))
 elif not key_source(c['base_url']):raise ValueError('Please enter API key')
 c={**c,'base_url':c['base_url'].strip(),'model':c['model'].strip(),'reasoning_effort':(c.get('reasoning_effort') or '').strip()}
 data={k:c.get(k,DEFAULTS[k]) for k in DEFAULTS}
 data['key_url']=key_url
 if inactive:data['inactive']=inactive
 p.write_text(json.dumps(data,indent=2),encoding='utf-8');return p

def api_settings(project=None):
 c=public_settings()
 # A saved connection is the explicit UI choice, overriding older project model defaults.
 if not settings_path().exists() and project and project.get('model'):c['model']=project['model']
 validate(c)
 if c['api_format']=='chatgpt':
  # Sign in with ChatGPT: the user's plan, through the public Responses endpoint only.
  from .chatgpt_auth import RESOURCE,access_token
  return {**c,'base_url':RESOURCE},access_token()
 return c,api_key(c['base_url'])

def api_key(url):
 source=key_source(url)
 key=os.environ.get('DEEPSEEK_API_KEY') if source=='environment' else None
 if source=='saved':key=protect(settings_path().with_name('api_key.dpapi').read_bytes(),decrypt=True).decode('utf-8')
 if not key:raise RuntimeError('Missing DeepSeek API key. Open the connection setup window or set DEEPSEEK_API_KEY.')
 return key

