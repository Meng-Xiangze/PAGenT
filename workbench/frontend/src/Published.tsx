import React,{useEffect,useState} from 'react'
import {ArrowLeft,ChevronLeft,ChevronRight} from 'lucide-react'
import type {Service} from './ResearchDesk'
import Markdown from './Markdown'
import MechanismPanel from './MechanismPanel'
import {LocalResult} from './Calculations'
import {usePaneWidths} from './panelResize'

export default function Published({api,number}:{api:Service,number:string}){
 usePaneWidths()
 const [data,set]=useState<any>()
 const [error,fail]=useState('')
 const lang=localStorage.getItem('polymer-language')==='en'?'en':'zh'
 const zh=lang==='zh'
 useEffect(()=>{
  document.documentElement.lang=lang
  api('/studies/'+encodeURIComponent(number)).then(set).catch(e=>fail(e.message))
 },[number,lang,api])
 const home=<a href="?view=history" className="rd-link"><ArrowLeft size={16}/>{zh?'任务历史':'History'}</a>
 if(!data)return <main className="rd-case">{home}<p role="status">{error||(zh?'读取记录…':'Loading…')}</p></main>
 const {record:r,numbers,commit,calculations,question}=data
 const p=r.path,i=numbers.indexOf(number)
 const task={id:'published-'+commit+'-'+number,finished:commit,status:r.status,
  research_sources:{...p,...r.verification,endpoint_quotes:p.quotes,open_question:r.open_question,
   sample:r.final_pool.sample,repeat_units:r.final_pool.repeat_units,assumptions:r.start.assumptions,
   refinement:r.refinement,start:{...r.start,repeats:r.start.pool.repeat_units||[]}},
  mechanism_steps:p.steps.map((s:any)=>({n:s.step,title:s.title,callId:s.call,summary:s.summary,
   verified:s.view&&{reactants:s.view.before,products:s.view.after,reactantTerms:s.view.before_terms,productTerms:s.view.after_terms}}))}
 return <div className="desk rd-record">
  <MechanismPanel task={task} lang={lang}/>
  <main className="rd-case">
   <nav>{home}
    {i>0&&<a href={'?case='+numbers[i-1]} aria-label={zh?'上一题':'Previous'}><ChevronLeft size={16}/></a>}
    <select aria-label={zh?'原题编号':'Question number'} value={number} onChange={e=>location.search='?case='+e.target.value}>
     {numbers.map((id:string)=><option key={id}>{id}</option>)}
    </select>
    {i+1<numbers.length&&<a href={'?case='+numbers[i+1]} aria-label={zh?'下一题':'Next'}><ChevronRight size={16}/></a>}
   </nav>
   <p className="rd-muted">{zh?'公开盲测 · 只读':'Published study · Read-only'} &nbsp; / &nbsp; Flash low &nbsp; / &nbsp; {commit.slice(0,8)}</p>
   <h1>{question}</h1>
   <p className="rd-caption">{r.status} · {r.turns.length} {zh?'次请求':'requests'} · {p.steps.length} {zh?'步反应':'steps'}</p>
   {r.error&&<p>{r.error}</p>}
   <h2>{r.answer?(zh?'首答':'First answer'):(zh?'未确认的输出':'Unconfirmed output')}</h2>
   <Markdown text={r.answer||r.unconfirmed_text||(zh?'未返回文字答复。':'No text returned.')}/>
   <h2>{zh?'本题计算':'Calculations'}</h2>
   {!calculations.length&&<p className="rd-caption">{zh?'本题没有新增计算。':'No new computation for this question.'}</p>}
   {calculations.map((item:any)=><details key={item.file}>
    <summary>{item.request.template} · {item.state} · {(item.finished_s-item.started_s).toFixed(1)} s
     {item.late&&(zh?' · 首答后完成':' · Finished after the answer')}</summary>
    <p>{item.request.question}</p>
    {item.state==='computed'?<LocalResult item={item} lang={lang}/>:<p>{item.result.error}</p>}
   </details>)}
   <details><summary>{zh?'查看工具调用与回执':'Tool calls and receipts'}</summary>
    {r.turns.flatMap((t:any)=>t.calls).map((c:any)=><details key={c.id}>
     <summary>{c.name} · {c.receipt.status||c.receipt.reason_code||'–'} {c.receipt.withdrawn&&(zh?' · 已撤回':' · Withdrawn')}</summary>
     <pre>{c.arguments}</pre><pre>{JSON.stringify(c.receipt,null,2)}</pre>
    </details>)}
   </details>
  </main>
 </div>
}
