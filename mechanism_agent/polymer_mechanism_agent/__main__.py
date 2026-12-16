import argparse,json,signal,sys
from .session import ask
from .provider import DEFAULT_MAX_CALLS
def main():
 p=argparse.ArgumentParser();p.add_argument('command',choices=['ask','resume','setup']);p.add_argument('text',nargs='?',default='');p.add_argument('--session',default='work/mechanism_session');p.add_argument('--language',choices=['zh','en'],default=None,help='Reply language. zh or en. Omit to keep the session choice.');p.add_argument('--max-calls',type=int,default=DEFAULT_MAX_CALLS,help='Model calls per turn');a=p.parse_args()
 if a.command=='setup':
  from .setup_ui import main as setup
  setup();return
 flag={'stop':False}
 def handler(signum,frame):
  if flag['stop']:raise KeyboardInterrupt
  flag['stop']=True
  print('Stopping; the checked steps remain saved.',file=sys.stderr)
 signal.signal(signal.SIGINT,handler)
 result=ask(a.text if a.command=='ask' else '',a.session,language=a.language,stop_requested=lambda:flag['stop'],max_calls=a.max_calls)
 print(json.dumps(result,ensure_ascii=False,indent=2))
if __name__=='__main__':main()
