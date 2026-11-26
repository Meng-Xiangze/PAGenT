import React,{useEffect,useMemo,useRef,useState} from 'react';
import {BrainCircuit,Check,AlertCircle,LoaderCircle,ChevronDown,ArrowDown,Sparkles,Wrench} from 'lucide-react';
import Markdown from './Markdown';
import VerifyStepActivity from './VerifyStepActivity';
import ChatChemistry,{chatDrawing} from './ChatChemistry';
import {activityRecords,activityTimeline,activityKey,formatEventDuration,liveRecordState,toolName,toolSummary,ActivityRecord} from './activity';
import {friendlyError} from './errors';
import {presentReply} from './presentation';
import type {Language} from './i18n';
import useConversationFollow from './useConversationFollow';

const emptyActivity:any[]=[];
const elapsed=(s:number)=>s<1?'<1s':s>=60?`${Math.floor(s/60)}m ${Math.floor(s%60)}s`:`${Math.max(0,Math.floor(s))}s`;
// A resumed run has a new started time, but may retain events from the earlier attempt.
const liveFor=(row:ActivityRecord,task:any)=>!!task.live&&(!task.started||row.time>=task.started);
function eventDuration(start:number|undefined,end:number|undefined,running:boolean,clock:number){
 if(start==null||!Number.isFinite(start))return '';
 const stop=end!=null&&Number.isFinite(end)?end:running?clock:NaN;
 if(!Number.isFinite(stop))return '';
 return formatEventDuration(Math.max(0,stop-start));
}

function Reasoning({row,running,clock,zh}:{row:ActivityRecord,running:boolean,clock:number,zh:boolean}){
 const body=useRef<HTMLDivElement>(null),[track,setTrack]=useState(true);
 const [choice,setChoice]=useState<boolean|null>(null),hasText=!!row.reasoning||!!row.summaries?.length,open=choice??false;
 useEffect(()=>{if(running&&track&&body.current)body.current.scrollTop=body.current.scrollHeight},[row.reasoning,track,running]);
 if(!hasText&&(!running||!row.thinking))return null;
 const thinkingTime=eventDuration(row.thinkingStart,row.thinkingEnd,running,clock);
 return <details className={'agent-reasoning '+(running?'is-active':'')} open={open&&hasText}>
  <summary onClick={e=>{e.preventDefault();if(hasText)setChoice(!open)}}><BrainCircuit size={14}/><span className={running?'status-shimmer':''}>{running?(zh?'正在思考':'Thinking'):(zh?'思考过程':'Reasoning')}</span>{thinkingTime&&<span className="activity-duration">{thinkingTime}</span>}{hasText&&<ChevronDown size={13} className={open?'expanded':''}/>}</summary>
  {hasText&&<div className="reasoning-content" ref={body} onWheel={e=>{if(e.deltaY<0)setTrack(false)}} onScroll={e=>{const el=e.currentTarget;if(el.scrollHeight-el.scrollTop-el.clientHeight<24)setTrack(true)}}>{row.reasoning?<Markdown text={presentReply(row.reasoning,zh?'zh':'en')}/>:row.summaries?.map((s,i)=><Markdown key={i} text={presentReply(s,zh?'zh':'en')}/>)}</div>}
 </details>
}

