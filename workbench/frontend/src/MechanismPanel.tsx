import React,{useEffect,useMemo,useState} from 'react';
import {ArrowRight,PanelRightClose,PanelRightOpen} from 'lucide-react';
import {activityRecords} from './activity';
import {chatDrawing,o2TermLabel,speciesURL} from './ChatChemistry';
import type {Language} from './i18n';
import './mechanism-panel.css';

type Shown={reactants:string[];products:string[];caption?:string;reactantTerms?:Array<string|null>;productTerms?:Array<string|null>};
export type PanelStep={n:number;callId:string;time:number;verified:Shown|null;drawing:Shown|null};

function smilesList(value:unknown){return Array.isArray(value)?value.filter((s):s is string=>typeof s==='string'&&!!s.trim()):[]}

/** Accepted chemical steps of the latest exploration, numbered as accepted_step.
 *  A withdrawn step is not a current step. A drawing the model redrew later is replaced by the later one. */
export function mechanismSteps(events:any[]):PanelStep[]{
 const records=activityRecords(events||[]);
 const segments:Map<number,PanelStep>[]=[];let current=new Map<number,PanelStep>();
 const byCall=new Map<string,PanelStep>();
 const drawings:{time:number;step:string;shown:Shown}[]=[];
 for(const row of records){
  if(row.type!=='tool'||row.state==='error')continue;
  const r:any=row.result||{};
  if(row.tool==='define_structure'&&r.status==='accepted'){if(current.size)segments.push(current);current=new Map();continue}
  if(row.tool==='verify_step'&&r.pool&&r.status==='accepted'&&Number.isInteger(r.accepted_step)){
   if(r.step_withdrawn)continue;
   const n=r.accepted_step;
   const before=smilesList(r.reaction_view?.before),after=smilesList(r.reaction_view?.after);
   const step:PanelStep={n,callId:row.id,time:row.time,verified:before.length||after.length?{reactants:before,products:after,reactantTerms:r.reaction_view?.before_terms,productTerms:r.reaction_view?.after_terms}:null,drawing:null};
   for(const k of [...current.keys()])if(k>=n)current.delete(k);
   current.set(n,step);byCall.set(row.id,step);continue;
  }
  if(row.tool==='withdraw_steps'&&r.status==='accepted'&&Number.isInteger(r.k)){
   for(const n of [...current.keys()])if(n>=r.k)current.delete(n);
   continue;
  }
  if(row.tool==='draw_chemistry'&&r.status==='drawn'&&!r.withdrawn&&typeof r.page_step_call_id==='string'){
   const d=chatDrawing(r.chemical_drawing);
   if(d&&d.kind==='reaction')drawings.push({time:row.time,step:r.page_step_call_id,shown:{reactants:d.reactants,products:d.products,caption:d.caption,reactantTerms:d.reactantTerms,productTerms:d.productTerms}});
  }
 }
 const latest=current.size?current:segments[segments.length-1]||new Map();
 for(const d of drawings.sort((a,b)=>a.time-b.time)){const step=byCall.get(d.step);if(step)step.drawing=d.shown}
 return [...latest.values()].sort((a,b)=>a.n-b.n);
}

const unfinished=new Set(['paused','interrupted','error','needs_attention','api_limit_reached','running']);
export function mechanismReady(task:any,steps:PanelStep[]){
 if(!task||task.live||unfinished.has(task.status)||task.stop_requested)return false;
 if(!steps.length)return false;
 return (task.model_events||[]).some((e:any)=>e?.kind==='tool_end'&&e.tool==='draw_chemistry'&&e.result?.status==='drawn'&&e.result?.chemical_drawing?.kind==='reaction');
}

// The step number is shown once. A caption that already starts with its own step number loses that prefix here.
function captionText(caption?:string){
 return (caption||'').trim().replace(/^(第\s*\d+\s*步|step\s*\d+)\s*[:：.、,，-]?\s*/i,'').trim();
}

