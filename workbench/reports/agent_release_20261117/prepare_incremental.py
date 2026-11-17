"""Plan or apply an additive, reviewable PAGenT repository synchronization.

The default is a read-only plan plus a manifest in this report directory.
Use --apply only after reviewing the plan. No history is deleted. Optional
pruning affects only clean, tracked, unreferenced generated static assets.
"""
import argparse, gzip, hashlib, json, os, re, shutil, subprocess, sys
from datetime import datetime, timezone
from pathlib import Path, PurePosixPath

HERE=Path(__file__).resolve().parent
DEFAULT_OUTPUTS=HERE.parents[2]
parser=argparse.ArgumentParser()
parser.add_argument('--outputs',type=Path,default=DEFAULT_OUTPUTS)
parser.add_argument('--repo',type=Path)
parser.add_argument('--vite-manifest',type=Path)
parser.add_argument('--plan',type=Path,help='Write the review manifest here instead of sync_manifest.json.')
parser.add_argument('--apply',action='store_true')
parser.add_argument('--prune-stale-static',action='store_true')
args=parser.parse_args()
outputs=args.outputs.resolve()
repo=(args.repo or outputs.parent/'work/PAGenT-clean-install-a499aa3').resolve()
kernel=outputs/'mechanism_kernel';agent=outputs/'mechanism_agent';workbench=outputs/'workbench'
static=workbench/'polymer_pathway_ui/static'
vite=(args.vite_manifest or static/'.vite/manifest.json').resolve()
plan_file=(args.plan or HERE/'sync_manifest.json').resolve()
if not all(p.is_dir() for p in (kernel,agent,workbench)) or not (repo/'.git').exists():
    raise SystemExit('Expected outputs directories and an existing Git checkout; pass --outputs/--repo if needed.')
if args.prune_stale_static and not args.apply:
    raise SystemExit('--prune-stale-static requires --apply after reviewing the dry-run plan.')

def sha(data):return hashlib.sha256(data).hexdigest()
def git(*cmd):
    return subprocess.run(['git',*cmd],cwd=repo,capture_output=True,check=True).stdout
def git_paths(*cmd):
    return {x.decode('utf-8','surrogateescape').replace('\\','/') for x in git(*cmd).split(b'\0') if x}

head=git('rev-parse','HEAD').decode().strip()
tracked=git_paths('ls-files','-z')
dirty=git_paths('diff','--name-only','-z') | git_paths('diff','--cached','--name-only','-z')
previous={};previous_stale=[]
if plan_file.is_file():
    prior=json.loads(plan_file.read_text(encoding='utf-8'))
    if prior.get('repo')==str(repo) and prior.get('head')==head:
        previous={row['destination']:row for row in prior.get('files',[])}
        previous_stale=prior.get('stale_tracked_static',[])
candidates={};excluded=[];blockers=[];secret_suspects=[]
skip_dirs={'.git','.venv','__pycache__','node_modules','.pytest_cache','maintenance_runtime','freeze_probe','acceptance_aux','static'}
forbidden_names={'.env','session.json','events.json','journal.json','credentials.json','settings.json','live_agent_receipts.json'}
text_suffix={'.py','.pyw','.md','.txt','.log','.json','.toml','.ts','.tsx','.js','.mjs','.css','.html','.csv','.svg'}
secret_patterns=[re.compile(rb'(?i)(?:^|[^a-z0-9])(?:sk-[a-z0-9_-]{32,}|ghp_[a-z0-9]{30,}|github_pat_[a-z0-9_]{30,})'),
    re.compile(rb'''(?i)["']?(?:api[_-]?key|access[_-]?token|password|secret)["']?\s*[:=]\s*["'](?!your|test|example|dummy|fake|redacted|placeholder)[a-z0-9_./+\-]{20,}["']''')]

def add(src,relative):
    src=src.resolve();rel=PurePosixPath(str(relative).replace('\\','/'))
    if rel.is_absolute() or '..' in rel.parts or not src.is_file() or not src.is_relative_to(outputs):
        blockers.append('invalid source or relative path: '+str(relative));return
    target=(repo/Path(*rel.parts)).resolve()
    if not target.is_relative_to(repo):blockers.append('destination outside checkout: '+str(rel));return
    key=rel.as_posix()
    if key in candidates and candidates[key]!=src:blockers.append('duplicate destination: '+key);return
    candidates[key]=src

