import os,sys
from pathlib import Path
os.environ['POLYMER_MECHANISM_CONNECTION']=str(Path(__file__).resolve().parents[2]/'work/mechanism_agent_private/connection.json')
from polymer_mechanism_agent.setup_ui import main
main()
