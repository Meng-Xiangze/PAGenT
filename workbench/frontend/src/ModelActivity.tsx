import React,{useEffect,useRef,useState} from 'react';
import {BrainCircuit,Check,AlertCircle,LoaderCircle,ChevronDown,ArrowDown,Sparkles,Wrench} from 'lucide-react';
import Markdown from './Markdown';
import VerifyStepActivity from './VerifyStepActivity';
import {activityRecords,argumentSummary,liveRecordState,toolName,ActivityRecord} from './activity';
import {friendlyError} from './errors';
import {presentReply} from './presentation';
import type {Language} from './i18n';

const elapsed=(s:number)=>s<1?'<1s':s>=60?`${Math.floor(s/60)}m ${Math.floor(s%60)}s`:`${Math.max(0,Math.floor(s))}s`;
// A resumed run has a new started time, but may retain events from the earlier attempt.
const liveFor=(row:ActivityRecord,task:any)=>!!task.live&&(!task.started||row.time>=task.started);

function Reasoning({row,running,clock,zh}:{row:ActivityRecord,running:boolean,clock:number,zh:boolean}){
 const body=useRef<HTMLDivElement>(null),[track,setTrack]=useState(true);
 const [choice,setChoice]=useState<boolean|null>(null),hasText=!!row.reasoning||!!row.summaries?.length,open=choice??running;
 useEffect(()=>{if(running&&track&&body.current)body.current.scrollTop=body.current.scrollHeight},[row.reasoning,track,running]);
 if(!hasText&&(!running||!row.thinking))return null;
 return <details className={'agent-reasoning '+(running?'is-active':'')} open={open&&hasText}>
  <summary onClick={e=>{e.preventDefault();if(hasText)setChoice(!open)}}><BrainCircuit size={14}/><span className={running?'status-shimmer':''}>{running?(zh?'正在思考':'Thinking'):(zh?'思考过程':'Reasoning')}</span><span className="activity-duration">{row.end||running?elapsed((row.end||clock)-row.time):'—'}</span>{hasText&&<ChevronDown size={13} className={open?'expanded':''}/>}</summary>
  {hasText&&<div className="reasoning-content" ref={body} onWheel={e=>{if(e.deltaY<0)setTrack(false)}} onScroll={e=>{const el=e.currentTarget;if(el.scrollHeight-el.scrollTop-el.clientHeight<24)setTrack(true)}}>{row.reasoning?<Markdown text={presentReply(row.reasoning,zh?'zh':'en')}/>:row.summaries?.map((s,i)=><Markdown key={i} text={presentReply(s,zh?'zh':'en')}/>)}</div>}
 </details>
}

