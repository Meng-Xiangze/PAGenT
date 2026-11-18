import json,os,sys,time,hashlib,uuid
from pathlib import Path

ROOT=Path(__file__).resolve().parents[2]
KERNEL=Path(os.environ.get('POLYMER_KERNEL',ROOT/('mechanism' if (ROOT/'mechanism').exists() else 'mechanism_kernel')))
AGENT=ROOT/'mechanism_agent'
sys.path[:0]=[str(KERNEL),str(AGENT)]
DATA=Path(os.environ.get('POLYMER_UI_DATA',ROOT/'work'/'polymer_ui')).resolve()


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

def read(p,default=None):
 p=Path(p)
 return json.loads(p.read_text(encoding='utf-8-sig')) if p.exists() else default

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

def load_result(path):
 if str(path).endswith('.gz'):
  import gzip
  with gzip.open(path,'rt',encoding='utf-8') as f:return json.load(f)
 return read(path)
