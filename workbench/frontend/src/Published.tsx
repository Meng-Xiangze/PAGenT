import React,{useEffect,useState} from 'react'
import {ArrowLeft,ChevronLeft,ChevronRight} from 'lucide-react'
import type {Service} from './ResearchDesk'
import Markdown from './Markdown'
import MechanismPanel from './MechanismPanel'
import {LocalResult,labels as jobLabels} from './Calculations'
import {usePaneWidths} from './panelResize'

function clock(seconds:number){
 const whole=Math.round(seconds)
 return [Math.floor(whole/60),whole%60].map(x=>String(x).padStart(2,'0')).join(':')
}

type Measurement={title:string;reference:string;chemical_steps:string;absorptions:string;attempts:string}
type Entry={number:string;question:string;metrics?:Measurement}

function matchLabel(key:string,zh:boolean){
 const labels:Record<string,[string,string]>={matched:['结构命中','Matched'],missing:['结构未命中','Unmatched'],
  unresolved:['邻域待核','Unresolved'],'no steps':['无保留步骤','No retained steps'],control:['对照题','Control']}
 return labels[key]?.[zh?0:1]??key
}
function activity(m:Measurement,zh:boolean){
 return zh?`化学步骤 ${m.chemical_steps} · 吸光 ${m.absorptions} 次 · DFT ${m.attempts} 次`:
  `Chemical steps ${m.chemical_steps} · Absorptions ${m.absorptions} · DFT attempts ${m.attempts}`
}

function Index({items,zh,version}:{items:Entry[],zh:boolean,version:string}){
 const [query,search]=useState('')
 const [kind,filter]=useState('')
 const kinds=[...new Set(items.flatMap(x=>x.metrics?[x.metrics.reference]:[]))]
 const terms=query.toLowerCase().trim().split(/\s+/)
 const shown=items.filter(x=>{
  if(kind&&x.metrics?.reference!==kind)return false
  const text=[x.number,x.question,x.metrics?.title??''].join(' ').toLowerCase()
  return terms.every(t=>text.includes(t))
 })
 const prompt=zh?'搜索题号、材料或题目':'Search number, material or question'
 return <div className="desk rd-record"><main className="rd-case rd-index">
  <nav><a href="?view=history"><ArrowLeft size={16}/>{zh?'任务历史':'History'}</a></nav>
  <p className="rd-muted">PAGenT {version} · DeepSeek Flash low</p>
  <h1>{zh?'公开盲测记录':'Published studies'}</h1>
  <p className="rd-caption">{zh?'每题保留首次会话。结构命中只表示终池符合离线查询。':'Each case retains the first session. A match refers to the offline structure query.'}</p>
  <div className="rd-find">
   <input type="search" aria-label={prompt} placeholder={prompt} value={query} onChange={e=>search(e.target.value)}/>
   {!!kinds.length&&<select aria-label={zh?'筛选离线查询结果':'Filter structural checks'} value={kind} onChange={e=>filter(e.target.value)}>
    <option value="">{zh?'全部结果':'All outcomes'}</option>
    {kinds.map(k=><option key={k} value={k}>{matchLabel(k,zh)}</option>)}
   </select>}
  </div>
  <p role="status" className="rd-caption">{shown.length} / {items.length} {zh?'题':'questions'}</p>
  {shown.map(x=><a className="rd-entry" key={x.number} href={'?case='+x.number}>
   <span>{x.number}</span>
   <div><strong>{x.metrics?.title??x.question}</strong>
    <p>{x.metrics&&activity(x.metrics,zh)}</p></div>
   <small>{x.metrics&&matchLabel(x.metrics.reference,zh)}</small>
  </a>)}
 </main></div>
}

