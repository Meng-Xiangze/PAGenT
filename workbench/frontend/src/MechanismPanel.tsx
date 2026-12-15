import React,{useEffect,useMemo,useRef,useState} from 'react';
import {ArrowRight,PanelRightClose,PanelRightOpen} from 'lucide-react';
import {activityRecords} from './activity';
import {o2TermLabel,speciesURL} from './ChatChemistry';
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

type Shown={reactants:string[];products:string[];reactantTerms?:Array<string|null>;productTerms?:Array<string|null>};
export type PanelStep={n:number;callId:string;time:number;verified:Shown|null;title:string;summary:string;scheme:string};

function smilesList(value:unknown){return Array.isArray(value)?value.filter((s):s is string=>typeof s==='string'&&!!s.trim()):[]}
function text(value:unknown){return typeof value==='string'?value.trim():''}

/** Accepted chemical steps of the latest exploration, numbered as accepted_step.
 *  The structures are the engine's own verified before/after of each step.
 *  A withdrawn step is not a current step. summarize_step gives a step its title and summary;
 *  it belongs to the accepted step it names (step_call_id), so a withdrawn or replaced step drops it. */
export function mechanismSteps(events:any[]):PanelStep[]{
 const records=activityRecords(events||[]);
 const segments:Map<number,PanelStep>[]=[];let current=new Map<number,PanelStep>();
 for(const row of records){
  if(row.type!=='tool'||row.state==='error')continue;
  const r:any=row.result||{};
  if(row.tool==='define_structure'&&r.status==='accepted'){if(current.size)segments.push(current);current=new Map();continue}
  if(row.tool==='verify_step'&&r.pool&&r.status==='accepted'&&Number.isInteger(r.accepted_step)){
   if(r.step_withdrawn)continue;
   const n=r.accepted_step;
   const before=smilesList(r.reaction_view?.before),after=smilesList(r.reaction_view?.after);
   const scheme=typeof r.transition_scheme_svg==='string'&&r.transition_scheme_svg.includes('<svg')?r.transition_scheme_svg:'';
   const step:PanelStep={n,callId:row.id,time:row.time,verified:before.length||after.length?{reactants:before,products:after,reactantTerms:r.reaction_view?.before_terms,productTerms:r.reaction_view?.after_terms}:null,title:'',summary:'',scheme};
   for(const k of [...current.keys()])if(k>=n)current.delete(k);
   current.set(n,step);continue;
  }
  if(row.tool==='withdraw_steps'&&r.status==='accepted'&&Number.isInteger(r.k)){
   for(const n of [...current.keys()])if(n>=r.k)current.delete(n);
   continue;
  }
  if(row.tool==='summarize_step'&&Number.isInteger(r.step)){
   const step=current.get(r.step);
   if(r.status==='withdrawn'&&step){step.title='';step.summary=''}
   if(r.status==='recorded'&&step&&step.callId===r.step_call_id){step.title=text(r.title);step.summary=text(r.summary)}
  }
 }
 const latest=current.size?current:segments[segments.length-1]||current;
 return [...latest.values()].sort((a,b)=>a.n-b.n);
}

/** True when the last summarize_step receipt confirmed the list and nothing changed after it. */
export function summariesConfirmed(events:any[]):boolean{
 let confirmed=false;
 for(const row of activityRecords(events||[])){
  if(row.type!=='tool'||row.state==='error')continue;
  const r:any=row.result||{};
  if(row.tool==='summarize_step'&&typeof r.confirmed==='boolean')confirmed=r.confirmed;
  else if(['define_structure','withdraw_steps','verify_step'].includes(row.tool||'')&&r.status==='accepted')confirmed=false;
 }
 return confirmed;
}

const unfinished=new Set(['paused','interrupted','error','needs_attention','api_limit_reached','running']);
export function mechanismReady(task:any,steps:PanelStep[]){
 if(!task||task.live||unfinished.has(task.status)||task.stop_requested)return false;
 return steps.length>0;
}

// The step number is shown once. A title that already starts with its own step number loses that prefix here.
function titleText(title?:string){
 return (title||'').trim().replace(/^(第\s*\d+\s*步|step\s*\d+)\s*[:：.、,，-]?\s*/i,'').trim();
}

function Side({items,label,terms,onOpen,openLabel}:{items:string[];label:string;terms?:Array<string|null>;onOpen:(smiles:string)=>void;openLabel:string}){
 return <div className="mechanism-panel-side"><small>{label}</small><div className="mechanism-panel-species">
  {items.map((smiles,i)=>{const text=o2TermLabel(terms?.[i],smiles);const name=label+' '+(i+1);return <React.Fragment key={i+':'+smiles}>{i>0&&<span aria-hidden="true">+</span>}{text?<span className="o2-species">{text}</span>:<button type="button" className="mechanism-panel-structure" aria-label={openLabel+': '+smiles} onClick={()=>onOpen(smiles)}><img src={speciesURL(smiles)} alt={name+': '+smiles} loading="lazy" decoding="async"/></button>}</React.Fragment>})}
 </div></div>;
}

