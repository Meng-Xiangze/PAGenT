"""Scan the current Git candidate without printing matching content.

This is a targeted high-confidence pattern check, not a replacement for a
dedicated secret scanner or review of the final staged diff. Gzip and ZIP
members are decompressed and scanned; raw conversations are not opened.
"""
import gzip,hashlib,json,re,subprocess,sys,zipfile
from datetime import datetime,timezone
from pathlib import Path,PurePosixPath

HERE=Path(__file__).resolve().parent
plan=json.loads((HERE/'sync_manifest.json').read_text(encoding='utf-8'))
repo=Path(plan['repo']).resolve();receipt_path=HERE/'candidate_secret_scan.json'
def git(*args):return subprocess.run(['git',*args],cwd=repo,capture_output=True,check=True).stdout
def names(*args):return {x.decode('utf-8','surrogateescape').replace('\\','/') for x in git(*args).split(b'\0') if x}
head=git('rev-parse','HEAD').decode().strip()
paths=names('diff','--name-only','-z')|names('diff','--cached','--name-only','-z')|names('ls-files','--others','--exclude-standard','-z')|set(plan.get('ignored_untracked',[]))
forbidden={'session.json','events.json','journal.json','credentials.json','settings.json','live_agent_receipts.json','.env'}
patterns=[
 ('private_key_block',re.compile(rb'-----BEGIN (?:RSA |EC |OPENSSH |DSA )?PRIVATE KEY-----')),
 ('provider_key',re.compile(rb'''(?i)(?:^|[\x00-\x20"'=])sk-(?:proj-)?[a-z0-9_-]{24,}(?=$|[\x00-\x20"',;])''')),
 ('github_token',re.compile(rb'(?i)(?:gh[pousr]_[a-z0-9]{30,}|github_pat_[a-z0-9_]{30,})')),
 ('cloud_key_id',re.compile(rb'(?<![A-Z0-9])(?:AKIA|ASIA)[A-Z0-9]{16}(?![A-Z0-9])')),
 ('google_key',re.compile(rb'(?<![A-Za-z0-9])AIza[0-9A-Za-z_-]{35}(?![A-Za-z0-9_-])')),
 ('slack_token',re.compile(rb'(?i)xox[baprs]-[a-z0-9-]{20,}')),
 ('literal_credential',re.compile(rb'''(?i)["']?(?:api[_-]?key|access[_-]?token|client[_-]?secret|password)["']?\s*[:=]\s*["']([^"'\r\n]{20,})["']''')),
]
markers=(b'sk-',b'ghp_',b'gho_',b'ghu_',b'ghs_',b'ghr_',b'github_pat_',b'akia',b'asia',b'aiza',b'xox',b'private key',b'api_key',b'api-key',b'access_token',b'access-token',b'client_secret',b'client-secret',b'password')
placeholders=(b'your',b'example',b'dummy',b'fake',b'redacted',b'placeholder',b'test',b'none',b'null',b'not-set',b'<')
findings=[];errors=[];blocked_names=[];files=[];expanded=0;archives={'gzip':0,'zip':0,'zip_members':0}

def scan_stream(stream,path,member=None):
    global expanded
    tail=b'';total=0
    while True:
        chunk=stream.read(4*1024*1024)
        if not chunk:break
        total+=len(chunk);expanded+=len(chunk)
        if total>512*1024*1024:
            errors.append({'path':path,'member':member,'reason':'expanded member exceeds scan limit'});return
        data=tail+chunk;lower=data.lower()
        if any(x in lower for x in markers):
            for label,pattern in patterns:
                for match in pattern.finditer(data):
                    if match.end()<=len(tail):continue
                    if label=='literal_credential' and match.group(1).strip().lower().startswith(placeholders):continue
                    findings.append({'path':path,'member':member,'category':label})
        tail=data[-512:]

