"""Local/SSH Slurm transports. No credentials or arbitrary model-generated shell."""
import io,os,shlex,subprocess,sys,tarfile,time
import psutil
from pathlib import Path
from .store import read,write
LIVE={'RUNNING','PENDING','CONFIGURING','COMPLETING','SUBMITTING','UNKNOWN'}
def flags():return {'creationflags':subprocess.CREATE_NO_WINDOW} if os.name=='nt' else {'start_new_session':True}
_CONNECTION=None
def ssh_binary(c,command,payload=None):
 global _CONNECTION
 import paramiko,getpass
 from types import SimpleNamespace
 if _CONNECTION is None:
  cfg=c['bkyun'];client=paramiko.SSHClient();client.load_system_host_keys()
  # Normal known_hosts validation; no silent host-key acceptance.
  password=os.environ.get('BKYUN_PASSWORD')
  if password is None and sys.stdin.isatty():password=getpass.getpass('bkyun SSH password (Enter to use SSH key): ') or None
  user,host=cfg['host'].split('@',1)
  client.connect(host,port=22,username=user,password=password,look_for_keys=True,allow_agent=True,timeout=30)
  _CONNECTION=client
 stdin,stdout,stderr=_CONNECTION.exec_command(command,timeout=90)
 if payload is not None:stdin.write(payload);stdin.flush()
 stdin.channel.shutdown_write();out=stdout.read();err=stderr.read()
 return SimpleNamespace(returncode=stdout.channel.recv_exit_status(),stdout=out,stderr=err)
def ssh(c,command):
 r=ssh_binary(c,command);r.stdout=r.stdout.decode('utf-8',errors='replace');r.stderr=r.stderr.decode('utf-8',errors='replace');return r

def remote_path(c,task_id):return c['bkyun']['directory'].rstrip('/')+'/'+task_id

