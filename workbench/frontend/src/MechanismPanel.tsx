import React,{useEffect,useRef,useState} from 'react';
import {ArrowRight,PanelRightClose,PanelRightOpen} from 'lucide-react';
import {o2TermLabel,speciesURL} from './ChatChemistry';
import type {Language} from './i18n';
import './mechanism-panel.css';
import './structure-viewer.css';
import {PaneResizeHandle} from './panelResize';

const StructureViewer=React.lazy(()=>import('./StructureViewer'));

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
export type PanelStep={n:number;callId:string;time:number;verified:Shown|null;title:string;summary:string;scheme:string;unpaired?:{before:number[];after:number[]};photo?:{event:string}};

const unfinished=new Set(['paused','interrupted','error','needs_attention','api_limit_reached','running']);
export function mechanismReady(task:any,steps:PanelStep[]){
 if(!task||task.live||unfinished.has(task.status)||task.stop_requested)return false;
 return steps.length>0;
}

function Side({items,label,terms,unpaired,onOpen,openLabel}:{items:string[];label:string;terms?:Array<string|null>;unpaired?:number[];onOpen:(smiles:string,src:string)=>void;openLabel:string}){
 return <div className="mechanism-panel-side"><small>{label}</small><div className="mechanism-panel-species">
  {items.map((smiles,i)=>{
   const text=o2TermLabel(terms?.[i],smiles);
   const src=speciesURL(smiles,null,terms?.[i],unpaired);
   return <span className="mechanism-species-part" key={i+':'+smiles}>
    {i>0&&<span aria-hidden="true">+</span>}
    {text?<span className="o2-species">{text}</span>:<button type="button" className="mechanism-panel-structure"
     aria-label={openLabel+': '+smiles} onClick={()=>onOpen(smiles,src)}>
     <img src={src} alt={label+' '+(i+1)+': '+smiles} loading="lazy" decoding="async"/>
    </button>}
   </span>
  })}
 </div></div>;
}

function Repeat({unit:u,zh}:{unit:any,zh:boolean}){
 return <div>
  {u.connections?(zh?'周期网络单元':'Periodic network cell'):(zh?'重复单元':'Repeat unit')} {u.id}
  {u.cells?.length>0&&(zh?` · 池内共 ${u.cells.length} 个单元`:` · ${u.cells.length} ${u.cells.length===1?'cell':'cells'} in pool`)}
  {u.junction&&<span> · {zh?'单元间键':'Inter-unit bond'} {u.junction}</span>}
  {u.element_counts&&<span> · {zh?'组成':'Composition'} {Object.entries(u.element_counts).map(([element,n])=>
   <React.Fragment key={element}>{element}{Number(n)!==1&&<sub>{String(n)}</sub>}</React.Fragment>)}</span>}
  <code>{u.smiles}</code>
  {u.connections?.map((c:any)=><code key={c.a}>{c.a} → {c.b} [{c.offset.join(', ')}]</code>)}
 </div>
}

type Sample={
 id:string; seed:number; sample_size?:number; component_size?:number; junction_fraction:number;
 backbone?:{ports:string[]; lengths:number[]; cyclic:boolean}|null;
 composition:{name:string;degree:number;count:number}[];
 nodes:{id:number;name:string}[];
};