function plainTool(row:ActivityRecord){
 if(row.type!=='tool'||row.tool==='verify_step'||row.tool==='draw_chemistry')return false;
 return true;
}
function ToolLine({row,task,clock,zh,connectionLost}:{row:ActivityRecord,task:any,clock:number,zh:boolean,connectionLost:boolean}){
 const [open,setOpen]=useState(false);
 const state=liveRecordState(row,liveFor(row,task)),active=state==='running'&&!connectionLost,r=row.result||{};
 const took=eventDuration(row.time,row.end,active,clock);
 const labels:any={running:connectionLost?(zh?'状态待更新':'Status unavailable'):(zh?'进行中':'Running'),complete:'',waiting:zh?'等待':'Waiting',error:zh?'失败':'Failed',interrupted:zh?'已中断':'Interrupted'};
 const summary=toolSummary(row.tool,row.arguments,r,zh);
 const meta=state==='complete'?(took||(zh?'完成':'Done')):(labels[state||'complete']||(zh?'完成':'Done'));
 const search=['search_paths','continue_search'].includes(row.tool||'')&&active&&task.progress;
 const silent=search&&Number(task.progress?.silent_seconds)>15;
 const io={input:row.arguments??null,output:row.error?{error:row.error}:(row.result??null)};
 return <div className={'tool-line '+state}>
  <button type="button" className="tool-line-main" aria-expanded={open} onClick={()=>setOpen(value=>!value)}>
   {active?<LoaderCircle size={13} className="agent-spinner"/>:state==='error'?<AlertCircle size={13}/>:state==='complete'?<Check size={13}/>:<Wrench size={13}/>}
   <span className="tool-line-label">{toolName(row.tool,zh)}</span>
   {summary&&<span className="tool-line-summary">{summary}</span>}
   <span className="tool-line-meta">{meta}{state==='complete'&&took?'':state!=='complete'&&took?` ${took}`:''}</span>
   <ChevronDown size={12} className={open?'expanded':''}/>
  </button>
  {search&&<div className="tool-search-progress"><span>{zh?'已展开':'Expanded'} <b>{Number(search.expanded||0).toLocaleString()}</b></span><span>{zh?'候选路径':'Candidates'} <b>{search.candidate_paths??0}</b></span>{search.depth!==undefined&&<span>{zh?'当前深度':'Depth'} <b>{search.depth}</b></span>}</div>}
  {silent&&<p className="tool-heartbeat">{zh?`仍在搜索，${elapsed(task.progress.silent_seconds)} 没有新的展开状态`:`Still searching. No new expanded state for ${elapsed(task.progress.silent_seconds)}`}</p>}
  {row.error&&<p className="tool-failure">{row.error}</p>}
  {open&&<pre className="tool-raw">{JSON.stringify(io,null,2)}</pre>}
 </div>
}
function ToolActivity({row,task,clock,zh,connectionLost,attempt}:{row:ActivityRecord,task:any,clock:number,zh:boolean,connectionLost:boolean,attempt?:number}){
 const state=liveRecordState(row,liveFor(row,task)),active=state==='running'&&!connectionLost,r=row.result||{};
 const took=eventDuration(row.time,row.end,active,clock);
 if(row.tool==='verify_step')return <VerifyStepActivity row={row} state={state} zh={zh} connectionLost={connectionLost} duration={took} attempt={attempt}/>;
 if(row.tool==='draw_chemistry'){
  const drawing=chatDrawing(r.chemical_drawing);
  if(drawing)return <ChatChemistry drawing={drawing} zh={zh}/>;
  return <p className="chat-chemistry-issue">{zh?'这次未能绘制化学结构。':'Could not draw this chemical structure.'}</p>;
 }
 return <ToolLine row={row} task={task} clock={clock} zh={zh} connectionLost={connectionLost}/>
}
function ToolGroup({rows,task,clock,zh,connectionLost}:{rows:ActivityRecord[],task:any,clock:number,zh:boolean,connectionLost:boolean}){
 const n=rows.length;
 return <details className="tool-group">
  <summary><Wrench size={13}/><span>{zh?`已调用 ${n} 个工具`:`Used ${n} tools`}</span><ChevronDown size={12}/></summary>
  {rows.map(row=><ToolLine key={activityKey(row)} row={row} task={task} clock={clock} zh={zh} connectionLost={connectionLost}/>)}
 </details>
}