def submit(root,p,task_id):
 root=Path(root);t=p['tasks'][task_id];c=p['config'];d=root/'tasks'/task_id;d.mkdir(parents=True,exist_ok=True);write(d/'task.json',t)
 if c['backend']=='notebook':
  if os.name=='nt':raise RuntimeError('Notebook PySCF backend must run inside this laptop WSL/Linux environment; native Windows compute is not supported')
  package=Path(__file__).resolve().parents[1];env=os.environ.copy();env['PYTHONPATH']=str(package)+os.pathsep+env.get('PYTHONPATH','');env.update(OMP_NUM_THREADS=str(t['resources']['cpus']),OPENBLAS_NUM_THREADS='1')
  with (d/'stdout.log').open('ab') as out,(d/'stderr.log').open('ab') as err:
   proc=subprocess.Popen([sys.executable,'-m','polymer_dft_agent.worker',str(d),'--supervise'],env=env,stdout=out,stderr=err,**flags())
  t.update(state='RUNNING',pid=proc.pid,process_created=psutil.Process(proc.pid).create_time(),started=time.time());return
 s=c['bkyun'];remote=remote_path(c,task_id);payload=io.BytesIO()
 with tarfile.open(fileobj=payload,mode='w:gz') as tar:
  tar.add(Path(__file__).resolve().parent,arcname='polymer_dft_agent',filter=lambda info:None if '__pycache__' in info.name else info);tar.add(d/'task.json',arcname='task.json')
 upload=ssh_binary(c,'mkdir -p '+shlex.quote(remote)+' && tar xz -C '+shlex.quote(remote),payload.getvalue())
 if upload.returncode:raise RuntimeError(upload.stderr.decode(errors='replace'))
 script='#!/bin/bash\nset -euo pipefail\ncd '+shlex.quote(remote)+'\nexport PYTHONPATH="$PWD"\nexport OMP_NUM_THREADS='+str(t['resources']['cpus'])+'\nexport OPENBLAS_NUM_THREADS=1\nexec '+shlex.quote(s['python'])+' -m polymer_dft_agent.worker "$PWD"\n'
 write(d/'submission.json',{'remote':remote,'job_name':task_id})
 cmd='sbatch --parsable --no-requeue --job-name='+task_id+' --partition='+shlex.quote(s['partition'])+' --cpus-per-task='+str(t['resources']['cpus'])+' --time='+str(max(1,(t['resources']['time_limit_seconds']+59)//60))+' --output='+shlex.quote(remote+'/slurm.out')+' --error='+shlex.quote(remote+'/slurm.err')
 if s.get('request_memory',True):cmd+=' --mem='+str(t['resources'].get('allocation_memory_mb',t['resources']['memory_mb']*2))+'M'
 # Persist SUBMITTING before this call; uncertain submission is reconciled by unique job name.
 r=ssh(c,"printf %s "+shlex.quote(script)+' | '+cmd)
 if r.returncode:raise RuntimeError('Submission uncertain; reconcile by job name before retry: '+r.stderr)
 jid=r.stdout.strip().split(';')[0]
 if not jid.isdigit():raise RuntimeError('Submission response ambiguous; reconcile by job name')
 t.update(job_id=jid,state='PENDING',started=time.time())

def refresh(root,p,t):
 c=p['config'];d=Path(root)/'tasks'/t['id']
 if c['backend']=='bkyun':
  s=c['bkyun'];rp=remote_path(c,t['id'])
  if not t.get('job_id'):
   r=ssh(c,'sacct -nP --name='+shlex.quote(t['id'])+' --starttime=1970-01-01 -o JobIDRaw,State,ElapsedRaw,MaxRSS');rows=[x.split('|') for x in r.stdout.splitlines() if x.split('|')[0].isdigit()]
   if len(rows)!=1:t['state']='UNKNOWN';return
   t['job_id']=rows[0][0]
  r=ssh(c,'sacct -nP -j '+t['job_id']+' -o JobIDRaw,State,ElapsedRaw,MaxRSS')
  if r.returncode:t['state']='UNKNOWN';return
  rows=[x.split('|') for x in r.stdout.splitlines() if x.startswith(t['job_id']+'|')]
  if not rows:t['state']='UNKNOWN';return
  t['scheduler_accounting_raw']=r.stdout
  row=rows[0];t['scheduler_state']=row[1];t['elapsed_seconds']=int(row[2]);t['state']=row[1].split()[0]
  if t['state'] in LIVE:return
  files=ssh(c,'find '+shlex.quote(rp)+' -maxdepth 1 -type f -printf "%f\\n"')
  names=[x for x in files.stdout.splitlines() if x in ('result.json','failure.json','progress.json','worker_state.json','wavefunction_history.jsonl','gradient_timing.jsonl','slurm.out','slurm.err','checked_density.chk')]
  if names:
   fetch=ssh_binary(c,'tar cz -C '+shlex.quote(rp)+' '+' '.join(shlex.quote(n) for n in names))
   if fetch.returncode:t['state']='UNKNOWN';return
   with tarfile.open(fileobj=io.BytesIO(fetch.stdout),mode='r:gz') as tar:
    for member in tar.getmembers():
     if member.name not in names or not member.isfile():raise ValueError('Unexpected remote archive member')
     (d/member.name).write_bytes(tar.extractfile(member).read())
 else:
  if (d/'worker_state.json').exists():t['state']=read(d/'worker_state.json')['state']
  if t['state'] in LIVE:
   try:
    proc=psutil.Process(t['pid'])
    if abs(proc.create_time()-t['process_created'])>0.01 or not proc.is_running():raise OSError('Original process no longer running')
   except (OSError,KeyError,psutil.Error):t['state']='UNKNOWN';return
   if time.time()-t.get('started',time.time())>t['resources']['time_limit_seconds']:cancel(p,t);t['state']='TIMEOUT'
 if (d/'result.json').exists():
  result=read(d/'result.json')
  if result['model_digest']!=t['model_digest']:raise ValueError('Result/model digest mismatch')
  t['result']=result;t['state']='COMPLETED'
 if (d/'failure.json').exists() and t['state'] not in LIVE:t['failure']=read(d/'failure.json')

def cancel(p,t):
 if p['config']['backend']=='bkyun':
  if not t.get('job_id'):raise ValueError('Unknown job ID: reconcile first')
  r=ssh(p['config'],'scancel '+t['job_id'])
  if r.returncode:raise RuntimeError(r.stderr)
 else:
  if os.name=='nt':subprocess.run(['taskkill','/PID',str(t['pid']),'/T','/F'],capture_output=True,**flags())
  else:
   import signal;os.killpg(t['pid'],signal.SIGTERM)
 t['state']='CANCELLED'
