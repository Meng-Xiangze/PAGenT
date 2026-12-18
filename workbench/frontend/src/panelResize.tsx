import React,{useLayoutEffect,useRef,useState} from 'react';

export const SIDEBAR_DEFAULT=280;
export const SIDEBAR_MIN=180;
export const SIDEBAR_MAX=420;
export const MECHANISM_DEFAULT=440;
export const MECHANISM_MIN=260;
export const MECHANISM_MAX_RATIO=0.6;
export const CENTER_MIN=360;
const OVERLAY_MAX=900;
const SIDEBAR_KEY='pagent-sidebar-width';
const MECHANISM_KEY='pagent-mechanism-panel-width';

function stored(key:string,fallback:number){
 try{const n=Number(localStorage.getItem(key));if(Number.isFinite(n)&&n>0)return Math.round(n)}catch{}
 return fallback;
}
function remember(key:string,value:number){
 try{localStorage.setItem(key,String(value))}catch{}
}
function clamp(n:number,min:number,max:number){
 if(!Number.isFinite(n))return Math.round(min);
 if(max<min)return Math.round(Math.max(0,max));
 return Math.round(Math.min(max,Math.max(min,n)));
}
function windowWidth(){return typeof window==='undefined'?1280:window.innerWidth}
function mechanismOpen(){return typeof document!=='undefined'&&document.body.classList.contains('mechanism-panel-open')}
function overlays(width=windowWidth()){return width<=OVERLAY_MAX}

export function sidebarRange(mechanism:number,width=windowWidth(),open=mechanismOpen()){
 const reserved=open&&!overlays(width)?mechanism:0;
 const max=Math.min(SIDEBAR_MAX,Math.max(0,width-CENTER_MIN-reserved));
 return {min:Math.min(SIDEBAR_MIN,max),max};
}
export function mechanismRange(sidebar:number,width=windowWidth(),open=mechanismOpen()){
 const ratio=overlays(width)?Math.min(540,width):Math.round(width*MECHANISM_MAX_RATIO);
 const reserved=open&&!overlays(width)?sidebar:0;
 const max=Math.min(ratio,Math.max(0,overlays(width)?width:width-CENTER_MIN-reserved));
 return {min:Math.min(MECHANISM_MIN,max),max};
}

let preferredSidebar=stored(SIDEBAR_KEY,SIDEBAR_DEFAULT);
let preferredMechanism=stored(MECHANISM_KEY,MECHANISM_DEFAULT);
let sidebar=preferredSidebar;
let mechanism=preferredMechanism;
const listeners=new Set<()=>void>();

function apply(){
 if(typeof document==='undefined')return;
 const root=document.documentElement.style;
 root.setProperty('--sidebar-width',sidebar+'px');
 root.setProperty('--mechanism-panel-width',mechanism+'px');
}
function publish(){
 apply();
 for(const listener of listeners)listener();
}
function fit(nextSidebar=preferredSidebar,nextMechanism=preferredMechanism,persist=false){
 preferredSidebar=nextSidebar;preferredMechanism=nextMechanism;
 const width=windowWidth(),open=mechanismOpen();
 const mRange=mechanismRange(nextSidebar,width,open);
 const m=clamp(nextMechanism,mRange.min,mRange.max);
 const sRange=sidebarRange(m,width,open);
 const s=clamp(nextSidebar,sRange.min,sRange.max);
 const changed=s!==sidebar||m!==mechanism;
 sidebar=s;mechanism=m;
 if(persist){remember(SIDEBAR_KEY,preferredSidebar);remember(MECHANISM_KEY,preferredMechanism)}
 if(changed)publish();
 else apply();
}

if(typeof window!=='undefined'){
 fit(preferredSidebar,preferredMechanism,false);
 window.addEventListener('resize',()=>fit(preferredSidebar,preferredMechanism,false));
}

