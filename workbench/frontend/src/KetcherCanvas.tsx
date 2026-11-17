import React,{forwardRef,useEffect,useImperativeHandle,useMemo,useRef,useState} from 'react';
import {Editor} from 'ketcher-react';
import {StandaloneStructServiceProvider} from 'ketcher-standalone';
import {Struct,Atom,Bond,Vec2,MolSerializer,fromAtomsAttrs} from 'ketcher-core';
import 'ketcher-react/dist/index.css';
import {friendlyError} from './errors';
import type {Drawing,DrawAtom} from './StructureEditor';
export type SketchHandle={patchAtom:(id:string,changes:Partial<DrawAtom>)=>void};
const serializer=new MolSerializer();
const nativeRadical=(r:number)=>r===1?2:r===2?3:0;
function toStruct(d:Drawing){
 if(d.molfile){const s=serializer.deserialize(d.molfile);for(const a of s.atoms.values())if(a.isotope===0)a.isotope=null;return s;}
 const lengths=d.bonds.map(b=>{const a=d.atoms.find(a=>a.id===b.a),c=d.atoms.find(a=>a.id===b.b);return a&&c?Math.hypot(a.x-c.x,a.y-c.y):0}).filter(n=>n>0).sort((a,b)=>a-b);
 const scale=lengths.length?lengths[Math.floor(lengths.length/2)]:40;
 const cx=d.atoms.length?d.atoms.reduce((n,a)=>n+a.x,0)/d.atoms.length:450,cy=d.atoms.length?d.atoms.reduce((n,a)=>n+a.y,0)/d.atoms.length:250;
 const s=new Struct(),ids=new Map<string,number>();
 for(const a of d.atoms)ids.set(a.id,s.atoms.add(new Atom({label:a.element,pp:new Vec2((a.x-cx)/scale,(cy-a.y)/scale),charge:a.charge||0,radical:nativeRadical(a.radical||0),isotope:a.isotope||null,implicitHCount:a.hydrogen_mode==='manual'?(a.hydrogens||0):null})));
 for(const b of d.bonds)s.bonds.add(new Bond({begin:ids.get(b.a)!,end:ids.get(b.b)!,type:b.order===1.5?4:b.order}));
 return s;
}
export default forwardRef<SketchHandle,{value:Drawing,onChange:(d:Drawing)=>void,onSelect:(id:string|null)=>void,readOnly:boolean,zh:boolean,onValidity:(valid:boolean)=>void}>(function KetcherCanvas({value,onChange,onSelect,readOnly,zh,onValidity},ref){
 const provider=useMemo(()=>new StandaloneStructServiceProvider(),[]),instance=useRef<any>(null),current=useRef(value),ids=useRef(new Map<number,string>()),loading=useRef(false),emitted=useRef(''),host=useRef<HTMLDivElement>(null),locked=useRef(readOnly),[ready,setReady]=useState(false),[problem,setProblem]=useState('');
 const callbacks=useRef({onChange,onSelect,onValidity});callbacks.current={onChange,onSelect,onValidity};current.current=value;locked.current=readOnly;
 function pull(){
  const k=instance.current;if(!k||loading.current)return;
  if(locked.current){void load(current.current);return}
  try{
   const s=k.editor.struct(),old=current.current,atoms:DrawAtom[]=[],used=new Set([...old.atoms.map(a=>a.id),...ids.current.values()]);
   for(const [index,a] of s.atoms){let id=ids.current.get(index);if(!id){let n=1;while(used.has('a'+n))n++;id='a'+n;ids.current.set(index,id);used.add(id)}
    const previous=old.atoms.find(x=>x.id===id);if(a.radical===1)throw Error(zh?'当前状态服务尚不支持单重态卡宾，请保留该结构并明确电子态。':'Singlet carbenes require an explicit supported electronic-state assignment.');
    atoms.push({...previous,id,element:a.label,x:450+a.pp.x*40,y:250-a.pp.y*40,charge:a.charge||0,radical:a.radical===2?1:a.radical===3?2:0,isotope:a.isotope||0,...(a.implicitHCount!==null&&a.implicitHCount!==undefined?{hydrogen_mode:'manual' as const,hydrogens:a.implicitHCount}:{hydrogen_mode:'auto' as const})})
   }
   const bonds=[...s.bonds.values()].map((b:any)=>({a:ids.current.get(b.begin)!,b:ids.current.get(b.end)!,order:b.type===4?1.5:b.type}));
   if(bonds.some(b=>![1,1.5,2,3].includes(b.order)))throw Error(zh?'请使用确定的化学键；查询键不能作为反应物。':'Use defined chemical bonds rather than query bonds.');
   const ports=new Set(atoms.filter(a=>a.element==='*').map(a=>a.id));
   const d:Drawing={...old,atoms,bonds,mode:ports.size?'periodic':old.mode,connections:old.connections.filter(c=>ports.has(c.a)&&ports.has(c.b)),molfile:serializer.serialize(s)};
   emitted.current=JSON.stringify(d);current.current=d;callbacks.current.onChange(d);setProblem('');callbacks.current.onValidity(true)
  }catch(e){const message=(e as Error).message;setProblem(/单重态卡宾|查询键|Singlet carbenes|query bonds/.test(message)?message:friendlyError(e,zh));callbacks.current.onValidity(false)}
 }
 function selection(){const selected=instance.current?.editor.selection()?.atoms||[];callbacks.current.onSelect(selected.length===1?ids.current.get(selected[0])||null:null)}
 async function load(d:Drawing){
  const k=instance.current;if(!k)return;loading.current=true;
  try{ids.current=new Map();const s=toStruct(d);[...s.atoms.keys()].forEach((i,n)=>ids.current.set(i,d.atoms[n]?.id||'a'+(n+1)));await k.setMolecule(serializer.serialize(s));emitted.current=JSON.stringify(d);setProblem('');callbacks.current.onValidity(true)}
  catch(e){setProblem(friendlyError(e,zh));callbacks.current.onValidity(false)}finally{loading.current=false}
 }
 useEffect(()=>{if(ready&&JSON.stringify(value)!==emitted.current)void load(value)},[value,ready]);
 useEffect(()=>{if(readOnly&&host.current?.contains(document.activeElement))(document.activeElement as HTMLElement)?.blur()},[readOnly]);
 useImperativeHandle(ref,()=>({patchAtom(id,changes){const k=instance.current,index=[...ids.current].find(([,key])=>key===id)?.[0];if(!k||index===undefined)return;const before=current.current.atoms.find(a=>a.id===id)!;const next={...before,...changes};if(changes.hydrogen_mode==='manual'&&changes.hydrogens===undefined&&before.hydrogen_mode!=='manual')next.hydrogens=k.editor.struct().atoms.get(index).implicitH??before.hydrogens??0;const attrs:any={label:next.element,charge:next.charge||0,radical:nativeRadical(next.radical||0),isotope:next.isotope||null,implicitHCount:next.hydrogen_mode==='manual'?next.hydrogens||0:null};k.editor.update(fromAtomsAttrs(k.editor.render.ctab,index,attrs,null));pull();callbacks.current.onSelect(id)}}));
 return <div ref={host} className={'native-sketch '+(readOnly?'native-sketch-preview':'')}>
  {problem&&<div className="error-banner" role="alert">{problem}</div>}
  <div inert={readOnly||undefined}><Editor staticResourcesUrl="/assets/ketcher" structServiceProvider={provider} errorHandler={message=>{setProblem(friendlyError(message,zh));callbacks.current.onValidity(false)}} buttons={{miew:{hidden:true},recognize:{hidden:true},analyse:{hidden:true},'create-monomer':{hidden:true},rgroup:{hidden:true},sgroup:{hidden:true},'reaction-mapping-tools':{hidden:true},'reaction-plus':{hidden:true},arrows:{hidden:true},shape:{hidden:true},text:{hidden:true}}} onInit={k=>{instance.current=k;k.editor.subscribe('change',pull);k.editor.subscribe('selectionChange',selection);void load(current.current).then(()=>setReady(true))}}/></div>
  {readOnly&&<div className="native-sketch-readonly"/>}
 </div>
});