for name in sorted(paths):
    rel=PurePosixPath(name)
    if rel.is_absolute() or '..' in rel.parts:
        errors.append({'path':name,'reason':'invalid path'});continue
    p=repo/Path(*rel.parts)
    if not p.exists():continue  # tracked generated assets removed by the reviewed manifest plan
    if p.name.lower() in forbidden or any(part.lower() in ('.git','.venv','node_modules') for part in rel.parts):
        blocked_names.append(name);continue
    if not p.is_file() or not p.resolve().is_relative_to(repo):
        errors.append({'path':name,'reason':'non-file or outside checkout'});continue
    try:
        with p.open('rb') as f:raw_sha=hashlib.file_digest(f,'sha256').hexdigest()
        files.append({'path':name,'sha256':raw_sha,'bytes':p.stat().st_size})
        if p.suffix.lower()=='.gz':
            archives['gzip']+=1
            with gzip.open(p,'rb') as f:scan_stream(f,name)
        elif zipfile.is_zipfile(p):
            archives['zip']+=1
            with zipfile.ZipFile(p) as z:
                for item in z.infolist():
                    if item.is_dir():continue
                    archives['zip_members']+=1
                    if PurePosixPath(item.filename).name.lower() in forbidden:
                        blocked_names.append(name+'::'+item.filename);continue
                    with z.open(item) as f:scan_stream(f,name,item.filename)
        else:
            with p.open('rb') as f:scan_stream(f,name)
    except Exception as exc:
        errors.append({'path':name,'reason':type(exc).__name__})

drift=[]
for row in files:
    p=repo/Path(*PurePosixPath(row['path']).parts)
    try:
        with p.open('rb') as f:actual=hashlib.file_digest(f,'sha256').hexdigest()
        if actual!=row['sha256']:drift.append(row['path'])
    except OSError:drift.append(row['path'])
deleted=names('diff','--diff-filter=D','--name-only','-z')|names('diff','--cached','--diff-filter=D','--name-only','-z')
unexpected_deletions=sorted(x for x in deleted if not x.startswith('workbench/polymer_pathway_ui/static/assets/'))
core_manifest=json.loads((repo/'mechanism/reports/agent_release_20261117/frozen_manifest.json').read_text(encoding='utf-8'))
core_mismatch=[]
for name,want in core_manifest['core_files'].items():
    p=repo/'mechanism/disk_backend/src'/name
    if not p.is_file() or hashlib.sha256(p.read_bytes()).hexdigest()!=want:core_mismatch.append(name)
static_prefix='workbench/polymer_pathway_ui/static/'
expected={x['destination'][len(static_prefix):] for x in plan['files'] if x['destination'].startswith(static_prefix)}
static_root=repo/'workbench/polymer_pathway_ui/static'
actual={p.relative_to(static_root).as_posix() for p in static_root.rglob('*') if p.is_file()}
result={'created_utc':datetime.now(timezone.utc).isoformat(),'head':head,'files_scanned':len(files),'archives':archives,
        'expanded_bytes_scanned':expanded,'finding_count':len(findings),'findings':findings,'errors':errors,
        'sensitive_filenames_not_opened':blocked_names,'candidate_file_drift':drift,
        'core_sha256':core_manifest['core_sha256'],'core_files_checked':len(core_manifest['core_files']),'core_mismatch':core_mismatch,
        'unexpected_tracked_deletions':unexpected_deletions,'static_missing':sorted(expected-actual),'static_extra':sorted(actual-expected),
        'candidate_files':files,'scope':'High-confidence patterns, including expanded gzip and ZIP members; encrypted or novel secrets require independent review.'}
result['status']='passed' if not any((findings,errors,blocked_names,drift,core_mismatch,unexpected_deletions,expected-actual,actual-expected)) else 'needs_review'
receipt_path.write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({k:result[k] for k in ('status','files_scanned','archives','expanded_bytes_scanned','finding_count','core_sha256','core_mismatch','unexpected_tracked_deletions','static_missing','static_extra')},ensure_ascii=False))
raise SystemExit(0 if result['status']=='passed' else 1)
