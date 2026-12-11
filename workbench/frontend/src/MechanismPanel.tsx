import React,{useEffect,useMemo,useRef,useState} from 'react';
import {ArrowRight,PanelRightClose,PanelRightOpen} from 'lucide-react';
import {activityRecords} from './activity';
import {chatDrawing,o2TermLabel,speciesURL} from './ChatChemistry';
import type {Language} from './i18n';
import './mechanism-panel.css';
import './structure-viewer.css';
import {PaneResizeHandle} from './panelResize';

const StructureViewer=React.lazy(async()=>{
 // Ketcher's bundled Node helpers read process at load. The production build guards that access; dev does not.
 const root=globalThis as {process?:{env:Record<string,string>}};
 if(root.process===undefined)root.process={env:{}};
 return import('./StructureViewer');
});

class ViewerBoundary extends React.Component<{smiles:string;zh:boolean;onClose:()=>void;children:React.ReactNode},{failed:boolean}>{
 state={failed:false};
 static getDerivedStateFromError(){return {failed:true}}
 render(){
  if(!this.state.failed)return this.props.children;
  const {zh,smiles,onClose}=this.props;
  const title=zh?'查看结构':'View structure';
  return <div className="modal-backdrop structure-viewer-backdrop" onClick={event=>{if(event.target===event.currentTarget)onClose()}}>
   <section className="structure-viewer" role="dialog" aria-modal="true" aria-label={title}>
    <header><h2>{title}</h2><button type="button" onClick={onClose} aria-label={zh?'关闭查看器':'Close the viewer'}>×</button></header>
    <div className="viewer-error" role="alert"><p>{zh?'这个结构无法在查看器中打开。':'This structure cannot be opened in the viewer.'}</p><code>{smiles}</code></div>
   </section>
  </div>;
 }
}

type Shown={reactants:string[];products:string[];caption?:string;reactantTerms?:Array<string|null>;productTerms?:Array<string|null>};
export type PanelStep={n:number;callId:string;time:number;verified:Shown|null;drawing:Shown|null};

function smilesList(value:unknown){return Array.isArray(value)?value.filter((s):s is string=>typeof s==='string'&&!!s.trim()):[]}
function normSmiles(value:string){return value.trim().replace(/:\d+/g,'')}
function speciesBag(shown:Shown|null){
 const bag=new Set<string>();
 if(!shown)return bag;
 for(const raw of [...shown.reactants,...shown.products]){
  for(const part of String(raw).split('.')){
   const s=normSmiles(part);
   if(s)bag.add(s);
  }
 }
 return bag;
}
function equationKey(shown:Shown|null){
 if(!shown)return '';
 const left=shown.reactants.map(normSmiles).filter(Boolean).sort();
 const right=shown.products.map(normSmiles).filter(Boolean).sort();
 return left.length&&right.length?left.join('\n')+'\n>\n'+right.join('\n'):'';
}
function sharedCount(a:Set<string>,b:Set<string>){
 let n=0;for(const x of a)if(b.has(x))n++;return n;
}

/** Accepted chemical steps of the latest exploration, numbered as accepted_step.
 *  A withdrawn step is not a current step. A later drawing of the same step replaces the earlier one.
 *  Same step means: exact equation key first; otherwise the already-drawn step that shares
 *  strictly more reactant/product species than the next undrawn step; otherwise the earliest undrawn step. */
