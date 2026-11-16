import argparse,json
from . import prepare,run,resume,status,export

def main():
 p=argparse.ArgumentParser(description='Unvalidated polymer pathway DFT agent framework');s=p.add_subparsers(dest='command',required=True)
 a=s.add_parser('prepare');a.add_argument('config');a.add_argument('directory')
 for name in ('run','resume','status','export'):
  a=s.add_parser(name);a.add_argument('directory')
  if name in ('run','resume'):a.add_argument('--once',action='store_true');a.add_argument('--background',action='store_true')
 args=p.parse_args()
 if args.command=='prepare':result=prepare(args.config,args.directory)
 elif args.command in ('run','resume'):
  if args.background:
   import subprocess,sys,os
   from pathlib import Path
   if not os.environ.get('DEEPSEEK_API_KEY'):raise RuntimeError('Missing DEEPSEEK_API_KEY')
   root=Path(args.directory).resolve();env=os.environ.copy();env['PYTHONPATH']=str(Path(__file__).resolve().parents[1])+os.pathsep+env.get('PYTHONPATH','')
   with (root/'agent.stdout.log').open('ab') as out,(root/'agent.stderr.log').open('ab') as err:
    flags={'creationflags':subprocess.CREATE_NO_WINDOW} if os.name=='nt' else {'start_new_session':True}
    child=subprocess.Popen([sys.executable,'-m','polymer_dft_agent',args.command,str(root)],env=env,stdout=out,stderr=err,**flags)
   result={'background_pid':child.pid}
  else:result=globals()[args.command](args.directory,once=args.once)
 else:result=globals()[args.command](args.directory)
 print(json.dumps(result,ensure_ascii=False,indent=2))
if __name__=='__main__':main()
