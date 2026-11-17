export type ActivityRecord={type:'model'|'tool'|'message',id:string,time:number,end?:number,state?:string,text?:string,reasoning?:string,summaries?:string[],thinking?:boolean,replyPreparing?:boolean,tool?:string,pendingTool?:string,result?:Record<string,any>,error?:string,message?:any};
export const toolNames:Record<string,[string,string]>={interpret_request:['理解研究需求','Understand request'],catalog:['查询结构与能力','Inspect models'],define_material:['建立结构草稿','Build structure draft'],inspect_structure:['核对当前结构','Inspect current structure'],use_drawn_structure:['使用结构','Use structure'],resolve_drawn_structure:['核对续链连接','Resolve continuation'],propose_drawing_edit:['准备绘图修改','Prepare drawing edit'],confirm_material:['确认材料结构','Confirm structure'],confirm_task:['确认研究任务','Confirm task'],build_search_task:['准备搜索任务','Prepare search'],search_paths:['搜索反应路径','Search pathways'],continue_search:['继续搜索','Continue search'],inspect_paths:['核对路径与物料','Check pathways'],review_paths:['整理研究结果','Review results'],request_user_decision:['需要你补充信息','Needs your input']};
export function toolName(name:string|undefined,zh:boolean){return toolNames[name||'']?.[zh?0:1]||(zh?'执行研究工具':'Run research tool')}
export function activityRecords(events:any[]):ActivityRecord[]{
 const models=new Map<string,ActivityRecord>(),tools=new Map<string,ActivityRecord>();
 for(const e of events){if(!e.time)continue;
  if(e.kind.startsWith('model_')){
   const id=e.turn||'legacy:'+String(e.time);let row=models.get(id);
   if(!row){row={type:'model',id,time:e.time,state:'running',text:'',reasoning:'',summaries:[]};models.set(id,row)}
   if(e.kind==='model_start'){row.time=e.time;row.thinking=e.thinking}
   if(e.kind==='model_text'){row.text+=e.text||'';row.replyPreparing=false}
   if(e.kind==='model_reasoning'){row.reasoning+=e.text||'';row.replyPreparing=false}
   if(e.kind==='model_reply_preparing')row.replyPreparing=true;
   if(e.kind==='model_tool_preparing'){row.pendingTool=e.tool||'unknown';row.replyPreparing=false}
   if(e.kind==='model_complete'){row.text=e.text||'';row.summaries=e.summaries||[]}
   if(['model_complete','model_end'].includes(e.kind)&&Array.isArray(e.tools)&&e.tools.length){row.text='';row.pendingTool=e.tools[0]||'unknown';row.replyPreparing=false}
   if(['model_complete','model_end','model_error','model_interrupted'].includes(e.kind)){row.end=e.time;row.replyPreparing=false;row.state=e.kind==='model_interrupted'?'interrupted':e.kind==='model_error'?'error':'complete'}
  }else if(e.kind.startsWith('tool_')){
   const id=e.call_id||'legacy:'+e.tool+':'+e.time;let row=tools.get(id);
   if(!row){row={type:'tool',id,time:e.time,tool:e.tool,state:'running'};tools.set(id,row)}
   if(e.kind==='tool_end'){row.end=e.time;row.state=e.awaiting_user?'waiting':'complete';row.result=e.result}
   if(e.kind==='tool_error'){row.end=e.time;row.state='error';row.error=e.error}
  }
 }
 return [...models.values(),...tools.values()].sort((a,b)=>a.time-b.time);
}
export function liveRecordState(row:ActivityRecord,live:boolean){return row.state==='running'&&!live?'interrupted':row.state}
