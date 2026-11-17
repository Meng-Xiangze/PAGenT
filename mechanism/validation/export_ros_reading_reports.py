"""Reuse the workbench's polymer/LaTeX report renderer on saved layouts."""
import sys,os,json,gzip,re,shutil
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT.parent/'workbench'));sys.path.insert(0,str(ROOT))
from polymer_pathway_ui.exporter import report
OUT=ROOT/os.environ.get('MECHANISM_ROS_RELEASE_OUT','reports/ros_academic');folder=OUT/'publication'
fonts=ROOT.parent/'workbench/polymer_pathway_ui/static/fonts'
if (fonts/'NotoSansSC-subset.woff2').exists():
    shutil.copy2(fonts/'NotoSansSC-subset.woff2',folder/'NotoSansSC-subset.woff2')
    shutil.copy2(fonts/'LICENSE.txt',folder/'FONT-LICENSE.txt')
index=['# PAGenT: polymer mechanism reading reports','',
       'Bilingual polymer equations, actual structures and printable SVG figures.','']
for entry in json.loads((OUT/'exports.json').read_text(encoding='utf-8')):
    if not entry.get('path_count'):
        continue
    name=entry['id'];path=folder/(name+'.layout.json')
    if path.exists():
        v=json.loads(path.read_text(encoding='utf-8'))
    else:
        with gzip.open(str(path)+'.gz','rt',encoding='utf-8') as f:v=json.load(f)
    links=[]
    shown={**v,'job':{**v['job'],'reactants':[
        {'smiles':r,'count':1} if isinstance(r,str) else r for r in v['job'].get('reactants',[])]}}
    for lang in ('zh','en'):
        md,document=report(shown,entry['verification'],lang,{})
        outcome={'passed':'通过','failed':'未通过','not_hit':'未命中'}.get(entry['status'],entry['status']) if lang=='zh' else entry['status']
        label=('案例验收：' if lang=='zh' else 'Frozen case assessment: ')+outcome
        md='# '+name+'\n\n'+label+'\n\n'+md
        document=document.replace('<h1>PAGenT','<p>'+label+'</p><h1>PAGenT',1)
        document=re.sub(r'@font-face\{[^}]*\}','',document)
        document=document.replace('<style>','<style>@font-face{font-family:Research;src:url(NotoSansSC-subset.woff2) format("woff2");}',1)
        (folder/(name+'.report.'+lang+'.md')).write_text(md,encoding='utf-8')
        (folder/(name+'.report.'+lang+'.html')).write_text(document,encoding='utf-8')
        links.append(f'[{lang}](publication/{name}.report.{lang}.md)')
    index.append('- '+name+' · '+' · '.join(links))
(OUT/'READING_REPORTS.md').write_text('\n'.join(index)+'\n',encoding='utf-8')
print('Generated',len(index)-4,'bilingual reading reports')