export default function ModelActivity({task,lang,clock,compact=false,connectionLost=false,suppressReport=false,followRequest=0,followEnabled=true}:{task:any,lang:Language,clock:number,compact?:boolean,connectionLost?:boolean,suppressReport?:boolean,followRequest?:number,followEnabled?:boolean}){
 const basePhase=task.phase_since<task.started&&['ask','prepare'].includes(task.action)?'model_waiting':task.phase;
 const zh=lang==='zh';
 const {section,end,following,followLatest}=useConversationFollow({compact,live:!!task.live,enabled:followEnabled,request:followRequest,present:!!(task.messages?.length||task.model_events?.length||task.live||task.response?.report||task.drawing_proposal)});
 const events=task.model_events||emptyActivity,messages=task.messages||emptyActivity,cutoff=task.turn_started||task.started||0;
 const records=useMemo(()=>activityRecords(events),[events]);
 const attemptNumbers=new Map(records.filter(r=>r.type==='tool'&&r.tool==='verify_step').map((r,i)=>[r.id,i+1]));
 const timeline=useMemo(()=>activityTimeline(records,messages,text=>presentReply(text,lang)),[records,messages,lang]);
 const current=timeline.filter(r=>r.time>=cutoff);
 const replyPreparing=current.some(r=>r.type==='model'&&r.state==='running'&&liveFor(r,task)&&r.replyPreparing&&!r.pendingTool);
 const phase=replyPreparing&&!['model_tool_preparing','tool','search','review'].includes(basePhase)?'model_reply':basePhase;
 const reportText=presentReply(task.research_report||task.response?.report||'',lang);
 const assistantText=(row:ActivityRecord)=>row.type==='message'&&row.message?.role==='assistant'?row.message.content:row.type==='model'&&!row.pendingTool?row.text:undefined;
 const reportRow=suppressReport&&reportText?[...timeline].reverse().find(row=>presentReply(assistantText(row)||'',lang)===reportText):undefined;
 const latest=events[events.length-1],sinceUpdate=latest?Math.max(0,clock-latest.time):0;
 const stalled=task.live&&!connectionLost&&!!latest&&sinceUpdate>15&&['model_waiting','model_thinking','model_reply'].includes(phase);
 const hasActive=current.some(r=>(r.type==='tool'&&r.tool!=='draw_chemistry'&&r.state==='running'&&liveFor(r,task))||(r.type==='model'&&r.state==='running'&&liveFor(r,task)&&!r.pendingTool&&(!!r.text||(phase==='model_thinking'&&(r.thinking||!!r.reasoning)))));
 const status=task.stop_requested?(zh?'正在停止并保存':'Stopping and saving'):phase==='model_waiting'?(zh?'等待模型返回':'Waiting for model response'):phase==='model_thinking'?(zh?'正在思考':'Thinking'):phase==='model_reply'?(zh?'正在整理回复':'Preparing reply'):phase==='model_tool_preparing'?(task.active_tool==='draw_chemistry'?(zh?'正在准备化学结构':'Preparing chemical structures'):(zh?'正在准备：':'Preparing: ')+toolName(task.active_tool,zh)):phase==='tool'?(task.active_tool==='draw_chemistry'?(zh?'正在绘制化学结构':'Drawing chemical structures'):toolName(task.active_tool,zh)):phase==='search'?(zh?'正在搜索反应路径':'Searching reaction pathways'):phase==='review'?(zh?'正在审阅结果':'Reviewing results'):(zh?'正在处理':'Working');
 function message(m:any,key:string){return <article className={m.role==='user'?'user-message':'model-text legacy-reply'} key={key}><small>{m.role==='user'?(zh?'你':'You'):'PAGenT'}</small>{m.role==='user'?<div>{m.content}</div>:m.legacy?<details className="legacy-transcript"><summary>{zh?'展开历史回复':'Read historical reply'}</summary><Markdown text={presentReply(m.content||'',lang)}/></details>:<Markdown text={presentReply(m.content||'',lang)}/>}</article>}
 function model(row:ActivityRecord){
  const state=liveRecordState(row,liveFor(row,task)),unfinished=state==='interrupted'||state==='error',running=state==='running'&&liveFor(row,task)&&!connectionLost;
  const replyTime=eventDuration(row.replyStart,row.replyEnd,running&&!!row.text,clock);
  const byline=<small>PAGenT{replyTime&&<span className="activity-duration">{replyTime}</span>}</small>;
  return <React.Fragment key={activityKey(row)}>
   <Reasoning row={row} running={running&&!row.text&&!row.pendingTool&&phase==='model_thinking'} clock={clock} zh={zh}/>
   {row.text&&!row.pendingTool&&row!==reportRow&&(unfinished?<details className="model-text interrupted-output"><summary>{zh?'未完成的输出':'Interrupted output'}{replyTime&&<span className="activity-duration">{replyTime}</span>}</summary><Markdown text={presentReply(row.text,lang)}/></details>:<article className={'model-text legacy-reply '+(running?'is-streaming':'')}>{byline}<Markdown text={presentReply(row.text,lang)}/></article>)}
  </React.Fragment>
 }
 if(!messages.length&&!events.length&&!task.live&&!task.response?.report&&!task.drawing_proposal)return null;

 return <section className="model-activity agent-conversation" aria-label={zh?'研究对话':'Research conversation'} ref={section}>
  <div className="conversation-content">
  {!compact&&<div className="conversation-label"><Sparkles size={13}/>PAGenT · {zh?'研究对话':'Research conversation'}</div>}
  <div className="agent-timeline">{(()=>{const nodes:React.ReactNode[]=[];for(let i=0;i<timeline.length;){const row=timeline[i];if(plainTool(row)){let j=i;while(j<timeline.length&&plainTool(timeline[j]))j++;const group=timeline.slice(i,j);nodes.push(group.length>1?<ToolGroup key={activityKey(group[0])} rows={group} task={task} clock={clock} zh={zh} connectionLost={connectionLost}/>:<ToolActivity key={activityKey(group[0])} row={group[0]} task={task} clock={clock} zh={zh} connectionLost={connectionLost}/>);i=j;continue}if(row!==reportRow)nodes.push(row.type==='message'?message(row.message,activityKey(row)):row.type==='tool'?<ToolActivity key={activityKey(row)} row={row} task={task} clock={clock} zh={zh} connectionLost={connectionLost} attempt={attemptNumbers.get(row.id)}/>:model(row));i++}return nodes})()}</div>
  {!task.live&&task.status==='drawing_proposed'&&task.drawing_proposal&&(!task.drawing_proposal.explanation||!messages.some((m:any)=>m.role==='assistant'&&presentReply(m.content||'',lang)===presentReply(task.drawing_proposal.explanation,lang)))&&<article className="model-text drawing-result"><small>PAGenT</small><p>{zh?'结构修改草稿已生成，请查看画布。':'The revised structure is ready on the canvas.'}</p><Markdown text={presentReply(task.drawing_proposal.explanation||'',lang)}/></article>}
  {!task.live&&['paused','interrupted'].includes(task.status)&&<p role="status">{zh?'本轮已停止，进度已保存。':'This run stopped; progress is saved.'}</p>}
  {!suppressReport&&!compact&&!task.live&&task.response?.report&&!current.some(row=>presentReply(assistantText(row)||'',lang)===presentReply(task.response.report,lang))&&<article className="model-text legacy-reply"><Markdown text={presentReply(task.response.report,lang)}/></article>}
  {task.live&&!connectionLost&&(!hasActive||stalled)&&<div className="agent-live-status" role="status" aria-live="polite"><span className="status-orbit"><i/></span><div><strong className="status-shimmer">{status}</strong><small>{elapsed(Math.max(0,clock-Math.max(task.phase_since||0,task.started||clock)))}{stalled?(zh?` · 暂时没有新输出（${elapsed(sinceUpdate)}）`:` · No new output yet (${elapsed(sinceUpdate)})`):''}</small></div><span className="live-wave"><i/><i/><i/></span></div>}
  {!task.live&&task.status==='api_limit_reached'&&<p role="status">{zh?'本轮已达到模型调用次数限制，进度已保存。可选择继续处理。':'This run reached its model-call limit. Progress is saved; choose Continue to proceed.'}</p>}
  {task.error&&<div className="error-card" role="alert"><div><p>{task.recovery_action==='review'?(zh?'搜索结果已保存，审阅尚未完成，可重试审阅。':'Search results are saved; retry the incomplete review.'):(zh?'本轮处理未完成，可以查看原因后继续。':'This run is incomplete; inspect the reason before continuing.')}</p><details><summary>{zh?'查看原因':'View reason'}</summary><p>{friendlyError(task.error,zh)}</p></details></div></div>}
  <div ref={end} className="conversation-end" aria-hidden="true"/>
  </div>
  {compact&&!following&&task.live&&<button className="follow-output" onClick={followLatest}><ArrowDown size={13}/>{zh?'回到最新':'Jump to latest'}</button>}
 </section>
}
