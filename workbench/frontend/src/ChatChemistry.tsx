import React,{useState} from 'react';
import {ArrowRight} from 'lucide-react';
import './chat-chemistry.css';

export type BoundaryDrawing={smiles:string; boundaries:[number,'finite'|'infinite'][]};
type Drawing={kind:'structure'|'reaction'; reactants:string[]; products:string[]; caption?:string;
 reactantDepictions?:Array<BoundaryDrawing|null>; productDepictions?:Array<BoundaryDrawing|null>};
export function speciesURL(smiles:string, drawing?:BoundaryDrawing|null){
 const query='smiles='+encodeURIComponent(drawing?.smiles||smiles);
 const boundaries=drawing?.boundaries?.length?'&boundaries='+encodeURIComponent(JSON.stringify(drawing.boundaries)):'';
 return '/api/structures/species.svg?'+query+boundaries;
}

function structures(input:unknown):string[]|null{
 if(!Array.isArray(input)||input.some(value=>typeof value!=='string'||!value.trim()||value.length>4096))return null;
 return input;
}
export function chatDrawing(input:unknown):Drawing|null{
 if(!input||typeof input!=='object')return null;
 const drawing=input as Record<string,unknown>;
 if(drawing.kind!=='structure'&&drawing.kind!=='reaction')return null;
 const reactants=structures(drawing.reactants),products=structures(drawing.products);
 if(!reactants?.length||!products||((drawing.kind==='reaction')!==!!products.length))return null;
 return {kind:drawing.kind,reactants,products,caption:typeof drawing.caption==='string'?drawing.caption:undefined};
}

function Structure({smiles,label,depiction}:{smiles:string,label:string;depiction?:BoundaryDrawing|null}){
 const [notDrawn,setNotDrawn]=useState(false);
 return notDrawn?<code>{smiles}</code>:<img
  src={speciesURL(smiles,depiction)}
  alt={label+': '+smiles} loading="lazy" decoding="async" onError={()=>setNotDrawn(true)}
 />;
}

export default function ChatChemistry({drawing,zh}:{drawing:Drawing,zh:boolean}){
 const reaction=drawing.kind==='reaction';
 function side(items:string[],label:string,depictions?:Array<BoundaryDrawing|null>){
  return <div className="chat-chemistry-side">
   {reaction&&<small>{label}</small>}
   <div className="chat-chemistry-species">
    {items.map((smiles,i)=><React.Fragment key={`${i}:${smiles}`}>
     {i>0&&<span aria-hidden="true">+</span>}
     <Structure smiles={smiles} label={`${label} ${i+1}`} depiction={depictions?.[i]}/>
    </React.Fragment>)}
   </div>
  </div>;
 }
 const label=reaction?(zh?'反应结构图':'Reaction diagram'):(zh?'化学结构图':'Chemical structures');
 return <figure className="chat-chemistry" aria-label={label}>
  {drawing.caption?.trim()&&<figcaption dir="auto">{drawing.caption}</figcaption>}
  <div className={'chat-chemistry-body'+(reaction?' is-reaction':'')}>
   {side(drawing.reactants,reaction?(zh?'反应前':'Before reaction'):label,drawing.reactantDepictions)}
   {reaction&&<><ArrowRight className="chat-chemistry-arrow" size={25} aria-hidden="true"/>{side(drawing.products,zh?'反应后':'After reaction',drawing.productDepictions)}</>}
  </div>
 </figure>;
}