function MaterialSample({sample,zh}:{sample:Sample;zh:boolean}){
 const {nodes,composition,backbone,sample_size:size,component_size:component}=sample;
 const totals=new Map<string,number>();
 let ports=0;
 for(const {name,degree,count} of composition){
  totals.set(name,(totals.get(name)??0)+count);
  ports+=degree*count;
 }
 const gcd=(a:number,b:number):number=>b?gcd(b,a%b):a;
 const scale=[...totals.values()].reduce(gcd,0);
 const ratio=[...totals].map(([name,n])=>name+' '+(n/scale)).join(' ∶ ');
 const crosslinks=ports/2-(size||0);
 const junctions=Number((sample.junction_fraction*100).toFixed(3))+'%';
 return <details className="mechanism-endpoint sample-facts">
  <summary>{zh?'统计样本':'Statistical sample'} · {nodes.length}{component?' / '+component:''} {zh?'个单元已展开':'residues in view'}</summary>
  <p className="rd-caption">{size
   ? (zh?'连接图在建样时确定，结论仅适用于这一局部样本。':'Connectivity is fixed at setup. Findings apply to this sample only.')
   : (zh?'旧样本保留已登记的邻居，未登记的连接仍未知。':'Archived sample. Only saved neighbours are known.')}</p>
  <dl>
   <dt>{zh?'并入摩尔比':'Mole ratio'}</dt><dd>{ratio}</dd>
   {size&&<><dt>{zh?'抽样规模':'Sample size'}</dt><dd>{size} {zh?'个单元':'residues'}</dd>
    {component&&<><dt>{zh?'起点所在团簇':'Starting component'}</dt><dd>{component} {zh?'个单元':'residues'}</dd></>}
    <dt>{zh?'主链':'Backbone'}</dt><dd>{backbone
      ? (backbone.cyclic?(zh?'环形':'Cyclic'):(zh?'开放片段':'Open segments'))+' · '+backbone.lengths.join(' + ')
      : (zh?'未预设主链':'No preformed chain')}</dd>
    <dt>{backbone?(zh?'交联边':'Crosslinks'):(zh?'配对边':'Paired edges')}</dt><dd>{backbone?crosslinks:ports/2}</dd></>}
   <dt>{zh?'三端及以上':'3+ ports'}</dt><dd>{junctions}</dd>
   <dt>{zh?'随机种子':'Seed'}</dt><dd><code>{sample.seed}</code></dd>
   <dt>{zh?'样本编号':'Sample ID'}</dt><dd><code>{sample.id}</code></dd>
  </dl>
  <div>{zh?'展开顺序':'Reveal order'}<code>{nodes.map(n=>n.name+' #'+n.id).join(' · ')}</code></div>
 </details>;
}

function CheckDetail({check,zh}:{check?:{matched:boolean;broken_bond?:number[];atoms?:number[];before?:number;after?:number;across_units?:boolean};zh:boolean}){
 if(!check)return null;
 const {matched,broken_bond,atoms,before,after,across_units}=check;
 return <div className="rd-caption">
  {matched?(zh?'已命中':'Matched'):(zh?'未核实':'Unverified')}
  {broken_bond&&' · '+(zh?'原键 ':'Original bond ')+broken_bond.join('–')}
  {atoms&&' · '+(zh?'池内原子 ':'Pool atoms ')+atoms.join(', ')}
  {before!=null&&` · ${before} → ${after}`}
  {across_units&&(zh?' · 跨单元':' · Across units')}
 </div>;
}

