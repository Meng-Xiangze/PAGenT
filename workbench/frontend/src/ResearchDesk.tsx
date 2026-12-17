import React,{useEffect,useRef,useState} from 'react'
import {CircleHelp,ArrowLeft,BookOpen,Check,ChevronRight,ClipboardCopy,ExternalLink,FlaskConical,Search,X,Atom,FileText,LoaderCircle} from 'lucide-react'
import type {Language} from './i18n'
import {EnergyTable, type EnergyRow, LocalResult, RequestDialog, type RecordItem} from './Calculations'

export type Card={zh:string,en:string,doi?:string,template:string,method?:string,location:string,source?:string}
export type Cards=Record<string,Card>
export type Library={enabled:boolean,notes:boolean,cards:Cards,model:string,effort:string,rule_count:number,catalog:boolean}
export type Service=<T=any>(url:string,method?:string,data?:any)=>Promise<T>
type Props={lang:Language,api:Service}
export function Modal({title,close,children}:{title:string,close:()=>void,children:React.ReactNode}){
 const ref=useRef<HTMLDialogElement>(null)
 useEffect(()=>{const d=ref.current!;d.showModal();return()=>d.close()},[])
 return <dialog className="rd-modal" aria-label={title} ref={ref} onCancel={e=>{e.preventDefault();close()}}
  onClick={e=>{if(e.target===e.currentTarget)close()}}><div>
  <header><h2>{title}</h2><button aria-label={document.documentElement.lang==='zh'?'关闭':'Close'} onClick={close}><X size={19}/></button></header>
  {children}</div></dialog>
}

export function Guide({lang}:{lang:Language}){
 const [show,set]=useState(false),zh=lang==='zh'
 const title=zh?'怎样提问':'Writing a question'
 return <><button className="rd-help" type="button" title={title} aria-label={title} onClick={()=>set(true)}><CircleHelp size={17}/></button>
 {show&&<Modal title={title} close={()=>set(false)}><div className="rd-guide">
  <h3>{zh?'起始材料和结构':'Starting material'}</h3><p>{zh?'可以直接写材料名、粘贴 SMILES，或在画布中绘结构。若链端、缺陷或已有自由基很重要，请指出位置。':'Name the polymer, paste SMILES, or draw a structure. Identify any relevant end groups, defects or pre-existing radicals.'}</p>
  <h3>{zh?'反应条件':'Conditions'}</h3><p>{zh?'说明温度、光照、氧气、水分和添加物。空气可以供氧，单写空气没有指定水源。请注明哪些物种可持续补充。':'Include heat, light, oxygen, moisture and additives. Air supplies oxygen. Specify water and which species can be replenished.'}</p>
  <h3>{zh?'想解释什么':'What would you like to explain?'}</h3><p>{zh?'产物可以留空。若关心某个中间体、某根键或特定位置，请写清楚。引擎逐步核对结构变化，机理的可信度仍需结合条件和证据判断。':'Products are optional. Specify any required intermediate, bond or site. The engine checks structural changes. Assess plausibility separately using conditions and evidence.'}</p>
 </div></Modal>}</>
}

