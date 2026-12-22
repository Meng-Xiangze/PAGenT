import React,{useState} from 'react';
import {ArrowRight} from 'lucide-react';
import './chat-chemistry.css';

export type BoundaryDrawing={smiles:string; boundaries:[number,'finite'|'infinite'][]};
export type O2StateChange={from:string;to:string;label:string};
type Drawing={kind:'structure'|'reaction'; reactants:string[]; products:string[]; caption?:string;
 reactantDepictions?:Array<BoundaryDrawing|null>; productDepictions?:Array<BoundaryDrawing|null>;
 reactantTerms?:Array<string|null>; productTerms?:Array<string|null>;
 presentation?:'o2_state_change'; stateChange?:O2StateChange; ruleId?:string};
export function speciesURL(smiles:string, drawing?:BoundaryDrawing|null, term?:string|null, unpaired?:number[]|null){
 const query='smiles='+encodeURIComponent(drawing?.smiles||smiles);
 const boundaries=drawing?.boundaries?.length?'&boundaries='+encodeURIComponent(JSON.stringify(drawing.boundaries)):'';
 const sites=unpaired==null?'':'&unpaired='+encodeURIComponent(JSON.stringify(unpaired));
 return '/api/structures/species.svg?'+query+boundaries+sites+(term?'&term='+encodeURIComponent(term):'');
}

const O2_LABELS:Record<string,string>={unknown:'O₂ (?)','X3Sigma_g-':'³O₂',triplet:'³O₂','a1Delta_g':'¹O₂','b1Sigma_g+':'¹O₂ (b¹Σg⁺)'};
export function isO2Smiles(smiles:string){
 const plain=smiles.replace(/:\d+/g,'');
 return plain==='O=O'||plain==='[O][O]'||plain==='[O]=[O]';
}
export function o2TermLabel(term?:string|null, smiles?:string){
 if(term&&O2_LABELS[term])return O2_LABELS[term];
 if(smiles&&isO2Smiles(smiles))return O2_LABELS[term||'X3Sigma_g-'];
}

function termList(input:unknown):Array<string|null>|undefined{
 return Array.isArray(input)?input.map(t=>typeof t==='string'?t:null):undefined;
}
function stateChangeOf(input:unknown):O2StateChange|undefined{
 if(!input||typeof input!=='object')return;
 const row=input as Record<string,unknown>;
 if(typeof row.from==='string'&&typeof row.to==='string'&&typeof row.label==='string'&&row.label)
  return {from:row.from,to:row.to,label:row.label};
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
 const change=drawing.presentation==='o2_state_change'?stateChangeOf(drawing.state_change):undefined;
 return {kind:drawing.kind,reactants,products,caption:typeof drawing.caption==='string'?drawing.caption:undefined,
  reactantTerms:termList(drawing.reactant_terms),productTerms:termList(drawing.product_terms),
  presentation:change?'o2_state_change':undefined,stateChange:change,
  ruleId:typeof drawing.rule_id==='string'?drawing.rule_id:undefined};
}

function Structure({smiles,label,depiction,term}:{smiles:string,label:string;depiction?:BoundaryDrawing|null;term?:string|null}){
 const text=o2TermLabel(term,smiles);
 const [notDrawn,setNotDrawn]=useState(false);
 if(text)return <span className="o2-species" aria-label={label}>{text}</span>;
 return notDrawn?<code>{smiles}</code>:<img
  src={speciesURL(smiles,depiction)}
  alt={label+': '+smiles} loading="lazy" decoding="async" onError={()=>setNotDrawn(true)}
 />;
}

export default function ChatChemistry({drawing,zh}:{drawing:Drawing,zh:boolean}){
 const reaction=drawing.kind==='reaction';
 function side(items:string[],label:string,depictions?:Array<BoundaryDrawing|null>,terms?:Array<string|null>){
  return <div className="chat-chemistry-side">
   {reaction&&<small>{label}</small>}
   <div className="chat-chemistry-species">
    {items.map((smiles,i)=><React.Fragment key={`${i}:${smiles}`}>
     {i>0&&<span aria-hidden="true">+</span>}
     <Structure smiles={smiles} label={`${label} ${i+1}`} depiction={depictions?.[i]} term={terms?.[i]}/>
    </React.Fragment>)}
   </div>
  </div>;
 }
 const label=reaction?(zh?'反应结构图':'Reaction diagram'):(zh?'化学结构图':'Chemical structures');
 return <figure className="chat-chemistry" aria-label={label}>
  {drawing.caption?.trim()&&<figcaption dir="auto">{drawing.caption}</figcaption>}
  <div className={'chat-chemistry-body'+(reaction?' is-reaction':'')}>
   {side(drawing.reactants,reaction?(zh?'反应前':'Before reaction'):label,drawing.reactantDepictions,drawing.reactantTerms)}
   {reaction&&<><ArrowRight className="chat-chemistry-arrow" size={25} aria-hidden="true"/>{side(drawing.products,zh?'反应后':'After reaction',drawing.productDepictions,drawing.productTerms)}</>}
  </div>
 </figure>;
}