export default function MechanismPanel({task,lang}:{task:any;lang:Language}){
 const zh=lang==='zh',id=String(task?.id||'');
 const start=task?.research_sources?.start;
 const species=start?.species?.filter((s:any)=>s.smiles)??[];
 const steps:PanelStep[]=task?.mechanism_steps??[];
 const {operations,light,radiation,checks=[],confirmed,endpoint,endpoint_verified,endpoint_quotes={},open_question,assumptions=[],refinement,sample,unresolved=[],limited=[],missing=[],across_units=[],repeat_units=[]}=task?.research_sources??{};
 const status=confirmed
  ? endpoint_verified===true
    ? sample?(zh?'终点在该样本内成立':'Target verified in this sample'):(zh?'声明的终点已核对':'Declared endpoint verified')
    : (zh?'路径已确认 · 未指定结构终点':'Path confirmed · No structural target')
  : missing.length?(zh?'终点未满足':'Target not met')
  : limited.length?(zh?'超出核对上限':'Verification limit reached')
  : unresolved.length?(zh?'邻接信息不足':'Unknown neighbours')
  : task?.live?(zh?'进行中':'In progress'):(zh?'路径未确认':'Path unconfirmed');
 const ready=mechanismReady(task,steps);
 const events=task?.model_events||[];
 const completion=id+':'+(task?.finished??events[events.length-1]?.time??'');
 const [open,setOpen]=useState(()=>{try{return window.innerWidth>=1100&&localStorage.getItem('pagent-mechanism-panel-'+id)==='open'}catch{return false}});
 // Open by itself once per completed run with a mechanism. Never close by itself.
 useEffect(()=>{
  if(!ready||open||window.innerWidth<1100)return;
  const key='pagent-mechanism-panel-auto-'+id;
  try{if(localStorage.getItem(key)===completion)return;localStorage.setItem(key,completion);localStorage.setItem('pagent-mechanism-panel-'+id,'open')}catch{}
  setOpen(true);
 },[ready,completion,open,id]);
 useEffect(()=>{document.body.classList.toggle('mechanism-panel-open',open);return()=>document.body.classList.remove('mechanism-panel-open')},[open]);
 function choose(value:boolean){
  try{localStorage.setItem('pagent-mechanism-panel-'+id,value?'open':'closed');if(ready)localStorage.setItem('pagent-mechanism-panel-auto-'+id,completion)}catch{}
  setOpen(value);
 }
 useEffect(()=>{
  if(!open)return;
  const media=window.matchMedia('(max-width: 900px)');
  const onResize=()=>{if(media.matches)setOpen(false)};
  media.addEventListener('change',onResize);
  return ()=>media.removeEventListener('change',onResize);
 },[open]);
 const title=zh?'机理':'Mechanism';
 const viewId=useRef(0);
 const [viewer,setViewer]=useState<{id:number;smiles:string;src:string}|null>(null);
 const [schemeView,setSchemeView]=useState<string|null>(null);
 function openStructure(smiles:string,src:string){viewId.current+=1;setViewer({id:viewId.current,smiles,src})}
 return <>
  <button type="button" className={'mechanism-panel-toggle'+(open?' is-open':'')} aria-expanded={open} aria-controls="mechanism-panel"
   aria-label={open?(zh?'收起机理面板':'Close the mechanism panel'):(zh?'展开机理面板':'Open the mechanism panel')} onClick={()=>choose(!open)}>
   {open?<PanelRightClose size={16}/>:<PanelRightOpen size={16}/>}<span>{title}</span>{steps.length>0&&<b>{steps.length}</b>}
  </button>
  {/* Kept mounted while closed so the HTML export can include the mechanism as the panel shows it. */}
  <aside id="mechanism-panel" className="mechanism-panel" aria-label={title} hidden={!open}>
   <PaneResizeHandle edge="mechanism" label={zh?'拖动调整机理面板宽度，双击恢复默认':'Drag to resize the mechanism panel; double-click to reset'}/>
   <header><h2>{title}</h2><span>{status}</span></header>
   {species.length>0&&<details className="mechanism-start mechanism-endpoint" open={!steps.length}>
    <summary>{zh?'起始结构':'Starting structures'}<span>{start.name} · {species.length} {zh?'个组分':'components'}</span></summary>
    <Side items={species.map((s:any)=>s.smiles)} terms={species.map((s:any)=>s.term)} unpaired={start.unpaired}
      label={zh?'建池时的实际结构':'Initial material pool'} onOpen={openStructure} openLabel={zh?'查看起始结构':'View starting structure'}/>
    {start.written_smiles&&<div className="rd-caption">{zh?'建池时提交的 SMILES':'Submitted SMILES'}<code>{start.written_smiles}</code></div>}
    {start.repeats.map((u:any)=><Repeat key={u.id} unit={u} zh={zh}/>)}
   </details>}
   {sample&&<MaterialSample sample={sample} zh={zh}/>}
   {!!across_units.length&&<p className="rd-caption">{sample
    ?(zh?'已沿已知连接核对跨单元结构。':'Checked across known material connections.')
    :(zh?'已按声明的重复单元跨边界核对结构。':'Checked across declared repeat boundaries.')}</p>}
   {operations&&operations.steps>0&&<div className="rd-caption">
    {zh?`保留 ${operations.steps} 步反应 · 扩链 ${operations.expansions} 次 · 补料 ${operations.supplies} 次`
        :`${operations.steps} reaction steps · ${operations.expansions} expansions · ${operations.supplies} supplies`}
    <div>{zh?`探索中撤回 ${operations.withdrawals} 次 · 反应核验拒绝 ${operations.rejected_step_checks} 次`
             :`${operations.withdrawals} withdrawals · ${operations.rejected_step_checks} rejected step checks`}</div>
   </div>}
   {radiation&&<p className="rd-caption">{zh
     ?`电离辐射 · 束流输入 ${radiation.incoming_electrons} 个电子，剩余 ${radiation.remaining_electrons} 个游离电子。未计算剂量和产额。`
     :`Ionizing radiation · ${radiation.incoming_electrons} incoming and ${radiation.remaining_electrons} unbound electrons. Dose and yields were not calculated.`}</p>}
   {light&&<p className="rd-caption">{zh
     ?`记录吸光 ${light.recorded} 个光子${light.cap==null?'':'，上限 '+light.cap}。实际吸光与电子态演化未经验证。`
     :`Recorded photon count ${light.recorded}${light.cap==null?'':' of at most '+light.cap}. Absorption and electronic evolution are unverified.`}</p>}
   {(endpoint||open_question||(!start?.repeats?.length&&repeat_units.length>0)||assumptions.length>0)&&<details className="mechanism-endpoint">
    <summary>{zh?'终点依据与建模假设':'Requirements and assumptions'}</summary>
    {!endpoint&&<div>{zh?'未锁定结构终点':'No structural target'}
      {open_question&&<><q>{open_question.quote}</q><div>{open_question.reason}</div></>}
    </div>}
    {Object.entries(endpoint??{}).map(([key,value])=><div key={key}>
     {(zh?{cleaved:'指定原键已断开',formed:'新生结构 · 位置不限',chain:'链上新生结构',free:'游离物种净增',present:'终池存在 · 不要求净增',same:'恢复原结构、数量与已记录的氧气电子态'}
        :{cleaved:'Original bond cleavage',formed:'New motif anywhere',chain:'New motif retained on chain',free:'Net increase in free species',present:'Present at end · no net gain required',same:'Restore graphs, counts and recorded oxygen terms'} as Record<string,string>)[key]}
     {(Array.isArray(value)?value:[value]).map((p,i)=><div key={i}>
      {[endpoint_quotes[key]?.[i]].flat().filter(Boolean).map((quote:string,j:number)=><q key={j}>{quote}</q>)}
      <CheckDetail check={checks.find((c:any)=>c.field===key&&c.index===i+1)} zh={zh}/>
      {typeof p==='string'?<code>{p}</code>:p?.ring_size&&<code>{zh?`${p.ring_size} 元环 · 环内 ${p.path}`:`${p.ring_size}-membered ring · on ring ${p.path}`}</code>}
      {!!p?.from_groups?.length&&<code>{zh?'原子来源':'Atoms from'}　{p.from_groups.join(' + ')}</code>}
     </div>)}
    </div>)}
    {refinement&&[refinement].flat().map((edit,i)=><div key={i}>
     {zh?'纠正前的终点表达':'Before refinement'}<code>{edit.pattern}</code>
     {zh?'原题依据':'Question excerpt'} “{edit.quote}”
    </div>)}
    {assumptions.length>0&&<div>{zh?'建模假设 · 不作为终点条件':'Assumptions · Outside the target check'}
     {assumptions.map((a:string,i:number)=><div key={i}>{a}</div>)}
    </div>}
    {!start?.repeats?.length&&repeat_units.map((u:any)=><Repeat key={u.id} unit={u} zh={zh}/>)}
    {[[zh?'跨单元核实':'Across units',across_units],[zh?'超出核对上限':'Verification limit',limited],[zh?'信息不足':'Unresolved',unresolved.filter((item:string)=>!limited.includes(item))],[zh?'未满足':'Unmet',missing]].map(([label,items])=>
     items.length>0&&<div key={label}>{label}{items.map((item:string)=><code key={item}>{item}</code>)}</div>)}
   </details>}
   {!!steps.length&&<p className="rd-caption">{zh?'图注来自引擎记录的实际结构变化。对话中的机理解释由模型撰写。':'Captions show recorded structural changes. The model explains the mechanism in chat.'}</p>}
   {!steps.length&&<p className="mechanism-panel-empty">{zh?'这次探索还没有已接受的步骤。':'No accepted step in this exploration yet.'}</p>}
   <ol>{steps.map(step=>{
    const shown=step.verified;
    const event=step.photo?.event;
    const scheme=zh?step.scheme?.replace('>Forming<','>形成中<').replace('>Breaking<','>断裂中<'):step.scheme;
    const terms=scheme?[
     ...(shown?.reactantTerms??[]).filter(Boolean).map(t=>(zh?'反应物 ':'Reactant ')+o2TermLabel(t)),
     ...(shown?.productTerms??[]).filter(Boolean).map(t=>(zh?'产物 ':'Product ')+o2TermLabel(t))
    ]:[];
    const symbol=event&&({'photo.absorb':'hν','radiation.excite':zh?'辐射':'rad.','photo.isc':'ISC','photo.relax':zh?'退激':'relax'} as Record<string,string>)[event];
    return <li key={step.callId} className="mechanism-panel-step" data-step={step.n}>
     <h3><span>{zh?`第 ${step.n} 步`:`Step ${step.n}`}</span>{step.title&&<em dir="auto">{step.title}</em>}{terms.length>0&&<em>{terms.join(' · ')}</em>}</h3>
     {scheme?<div className="mechanism-panel-reaction mechanism-panel-scheme"><button type="button" className="mechanism-panel-scheme-button" aria-label={zh?`放大第 ${step.n} 步：反应物 → 成断键示意 → 产物`:`Enlarge step ${step.n}: reactants → transition state → products`} onClick={()=>setSchemeView(scheme)}><img src={'data:image/svg+xml;charset=utf-8,'+encodeURIComponent(scheme)} alt={zh?`第 ${step.n} 步：反应物 → 成断键示意 → 产物`:`Step ${step.n}: reactants → transition state → products`} loading="lazy" decoding="async"/></button></div>:shown?<div className="mechanism-panel-reaction">
      <Side items={shown.reactants} terms={shown.reactantTerms} unpaired={step.unpaired?.before} label={zh?'反应前':'Before'} onOpen={openStructure} openLabel={zh?'在查看器中打开':'Open in the viewer'}/>
      <span className="mechanism-event">{symbol&&<span>{symbol}</span>}<ArrowRight size={20} aria-hidden="true" className="mechanism-panel-arrow"/></span>
      <Side items={shown.products} terms={shown.productTerms} unpaired={step.unpaired?.after} label={zh?'反应后':'After'} onOpen={openStructure} openLabel={zh?'在查看器中打开':'Open in the viewer'}/>
     </div>:<p className="mechanism-panel-empty">{zh?'这一步的结构未记录。':'Structures for this step were not recorded.'}</p>}
     {step.summary&&<p className="mechanism-panel-summary" dir="auto">{step.summary}</p>}
    </li>})}</ol>
  </aside>
  {viewer&&<ViewerBoundary key={viewer.id} smiles={viewer.smiles} zh={zh} onClose={()=>setViewer(null)}>
   <React.Suspense fallback={<div className="modal-backdrop structure-viewer-backdrop" role="status"><section className="structure-viewer" aria-label={zh?'查看结构':'View structure'}><p className="viewer-pending">{zh?'正在打开查看器':'Opening the viewer'}</p></section></div>}>
    <StructureViewer smiles={viewer.smiles} src={viewer.src} lang={lang} onClose={()=>setViewer(null)}/>
   </React.Suspense>
  </ViewerBoundary>}
  {schemeView&&<div className="modal-backdrop mechanism-scheme-backdrop" onClick={event=>{if(event.target===event.currentTarget)setSchemeView(null)}} onKeyDown={event=>{if(event.key==='Escape')setSchemeView(null)}}>
   <section className="mechanism-scheme-viewer" role="dialog" aria-modal="true" aria-label={zh?'反应物 → 成断键示意 → 产物':'Reactants → bond changes → products'}>
    <button type="button" className="mechanism-scheme-close" autoFocus onClick={()=>setSchemeView(null)} aria-label={zh?'关闭':'Close'}>×</button>
    <img src={'data:image/svg+xml;charset=utf-8,'+encodeURIComponent(schemeView)} alt={zh?'反应物 → 成断键示意 → 产物':'Reactants → bond changes → products'}/>
   </section>
  </div>}
 </>;
}