function DOI({value}:{value?:string}){
 return value&&/^10\.\d{4,9}\/\S+$/.test(value)?<a className="rd-doi" target="_blank" rel="noreferrer" href={'https://doi.org/'+value}>{value}<ExternalLink size={13}/></a>:null
}
function split(card:Card,lang:Language){
 const [label,...rest]=card[lang].split(/[|｜]/)
 return rest.length?[label.trim(),rest.join(' ').trim()]:['',label]
}
const titles:Record<string,string[]>={
 ROO_intra_Hshift:['过氧自由基链内夺氢','Intrachain H abstraction'],
 ROO_RH_Habs:['过氧自由基夺取烷烃氢','Alkane H abstraction'],
 acid_hydrolysis_ester:['酯的酸催化水解','Acidic ester hydrolysis'],
 base_hydrolysis_ester:['酯的碱性水解','Alkaline ester hydrolysis'],
 acid_hydrolysis_amide:['酰胺的酸催化水解','Acidic amide hydrolysis'],
 R_O2_addition:['烷基自由基加氧','Alkyl radical capture of oxygen'],
 cage_R_HOO_recomb:['自由基对复合','Radical pair recombination'],
 acyl_O2:['酰基自由基加氧','Acyl radical addition to oxygen'],
 SET_O2:['向氧气转移电子','Electron transfer to oxygen'],
 ROOH_OO_homolysis:['氢过氧化物均裂','Hydroperoxide homolysis'],
 'intramolecular proton transfer from carboxylic acid to nitrile':['羧酸与腈的分子内质子转移','Intramolecular acid–nitrile proton transfer']
}
function nameOf(card:Card,lang:Language){return titles[card.template]?.[lang==='zh'?0:1]||card.template}
type Finding={energies?:EnergyRow[],energy_source?:string,conditions_evidence?:string,temperature?:string,spin?:{value:string},optional?:{zpe_scale:string,standard_state:string,ts_verification:string,uncertainty:string},template_scope?:{scope?:string},system?:string,phase_solvent?:string,method?:{string?:string},barrier?:{qty:string,value:string,reference_point:string},reference?:{authors:string,year:string,doi:string,journal:string}}
type Entry={id:string,template:string,template_example:string,group:string,findings:Finding[]}
function FullEntry({row,lang}:{row:Entry,lang:Language}){
 const zh=lang==='zh'
 return <><h2>{row.template}</h2><p className="rd-muted">{row.template_example}</p>
 {!row.findings?.length&&<p>{zh?'这类反应暂缺可用计算资料。':'No calculation available for this reaction yet.'}</p>}
 {row.findings?.map((f,i)=><section className="rd-finding" key={i}><h4>{zh?'来源 ':'Source '}{i+1}</h4>
 <p>{f.reference?.authors} · {f.reference?.journal} {f.reference?.year}</p><DOI value={f.reference?.doi}/>
 <dl>{[[zh?'计算体系':'System',f.system],[zh?'物理量':'Quantity',f.barrier?.qty],[zh?'原值':'Value',f.barrier?.value],[zh?'参照':'Reference',f.barrier?.reference_point],[zh?'计算方法':'Method',f.method?.string],[zh?'零点校正因子':'ZPE factor',f.optional?.zpe_scale],[zh?'适用范围':'Scope',f.template_scope?.scope]].map(([label,value])=>value&&value!=='—'?<div key={label}><dt>{label}</dt><dd>{value}</dd></div>:null)}</dl>
 <EnergyTable rows={f.energies} zh={zh}/>
 <details className="rd-basis"><summary>{zh?'条件与依据':'Conditions and evidence'}</summary>
  <p>{[f.temperature,f.phase_solvent,f.spin?.value,f.optional?.standard_state].filter(x=>x&&x!=='未注明').join(' · ')||'—'}</p>
  <p>{[f.optional?.ts_verification,f.conditions_evidence,f.optional?.uncertainty].filter(x=>x&&x!=='未注明').join(' · ')||(zh?'暂无验证过程记录':'No verification documented')}</p>
  {f.energy_source&&<a href={f.energy_source} target="_blank" rel="noreferrer">{zh?'查看补充材料':'Supporting information'}</a>}
 </details></section>)}</>
}

