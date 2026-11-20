import {useEffect,useState} from 'react';
import type {Language} from './i18n';
import Markdown from './Markdown';
import './written-mechanism.css';

type Props={taskId:string; rank:number; lang:Language; replayStatus?:string; resultDigest?:string};
type Receipt={status:'verified'|'not_verified'|'no_path'; rank?:number; language?:Language; result_sha256?:string; markdown?:string};
type Load={key:string; receipt?:Receipt; error?:boolean};

export default function WrittenMechanism({taskId,rank,lang,replayStatus,resultDigest}:Props){
 const zh=lang==='zh',title=zh?'文字机理':'Written mechanism';
 const key=replayStatus==='passed'&&resultDigest?JSON.stringify([taskId,rank,lang,resultDigest]):null;
 const [load,setLoad]=useState<Load|null>(null);
 const [retry,setRetry]=useState(0);
 useEffect(()=>{
  if(!key||!resultDigest)return;
  const signal=new AbortController();
  const query=new URLSearchParams({rank:String(rank),language:lang,result_sha256:resultDigest});
  fetch(`/api/tasks/${encodeURIComponent(taskId)}/written-mechanism?${query}`,{signal:signal.signal,cache:'no-store'})
   .then(async response=>{if(!response.ok)throw Error('Report unavailable');return await response.json() as Receipt})
   .then(receipt=>{if(!signal.signal.aborted)setLoad({key,receipt});})
   .catch(()=>{if(!signal.signal.aborted)setLoad({key,error:true});});
  return()=>signal.abort();
 },[key,taskId,rank,lang,resultDigest,retry]);
 const current=key&&load?.key===key?load:null;
 const result=current?.receipt;
 const verified=result?.status==='verified'&&result.rank===rank&&result.language===lang&&result.result_sha256===resultDigest&&!!result.markdown;
 return <section id="written-mechanism" className="written-mechanism" aria-label={title}>
  <header><h2>{title}</h2>{verified&&<span>{zh?'已回放核对':'Replay verified'}</span>}</header>
  {verified?<Markdown text={result.markdown!}/>:current?.error?
   <p>{zh?'文字机理暂不可读取。':'Could not load the written mechanism.'} <button type="button" onClick={()=>{setLoad(null);setRetry(v=>v+1)}}>{zh?'重试':'Retry'}</button></p>:
   key&&!current?<p role="status">{zh?'正在读取已回放的路径…':'Loading the replay-verified path…'}</p>:
   <p>{zh?'这条路径还没有与当前结果匹配的通过回执。候选步骤可在上方查看，暂不作为正式机理。':'No passing replay is recorded for this result. The candidate steps remain above, but are not a verified mechanism.'}</p>}
 </section>;
}