def tree(src,dest,exts=None):
    if not src.exists():return
    for p in src.rglob('*'):
        if not p.is_file() or p.is_symlink():continue
        rel=p.relative_to(src)
        if skip_dirs.intersection(rel.parts) or p.name.lower() in forbidden_names:continue
        if exts and not any(p.name.endswith(x) for x in exts):continue
        if 'checkpoint' in p.name.lower() and p.stat().st_size>10*1024*1024:
            excluded.append({'path':str(p.relative_to(outputs)).replace('\\','/'),'reason':'checkpoint exceeds 10 MiB'});continue
        if p.name.endswith(('.qm.json','.layout.json')):
            compressed=p.with_name(p.name+'.gz')
            if not compressed.is_file() or gzip.decompress(compressed.read_bytes())!=p.read_bytes():
                blockers.append('missing or mismatched compressed counterpart: '+str(p.relative_to(outputs)))
            else:excluded.append({'path':str(p.relative_to(outputs)).replace('\\','/'),'reason':'lossless compressed counterpart selected'})
            continue
        add(p,PurePosixPath(dest)/PurePosixPath(rel.as_posix()))

for p in kernel.iterdir():
    if p.is_file() and (p.suffix in ('.py','.md','.txt') or p.name in ('.gitignore','.gitattributes')):add(p,'mechanism/'+p.name)
for folder in ('disk_backend','disk_benchmarks','validation','examples'):
    tree(kernel/folder,'mechanism/'+folder,('.py','.json','.json.gz','.md','.txt'))
for folder in ('agent_release_20261117','h2_scope_barrier','rule_audit'):
    tree(kernel/'reports'/folder,'mechanism/reports/'+folder)
for p in agent.iterdir():
    if p.is_file() and p.suffix in ('.pyw','.toml','.md'):add(p,'mechanism_agent/'+p.name)
tree(agent/'polymer_mechanism_agent','mechanism_agent/polymer_mechanism_agent',('.py',))
tree(agent/'tests','mechanism_agent/tests',('.py',))
for name in ('drawing_acceptance.md','drawing_acceptance.json',
             'drawing_concept_acceptance.md','drawing_concept_acceptance.json',
             'drawing_diagnostic_history.json','drawing_visible_samples.md','drawing_visible_samples.json',
             'drawing_live_reproduce.py','drawing_live_summarize.py','drawing_concept_reproduce.py',
             'research_live_report.md','research_live_final3.json','research_live_reproduce.py',
             'research_live_diagnostics.json','research_live_final2_diagnostic.json',
             'research_live_automatic_diagnostic.json','research_live_final5.json',
             'research_live_final4_diagnostic.json','research_live_final3_report.md',
             'research_live_final3_reproduce.py','drawing_concept_diagnostic_history.json',
             'research_live_final6.json','research_live_final5_report.md',
             'research_live_final5_reproduce.py'):
    add(agent/'reports/agent_release_20261117'/name,'mechanism_agent/reports/agent_release_20261117/'+name)
for p in workbench.iterdir():
    if p.is_file() and (p.suffix in ('.pyw','.toml','.md') or p.name=='.gitignore'):add(p,'workbench/'+p.name)
tree(workbench/'polymer_pathway_ui','workbench/polymer_pathway_ui',('.py','.json'))
tree(workbench/'tests','workbench/tests',('.py',))
tree(workbench/'examples','workbench/examples',('.json.gz','.json'))
frontend=workbench/'frontend'
for p in frontend.iterdir():
    if p.is_file() and p.suffix in ('.json','.html','.ts','.mjs'):add(p,'workbench/frontend/'+p.name)
tree(frontend/'src','workbench/frontend/src',('.ts','.tsx','.css','.json'))
for folder in ('drawing','ui_feedback','agent_release_20261117'):
    tree(workbench/'reports'/folder,'workbench/reports/'+folder,('.py','.md','.log','.json'))
add(workbench/'reports/agent_release_20261117/CLEAN_ENVIRONMENT.txt',
    'workbench/reports/agent_release_20261117/CLEAN_ENVIRONMENT.txt')
for name in ('real-pmma-workspace.jpg','print-report.jpg','mobile-workspace.jpg',
             'mobile-drawing.jpg','busy-drawing.jpg','PMMA_UI_HANDOFF.zip',
             'clean-install-blank-editor.jpg','clean-install-rules-en.jpg',
             'clean-install-pmma.jpg','PMMA_CLEAN_INSTALL_HANDOFF.zip'):
    add(workbench/'reports/agent_release_20261117/ui'/name,
        'workbench/reports/agent_release_20261117/ui/'+name)
for p in (workbench/'validation').rglob('*'):
    if p.is_file() and not skip_dirs.intersection(p.parts) and p.name not in ('ai_rule_draft.json','live_acceptance.json') and p.suffix in ('.md','.log'):
        add(p,'workbench/validation/'+p.relative_to(workbench/'validation').as_posix())

