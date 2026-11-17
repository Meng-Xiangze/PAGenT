"""Summarize every preserved live case, including failures and tool errors."""
import argparse, hashlib, json
from pathlib import Path

ROOT=next(p for p in Path(__file__).resolve().parents
          if (p/'outputs'/'mechanism_agent').is_dir() and (p/'outputs'/'mechanism_kernel').is_dir())
parser=argparse.ArgumentParser();parser.add_argument('--input-dir',default=str(Path(__file__).resolve().parent))
HERE=Path(parser.parse_args().input_dir).resolve()
review_path=HERE/'semantic_review.json'
review=json.loads(review_path.read_text(encoding='utf-8')).get('cases',{}) if review_path.exists() else {}
reports=[]
for path in sorted(HERE.glob('*/report.json')):
    report=json.loads(path.read_text(encoding='utf-8'))
    manifest=json.loads((path.parent/'manifest.json').read_text(encoding='utf-8'))
    reports.append((path,report,manifest))

rows=[]
for path,report,manifest in reports:
    failed=[name for name,value in report.get('checks',{}).items() if value is False]
    semantic=review.get(report['case'],{'status':'unreviewed','reason':''})
    status=('failed' if report['status']!='passed' or semantic['status']=='failed' else
            'passed' if semantic['status']=='passed' else 'unreviewed')
    rows.append({'case':report['case'],'status':status,'automatic_status':report['status'],
        'semantic_status':semantic['status'],'semantic_reason':semantic['reason'],
        'semantic_diagnostic':semantic.get('diagnostic',''),'failed_checks':failed,
        'api_calls':report['turns'][-1]['api_calls'] if report.get('turns') else 0,
        'tool_calls':report.get('tool_metrics',{}).get('calls',0),
        'tool_errors':report.get('tool_metrics',{}).get('errors',0),
        'tool_error_details':[entry['error'] for turn in report.get('turns',[]) for entry in turn['tools'] if entry.get('error')],
        'report':str(path),'source_sha256':manifest['source_sha256'],
        'source_unchanged_during_case':report.get('checks',{}).get('source_unchanged_during_case'),
        'web_sources_unchanged_during_case':report.get('web_sources_unchanged_during_case')})

total_tools=sum(row['tool_calls'] for row in rows);total_errors=sum(row['tool_errors'] for row in rows)
runtime_paths=[p for p in (reports[0][2]['source_sha256'] if reports else {})
               if 'polymer_pathway_ui' not in p]
unique_runtime={tuple(sorted((key,row['source_sha256'][key]) for key in runtime_paths)) for row in rows}
unique_sources={tuple(sorted(row['source_sha256'].items())) for row in rows}
current_matches={}
if reports:
    for name,digest in reports[0][2]['source_sha256'].items():
        path=ROOT/Path(name)
        current_matches[name]=path.is_file() and hashlib.sha256(path.read_bytes()).hexdigest()==digest

summary={'cases':len(rows),'passed':sum(row['status']=='passed' for row in rows),
         'failed':sum(row['status']=='failed' for row in rows),'unreviewed':sum(row['status']=='unreviewed' for row in rows),
         'total_api_calls':sum(row['api_calls'] for row in rows),
         'total_tool_calls':total_tools,'tool_errors':total_errors,
         'tool_error_rate':total_errors/total_tools if total_tools else 0,
         'one_runtime_snapshot_for_all_cases':len(unique_runtime)==1,
         'all_runtime_unchanged_during_cases':all(row['source_unchanged_during_case'] for row in rows),
         'one_complete_source_snapshot_for_all_cases':len(unique_sources)==1,
         'all_recorded_sources_unchanged_during_cases':all(report.get('checks',{}).get('all_recorded_sources_unchanged_during_case') for _,report,_ in reports),
         'current_files_match_tested':current_matches,
         'settings':reports[0][2]['settings'] if reports else None,'cases_detail':rows}
(HERE/'summary.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2),encoding='utf-8')
lines=['# 真实模型验收记录','',
       f"共 {summary['cases']} 项，{summary['passed']} 项通过，{summary['failed']} 项失败，{summary['unreviewed']} 项未完成人工复核；总计 {summary['total_api_calls']} 次模型请求。",
       f"工具调用 {total_tools} 次，其中错误 {total_errors} 次（{summary['tool_error_rate']:.1%}）；错误及后续恢复均保留。",
       '每项的输入、预期、无密钥模型设置、源码快照和完整会话保存在对应目录。', '',
       '| 场景 | 综合结果 | 自动检查 | 人工语义 | 模型请求 | 工具错误 | 未通过检查或语义问题 |', '|---|---|---|---|---:|---:|---|']
for row in rows:
    relative=Path(row['report']).parent.name+'/report.json'
    note='; '.join(row['failed_checks']+([row['semantic_reason']] if row['semantic_reason'] else [])+
                   (['技术记录（未显示）：'+row['semantic_diagnostic']] if row['semantic_diagnostic'] else [])) or '—'
    lines.append(f"| [{row['case']}]({relative}) | {row['status']} | {row['automatic_status']} | {row['semantic_status']} | {row['api_calls']} | {row['tool_errors']} | {note} |")
lines.extend(['','每项未通过的具体检查与工具错误见对应报告，原始失败不会从本汇总中筛除。',
    '不同版本的当前文件不等于这些测试时的源码；每例的 source_snapshot 与 source_sha256 才是对应证据。'])
if (HERE/'semantic_review.md').exists():lines.append('另见 [语义复核补充](semantic_review.md)。')
(HERE/'summary.md').write_text('\n'.join(lines)+'\n',encoding='utf-8')
print(json.dumps({k:v for k,v in summary.items() if k!='cases_detail'},ensure_ascii=True))