export function mechanismSteps(events:any[]):PanelStep[]{
 const records=activityRecords(events||[]);
 type Seg={steps:Map<number,PanelStep>;drawings:{time:number;shown:Shown}[]};
 const segments:Seg[]=[];let current:Seg={steps:new Map(),drawings:[]};
 for(const row of records){
  if(row.type!=='tool'||row.state==='error')continue;
  const r:any=row.result||{};
  if(row.tool==='define_structure'&&r.status==='accepted'){if(current.steps.size)segments.push(current);current={steps:new Map(),drawings:[]};continue}
  if(row.tool==='verify_step'&&r.pool&&r.status==='accepted'&&Number.isInteger(r.accepted_step)){
   if(r.step_withdrawn)continue;
   const n=r.accepted_step;
   const before=smilesList(r.reaction_view?.before),after=smilesList(r.reaction_view?.after);
   const step:PanelStep={n,callId:row.id,time:row.time,verified:before.length||after.length?{reactants:before,products:after,reactantTerms:r.reaction_view?.before_terms,productTerms:r.reaction_view?.after_terms}:null,drawing:null};
   for(const k of [...current.steps.keys()])if(k>=n)current.steps.delete(k);
   current.steps.set(n,step);continue;
  }
  if(row.tool==='withdraw_steps'&&r.status==='accepted'&&Number.isInteger(r.k)){
   for(const n of [...current.steps.keys()])if(n>=r.k)current.steps.delete(n);
   continue;
  }
  if(row.tool==='draw_chemistry'&&r.status==='drawn'&&!r.withdrawn&&row.arguments?.basis!=='illustration'){
   const d=chatDrawing(r.chemical_drawing);
   if(d&&d.kind==='reaction')current.drawings.push({time:row.time,shown:{reactants:d.reactants,products:d.products,caption:d.caption,reactantTerms:d.reactantTerms,productTerms:d.productTerms}});
  }
 }
 const latest=current.steps.size?current:segments[segments.length-1]||current;
 const list=[...latest.steps.values()].sort((a,b)=>a.n-b.n);
 const matched=new Set<string>();
 for(const d of latest.drawings.slice().sort((a,b)=>a.time-b.time)){
  const key=equationKey(d.shown),species=speciesBag(d.shown);
  let target=key?list.find(s=>equationKey(s.verified)===key):undefined;
  if(!target){
   const undrawn=list.find(s=>!matched.has(s.callId));
   let best:PanelStep|undefined,bestScore=0;
   for(const s of list){
    if(!matched.has(s.callId))continue;
    const verified=speciesBag(s.verified);
    const score=sharedCount(species,verified.size?verified:speciesBag(s.drawing));
    if(score>bestScore){best=s;bestScore=score}
   }
   const undrawnScore=undrawn?sharedCount(species,speciesBag(undrawn.verified)):-1;
   target=(best&&bestScore>0&&(undrawn===undefined||bestScore>undrawnScore))?best:undrawn;
  }
  if(!target)continue;
  target.drawing=d.shown;
  matched.add(target.callId);
 }
 return list;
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

function Side({items,label,terms,onOpen,openLabel}:{items:string[];label:string;terms?:Array<string|null>;onOpen:(smiles:string)=>void;openLabel:string}){
 return <div className="mechanism-panel-side"><small>{label}</small><div className="mechanism-panel-species">
  {items.map((smiles,i)=>{const text=o2TermLabel(terms?.[i],smiles);const name=label+' '+(i+1);return <React.Fragment key={i+':'+smiles}>{i>0&&<span aria-hidden="true">+</span>}{text?<span className="o2-species">{text}</span>:<button type="button" className="mechanism-panel-structure" aria-label={openLabel+': '+smiles} onClick={()=>onOpen(smiles)}><img src={speciesURL(smiles)} alt={name+': '+smiles} loading="lazy" decoding="async"/></button>}</React.Fragment>})}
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
 const viewId=useRef(0);
 const [viewer,setViewer]=useState<{id:number;smiles:string}|null>(null);
 function openStructure(smiles:string){viewId.current+=1;setViewer({id:viewId.current,smiles})}
 return <>
  <button type="button" className={'mechanism-panel-toggle'+(open?' is-open':'')} aria-expanded={open} aria-controls="mechanism-panel"
   aria-label={open?(zh?'收起机理面板':'Close the mechanism panel'):(zh?'展开机理面板':'Open the mechanism panel')} onClick={()=>choose(!open)}>
   {open?<PanelRightClose size={16}/>:<PanelRightOpen size={16}/>}<span>{title}</span>{steps.length>0&&<b>{steps.length}</b>}
  </button>
  {/* Kept mounted while closed so the HTML export can include the mechanism as the panel shows it. */}
  <aside id="mechanism-panel" className="mechanism-panel" aria-label={title} hidden={!open}>
   <PaneResizeHandle edge="mechanism" label={zh?'拖动调整机理面板宽度，双击恢复默认':'Drag to resize the mechanism panel; double-click to reset'}/>
   <header><h2>{title}</h2><span>{ready?(zh?'已完成':'Finished'):task?.live?(zh?'进行中':'In progress'):(zh?'未完成':'Not finished')}</span></header>
   {!steps.length&&<p className="mechanism-panel-empty">{zh?'这次探索还没有已接受的步骤。':'No accepted step in this exploration yet.'}</p>}
   <ol>{steps.map(step=>{
    const shown=step.drawing||step.verified;
    return <li key={step.callId} className="mechanism-panel-step" data-step={step.n}>
     <h3><span>{zh?`第 ${step.n} 步`:`Step ${step.n}`}</span>{captionText(step.drawing?.caption)&&<em dir="auto">{captionText(step.drawing?.caption)}</em>}</h3>
     {shown?<div className="mechanism-panel-reaction">
      <Side items={shown.reactants} terms={shown.reactantTerms} label={zh?'反应前':'Before'} onOpen={openStructure} openLabel={zh?'在查看器中打开':'Open in the viewer'}/>
      <ArrowRight size={20} aria-hidden="true" className="mechanism-panel-arrow"/>
      <Side items={shown.products} terms={shown.productTerms} label={zh?'反应后':'After'} onOpen={openStructure} openLabel={zh?'在查看器中打开':'Open in the viewer'}/>
     </div>:<p className="mechanism-panel-empty">{zh?'这一步的结构未记录。':'Structures for this step were not recorded.'}</p>}
     {!step.drawing&&shown&&<small className="mechanism-panel-note">{zh?'核验回执中的结构':'Structures from the check receipt'}</small>}
    </li>})}</ol>
  </aside>
  {viewer&&<ViewerBoundary key={viewer.id} smiles={viewer.smiles} zh={zh} onClose={()=>setViewer(null)}>
   <React.Suspense fallback={<div className="modal-backdrop structure-viewer-backdrop" role="status"><section className="structure-viewer" aria-label={zh?'查看结构':'View structure'}><p className="viewer-pending">{zh?'正在打开查看器':'Opening the viewer'}</p></section></div>}>
    <StructureViewer smiles={viewer.smiles} lang={lang} onClose={()=>setViewer(null)}/>
   </React.Suspense>
  </ViewerBoundary>}
 </>;
}
