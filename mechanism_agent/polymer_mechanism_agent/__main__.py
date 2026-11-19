import argparse,json,signal,sys
from .provider import progress_sink
from .session import ask
def main():
 p=argparse.ArgumentParser();p.add_argument('command',choices=['ask','resume','setup']);p.add_argument('text',nargs='?',default='');p.add_argument('--session',default='work/mechanism_session');p.add_argument('--language',choices=['zh','en'],default=None,help='Reply language. zh or en. Omit to keep the session choice.');p.add_argument('--strategy',choices=['adaptive','goal_directed'],default=None,help='Search strategy for a new task. Omit to keep the session choice.');a=p.parse_args()
 if a.command=='setup':
  from .setup_ui import main as setup
  setup();return
 flag={'stop':False}
 def handler(signum,frame):
  if flag['stop']:raise KeyboardInterrupt
  flag['stop']=True
  print('Stopping; returning paths found so far.',file=sys.stderr)
 signal.signal(signal.SIGINT,handler)
 def on_event(event):
  if event.get('kind')!='search_progress':return
  elapsed=event.get('elapsed_seconds')
  text=f"search  expanded={event.get('expanded')}  paths={event.get('candidate_paths')}  depth={event.get('depth')}"
  if isinstance(elapsed,(int,float)):text+=f"  {elapsed:.1f}s"
  print(text,file=sys.stderr)
 token=progress_sink.set(on_event)
 try:result=ask(a.text if a.command=='ask' else '',a.session,language=a.language,stop_requested=lambda:flag['stop'],search_strategy=a.strategy)
 finally:progress_sink.reset(token)
 print(json.dumps(result,ensure_ascii=False,indent=2))
if __name__=='__main__':main()
