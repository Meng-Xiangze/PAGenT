"""Persistent data and fixed project policy. No chemistry imports at import time."""
import contextlib,hashlib,json,os,time,uuid
from pathlib import Path

def digest(x):return hashlib.sha256(json.dumps(x,sort_keys=True,separators=(',',':'),allow_nan=False).encode()).hexdigest()
def read(p):
 raw=Path(p).read_bytes()
 if raw[:2]==b'\x1f\x8b':
  import gzip
  raw=gzip.decompress(raw)
 return json.loads(raw.decode('utf-8-sig'))
def write(p,x):
 p=Path(p);p.parent.mkdir(parents=True,exist_ok=True);tmp=p.with_name(p.name+'.'+uuid.uuid4().hex+'.tmp');tmp.write_text(json.dumps(x,ensure_ascii=False,indent=2,allow_nan=False),encoding='utf-8')
 for attempt in range(30):
  try:os.replace(tmp,p);break
  except PermissionError:
   if attempt==29:raise
   time.sleep(.02)
def record(root,kind,data):
 with (Path(root)/'decisions.jsonl').open('a',encoding='utf-8') as f:f.write(json.dumps({'time':time.time(),'kind':kind,**data},ensure_ascii=False,allow_nan=False)+'\n')
@contextlib.contextmanager
def lock(root):
 p=Path(root)/'.agent.lock';f=p.open('a+b');f.seek(0);f.write(b'0');f.flush();f.seek(0)
 try:
  if os.name=='nt':
   import msvcrt;msvcrt.locking(f.fileno(),msvcrt.LK_NBLCK,1)
  else:
   import fcntl;fcntl.flock(f,fcntl.LOCK_EX|fcntl.LOCK_NB)
  yield
 finally:f.close()