export function setSidebarWidth(value:number){
 const range=sidebarRange(mechanism);
 fit(clamp(value,range.min,range.max),preferredMechanism,true);
}
export function setMechanismWidth(value:number){
 const range=mechanismRange(sidebar);
 fit(preferredSidebar,clamp(value,range.min,range.max),true);
}
export function resetSidebarWidth(){fit(SIDEBAR_DEFAULT,preferredMechanism,true)}
export function resetMechanismWidth(){fit(preferredSidebar,MECHANISM_DEFAULT,true)}
export function reclampPanes(){fit(preferredSidebar,preferredMechanism,false)}

export function usePaneWidths(){
 const[,setTick]=useState(0);
 useLayoutEffect(()=>{
  const listener=()=>setTick(n=>n+1);
  listeners.add(listener);
  apply();
  const body=document.body;
  const observer=new MutationObserver(()=>fit());
  observer.observe(body,{attributes:true,attributeFilter:['class']});
  return()=>{listeners.delete(listener);observer.disconnect()};
 },[]);
 return {sidebarWidth:sidebar,mechanismWidth:mechanism,sidebarLimit:sidebarRange(mechanism),mechanismLimit:mechanismRange(sidebar)};
}

export function PaneResizeHandle({edge,label}:{edge:'sidebar'|'mechanism';label:string}){
 const {sidebarWidth,mechanismWidth,sidebarLimit,mechanismLimit}=usePaneWidths();
 const width=edge==='sidebar'?sidebarWidth:mechanismWidth;
 const limit=edge==='sidebar'?sidebarLimit:mechanismLimit;
 const dragging=useRef(false);
 const grab=useRef(0);
 function moveTo(clientX:number){
  if(edge==='sidebar')setSidebarWidth(clientX-grab.current);
  else setMechanismWidth(window.innerWidth-(clientX-grab.current));
 }
 function pointerDown(e:React.PointerEvent<HTMLButtonElement>){
  if(e.button!==0)return;
  dragging.current=true;
  grab.current=edge==='sidebar'?e.clientX-width:e.clientX-(window.innerWidth-width);
  e.currentTarget.setPointerCapture(e.pointerId);
  document.body.classList.add('is-resizing-panes');
  e.preventDefault();
 }
 function pointerMove(e:React.PointerEvent<HTMLButtonElement>){
  if(dragging.current)moveTo(e.clientX);
 }
 function pointerUp(e:React.PointerEvent<HTMLButtonElement>){
  if(!dragging.current)return;
  dragging.current=false;
  document.body.classList.remove('is-resizing-panes');
  if(e.currentTarget.hasPointerCapture(e.pointerId))e.currentTarget.releasePointerCapture(e.pointerId);
 }
 function onKeyDown(e:React.KeyboardEvent<HTMLButtonElement>){
  const step=e.shiftKey?40:16;
  if(e.key==='ArrowLeft'){e.preventDefault();edge==='sidebar'?setSidebarWidth(width-step):setMechanismWidth(width+step)}
  else if(e.key==='ArrowRight'){e.preventDefault();edge==='sidebar'?setSidebarWidth(width+step):setMechanismWidth(width-step)}
  else if(e.key==='Home'){e.preventDefault();edge==='sidebar'?setSidebarWidth(limit.min):setMechanismWidth(limit.max)}
  else if(e.key==='End'){e.preventDefault();edge==='sidebar'?setSidebarWidth(limit.max):setMechanismWidth(limit.min)}
 }
 return <button type="button" className={'pane-resize-handle pane-resize-'+edge} aria-label={label} title={label} role="separator" aria-orientation="vertical"
  aria-valuemin={limit.min} aria-valuemax={limit.max} aria-valuenow={width} tabIndex={0}
  onPointerDown={pointerDown} onPointerMove={pointerMove} onPointerUp={pointerUp} onPointerCancel={pointerUp}
  onDoubleClick={()=>edge==='sidebar'?resetSidebarWidth():resetMechanismWidth()} onKeyDown={onKeyDown}/>;
}
