import argparse,json
from .session import ask
def main():
 p=argparse.ArgumentParser();p.add_argument('command',choices=['ask','resume','setup']);p.add_argument('text',nargs='?',default='');p.add_argument('--session',default='work/mechanism_session');p.add_argument('--language',choices=['zh','en'],default=None,help='Reply language. zh or en. Omit to keep the session choice.');a=p.parse_args()
 if a.command=='setup':
  from .setup_ui import main as setup
  setup();return
 print(json.dumps(ask(a.text if a.command=='ask' else '',a.session,language=a.language),ensure_ascii=False,indent=2))
if __name__=='__main__':main()
