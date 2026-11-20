import {useEffect,useState} from 'react';
import type {Language} from './i18n';
import Markdown from './Markdown';
import './written-mechanism.css';

type Drawing={svg?:string};
type Step={physical?:boolean; index?:number; chemical_index?:number; title?:Partial<Record<Language,string>>; reactants?:Drawing[]; products?:Drawing[]; photons?:number};
type Props={taskId:string; rank:number; lang:Language; replayStatus?:string; resultDigest?:string; steps?:Step[]; revision?:string|number};
type Receipt={status:'verified'|'not_verified'|'no_path'; source?:'model_summary'|'event_fallback'; rank?:number; language?:Language; result_sha256?:string; markdown?:string};
type Load={key:string; receipt?:Receipt; error?:boolean};

function ReactionStructures({steps,lang}:{steps:Step[];lang:Language}){
 const zh=lang==='zh';
 const physical=steps.filter(step=>step.physical!==false);
 if(!physical.length)return null;
 function species(drawings:Drawing[]|undefined,label:string){
  return <div className="written-species-group"><small>{label}</small><div>
   {drawings?.flatMap(d=>{const svg=d.svg?.match(/<svg\b[\s\S]*<\/svg>/)?.[0];return svg?[svg]:[];}).map((svg,i)=><span key={i}>
    {i>0&&<b aria-hidden="true">+</b>}
    <img loading="lazy" decoding="async" alt={`${label} ${i+1}`} src={`data:image/svg+xml;charset=utf-8,${encodeURIComponent(svg)}`}/>
   </span>)}
  </div></div>;
 }
 return <div className="written-reaction-structures">
  <h3>{zh?'各步二维反应结构':'2D structures by reaction step'}</h3>
  {physical.map((step,i)=>{
   const number=step.chemical_index||i+1;
   const label=step.title?.[lang];
   return <figure key={step.index??i}>
    <figcaption>{zh?`第 ${number} 步`:`Step ${number}`}{label?' · '+label:''}</figcaption>
    <div className="written-reaction-row">
     {species(step.reactants,zh?'反应物':'Reactants')}
     <div className="written-reaction-arrow"><span aria-hidden="true">→</span>{!!step.photons&&<small>hν × {step.photons}</small>}</div>
     {species(step.products,zh?'产物':'Products')}
    </div>
   </figure>;
  })}
 </div>;
}

export default function WrittenMechanism({taskId,rank,lang,replayStatus,resultDigest,steps=[],revision}:Props){
 const zh=lang==='zh',title=zh?'文字机理':'Written mechanism';
 const key=replayStatus==='passed'&&resultDigest?JSON.stringify([taskId,rank,resultDigest,revision]):null;
 const [load,setLoad]=useState<Load|null>(null);
 const [retry,setRetry]=useState(0);
 useEffect(()=>{
  if(!key||!resultDigest)return;
  const controller=new AbortController();
  const query=new URLSearchParams({rank:String(rank),result_sha256:resultDigest});
  fetch(`/api/tasks/${encodeURIComponent(taskId)}/written-mechanism?${query}`,{signal:controller.signal,cache:'no-store'})
   .then(async response=>{if(!response.ok)throw Error('Report unavailable');return await response.json() as Receipt})
   .then(receipt=>{if(!controller.signal.aborted)setLoad({key,receipt});})
   .catch(()=>{if(!controller.signal.aborted)setLoad({key,error:true});});
  return()=>controller.abort();
 },[key,taskId,rank,resultDigest,retry]);
 const current=key&&load?.key===key?load:null;
 const result=current?.receipt;
 const verified=result?.status==='verified'&&result.rank===rank&&result.result_sha256===resultDigest&&!!result.markdown&&(result.language==='zh'||result.language==='en');
 return <section id="written-mechanism" className="written-mechanism" aria-label={title}>
  <header><h2>{title}</h2>{verified&&<span>{zh?'路径已回放核对':'Path replay verified'}</span>}</header>
  {verified?<div className="written-mechanism-body" lang={result.language}>
    <h3>{result.source==='model_summary'?(result.language==='zh'?'模型最终总结':'Final model summary'):(result.language==='zh'?'回放步骤（未保存模型总结）':'Replayed steps (no saved model summary)')}</h3>
    <Markdown text={result.markdown!}/>
    <ReactionStructures steps={steps} lang={result.language!}/>
   </div>:current?.error?
   <p>{zh?'文字机理暂不可读取。':'Could not load the written mechanism.'} <button type="button" onClick={()=>{setLoad(null);setRetry(v=>v+1)}}>{zh?'重试':'Retry'}</button></p>:
   key&&!current?<p role="status">{zh?'正在读取已回放的路径…':'Loading the replay-verified path…'}</p>:
   <p>{zh?'这条路径还没有与当前结果匹配的通过回执。候选步骤可在上方查看，暂不作为正式机理。':'No passing replay is recorded for this result. The candidate steps remain above, but are not a verified mechanism.'}</p>}
 </section>;
}