function ToolActivity({row,task,clock,zh,connectionLost,attempt}:{row:ActivityRecord,task:any,clock:number,zh:boolean,connectionLost:boolean,attempt?:number}){
 const state=liveRecordState(row,liveFor(row,task)),active=state==='running'&&!connectionLost,r=row.result||{};
 if(row.tool==='verify_step')return <VerifyStepActivity row={row} state={state} zh={zh} connectionLost={connectionLost} duration={row.end||active?elapsed((row.end||clock)-row.time):'—'} attempt={attempt}/>;
 const labels:any={running:connectionLost?(zh?'状态待更新':'Status unavailable'):(zh?'进行中':'Running'),complete:zh?'完成':'Done',waiting:zh?'等待确认':'Awaiting input',error:zh?'失败':'Failed',interrupted:zh?'已中断':'Interrupted'};
 let summary=argumentSummary(row.arguments);
 if(!summary){
  if(row.tool==='propose_drawing_edit'&&state==='complete')summary=r.status==='drawing_working'?(zh?'画布已更新':'Canvas updated'):(zh?'结构修改草稿已生成':'The structure edit draft was generated');
  else if(r.question)summary=zh?'已提出需要补充的问题':'A clarification question is ready';
  else if(typeof r.path_count==='number')summary=r.path_count?(zh?`已找到 ${r.path_count} 条候选路径`:`Found ${r.path_count} candidate pathways`):(zh?'本轮未命中目标':'No target hit in this search');
  else if(r.verification_status==='passed')summary=zh?'路径回放与物料核对通过':'Path replay and inventory checks passed';
  else if(r.model_count!==undefined)summary=zh?'可用结构模型已读取':'Available structure models loaded';
  else if(r.review_saved)summary=zh?'结果与审阅意见已保存':'Results and review saved';
  else if(r.requires_confirmation||state==='waiting')summary=zh?'已准备好，请核对后继续':'Ready for your review';
 }
 const search=['search_paths','continue_search'].includes(row.tool||'')&&task.progress;
 const silent=active&&search&&Number(task.progress?.silent_seconds)>15;
 const io={input:row.arguments??null,output:row.error?{error:row.error}:(row.result??null)};
 return <article className={'agent-tool-row '+state} aria-label={row.tool||'tool'}>
  <span className="activity-node">{active?<LoaderCircle size={14} className="agent-spinner"/>:state==='complete'?<Check size={14}/>:state==='waiting'?<Wrench size={13}/>:<span className="tool-mark">{state==='error'?'×':'·'}</span>}</span>
  <div className="tool-content"><div className="tool-title"><strong>{row.tool||'tool'}</strong><span className="tool-state">{labels[state||'complete']}</span><span className="activity-duration">{row.end||active?elapsed((row.end||clock)-row.time):'—'}</span></div>
   {summary&&<p className="tool-args">{summary}</p>}{search&&active&&<div className="tool-search-progress"><span>{zh?'已展开':'Expanded'} <b>{Number(search.expanded||0).toLocaleString()}</b></span><span>{zh?'候选路径':'Candidates'} <b>{search.candidate_paths??0}</b></span>{search.depth!==undefined&&<span>{zh?'当前深度':'Depth'} <b>{search.depth}</b></span>}</div>}
   {silent&&<p className="tool-heartbeat">{zh?`仍在搜索，${elapsed(task.progress.silent_seconds)} 没有新的展开状态`:`Still searching. No new expanded state for ${elapsed(task.progress.silent_seconds)}`}</p>}
   {row.error&&<p className="tool-failure">{row.error}</p>}
   <details className="tool-io"><summary>{zh?'输入与输出':'Input and output'}</summary><pre>{JSON.stringify(io,null,2)}</pre></details>
  </div>
 </article>
}

