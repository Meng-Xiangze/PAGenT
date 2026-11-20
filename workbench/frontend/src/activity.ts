export type ActivityRecord={type:'model'|'tool'|'message',id:string,time:number,end?:number,state?:string,text?:string,reasoning?:string,summaries?:string[],thinking?:boolean,replyPreparing?:boolean,tool?:string,pendingTool?:string,arguments?:any,result?:Record<string,any>,error?:string,message?:any};
export function toolName(name:string|undefined,_zh?:boolean){return name||'tool'}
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
   if(e.arguments!==undefined)row.arguments=e.arguments;
   if(e.kind==='tool_end'){row.end=e.time;row.state=e.awaiting_user&&e.tool!=='propose_drawing_edit'?'waiting':'complete';row.result=e.result}
   if(e.kind==='tool_error'){row.end=e.time;row.state='error';row.error=e.error;row.result=e.result}
  }
 }
 return mergeThinking([...models.values(),...tools.values()].sort((a,b)=>a.time-b.time));
}
function mergeThinking(rows:ActivityRecord[]){
 const out:ActivityRecord[]=[];
 for(const row of rows){
  const prev=out[out.length-1];
  if(prev?.type==='model'&&row.type==='model'&&!prev.text&&!row.text&&!prev.pendingTool&&!row.pendingTool){
   const a=(prev.reasoning||'').trim(),b=(row.reasoning||'').trim();
   if(a&&b&&(a===b||a.includes(b)||b.includes(a))){
    if(b.length>a.length)prev.reasoning=row.reasoning;
    if(row.summaries?.length)prev.summaries=row.summaries;
    prev.end=row.end??prev.end;prev.state=row.state||prev.state;continue;
   }
  }
  out.push(row);
 }
 return out;
}
export function liveRecordState(row:ActivityRecord,live:boolean){return row.state==='running'&&!live?'interrupted':row.state}
