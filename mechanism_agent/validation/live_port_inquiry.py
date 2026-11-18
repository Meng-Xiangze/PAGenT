"""Ask the configured model about a saved synthetic copolymer drawing."""
import argparse
import hashlib
import json
import sys
import time
from pathlib import Path

ROOT=Path(__file__).resolve().parents[2]
sys.path[:0]=[str(ROOT/'mechanism_agent'),str(ROOT/'mechanism')]
from polymer_mechanism_agent.session import ask
from polymer_mechanism_agent.store import read,write,digest


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output',required=True,type=Path)
    args=parser.parse_args()
    output=args.output.resolve();output.mkdir(parents=True,exist_ok=False)
    drawing=read(ROOT/'mechanism_agent/reports/user-release-20261118/port-inspection-drawing.json')
    state={'schema':'mechanism-generation-session-v1','api_calls':0,'journal':{},'messages':[],
           'question':None,'status':'ready','limits':{'max_api_calls':6},'language':'zh',
           'drawing_working_document':drawing,'drawing_assistance_document':drawing}
    write(output/'session.json',state)
    files=[ROOT/'mechanism_agent/polymer_mechanism_agent'/name for name in ('session.py','drawing.py','drawing_tools.py','prompts.py','provider.py','store.py')]+[Path(__file__).resolve()]
    source={str(path.relative_to(ROOT)):hashlib.sha256(path.read_bytes()).hexdigest() for path in files}
    started=time.monotonic()
    result=ask('刚才画的结构里，两个星号分别表示什么？只解释，不改图。',output,max_api_calls=6,language='zh')
    saved=read(output/'session.json')
    calls=[entry for entry in saved.get('journal',{}).values() if entry.get('tool')=='inspect_structure']
    successful=[entry for entry in calls if not (entry.get('result') or {}).get('error')]
    facts=(successful[-1].get('result') or {}).get('facts',{}) if successful else {}
    ports={item['id']:item['anchor'] for item in facts.get('ports',[])}
    checks={'returned_reply':result.get('status')=='reported' and bool(result.get('report')),
            'tool_succeeded':bool(successful),
            'correct_port_anchors':ports=={'a1':'a17','a2':'a10'},
            'paired':facts.get('connections')==[{'a':'a1','b':'a2','offset':[1,0,0]}],
            'drawing_unchanged':saved.get('drawing_assistance_document')==drawing and saved.get('drawing_working_document')==drawing,
            'no_search':not saved.get('result_path') and not any(e.get('tool') in ('build_search_task','search_paths') for e in saved.get('journal',{}).values()),
            'source_unchanged':all(hashlib.sha256((ROOT/path).read_bytes()).hexdigest()==sha for path,sha in source.items()),
            'within_six_requests':saved.get('api_calls',0)<=6}
    receipt={'schema':'pagent-port-inquiry-v1','prompt':'刚才画的结构里，两个星号分别表示什么？只解释，不改图。',
             'drawing_sha256':digest(drawing),'api_calls':saved.get('api_calls',0),'status':result.get('status'),
             'tools':[{'name':e.get('tool'),'arguments':e.get('arguments'),
                       'error':bool((e.get('result') or {}).get('error'))} for e in saved.get('journal',{}).values()],
             'reply':result.get('report',''),'port_anchors':ports,'source_sha256':source,
             'checks':checks,'passed':all(checks.values()),'seconds':round(time.monotonic()-started,3)}
    write(output/'public-receipt.json',receipt)
    print(json.dumps(receipt,ensure_ascii=True))
    return 0 if receipt['passed'] else 1


if __name__=='__main__':raise SystemExit(main())
