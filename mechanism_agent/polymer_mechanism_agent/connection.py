"""Private local connection settings; API secrets never enter project records."""
import ctypes,json,os
from pathlib import Path
from urllib.parse import urlparse
DEFAULTS={'base_url':'https://api.deepseek.com','api_format':'chat','model':'deepseek-flash','reasoning_effort':'high','thinking':True}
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
def public_settings():
 p=settings_path();return {**DEFAULTS,**(json.loads(p.read_text(encoding='utf-8')) if p.exists() else {})}
def validate(c):
 u=urlparse(c['base_url'])
 if u.scheme!='https' or u.hostname!='api.deepseek.com' or u.username or u.password or u.query or u.fragment:raise ValueError('This prototype uses https://api.deepseek.com only; do not enter the full chat/completions or responses endpoint')
 if u.path.rstrip('/') not in ('','/v1'):raise ValueError('Base URL must be https://api.deepseek.com or https://api.deepseek.com/v1')
 if c['api_format'] not in ('chat','responses'):raise ValueError('Choose chat or responses')
 if c['reasoning_effort'] not in ('low','high','max'):raise ValueError('Choose low, high or max')
 if not c['model'].strip():raise ValueError('Model required')

def save(c,key):
 validate(c);p=settings_path();p.parent.mkdir(parents=True,exist_ok=True)
 if key:p.with_name('api_key.dpapi').write_bytes(protect(key.encode('utf-8')))
 elif not p.with_name('api_key.dpapi').exists() and not os.environ.get('DEEPSEEK_API_KEY'):raise ValueError('Please enter API key')
 p.write_text(json.dumps({k:c[k] for k in DEFAULTS},indent=2),encoding='utf-8');return p

def api_settings(project=None):
 c=public_settings()
 # A saved connection is the explicit UI choice, overriding older project model defaults.
 if not settings_path().exists() and project and project.get('model'):c['model']=project['model']
 validate(c);key=os.environ.get('DEEPSEEK_API_KEY')
 if not key:
  secret=settings_path().with_name('api_key.dpapi')
  if secret.exists():key=protect(secret.read_bytes(),decrypt=True).decode('utf-8')
 if not key:raise RuntimeError('Missing DeepSeek API key. Open the connection setup window or set DEEPSEEK_API_KEY.')
 return c,key