export function LibraryPage({lang,api,library}:{library?:Library}&Props){
 const zh=lang==='zh'
 const [mode,tab]=useState<'cards'|'catalog'|'inbox'>('cards')
 const [filter,set]=useState(''),[active,select]=useState(''),[expanded,expand]=useState(false)
 const [catalog,load]=useState<Entry[]>([]),[inbox,update]=useState<RecordItem[]>([])
 const [err,error]=useState(''),[request,open]=useState(false),[detail,show]=useState<RecordItem>()
 const [loading,busy]=useState(false),[revision,refresh]=useState(0)
 useEffect(()=>{
  let done=false;error('')
  if(mode==='cards'){busy(false);return}
  busy(true)
  const loadItems=mode==='catalog'?api<Entry[]>('/research-library/catalog').then(r=>{if(!done)load(r)}):
   api('/calculations').then(r=>{if(!done)update(r.records.filter((j:RecordItem)=>j.action!=='compute'))})
  loadItems.catch(e=>{if(!done)error(e.message)}).finally(()=>{if(!done)busy(false)})
  return()=>{done=true}
 },[mode,revision])
 const all=mode==='cards'?Object.entries(library?.cards||{}).map(([id,card])=>({id,title:nameOf(card,lang),tag:split(card,lang)[0],data:card as any})):
  mode==='catalog'?catalog.map(r=>({id:r.id,title:r.template,tag:(r.findings?.length||0)+(zh?' 条来源':' sources'),data:r as any})):
  inbox.map(r=>({id:r.id,title:r.template,tag:r.action==='paper'?(zh?'待核实':'Unverified'):(zh?'待查':'Open'),data:r as any}))
 const rows=all.filter(x=>JSON.stringify(x).toLowerCase().includes(filter.toLowerCase().trim()))
 const current=rows.find(r=>r.id===active)||rows[0],card:Card=current?.data
 const local=mode==='cards'&&!!card?.source
 useEffect(()=>{
  let done=false;show(undefined)
  if(current&&(local||mode==='inbox'))api((local?'/research-library/local/':'/calculations/')+current.id)
   .then(r=>{if(!done)show(r)}).catch(e=>{if(!done)error(e.message)})
  return()=>{done=true}
 },[mode,current?.id,local])
 useEffect(()=>{
  if(active&&active===current?.id)document.querySelector('.rd-list button[aria-pressed=true]')?.scrollIntoView({block:'nearest'})
 },[active,current?.id])
 function change(section:typeof mode){tab(section);select('');set('');expand(false)}
 return <main className="rd-page">
  <div className="rd-title"><div><h1>{zh?'计算资料':'Evidence library'}</h1><p>{zh?'按反应查阅适用条件和计算出处。':'Browse calculated reactions, scope and sources.'}</p></div>
   <button className="rd-primary" onClick={()=>open(true)}><FileText size={16}/>{zh?'记一条线索':'Add a lead'}</button></div>
  <div className="rd-tabs">{(['cards','catalog','inbox'] as const).map((id,i)=>
   <button key={id} aria-pressed={mode===id} onClick={()=>change(id)}>{(zh?['机理参考','完整文献库','待查线索']:['Research references','Full catalog','Research leads'])[i]}</button>)}</div>
  <p className="rd-caption">{mode==='cards'?(library?.enabled?(zh?'新研究会读取这些资料。只有同一组对照内的数值可以直接比较。':'Included in new studies. Compare values only within one controlled comparison.'):(zh?'新研究当前未启用参考资料。':'References are currently off for new studies.')):mode==='catalog'?(zh?'完整库供查阅。资料按官能团组织，未全部交给模型。':'The full catalog is in Chinese. Only selected references enter the prompt.'):(zh?'这里的想法和文献尚未核实，不会自动写入机理参考。':'These leads are unverified and stay out of the prompt.')}</p>
  {err&&<p className="rd-alert" role="alert">{err}</p>}
  <div className={'rd-split'+(expanded?' show-detail':'')}>
   <section className="rd-left"><label className="rd-search"><Search size={16}/><input type="search" placeholder={zh?'搜索反应、官能团或 DOI':'Reaction, group or DOI'} value={filter} onChange={e=>set(e.target.value)}/><span>{rows.length}</span></label>
   <div className="rd-list">{rows.map(row=><button key={row.id} aria-pressed={current?.id===row.id} onClick={()=>{select(row.id);expand(true)}}>
    <span><b>{row.title}</b><small>{mode==='cards'?row.id+' · ':''}{row.tag}</small></span><ChevronRight size={15}/></button>)}
    {!rows.length&&<div className="rd-empty">{loading?<LoaderCircle size={18}/>:filter?(zh?'未找到匹配资料':'No results'):mode==='catalog'&&!library?.catalog?(zh?'此安装未包含文献库':'Catalog not bundled'):(zh?'暂无记录':'No records yet')}</div>}</div></section>
   <article className="rd-detail" key={mode+current?.id}>
    <button className="rd-back" onClick={()=>expand(false)}><ArrowLeft size={15}/>{zh?'返回列表':'Back to list'}</button>
    {current&&mode==='cards'&&<>
     <div className="rd-kicker">{local?<Atom size={16}/>:<BookOpen size={16}/>}{current.id} · {current.tag}</div>
     <h2>{current.title}</h2><p className="rd-text">{split(card,lang)[1]}</p>
     {card.doi&&<div className="rd-source"><h4>{zh?'文献出处':'Reference'}</h4><DOI value={card.doi}/><p>{card.location}</p></div>}
     {local&&detail?.result&&<LocalResult item={detail} lang={lang}/>}
     {!local&&library?.catalog&&<button className="rd-link" onClick={()=>{change('catalog');select(card.template);expand(true)}}>{zh?'查看同类反应的计算资料':'Browse related calculations'}<ChevronRight size={15}/></button>}
    </>}
    {current&&mode==='catalog'&&<FullEntry row={current.data} lang={lang}/>}
    {current&&mode==='inbox'&&<><h2>{current.title}</h2><p>{current.data.question}</p>{detail?.request?.theory&&<>
     <DOI value={detail.request.theory.doi}/><p>{detail.request.theory.location}</p><p>{detail.request.theory.system_conditions}</p><EnergyTable rows={detail.request.theory.energies} zh={zh}/><p>{detail.request.theory.method}</p><p>{detail.request.theory.finding_and_reference}</p></>}</>}
   </article>
  </div>
  {request&&<RequestDialog lang={lang} api={api} compute={false} close={()=>open(false)} saved={id=>{open(false);change('inbox');refresh(v=>v+1);select(id);expand(true)}}/>}
 </main>
}