static_selected=set()
if not vite.is_file() or not vite.is_relative_to(static.resolve()):
    blockers.append('Vite manifest missing or outside static directory: '+str(vite))
else:
    data=json.loads(vite.read_text(encoding='utf-8'));entries=[k for k,v in data.items() if v.get('isEntry')]
    if not entries:blockers.append('Vite manifest has no entrypoint')
    build_inputs=[frontend/n for n in ('index.html','package.json','package-lock.json','vite.config.ts')]
    build_inputs += [p for p in (frontend/'src').rglob('*') if p.is_file() and p.suffix in ('.ts','.tsx','.css')]
    newer=[p.relative_to(outputs).as_posix() for p in build_inputs if p.is_file() and p.stat().st_mtime_ns>vite.stat().st_mtime_ns]
    if newer:blockers.append('Frontend inputs are newer than the Vite manifest; rebuild with --manifest before applying.')
    def static_file(name):
        rel=PurePosixPath(str(name).lstrip('/'))
        path=(static/Path(*rel.parts)).resolve()
        if rel.is_absolute() or '..' in rel.parts or not path.is_relative_to(static.resolve()) or not path.is_file():
            blockers.append('missing or invalid static dependency: '+str(name));return
        static_selected.add(rel.as_posix());add(path,'workbench/polymer_pathway_ui/static/'+rel.as_posix())
    seen=set()
    def visit(key):
        if key in seen:return
        seen.add(key)
        if key not in data:blockers.append('missing Vite manifest entry: '+key);return
        item=data[key]
        if item.get('file'):static_file(item['file'])
        for name in item.get('css',[])+item.get('assets',[]):static_file(name)
        for dep in item.get('imports',[])+item.get('dynamicImports',[]):visit(dep)
    for key in entries:visit(key)
    static_file('index.html');static_file(vite.relative_to(static.resolve()).as_posix())
    html=(static/'index.html').read_text(encoding='utf-8')
    for ref in re.findall(r'(?:src|href)=["\']([^"\']+)["\']',html):
        if ref.startswith(('/assets/','assets/')):static_file(ref)
    for p in (static/'fonts').rglob('*'):
        if p.is_file():static_file(p.relative_to(static).as_posix())
    for name in ('assets/Ketcher-LICENSE.txt','assets/Ketcher-NOTICE.txt'):
        static_file(name)
    for p in (static/'assets/ketcher').rglob('*'):
        if p.is_file():static_file(p.relative_to(static).as_posix())

history_prefixes=('mechanism/reports/ros_academic/','mechanism/reports/academic_review/',
                  'mechanism/legacy_engine_661c/','mechanism/reports/h2_scope_barrier/',
                  'mechanism/reports/agent_release_20261117/baseline/',
                  'mechanism/reports/agent_release_20261117/deep/',
                  'mechanism/reports/agent_release_20261117/intermediate_constraints/',
                  'mechanism/reports/agent_release_20261117/frozen/')
rows=[];conflicts=[]
for rel,src in sorted(candidates.items()):
    # The generated plan itself must not become an input to its own hash.
    if rel in ('workbench/reports/agent_release_20261117/sync_manifest.json',
               'workbench/reports/agent_release_20261117/candidate_secret_scan.json'):continue
    raw=src.read_bytes();target=repo/Path(*PurePosixPath(rel).parts);old=sha(target.read_bytes()) if target.is_file() else None
    new=sha(raw);status='unchanged' if old==new else 'add' if old is None else 'update'
    if len(raw)>95*1024*1024:blockers.append('file exceeds 95 MiB: '+rel)
    prior=previous.get(rel,{})
    owned=(prior.get('action')!='preserve_existing' and old is not None and
           old in (prior.get('sha256'),prior.get('destination_sha256')))
    if status=='update' and (rel.startswith(history_prefixes) or ((rel in dirty or rel not in tracked) and not owned)):
        conflicts.append({'path':rel,'reason':'modified/untracked destination or protected historical result'});status='preserve_existing'
    if src.suffix.lower() in text_suffix and any(pattern.search(raw) for pattern in secret_patterns):secret_suspects.append(rel)
    rows.append({'source':str(src.relative_to(outputs)).replace('\\','/'),'destination':rel,'bytes':len(raw),
                 'sha256':new,'destination_sha256':old,'action':status})