export default function ModelActivity({task,lang,clock,compact=false,connectionLost=false,suppressReport=false}:{task:any,lang:Language,clock:number,compact?:boolean,connectionLost?:boolean,suppressReport?:boolean}){
 const basePhase=task.phase_since<task.started&&['ask','prepare'].includes(task.action)?'model_waiting':task.phase;
 const zh=lang==='zh',end=useRef<HTMLDivElement>(null),[follow,setFollow]=useState(true);
 const events=task.model_events||[],messages=task.messages||[],records=activityRecords(events),cutoff=task.turn_started||task.started||0;
 const attemptNumbers=new Map(records.filter(r=>r.type==='tool'&&r.tool==='verify_step').map((r,i)=>[r.id,i+1]));
 const current=records.filter(r=>r.time>=cutoff),older=records.filter(r=>r.time<cutoff),modelTexts=new Set(current.filter(r=>r.type==='model'&&r.text&&!r.pendingTool).map(r=>presentReply(r.text!,lang)));
 const replyPreparing=current.some(r=>r.type==='model'&&r.state==='running'&&liveFor(r,task)&&r.replyPreparing&&!r.pendingTool);
 const phase=replyPreparing&&!['model_tool_preparing','tool','search','review'].includes(basePhase)?'model_reply':basePhase;
 const reportText=presentReply(task.research_report||task.response?.report||'',lang);
 const shown=(m:any)=>!(m.role==='assistant'&&modelTexts.has(presentReply(m.content||'',lang)))&&!(suppressReport&&m.role==='assistant'&&reportText&&presentReply(m.content||'',lang)===reportText);
 const history=messages.filter((m:any)=>(!m.created_at||m.created_at<cutoff)&&shown(m));
 const recent=messages.filter((m:any)=>m.created_at>=cutoff&&shown(m)).map((m:any,i:number)=>({type:'message' as const,id:m.id||'m'+i,time:m.created_at,message:m}));
 const timeline=[...current,...recent].sort((a,b)=>a.time-b.time);
 const latest=events[events.length-1],sinceUpdate=latest?Math.max(0,clock-latest.time):0;
 const stalled=task.live&&!connectionLost&&!!latest&&sinceUpdate>15&&['model_waiting','model_thinking','model_reply'].includes(phase);
 const hasActive=current.some(r=>(r.type==='tool'&&r.state==='running'&&liveFor(r,task))||(r.type==='model'&&r.state==='running'&&liveFor(r,task)&&!r.pendingTool&&(!!r.text||(phase==='model_thinking'&&(r.thinking||!!r.reasoning)))));
 const status=task.stop_requested?(zh?'正在停止并保存':'Stopping and saving'):phase==='model_waiting'?(zh?'等待模型返回':'Waiting for model response'):phase==='model_thinking'?(zh?'正在思考':'Thinking'):phase==='model_reply'?(zh?'正在整理回复':'Preparing reply'):phase==='model_tool_preparing'?(zh?'准备':'Preparing ')+toolName(task.active_tool,zh):phase==='tool'?toolName(task.active_tool,zh):phase==='search'?(zh?'正在搜索反应路径':'Searching reaction pathways'):phase==='review'?(zh?'正在审阅结果':'Reviewing results'):(zh?'正在处理':'Working');
 function followLatest(){const box=end.current?.closest('.model-activity');if(box&&box.scrollHeight>box.clientHeight)box.scrollTop=box.scrollHeight}
 useEffect(()=>{if(follow&&task.live&&!connectionLost)followLatest()},[events.length,messages.length,task.live,follow,connectionLost]);
 useEffect(()=>{const onWheel=(e:WheelEvent)=>{if(e.deltaY<0&&end.current?.parentElement?.contains(e.target as Node))setFollow(false)};window.addEventListener('wheel',onWheel,{passive:true});return()=>window.removeEventListener('wheel',onWheel)},[]);
 function message(m:any,key:string){return <article className={m.role==='user'?'user-message':'model-text legacy-reply'} key={key}><small>{m.role==='user'?(zh?'你':'You'):'PAGenT'}</small>{m.role==='user'?<div>{m.content}</div>:m.legacy?<details className="legacy-transcript"><summary>{zh?'展开历史回复':'Read historical reply'}</summary><Markdown text={presentReply(m.content||'',lang)}/></details>:<Markdown text={presentReply(m.content||'',lang)}/>}</article>}
 function model(row:ActivityRecord){
  const state=liveRecordState(row,liveFor(row,task)),unfinished=state==='interrupted'||state==='error',running=state==='running'&&liveFor(row,task)&&!connectionLost;
  return <React.Fragment key={'r'+row.id}>
   <Reasoning row={row} running={running&&!row.text&&!row.pendingTool&&phase==='model_thinking'} clock={clock} zh={zh}/>
   {row.text&&!row.pendingTool&&!(suppressReport&&presentReply(row.text,lang)===presentReply(task.research_report||task.response?.report||'',lang))&&(unfinished?<details className="model-text interrupted-output"><summary>{zh?'未完成的输出':'Interrupted output'}</summary><Markdown text={presentReply(row.text,lang)}/></details>:<article className={'model-text legacy-reply '+(running?'is-streaming':'')}><small>PAGenT</small><Markdown text={presentReply(row.text,lang)}/></article>)}
  </React.Fragment>
 }
 if(!messages.length&&!events.length&&!task.live&&!task.response?.report&&!task.drawing_proposal)return null;
 const earlier=older.filter(r=>r.type==='tool'||r.type==='model'&&(r.state==='interrupted'||r.state==='error'||r.state==='running'));
 return <section className="model-activity agent-conversation" aria-label={zh?'研究对话':'Research conversation'} onScroll={e=>{const el=e.currentTarget;setFollow(el.scrollHeight-el.scrollTop-el.clientHeight<48)}}>
  {!compact&&<div className="conversation-label"><Sparkles size={13}/>PAGenT · {zh?'研究对话':'Research conversation'}</div>}
  {history.map((m:any,i:number)=>message(m,m.id||'old'+i))}
  {earlier.length>0&&<details className="earlier-activity"><summary>{zh?'此前执行过程':'Earlier activity'}</summary>{earlier.map(row=>row.type==='tool'?<ToolActivity key={row.id} row={row} task={{...task,live:false}} clock={clock} zh={zh} connectionLost={connectionLost} attempt={attemptNumbers.get(row.id)}/>:model(row))}</details>}
  <div className="agent-timeline">{timeline.map((row:any)=>row.type==='message'?message(row.message,row.id):row.type==='tool'?<ToolActivity key={'t'+row.id} row={row} task={task} clock={clock} zh={zh} connectionLost={connectionLost} attempt={attemptNumbers.get(row.id)}/>:model(row))}</div>
  {!task.live&&task.status==='drawing_proposed'&&task.drawing_proposal&&(!task.drawing_proposal.explanation||!messages.some((m:any)=>m.role==='assistant'&&presentReply(m.content||'',lang)===presentReply(task.drawing_proposal.explanation,lang)))&&<article className="model-text drawing-result"><small>PAGenT</small><p>{zh?'结构修改草稿已生成，请查看画布。':'The revised structure is ready on the canvas.'}</p><Markdown text={presentReply(task.drawing_proposal.explanation||'',lang)}/></article>}
  {!task.live&&['paused','interrupted'].includes(task.status)&&<p role="status">{zh?'本轮已停止，进度已保存。':'This run stopped; progress is saved.'}</p>}
  {!suppressReport&&!compact&&!task.live&&task.response?.report&&!messages.some((m:any)=>m.role==='assistant'&&presentReply(m.content||'',lang)===presentReply(task.response.report,lang))&&!records.some(r=>r.type==='model'&&!r.pendingTool&&r.text&&presentReply(r.text,lang)===presentReply(task.response.report,lang))&&<article className="model-text legacy-reply"><Markdown text={presentReply(task.response.report,lang)}/></article>}
  {task.live&&!connectionLost&&(!hasActive||stalled)&&<div className="agent-live-status" role="status" aria-live="polite"><span className="status-orbit"><i/></span><div><strong className="status-shimmer">{status}</strong><small>{elapsed(Math.max(0,clock-Math.max(task.phase_since||0,task.started||clock)))}{stalled?(zh?` · 暂时没有新输出（${elapsed(sinceUpdate)}）`:` · No new output yet (${elapsed(sinceUpdate)})`):''}</small></div><span className="live-wave"><i/><i/><i/></span></div>}
  {!follow&&task.live&&!connectionLost&&<button className="follow-output" onClick={()=>{setFollow(true);followLatest()}}><ArrowDown size={13}/>{zh?'返回最新输出':'Latest output'}</button>}
  {!task.live&&task.status==='api_limit_reached'&&<p role="status">{zh?'本轮已达到模型调用次数限制，进度已保存。可选择继续处理。':'This run reached its model-call limit. Progress is saved; choose Continue to proceed.'}</p>}
  {task.error&&<div className="error-card" role="alert"><div><p>{task.recovery_action==='review'?(zh?'搜索结果已保存，审阅尚未完成，可重试审阅。':'Search results are saved; retry the incomplete review.'):(zh?'本轮处理未完成，可以查看原因后继续。':'This run is incomplete; inspect the reason before continuing.')}</p><details><summary>{zh?'查看原因':'View reason'}</summary><p>{friendlyError(task.error,zh)}</p></details></div></div>}
  <div ref={end}/>
 </section>
}
