import React,{useEffect,useMemo,useState} from 'react';
import {Editor} from 'ketcher-react';
import {StandaloneStructServiceProvider} from 'ketcher-standalone/dist/binaryWasmNoRender';
import 'ketcher-react/dist/index.css';
import type {Language} from './i18n';
import './structure-viewer.css';

function unpaired(radical:number){return radical===2?1:radical===1||radical===3?2:0}
function inventory(text:string){
 const ket=JSON.parse(text) as Record<string,any>;
 const counts=new Map<string,number>();
 let radicals=0,atoms=0;
 for(const value of Object.values(ket)){
  if(!value||!Array.isArray(value.atoms))continue;
  for(const atom of value.atoms){
   atoms+=1;
   const label=String(atom.label??'');
   counts.set(label,(counts.get(label)||0)+1);
   radicals+=unpaired(Number(atom.radical)||0);
  }
 }
 return {counts,radicals,atoms};
}
function sameStructure(loaded:any,text:string){
 const expected=inventory(text);
 const counts=new Map<string,number>();
 let radicals=0,atoms=0;
 for(const atom of loaded.atoms.values()){
  atoms+=1;
  const label=atom.label==='*'||atom.pseudo==='*'?'*':String(atom.label??'');
  counts.set(label,(counts.get(label)||0)+1);
  radicals+=unpaired(Number(atom.radical)||0);
 }
 if(atoms!==expected.atoms||radicals!==expected.radicals||counts.size!==expected.counts.size)return false;
 for(const [label,count] of expected.counts)if(counts.get(label)!==count)return false;
 return true;
}

/** A fresh Ketcher canvas for one species. Nothing is written back. */
export default function StructureViewer({smiles,lang,onClose}:{smiles:string;lang:Language;onClose:()=>void}){
 const zh=lang==='zh';
 const provider=useMemo(()=>new StandaloneStructServiceProvider(),[]);
 const [ket,setKet]=useState<string|null>(null);
 const [failed,setFailed]=useState(false);
 const [ready,setReady]=useState(false);
 useEffect(()=>{
  let cancel=false;
  (async()=>{
   try{
    const response=await fetch('/api/structures/species.ket?smiles='+encodeURIComponent(smiles));
    if(!response.ok)throw new Error(String(response.status));
    const text=await response.text();
    inventory(text);
    if(!cancel)setKet(text);
   }catch{if(!cancel)setFailed(true)}
  })();
  return ()=>{cancel=true};
 },[smiles]);
 useEffect(()=>{
  const keys=['ketcher-opts','ketcher_editor_saved_settings','ketcher_polymer_sequence_type'];
  const prior=new Map(keys.map(key=>[key,localStorage.getItem(key)]));
  function restore(){for(const key of keys){const value=prior.get(key);if(value==null)localStorage.removeItem(key);else localStorage.setItem(key,value)}}
  return ()=>{restore();window.setTimeout(restore,0)};
 },[]);
 useEffect(()=>{
  function onKey(event:KeyboardEvent){if(event.key==='Escape')onClose()}
  window.addEventListener('keydown',onKey);
  return ()=>window.removeEventListener('keydown',onKey);
 },[onClose]);
 const title=zh?'查看结构':'View structure';
 const unavailable=zh?'这个结构无法在查看器中打开。':'This structure cannot be opened in the viewer.';
 return <div className="modal-backdrop structure-viewer-backdrop" onClick={event=>{if(event.target===event.currentTarget)onClose()}}>
  <section className="structure-viewer" role="dialog" aria-modal="true" aria-label={title}>
   <header><h2>{title}</h2><button type="button" onClick={onClose} aria-label={zh?'关闭查看器':'Close the viewer'}>×</button></header>
   {failed?<div className="viewer-error" role="alert"><p>{unavailable}</p><code>{smiles}</code></div>:ket?<div className="viewer-canvas">{!ready&&<p className="viewer-pending" role="status">{zh?'正在打开查看器':'Opening the viewer'}</p>}<div className={'native-sketch'+(ready?'':' is-loading')}><Editor staticResourcesUrl="/assets/ketcher" structServiceProvider={provider} errorHandler={()=>{}} buttons={{miew:{hidden:true},recognize:{hidden:true},analyse:{hidden:true},'create-monomer':{hidden:true},rgroup:{hidden:true},sgroup:{hidden:true},'reaction-mapping-tools':{hidden:true},'reaction-plus':{hidden:true},arrows:{hidden:true},shape:{hidden:true},text:{hidden:true}}} onInit={async ketcher=>{try{await ketcher.setMolecule(ket);if(!sameStructure(ketcher.editor.struct(),ket))throw new Error('mismatch');setReady(true)}catch{setFailed(true)}}}/></div></div>:<p className="viewer-pending" role="status">{zh?'正在打开查看器':'Opening the viewer'}</p>}
  </section>
 </div>;
}
