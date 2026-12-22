import json,os,sys,time,hashlib,uuid
from pathlib import Path

ROOT=Path(__file__).resolve().parents[2]
KERNEL=Path(os.environ.get('POLYMER_KERNEL',ROOT/'mechanism'))
AGENT=ROOT/'mechanism_agent'
sys.path[:0]=[str(ROOT),str(KERNEL),str(AGENT)]
from data_home import default_data_dir
DATA=Path(os.environ['POLYMER_UI_DATA']).resolve() if os.environ.get('POLYMER_UI_DATA') else default_data_dir(ROOT)


def configure_data(path):
 """Set one data directory before loading services that import it."""
 global DATA
 DATA=Path(path).resolve()
 os.environ['POLYMER_UI_DATA']=str(DATA)
 # A caller can invoke server.main() after importing the rule module.
 rules=sys.modules.get('polymer_pathway_ui.rules')
 if rules is not None:rules.DATA=DATA
 return DATA


def connection_path(data,root=ROOT):
 """Use settings next to an existing workspace, then the repository default."""
 adjacent=Path(data).parent/'mechanism_agent_private'/'connection.json'
 default=Path(root)/'work'/'mechanism_agent_private'/'connection.json'
 return adjacent if adjacent.exists() else default

class WorkspaceBusy(PermissionError):
 pass


def read(p,default=None):
 p=Path(p)
 # Windows can briefly deny a read while a worker replaces a task snapshot.
 for delay in (.015,.035,.075,.15,.2,None):
  try:return json.loads(p.read_text(encoding='utf-8-sig'))
  except FileNotFoundError:return default
  except PermissionError as exc:
   if delay is None:raise WorkspaceBusy(p) from exc
   time.sleep(delay)

def conversation_meta(p):
 meta=read(p/'task.json')
 manual=read(p/'archive.json',{})
 proposed=read(p/'conversation_title.json',{})
 meta.update(manual)
 if proposed.get('title') and (
     not manual.get('title') or
     (proposed.get('source')=='request' and proposed.get('turn_started',0)>manual.get('title_updated_at',0))):
  meta['title']=proposed['title']
 return meta

def write(p,value):
 p=Path(p);p.parent.mkdir(parents=True,exist_ok=True);tmp=p.with_name(p.name+'.'+uuid.uuid4().hex+'.tmp')
 tmp.write_text(json.dumps(value,ensure_ascii=False,allow_nan=False,indent=2),encoding='utf-8')
 for attempt in range(30):
  try:os.replace(tmp,p);break
  except PermissionError:
   if attempt==29:raise
   time.sleep(.02)

def append(p,value):
 p=Path(p);p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('a',encoding='utf-8') as f:f.write(json.dumps(value,ensure_ascii=False,allow_nan=False)+'\n')

def rows(p):
 out=[]
 if Path(p).exists():
  for line in Path(p).read_text(encoding='utf-8').splitlines():
   try:out.append(json.loads(line))
   except json.JSONDecodeError:pass
 return out

def digest(value):return hashlib.sha256(json.dumps(value,sort_keys=True,separators=(',',':'),ensure_ascii=True,allow_nan=False).encode()).hexdigest()

def stored_result_path(directory):
 """Prefer the compact gzip result, and still open an older plain result.json."""
 directory=Path(directory)
 gzipped=directory/'result.json.gz'
 plain=directory/'result.json'
 if gzipped.exists():return gzipped
 if plain.exists():return plain
 return gzipped

def save_search_result(result,directory):
 """Write a compact gzip result and drop a previous uncompressed copy."""
 import gzip
 from pagent_engine.mechanism_io import slim_stored_result
 directory=Path(directory);directory.mkdir(parents=True,exist_ok=True)
 target=directory/'result.json.gz'
 payload=json.dumps(slim_stored_result(result),ensure_ascii=False,allow_nan=False).encode()
 tmp=target.with_name(target.name+'.'+uuid.uuid4().hex+'.tmp')
 with open(tmp,'wb') as raw, gzip.GzipFile(fileobj=raw,mode='wb',mtime=0) as stream:stream.write(payload)
 os.replace(tmp,target)
 plain=directory/'result.json'
 if plain.exists():plain.unlink()
 return target

def load_result(path):
 path=Path(path)
 if not path.exists() and path.name=='result.json' and path.with_name('result.json.gz').exists():
  path=path.with_name('result.json.gz')
 if str(path).endswith('.gz') or (path.exists() and path.read_bytes()[:2]==b'\x1f\x8b'):
  import gzip
  with gzip.open(path,'rt',encoding='utf-8') as f:return json.load(f)
 return read(path)

def note_legacy_data_once():
 """Say once when an older repository data folder is still in use."""
 legacy=(ROOT/'work'/'polymer_ui').resolve()
 if DATA!=legacy:return
 flag=legacy/'.using_legacy_data'
 if flag.exists():return
 legacy.mkdir(parents=True,exist_ok=True)
 flag.write_text('This install keeps work/polymer_ui so existing tasks remain available.\n',encoding='utf-8')
 print('PAGenT is keeping the existing data directory at '+str(legacy)+'. New installs use the per-user PAGenT folder.',file=sys.stderr,flush=True)