export function Sources({task,lang}:{task:any,lang:Language}){
 const [open,set]=useState(false),zh=lang==='zh',src=task?.research_sources
 if(!src)return null
 const rows=Object.entries(src.cards||{}) as [string,Card][]
 const label=zh?'本次依据':'Study sources'
 const report=task.messages?.filter((m:any)=>m.role==='assistant').at(-1)?.content||''
 const cited=(id:string)=>new RegExp('(^|[^A-Za-z0-9])'+id+'([^A-Za-z0-9]|$)').test(report)
 return <><button title={label} onClick={()=>set(true)}><BookOpen size={15}/>{label}</button>{open&&<Modal title={label} close={()=>set(false)}>
  <div className="rd-guide">
   <div className="rd-kicker"><Check size={15}/>{zh?'已接受 '+src.steps+' 步':src.steps+' accepted steps'}{src.pending&&(zh?' · 另有一步等待确认':' · One provisional step')}</div>
   <p>{zh?'核验覆盖拓扑与电子变化。下面列出会话开始时的资料，标记表示最近一条回复中出现过该行号。':'Checks cover topology and electrons. These references were available at session start. Labels indicate IDs in the latest reply.'}</p>
   {!!src.supplies?.length&&<details><summary>{zh?'本次补入的物料':'Materials added during this study'}</summary>
    <p>{zh?'补料由模型按题设选择，供料条件需单独核对。':'The model chose these additions. Check their availability under the stated conditions.'}</p>
    {src.supplies.map((x:{step:number,smiles:string},i:number)=><p key={i}>{zh?'第 '+x.step+' 步前':'Before step '+x.step}　<code>{x.smiles}</code></p>)}
   </details>}
   {src.notes&&<details><summary>{zh?'当时的专家笔记':'Notes at session start'}</summary><p style={{whiteSpace:'pre-wrap'}}>{src.notes[lang]}</p></details>}
   {!rows.length&&<p>{zh?'本会话没有存档计算资料。':'No reference snapshot for this session.'}</p>}
   {rows.sort(([a],[b])=>Number(cited(b))-Number(cited(a))).map(([id,c])=><details key={id} open={cited(id)}><summary>{id}　{nameOf(c,lang)} {cited(id)&&<em>{zh?'回复提及':'Mentioned'}</em>}</summary><p>{c[lang]}</p><DOI value={c.doi}/></details>)}
   {src.requests?.length>0&&<p>{zh?'本次记录的资料与计算请求':'Requests in this session'}<br/>{src.requests.join(' · ')}</p>}
  </div></Modal>}</>
}
