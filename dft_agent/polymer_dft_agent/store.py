"""Persistent data and fixed project policy. No chemistry imports at import time."""
import contextlib,hashlib,json,os,time
from pathlib import Path
PROTOCOL={'xc':'PBE0','dispersion':'d3bj','atm':False,'optimization_basis':'def2-SVPD','singlepoint_basis':'def2-TZVPD','grid_level':4,'scf_tol':1e-9,'zpe_scale':0.9848,'zpe_source':'10.1021/jp508422u Table 5; transfer to D3(BJ) is approximate','stability':'initial/final/anomaly; paired TS every geometry','symmetry':False}
def digest(x):return hashlib.sha256(json.dumps(x,sort_keys=True,separators=(',',':'),allow_nan=False).encode()).hexdigest()
def read(p):return json.loads(Path(p).read_text(encoding='utf-8-sig'))
def write(p,x):
 p=Path(p);p.parent.mkdir(parents=True,exist_ok=True);tmp=p.with_suffix(p.suffix+'.tmp');tmp.write_text(json.dumps(x,ensure_ascii=False,indent=2,allow_nan=False),encoding='utf-8');os.replace(tmp,p)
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
def config(path):
 c=read(path);c.setdefault('path_count',2);c.setdefault('model','deepseek-v4-pro');c.setdefault('backend','notebook');c.setdefault('poll_seconds',60);c.setdefault('resources',{})
 r=c['resources'];r.setdefault('cpus',4);r.setdefault('memory_mb',8000);r.setdefault('time_limit_seconds',3600);r.setdefault('concurrency',1 if c['backend']=='notebook' else 2)
 if c['backend'] not in ('notebook','bkyun'):raise ValueError('backend must be notebook or bkyun')
 if not isinstance(c['path_count'],int) or c['path_count']<1:raise ValueError('path_count must be positive')
 if any(type(r[k]) is not int or r[k]<1 for k in r):raise ValueError('resource values must be positive integers')
 if c['backend']=='bkyun':
  for key in ('host','directory','python','partition'):
   if not c.get('bkyun',{}).get(key):raise ValueError('missing slurm.'+key)
 return c
