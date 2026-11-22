import React,{useMemo} from 'react';
import ChatChemistry from './ChatChemistry';
import type {Language} from './i18n';
import {verifiedPrefix} from './verifiedPrefix';

export default function VerifiedPrefix({events,lang,titleFor}:{events:any[];lang:Language;titleFor:(event:any)=>string}){
 const info=useMemo(()=>verifiedPrefix(events),[events]);
 if(!info.steps.length)return null;
 const zh=lang==='zh';
 return <section className="clean-mechanism" aria-label={zh?'已验证的机理步骤':'Verified mechanism steps'}>
  <h2>{zh?'已验证的机理步骤':'Verified mechanism steps'}</h2>
  <p className="muted">{info.targetReached?(zh?'已命中目标。':'Target matched.'):(zh?'未记录目标命中。':'No target match recorded.')}{info.missingEarlier&&(zh?' 部分旧步骤缺少可绘制记录。':' Some earlier steps lack drawable records.')}</p>
  {info.steps.some(s=>s.beforeDepictions?.some(Boolean)||s.afterDepictions?.some(Boolean))&&
   <p className="muted">{zh?'波浪线：无限重复续链；短虚线：省略的有限链段。':'Wavy: infinite repeat continuation. Short dashed: omitted finite chain segment.'}</p>}
  {info.steps.map((step,i)=><article className="clean-mechanism-step" key={i}>
   <h3><span>{zh?`第 ${i+1} 步`:`Step ${i+1}`}</span>{titleFor(step.event)}</h3>
   {step.photons>0&&<small>hν{step.photons>1?' × '+step.photons:''}</small>}
   <ChatChemistry zh={zh} drawing={{kind:'reaction',reactants:step.before,products:step.after,reactantDepictions:step.beforeDepictions,productDepictions:step.afterDepictions}}/>
  </article>)}
 </section>
}