prefix='workbench/polymer_pathway_ui/static/'
stale=[]
for rel in sorted(tracked):
    if not rel.startswith(prefix+'assets/'):continue
    sub=rel[len(prefix):]
    if sub in static_selected or sub.startswith('assets/ketcher/') or sub in ('assets/Ketcher-LICENSE.txt','assets/Ketcher-NOTICE.txt'):continue
    p=repo/Path(*PurePosixPath(rel).parts)
    if p.is_file():stale.append({'path':rel,'bytes':p.stat().st_size,'sha256':sha(p.read_bytes()),'dirty':rel in dirty})
prior_static={rel:row['sha256'] for rel,row in previous.items() if row.get('action')!='preserve_existing'}
for rel,expected in sorted(prior_static.items()):
    if rel in tracked or not rel.startswith(prefix+'assets/'):continue
    sub=rel[len(prefix):]
    if sub in static_selected or sub.startswith('assets/ketcher/') or sub in ('assets/Ketcher-LICENSE.txt','assets/Ketcher-NOTICE.txt'):continue
    p=repo/Path(*PurePosixPath(rel).parts)
    if p.is_file():
        actual=sha(p.read_bytes())
        stale.append({'path':rel,'bytes':p.stat().st_size,'sha256':actual,'dirty':actual!=expected,'origin':'previous_copy'})
for oldrow in previous_stale:
    rel=oldrow['path'];sub=rel[len(prefix):] if rel.startswith(prefix) else ''
    if not sub.startswith('assets/') or sub in static_selected or any(x['path']==rel for x in stale):continue
    p=repo/Path(*PurePosixPath(rel).parts)
    if p.is_file():
        actual=sha(p.read_bytes())
        stale.append({'path':rel,'bytes':p.stat().st_size,'sha256':actual,'dirty':actual!=oldrow['sha256'],'origin':'previous_copy'})
if secret_suspects:blockers.append('high-confidence secret-like text found; review filenames without exposing values')
if conflicts:blockers.append('destination conflicts require review; existing files are preserved')
if args.prune_stale_static and any(x['dirty'] for x in stale):blockers.append('stale static set contains locally modified files')
counts={s:sum(r['action']==s for r in rows) for s in ('add','update','unchanged','preserve_existing')}
names=b''.join((r['destination']+'\0').encode('utf-8') for r in rows if r['destination'] not in tracked)
ignored_result=subprocess.run(['git','check-ignore','--stdin','-z'],cwd=repo,input=names,capture_output=True)
if ignored_result.returncode not in (0,1):raise RuntimeError('git check-ignore failed')
ignored=[x.decode('utf-8','surrogateescape') for x in ignored_result.stdout.split(b'\0') if x]
plan={'created_utc':datetime.now(timezone.utc).isoformat(),'repo':str(repo),'head':head,'outputs':str(outputs),
      'vite_manifest':str(vite),'static_dependencies':len(static_selected),'counts':counts,
      'copy_bytes':sum(r['bytes'] for r in rows if r['action'] in ('add','update')),
      'excluded':excluded,'conflicts':conflicts,'secret_suspect_paths':secret_suspects,'blockers':blockers,
      'ignored_untracked':ignored,'stale_tracked_static':stale,'files':rows,'no_history_deletions':True}
plan_file.write_text(json.dumps(plan,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'manifest':str(plan_file),'head':head,'counts':counts,'copy_bytes':plan['copy_bytes'],
                  'static_dependencies':len(static_selected),'stale_static':len(stale),
                  'excluded':len(excluded),'ignored_untracked':len(ignored),'conflicts':len(conflicts),
                  'secret_suspects':len(secret_suspects),'blockers':blockers},ensure_ascii=False))
if not args.apply:raise SystemExit(0 if not blockers else 1)
if blockers:raise SystemExit('Plan has blockers; no copy applied.')
if git('rev-parse','HEAD').decode().strip()!=head:raise SystemExit('HEAD changed since planning; no copy applied.')
for row in rows:
    if row['action'] not in ('add','update'):continue
    source=outputs/Path(*PurePosixPath(row['source']).parts);target=repo/Path(*PurePosixPath(row['destination']).parts)
    if sha(source.read_bytes())!=row['sha256']:raise SystemExit('Source changed during copy: '+row['source'])
    actual=sha(target.read_bytes()) if target.is_file() else None
    if actual!=row['destination_sha256']:raise SystemExit('Destination changed during copy: '+row['destination'])
    target.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(source,target)
if args.prune_stale_static:
    for row in stale:
        target=repo/Path(*PurePosixPath(row['path']).parts)
        if not target.resolve().is_relative_to((repo/Path(prefix)).resolve()) or sha(target.read_bytes())!=row['sha256']:
            raise SystemExit('Static asset changed during pruning: '+row['path'])
        target.unlink()
print('Applied incremental copy; historical reports retained.')
