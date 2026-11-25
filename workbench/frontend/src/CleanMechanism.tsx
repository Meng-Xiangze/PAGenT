import React from 'react';
import {ArrowRight} from 'lucide-react';
import type {Language} from './i18n';
import './clean-mechanism.css';

type Drawing={svg?:string};
type Step={index?:number; chemical_index?:number; physical?:boolean; title?:Partial<Record<Language,string>>; reactants?:Drawing[]; products?:Drawing[]; photons?:number; added_kind?:string; provenance_label?:string};

export default function CleanMechanism({steps,lang,titleFor,onEnlarge}:{steps:Step[];lang:Language;titleFor:(step:Step)=>string;onEnlarge:(drawing:Drawing)=>void}){
 const zh=lang==='zh';
 function group(drawings:Drawing[]|undefined,label:string){
  const species=(drawings??[]).filter(d=>typeof d.svg==='string'&&d.svg.includes('<svg'));
  return <section className="clean-mechanism-side">
   <h4>{label}</h4>
   <div className="clean-mechanism-species">
    {species.map((drawing,i)=><div className="clean-mechanism-species-item" key={i}>
     {i>0&&<span className="clean-mechanism-plus" aria-hidden="true">+</span>}
     <button type="button" className="clean-mechanism-molecule" aria-label={zh?`放大${label} ${i+1}`:`Enlarge ${label.toLowerCase()} ${i+1}`} onClick={()=>onEnlarge(drawing)}>
      <img loading="lazy" decoding="async" alt={`${label} ${i+1}`} src={'data:image/svg+xml;charset=utf-8,'+encodeURIComponent(drawing.svg!)}/>
     </button>
    </div>)}
    {!species.length&&<span className="clean-mechanism-unavailable">{zh?'结构未记录':'Structure not recorded'}</span>}
   </div>
  </section>;
 }
 return <div className="clean-mechanism">
  {steps.filter(step=>step.physical!==false).map((step,i)=><article className="clean-mechanism-step" id={'mechanism-step-'+(step.index??i)} key={step.index??i}>
   <h3><span>{zh?`第 ${step.chemical_index||i+1} 步`:`Step ${step.chemical_index||i+1}`}</span>{titleFor(step)}</h3>
   {step.provenance_label&&<p className="added-rule-label">{step.provenance_label}{zh?'（用户断言，未经文献核验）':''}</p>}
   {!step.provenance_label&&step.added_kind==='literature'&&<p className="added-rule-label">{zh?'文献规则':'Literature rule'}</p>}
   <div className="clean-mechanism-reaction">
    {group(step.reactants,zh?'反应前':'Before reaction')}
    <div className="clean-mechanism-arrow">{(step.photons??0)>0&&<small>hν{step.photons!>1?' × '+step.photons:''}</small>}<ArrowRight size={25} aria-hidden="true"/></div>
    {group(step.products,zh?'反应后':'After reaction')}
   </div>
  </article>)}
 </div>;
}
