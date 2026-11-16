"""Windows convenience entry; never opens a console window."""
import subprocess,sys,webbrowser,urllib.request,time,os
from pathlib import Path
root=Path(__file__).resolve().parents[1]
workspace=root.parent if root.name=='outputs' else root
url='http://127.0.0.1:8765'
try:urllib.request.urlopen(url,timeout=2)
except Exception:
 logs=workspace/'work';logs.mkdir(exist_ok=True)
 with (logs/'workbench-launch.log').open('ab') as stream:
  subprocess.Popen([sys.executable,'-m','polymer_pathway_ui.server'],cwd=workspace,stdout=stream,stderr=stream,creationflags=subprocess.CREATE_NO_WINDOW if os.name=='nt' else 0)
 for _ in range(30):
  try:urllib.request.urlopen(url,timeout=1);break
  except Exception:time.sleep(.2)
webbrowser.open(url)