function Side({items,label,terms}:{items:string[];label:string;terms?:Array<string|null>}){
 return <div className="mechanism-panel-side"><small>{label}</small><div className="mechanism-panel-species">
  {items.map((smiles,i)=>{const text=o2TermLabel(terms?.[i],smiles);return <React.Fragment key={i+':'+smiles}>{i>0&&<span aria-hidden="true">+</span>}{text?<span className="o2-species">{text}</span>:<img src={speciesURL(smiles)} alt={label+' '+(i+1)+': '+smiles} loading="lazy" decoding="async"/>}</React.Fragment>})}
 </div></div>;
}

export default function MechanismPanel({task,lang}:{task:any;lang:Language}){
 const zh=lang==='zh',id=String(task?.id||'');
 const steps=useMemo(()=>mechanismSteps(task?.model_events||[]),[task?.model_events]);
 const ready=mechanismReady(task,steps);
 const events=task?.model_events||[];
 const completion=id+':'+(task?.finished??events[events.length-1]?.time??'');
 const [open,setOpen]=useState(()=>{try{return localStorage.getItem('pagent-mechanism-panel-'+id)==='open'}catch{return false}});
 // Open by itself once per completed run with a mechanism. Never close by itself.
 useEffect(()=>{
  if(!ready||open)return;
  const key='pagent-mechanism-panel-auto-'+id;
  try{if(localStorage.getItem(key)===completion)return;localStorage.setItem(key,completion);localStorage.setItem('pagent-mechanism-panel-'+id,'open')}catch{}
  setOpen(true);
 },[ready,completion,open,id]);
 useEffect(()=>{document.body.classList.toggle('mechanism-panel-open',open);return()=>document.body.classList.remove('mechanism-panel-open')},[open]);
 function choose(value:boolean){
  try{localStorage.setItem('pagent-mechanism-panel-'+id,value?'open':'closed');if(ready)localStorage.setItem('pagent-mechanism-panel-auto-'+id,completion)}catch{}
  setOpen(value);
 }
 const title=zh?'机理':'Mechanism';
 return <>
  <button type="button" className={'mechanism-panel-toggle'+(open?' is-open':'')} aria-expanded={open} aria-controls="mechanism-panel"
   aria-label={open?(zh?'收起机理面板':'Close the mechanism panel'):(zh?'展开机理面板':'Open the mechanism panel')} onClick={()=>choose(!open)}>
   {open?<PanelRightClose size={16}/>:<PanelRightOpen size={16}/>}<span>{title}</span>{steps.length>0&&<b>{steps.length}</b>}
  </button>
  {open&&<aside id="mechanism-panel" className="mechanism-panel" aria-label={title}>
   <header><h2>{title}</h2><span>{ready?(zh?'已完成':'Finished'):task?.live?(zh?'进行中':'In progress'):(zh?'未完成':'Not finished')}</span></header>
   {!steps.length&&<p className="mechanism-panel-empty">{zh?'这次探索还没有已接受的步骤。':'No accepted step in this exploration yet.'}</p>}
   <ol>{steps.map(step=>{
    const shown=step.drawing||step.verified;
    return <li key={step.callId} className="mechanism-panel-step" data-step={step.n}>
     <h3><span>{zh?`第 ${step.n} 步`:`Step ${step.n}`}</span>{captionText(step.drawing?.caption)&&<em dir="auto">{captionText(step.drawing?.caption)}</em>}</h3>
     {shown?<div className="mechanism-panel-reaction">
      <Side items={shown.reactants} terms={shown.reactantTerms} label={zh?'反应前':'Before'}/>
      <ArrowRight size={20} aria-hidden="true" className="mechanism-panel-arrow"/>
      <Side items={shown.products} terms={shown.productTerms} label={zh?'反应后':'After'}/>
     </div>:<p className="mechanism-panel-empty">{zh?'这一步的结构未记录。':'Structures for this step were not recorded.'}</p>}
     {!step.drawing&&shown&&<small className="mechanism-panel-note">{zh?'核验回执中的结构':'Structures from the check receipt'}</small>}
    </li>})}</ol>
  </aside>}
 </>;
}
