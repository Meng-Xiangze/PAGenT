import os,sys
from pathlib import Path
base=Path(__file__).resolve().parents[1]
workspace=base.parent if base.name=='outputs' else base
os.environ['POLYMER_MECHANISM_CONNECTION']=str(workspace/'work/mechanism_agent_private/connection.json')
from polymer_mechanism_agent.setup_ui import main
main()
