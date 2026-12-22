export type ActivityRecord={type:'model'|'tool'|'message',id:string,time:number,end?:number,thinkingStart?:number,thinkingEnd?:number,replyStart?:number,replyEnd?:number,state?:string,text?:string,reasoning?:string,summaries?:string[],thinking?:boolean,replyPreparing?:boolean,tool?:string,pendingTool?:string,arguments?:any,result?:Record<string,any>,error?:string,message?:any};
export function formatEventDuration(seconds:number){
 const value=Math.max(0,Number(seconds)||0);
 if(value<60){
  if(value<10){
   const tenths=Math.round(value*10)/10;
   if(tenths>=60)return formatEventDuration(tenths);
   return (Number.isInteger(tenths)?String(tenths):tenths.toFixed(1))+'s';
  }
  const whole=Math.round(value);
  if(whole>=60)return formatEventDuration(whole);
  return whole+'s';
 }
 if(value<3600){
  const total=Math.round(value);
  if(total>=3600)return formatEventDuration(total);
  return `${Math.floor(total/60)}m ${total%60}s`;
 }
 const total=Math.round(value),h=Math.floor(total/3600),m=Math.floor((total%3600)/60),s=total%60;
 return `${h}h ${String(m).padStart(2,'0')}m ${String(s).padStart(2,'0')}s`;
}
// A pending proposal can survive an upgrade of the workspace.
export function pendingStep(status?:string){
 return status==='waiting_for_commit'||status==='waiting_for_rearrangement_decision';
}
const toolLabels:Record<string,[string,string]>={
 define_material:['定义材料','Define material'],
 define_explicit_context:['定义结构','Define structure'],
 request_user_decision:['请求确认','Ask to confirm'],
 build_search_task:['构建搜索任务','Build search task'],
 review_paths:['审阅路径','Review pathways'],
 search_paths:['搜索路径','Search pathways'],
 continue_search:['继续搜索','Continue search'],
 search_gap:['局部搜索','Search a local gap'],
 define_structure:['建立物料池','Establish the material pool'],
 expand_chain:['展开链段','Expand the chain'],
 supplement_pool:['补充物料','Supplement the pool'],
 check_steps:['核验步骤','Check a step'],
 commit_step:['提交反应步骤','Commit step'],
 decide_rearrangement:['电子重排决定','Decide rearrangement'],
 withdraw_steps:['撤回步骤','Withdraw steps'],
 verify_step:['核验步骤','Check a step'],
 confirm_path:['核对路径','Confirm path'],
 catalog:['查看材料库','Open the catalog'],
 inspect_structure:['查看结构','Inspect structure'],
 inspect_paths:['查看路径','Inspect pathways'],
 inspect_current_mixture:['查看混合物','Inspect the mixture'],
 inspect_tool_receipt:['查看回执','Read a receipt'],
 confirm_task:['确认任务','Confirm the task'],
 confirm_material:['确认材料','Confirm the material'],
 propose_drawing_edit:['修改结构','Edit the structure'],
 resolve_drawn_structure:['核对连接','Resolve connections'],
 use_drawn_structure:['采用结构','Use the drawing'],
 submit_mechanism:['提交机理','Submit the mechanism'],
 report_infeasible:['报告无法完成','Report not achievable'],
 select_intermediate:['选择中间体','Select an intermediate'],
 propose_added_rule:['提议规则','Propose a rule'],
 web_search:['检索资料','Search sources'],write_draft:['写入草稿','Write draft'],
 web_fetch:['打开网页','Open a page'],
 list_sessions:['列出历史对话','List conversations'],
 read_session:['读取历史对话','Read a conversation'],
 read_source:['阅读来源','Read a source'],
};
export function toolName(name:string|undefined,zh=false){
 if(!name)return zh?'工具':'Tool';
 return toolLabels[name]?.[zh?0:1]||(zh?'工具':'Tool');
}
function clip(value:unknown,limit=48){
 const text=typeof value==='string'?value.trim():typeof value==='number'||typeof value==='boolean'?String(value):'';
 if(!text)return '';
 return text.length>limit?text.slice(0,limit-1)+'…':text;
}
export function toolSummary(tool:string|undefined,args:any,result:any,zh:boolean){
 const a=args&&typeof args==='object'&&!Array.isArray(args)?args:{};
 const r=result&&typeof result==='object'?result:{};
 if(tool==='define_material'||tool==='define_explicit_context')return clip(a.name)||clip(a.repeat_smiles)||clip(a.mapped_smiles);
 if(tool==='request_user_decision')return clip(a.question||r.question,64);
 if(tool==='build_search_task'){
  const material=clip(a.material,24),target=clip(a.target_name||a.target_smiles,24);
  return [material,target].filter(Boolean).join(zh?' → ':' → ');
 }
 if(tool==='review_paths'){
  const ranks=Array.isArray(a.selected_ranks)?a.selected_ranks:Array.isArray(r.selected_ranks)?r.selected_ranks:[];
  return ranks.length?(zh?`路径 ${ranks.join('、')}`:`Path ${ranks.join(', ')}`):'';
 }
 if(tool==='search_paths'||tool==='continue_search'||tool==='search_gap'){
  if(typeof r.path_count==='number')return r.path_count?(zh?`${r.path_count} 条候选`:`${r.path_count} candidate${r.path_count===1?'':'s'}`):(zh?'未命中':'No hit');
  return clip(a.target_smiles);
 }
 if(tool==='propose_drawing_edit'){
  if(r.status==='drawing_working')return zh?'画布已更新':'Canvas updated';
  if(r.status==='drawing_proposed')return zh?'结构修改草稿已生成':'The structure edit draft was generated';
 }
 if(tool==='expand_chain'&&r.added?.sample_id&&!r.step_withdrawn){
  const label=r.added.residue+' #'+r.added.node;
  return (zh?'展开样本单元 ':'Revealed sample residue ')+label;
 }
 if(tool==='expand_chain'&&r.added?.cell&&!r.step_withdrawn){
  const position=r.added.cell.join(', '),atoms=r.added.atoms.length,ports=r.added.joins.length;
  return zh?`单元 [${position}] · 新增 ${atoms} 个原子，接通 ${ports} 个已有端口`
    :`Cell [${position}] · Added ${atoms} ${atoms===1?'atom':'atoms'}, joined ${ports} existing ${ports===1?'port':'ports'}`;
 }
 if(tool==='define_structure'||tool==='expand_chain'||tool==='supplement_pool'||tool==='withdraw_steps'||tool==='check_steps'||tool==='verify_step'||tool==='commit_step'||tool==='decide_rearrangement'){
  if(r.pool){
   const n=r.n, st=r.status;
   const bit=r.step_withdrawn?(zh?'已撤回':'withdrawn'):pendingStep(st)?(zh?'待提交':'pending commit'):st==='accepted'?(zh?'已接受':'accepted'):st==='rejected'?(zh?'未通过':'rejected'):'';
   const mols=typeof r.pool?.molecule_count==='number'?(zh?`${r.pool.molecule_count} 个分子`:`${r.pool.molecule_count} molecules`):'';
   const decision=r.rearrangement_decision==='none_needed'?(zh?'不需要重排':'none needed'):(r.electron_rearrangement||r.rearrangement_decision==='rearrange')?(zh?'已重排':'rearranged'):'';
   return [bit, decision, typeof n==='number'?`n=${n}`:'', mols].filter(Boolean).join(' ');
  }
 }
 if(tool==='verify_step')return clip(a.step_summary||a.family);
 if(tool==='confirm_path'){
  if(r.limited?.length)return clip((zh?'超出核对上限 ':'Verification limit reached ')+r.limited.join(', '),90);
  if(r.reason_code==='endpoint_context_unknown')return clip((zh?'邻接信息不足 ':'Unknown neighbours ')+(r.unresolved||[]).join(', '),90);
  if(r.across_units?.length&&r.confirmed)return zh?'已跨重复单元核对终点':'Verified across repeat units';
  if(r.reason_code==='endpoint_not_met')return clip((zh?'未满足 ':'Unmet ')+(r.missing||[]).join(', '),90);
  if(!r.confirmed)return zh?'路径未确认':'Path unconfirmed';
  if(r.sample_id&&r.endpoint_verified===true)return zh?'终点在该样本内成立':'Target verified in this sample';
  return r.endpoint_verified===true?(zh?'声明的终点已核对':'Declared endpoint verified'):(zh?'未指定结构终点':'No structural target');
 }
 if(tool==='submit_mechanism')return clip(a.title||a.summary);
 if(tool==='web_search'||tool==='list_sessions')return clip(a.query,64);
 if(tool==='web_fetch')return clip(a.url,64);
 if(tool==='read_session')return clip(a.id,64);
 if(r.question)return clip(r.question,64);
 if(typeof r.path_count==='number')return r.path_count?(zh?`${r.path_count} 条候选`:`${r.path_count} candidates`):(zh?'未命中':'No hit');
 return clip(a.name)||clip(a.question)||'';
}
export function argumentSummary(args:any){
 if(!args||typeof args!=='object'||Array.isArray(args))return '';
 const parts:string[]=[];
 for(const [key,value] of Object.entries(args)){
  if(value==null||value===''||(Array.isArray(value)&&value.length===0))continue;
  let text=typeof value==='string'?value:typeof value==='number'||typeof value==='boolean'?String(value):Array.isArray(value)?String(value.length):'…';
  if(text.length>48)text=text.slice(0,45)+'…';
  parts.push(key+'='+text);
  if(parts.length>=4)break;
 }
 return parts.join('  ');
}
export function activityRecords(events:any[]):ActivityRecord[]{
 const models=new Map<string,ActivityRecord>(),tools=new Map<string,ActivityRecord>();
 const order:ActivityRecord[]=[];
 for(const e of events){
  if(!Number.isFinite(e.time)||typeof e.kind!=='string')continue;
  if(e.kind.startsWith('model_')){
   const id=e.turn||'legacy:'+String(e.time);let row=models.get(id);
   if(!row){row={type:'model',id,time:e.time,state:'running',text:'',reasoning:'',summaries:[]};models.set(id,row);order.push(row)}
   if(e.kind==='model_start'){row.thinking=e.thinking;if(e.thinking)row.thinkingStart=e.time}
   if(e.kind==='model_text'){row.text+=e.text||'';row.replyPreparing=false;if(row.replyStart==null)row.replyStart=e.time;if(row.thinkingStart!=null&&row.thinkingEnd==null)row.thinkingEnd=e.time}
   if(e.kind==='model_reasoning'){row.reasoning+=e.text||'';row.replyPreparing=false;row.thinking=true;if(row.thinkingStart==null)row.thinkingStart=e.time}
   if(e.kind==='model_reply_preparing'){row.replyPreparing=true;if(row.replyStart==null)row.replyStart=e.time;if(row.thinkingStart!=null&&row.thinkingEnd==null)row.thinkingEnd=e.time}
   if(e.kind==='model_tool_preparing'){row.pendingTool=e.tool||'unknown';row.replyPreparing=false;if(row.thinkingStart!=null&&row.thinkingEnd==null)row.thinkingEnd=e.time}
   if(e.kind==='model_complete'){row.text=e.text||row.text;row.summaries=e.summaries||[]}
   if(['model_complete','model_end'].includes(e.kind)&&Array.isArray(e.tools)&&e.tools.length){row.text='';row.pendingTool=e.tools[0]||'unknown';row.replyPreparing=false}
   if(['model_complete','model_end','model_error','model_interrupted'].includes(e.kind)){
    row.end=e.time;row.replyPreparing=false;row.state=e.kind==='model_interrupted'?'interrupted':e.kind==='model_error'?'error':'complete';
    if(Number.isFinite(e.thinking_started))row.thinkingStart=e.thinking_started;
    if(Number.isFinite(e.thinking_ended))row.thinkingEnd=e.thinking_ended;
    if(Number.isFinite(e.reply_started))row.replyStart=e.reply_started;
    if(Number.isFinite(e.reply_ended))row.replyEnd=e.reply_ended;
    if(row.thinkingStart!=null&&row.thinkingEnd==null)row.thinkingEnd=e.time;
    if(row.replyStart!=null&&row.replyEnd==null&&!row.pendingTool)row.replyEnd=e.time;
    if(row.replyStart==null&&!row.pendingTool&&(row.text||e.text)){row.replyStart=row.time;row.replyEnd=e.time}
   }
  }else if(e.kind.startsWith('tool_')){
   const id=e.call_id||'legacy:'+e.tool+':'+e.time;let row=tools.get(id);
   if(!row){row={type:'tool',id,time:e.time,tool:e.tool,state:'running'};tools.set(id,row);order.push(row)}
   if(Number.isFinite(e.started_at))row.time=e.started_at;
   if(e.arguments!==undefined)row.arguments=e.arguments;
   if(e.kind==='tool_end'){row.end=Number.isFinite(e.ended_at)?e.ended_at:e.time;row.state=e.awaiting_user&&e.tool!=='propose_drawing_edit'?'waiting':'complete';row.result=e.result}
   if(e.kind==='tool_error'){row.end=Number.isFinite(e.ended_at)?e.ended_at:e.time;row.state='error';row.error=e.error;row.result=e.result}
  }
 }
 return order.sort((a,b)=>a.time-b.time);
}

