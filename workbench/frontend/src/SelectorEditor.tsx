import React from 'react';
import type {Language} from './i18n';
export type Selector=string|Record<string,any>;
export function selectorObject(value:Selector):Record<string,any>{return typeof value==='string'?{smiles:value,scope:'molecule'}:{...value}}
export function changeSelector(value:Selector,field:'pattern'|'kind'|'scope',next:string){
 const result=selectorObject(value),kind=result.smarts!==undefined?'smarts':'smiles';
 if(field==='pattern')result[kind]=next;
 else if(field==='scope')result.scope=next;
 else {const pattern=result[kind]||'';delete result.smiles;delete result.smarts;result[next]=pattern}
 return result;
}
export function SelectorFields({value,onChange,lang,disabled=false}:{value:Selector,onChange:(value:Record<string,any>)=>void,lang:Language,disabled?:boolean}){
 const s=selectorObject(value),kind=s.smarts!==undefined?'smarts':'smiles',zh=lang==='zh';
 return <div className="selector-fields"><label>{zh?'结构匹配方式':'Structure matching'}<select disabled={disabled} value={kind} onChange={e=>onChange(changeSelector(value,'kind',e.target.value))}><option value="smiles">{zh?'结构 · SMILES':'SMILES'}</option><option value="smarts">{zh?'模式 · SMARTS':'SMARTS'}</option></select></label><label>{zh?'结构表达式':'Structure expression'}<input disabled={disabled} value={s[kind]||''} onChange={e=>onChange(changeSelector(value,'pattern',e.target.value))}/></label><label>{zh?'匹配范围':'Match scope'}<select disabled={disabled} value={s.scope||(kind==='smarts'?'fragment':'molecule')} onChange={e=>onChange(changeSelector(value,'scope',e.target.value))}><option value="molecule">{zh?'游离分子':'Free molecule'}</option><option value="polymer_fragment">{zh?'高分子连接片段':'Polymer fragment'}</option><option value="fragment">{zh?'任意局部结构':'Any local motif'}</option></select></label></div>;
}
export default function SelectorList({title,values,onChange,lang,disabled=false}:{title:string,values:Selector[],onChange:(value:Selector[])=>void,lang:Language,disabled?:boolean}){
 return <fieldset className="selector-list" disabled={disabled}><legend>{title}</legend>{values.length===0&&<p>{lang==='zh'?'未指定':'None specified'}</p>}{values.map((value,i)=><div className="selector-row" key={i}><span>{i+1}</span><SelectorFields value={value} onChange={next=>onChange(values.map((old,n)=>n===i?next:old))} lang={lang} disabled={disabled}/><button type="button" aria-label={(lang==='zh'?'移除条件 ':'Remove condition ')+(i+1)} onClick={()=>onChange(values.filter((_,n)=>n!==i))}>{lang==='zh'?'移除':'Remove'}</button></div>)}<button type="button" onClick={()=>onChange([...values,{smiles:'',scope:'molecule'}])}>{lang==='zh'?'添加结构条件':'Add a structure condition'}</button></fieldset>;
}