export default function MechanismPanel({task,lang}:{task:any;lang:Language}){
 const zh=lang==='zh',id=String(task?.id||'');
 const steps=useMemo<PanelStep[]>(()=>task?.archived_steps??mechanismSteps(task?.model_events||[]),[task?.archived_steps,task?.model_events]);
 const ready=mechanismReady(task,steps);
 const confirmed=useMemo(()=>summariesConfirmed(task?.model_events||[]),[task?.model_events]);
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
 const [schemeView,setSchemeView]=useState<string|null>(null);
 function openStructure(smiles:string){viewId.current+=1;setViewer({id:viewId.current,smiles})}
 return <>
  <button type="button" className={'mechanism-panel-toggle'+(open?' is-open':'')} aria-expanded={open} aria-controls="mechanism-panel"
   aria-label={open?(zh?'收起机理面板':'Close the mechanism panel'):(zh?'展开机理面板':'Open the mechanism panel')} onClick={()=>choose(!open)}>
   {open?<PanelRightClose size={16}/>:<PanelRightOpen size={16}/>}<span>{title}</span>{steps.length>0&&<b>{steps.length}</b>}
  </button>
  {/* Kept mounted while closed so the HTML export can include the mechanism as the panel shows it. */}
  <aside id="mechanism-panel" className="mechanism-panel" aria-label={title} hidden={!open}>
   <PaneResizeHandle edge="mechanism" label={zh?'拖动调整机理面板宽度，双击恢复默认':'Drag to resize the mechanism panel; double-click to reset'}/>
   <header><h2>{title}</h2><span>{ready?(zh?'已完成':'Finished'):task?.live?(zh?'进行中':'In progress'):(zh?'未完成':'Not finished')}{confirmed&&(zh?'，说明已确认':', summaries confirmed')}</span></header>
   {!!steps.length&&<p className="rd-caption">{zh?'引擎核对结构变化，模型撰写步骤摘要。':'The engine checks structural changes. The model writes the summaries.'}</p>}
   {!steps.length&&<p className="mechanism-panel-empty">{zh?'这次探索还没有已接受的步骤。':'No accepted step in this exploration yet.'}</p>}
   <ol>{steps.map(step=>{
    const shown=step.verified;
    return <li key={step.callId} className="mechanism-panel-step" data-step={step.n}>
     <h3><span>{zh?`第 ${step.n} 步`:`Step ${step.n}`}</span>{titleText(step.title)&&<em dir="auto">{titleText(step.title)}</em>}</h3>
     {step.scheme?<div className="mechanism-panel-reaction mechanism-panel-scheme"><button type="button" className="mechanism-panel-scheme-button" aria-label={zh?`放大第 ${step.n} 步：反应物 → 过渡态 → 产物`:`Enlarge step ${step.n}: reactants → transition state → products`} onClick={()=>setSchemeView(step.scheme)}><img src={'data:image/svg+xml;charset=utf-8,'+encodeURIComponent(step.scheme)} alt={zh?`第 ${step.n} 步：反应物 → 过渡态 → 产物`:`Step ${step.n}: reactants → transition state → products`} loading="lazy" decoding="async"/></button></div>:shown?<div className="mechanism-panel-reaction">
      <Side items={shown.reactants} terms={shown.reactantTerms} label={zh?'反应前':'Before'} onOpen={openStructure} openLabel={zh?'在查看器中打开':'Open in the viewer'}/>
      <ArrowRight size={20} aria-hidden="true" className="mechanism-panel-arrow"/>
      <Side items={shown.products} terms={shown.productTerms} label={zh?'反应后':'After'} onOpen={openStructure} openLabel={zh?'在查看器中打开':'Open in the viewer'}/>
     </div>:<p className="mechanism-panel-empty">{zh?'这一步的结构未记录。':'Structures for this step were not recorded.'}</p>}
     {step.summary&&<p className="mechanism-panel-summary" dir="auto">{step.summary}</p>}
    </li>})}</ol>
  </aside>
  {viewer&&<ViewerBoundary key={viewer.id} smiles={viewer.smiles} zh={zh} onClose={()=>setViewer(null)}>
   <React.Suspense fallback={<div className="modal-backdrop structure-viewer-backdrop" role="status"><section className="structure-viewer" aria-label={zh?'查看结构':'View structure'}><p className="viewer-pending">{zh?'正在打开查看器':'Opening the viewer'}</p></section></div>}>
    <StructureViewer smiles={viewer.smiles} lang={lang} onClose={()=>setViewer(null)}/>
   </React.Suspense>
  </ViewerBoundary>}
  {schemeView&&<div className="modal-backdrop mechanism-scheme-backdrop" onClick={event=>{if(event.target===event.currentTarget)setSchemeView(null)}} onKeyDown={event=>{if(event.key==='Escape')setSchemeView(null)}}>
   <section className="mechanism-scheme-viewer" role="dialog" aria-modal="true" aria-label={zh?'反应物 → 过渡态 → 产物':'Reactants → transition state → products'}>
    <button type="button" className="mechanism-scheme-close" autoFocus onClick={()=>setSchemeView(null)} aria-label={zh?'关闭':'Close'}>×</button>
    <img src={'data:image/svg+xml;charset=utf-8,'+encodeURIComponent(schemeView)} alt={zh?'反应物 → 过渡态 → 产物':'Reactants → transition state → products'}/>
   </section>
  </div>}
 </>;
}