export function activityTimeline(records:ActivityRecord[],messages:any[],normalize:(text:string)=>string):ActivityRecord[]{
 // Use the first observed event as the stable anchor. A persisted reply enriches
 // that same row instead of replacing it and reparenting its open details.
 const merged=records.map(row=>({...row}));
 const models=merged.filter(row=>row.type==='model'&&!row.pendingTool);
 const modelsByTurn=new Map(models.map(row=>[row.id,row]));
 const matched=new Set<string>(),persisted:ActivityRecord[]=[];
 let precedingUser=-Infinity,precedingTime=0;
 for(const [index,message] of messages.entries()){
  const dated=Number.isFinite(message.created_at)&&message.created_at>0;
  const time=dated?message.created_at:precedingTime;
  precedingTime=time;
  if(message.role==='user')precedingUser=time;
  if(message.role==='assistant'&&!message.activity_call_id){
   let model=message.activity_turn?modelsByTurn.get(message.activity_turn):undefined;
   if(!message.activity_turn&&dated){
    const text=normalize(message.content||'');
    // Older saves lack a turn ID: match at most one preceding reply in the
    // same user turn, never an identical answer from an earlier turn.
    for(let i=models.length-1;i>=0;i--){
     const row=models[i];
     if(row.time<precedingUser)break;
     if(!matched.has(row.id)&&row.time<=time&&!!row.text&&normalize(row.text)===text){model=row;break;}
    }
   }
   if(model&&!matched.has(model.id)){
    matched.add(model.id);model.text=message.content;continue;
   }
  }
  persisted.push({type:'message',id:message.id||'persisted-'+index,time,message});
 }
 // At an exact timestamp the user message starts the turn; tool/model records
 // otherwise retain their first log appearance order before a same-time reply.
 return [...merged,...persisted].sort((a,b)=>a.time-b.time||
  (a.type==='message'&&b.type==='message'?0:
   Number(b.type==='message'&&b.message?.role==='user')-Number(a.type==='message'&&a.message?.role==='user')));
}

export function activityKey(row:ActivityRecord){return row.type+':'+row.id}
export function liveRecordState(row:ActivityRecord,live:boolean){return row.state==='running'&&!live?'interrupted':row.state}