export default function Published({api,number}:{api:Service,number:string}){
 usePaneWidths()
 const [data,set]=useState<any>()
 const [error,fail]=useState('')
 const lang=localStorage.getItem('polymer-language')==='en'?'en':'zh'
 const zh=lang==='zh'
 const index=number==='all'
 useEffect(()=>{
  document.documentElement.lang=lang
  api(index?'/studies':'/studies/'+encodeURIComponent(number)).then(set).catch(e=>fail(e.message))
 },[number,lang,api,index])
 const home=<a href="?view=history" aria-label={zh?'任务历史':'History'} className="rd-link"><ArrowLeft size={16}/>{zh?'任务历史':'History'}</a>
 if(!data)return <main className="rd-case">{home}<p role="status">{error||(zh?'读取记录…':'Loading…')}</p></main>
 if(index)return <Index items={data.items} zh={zh} version={data.version}/>
 const {record:r,numbers,commit,calculations,question,metrics}=data
 const p=r.path,i=numbers.indexOf(number)
 const states:Record<string,string[]>={reported:['已作答','Answered'],needs_attention:['未完成','Incomplete'],not_achievable:['模型判断不可达','Deemed infeasible by the model']}
 const calls=r.turns.flatMap((t:any)=>t.calls)
 const observations=new Set<string>()
 for(const [i,t] of r.turns.entries()){
  if(i+1===r.turns.length)break
  for(const c of t.calls){
   if(c.name!=='evidence')continue
   for(const item of c.receipt.result?.records??[]){
    if(item.state==='computed')observations.add(item.id)
   }
  }
 }
 const task={id:'published-'+commit+'-'+number,finished:commit,status:r.status,
  research_sources:{...p,...r.verification,endpoint_quotes:p.quotes,open_question:r.open_question,
   sample:r.final_pool.sample,repeat_units:r.final_pool.repeat_units,assumptions:r.start.assumptions,
   refinement:r.refinement,start:{...r.start,unpaired:data.initial_unpaired,repeats:r.start.pool.repeat_units||[]}},
  mechanism_steps:p.steps.map((s:any)=>({n:s.step,title:s.title,callId:s.call,summary:s.summary,
   scheme:data.schemes?.[s.step]??'',unpaired:data.unpaired?.[s.step],photo:s.photo,
   verified:s.view&&{reactants:s.view.before,products:s.view.after,reactantTerms:s.view.before_terms,productTerms:s.view.after_terms}}))}
 return <div className="desk rd-record">
  <MechanismPanel task={task} lang={lang}/>
  <main className="rd-case">
   <nav><a href="?case=all" aria-label={zh?'全部题目':'All questions'}><ArrowLeft size={16}/>{zh?'全部题目':'All questions'}</a>
    {i>0&&<a href={'?case='+numbers[i-1]} aria-label={zh?'上一题':'Previous'}><ChevronLeft size={16}/></a>}
    <select aria-label={zh?'原题编号':'Question number'} value={number} onChange={e=>location.search='?case='+e.target.value}>
     {numbers.map((id:string)=><option key={id}>{id}</option>)}
    </select>
    {i+1<numbers.length&&<a href={'?case='+numbers[i+1]} aria-label={zh?'下一题':'Next'}><ChevronRight size={16}/></a>}
   </nav>
   <p className="rd-muted">PAGenT {data.version} · Flash low · {zh?'首答 · 只读':'First answer · Read-only'} · {commit.slice(0,8)}</p>
   <h1>{question}</h1>
   <p className="rd-caption">{states[r.status]?.[zh?0:1]??r.status} · {r.turns.length} {zh?'次请求':'requests'} · {p.steps.length} {zh?'步':'events'} · {clock(r.elapsed_s)}</p>
   {metrics&&<aside className="rd-review">
    <strong>{metrics.title}</strong>
    <span>{zh?'离线结构查询':'Offline structural query'} · {matchLabel(metrics.reference,zh)}</span>
    <p>{activity(metrics,zh)}</p>
   </aside>}
   {r.error&&<p>{r.error}</p>}
   <h2>{r.status==='not_achievable'?(zh?'模型给出的理由':'Reason given by the model'):r.answer?(zh?'首答':'First answer'):(zh?'未确认的输出':'Unconfirmed output')}</h2>
   <Markdown text={r.answer||r.unconfirmed_text||(zh?'未返回文字答复。':'No text returned.')}/>
   <h2>{zh?'本题计算':'Calculations'}</h2>
   {!calculations.length&&<p className="rd-caption">{zh?'本题没有新增计算。':'No new computation for this question.'}</p>}
   {!!observations.size&&<p className="rd-caption">{zh?'首答前已返回的自算结果':'Computed records available before the answer'} · {observations.size}</p>}
   {calculations.map((item:any)=><details key={item.file}>
    <summary>{item.request.template} · {jobLabels[item.state]?.[zh?0:1]??item.state} · {clock(item.finished_s-item.started_s)}
     {item.state==='computed'&&!item.late&&(observations.has(item.job)?(zh?' · 答前查回':' · Retrieved before answer'):(zh?' · 未在答前查回':' · Not retrieved before answer'))}
     {item.late&&(zh?' · 首答后完成':' · Finished after the answer')}</summary>
    <p>{item.request.question}</p>
    {item.state==='computed'?<LocalResult item={item} lang={lang}/>:<p>{item.result.error}</p>}
   </details>)}
   <details><summary>{zh?'查看工具调用与回执':'Tool calls and receipts'} · {calls.length}</summary>
    {calls.map((c:any)=><details key={c.id}>
     <summary><time>{clock(c.finished_s)}</time>　{c.name} · {c.receipt.status||c.receipt.reason_code||'–'} {c.receipt.withdrawn&&(zh?' · 已撤回':' · Withdrawn')}</summary>
     {c.wait_s!=null&&<p>{zh?'等待计算':'Waiting for calculation'} · {clock(c.wait_s)}</p>}
     <pre>{c.arguments}</pre><pre>{JSON.stringify(c.receipt,null,2)}</pre>
    </details>)}
   </details>
  </main>
 </div>
}
