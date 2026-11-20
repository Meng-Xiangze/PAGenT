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
 const order:ActivityRecord[]=[];
 for(const e of events){
  if(!Number.isFinite(e.time)||typeof e.kind!=='string')continue;
  if(e.kind.startsWith('model_')){
   const id=e.turn||'legacy:'+String(e.time);let row=models.get(id);
   if(!row){row={type:'model',id,time:e.time,state:'running',text:'',reasoning:'',summaries:[]};models.set(id,row);order.push(row)}
   if(e.kind==='model_start')row.thinking=e.thinking;
   if(e.kind==='model_text'){row.text+=e.text||'';row.replyPreparing=false}
   if(e.kind==='model_reasoning'){row.reasoning+=e.text||'';row.replyPreparing=false}
   if(e.kind==='model_reply_preparing')row.replyPreparing=true;
   if(e.kind==='model_tool_preparing'){row.pendingTool=e.tool||'unknown';row.replyPreparing=false}
   if(e.kind==='model_complete'){row.text=e.text||row.text;row.summaries=e.summaries||[]}
   if(['model_complete','model_end'].includes(e.kind)&&Array.isArray(e.tools)&&e.tools.length){row.text='';row.pendingTool=e.tools[0]||'unknown';row.replyPreparing=false}
   if(['model_complete','model_end','model_error','model_interrupted'].includes(e.kind)){row.end=e.time;row.replyPreparing=false;row.state=e.kind==='model_interrupted'?'interrupted':e.kind==='model_error'?'error':'complete'}
  }else if(e.kind.startsWith('tool_')){
   const id=e.call_id||'legacy:'+e.tool+':'+e.time;let row=tools.get(id);
   if(!row){row={type:'tool',id,time:e.time,tool:e.tool,state:'running'};tools.set(id,row);order.push(row)}
   if(e.arguments!==undefined)row.arguments=e.arguments;
   if(e.kind==='tool_end'){row.end=e.time;row.state=e.awaiting_user&&e.tool!=='propose_drawing_edit'?'waiting':'complete';row.result=e.result}
   if(e.kind==='tool_error'){row.end=e.time;row.state='error';row.error=e.error;row.result=e.result}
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
