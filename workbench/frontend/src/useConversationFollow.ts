import {useLayoutEffect,useRef,useState} from 'react';

const EDGE=32;
const PAD=12;

/** The main transcript uses page scrolling. The drawing dialog has its own scroll area. */
export default function useConversationFollow({compact,live,enabled,request,present}:{compact:boolean,live:boolean,enabled:boolean,request:number,present:boolean}){
 const section=useRef<HTMLElement>(null),end=useRef<HTMLDivElement>(null);
 const tracking=useRef(true),expectedTop=useRef<number|null>(null);
 const [following,setFollowing]=useState(true);
 const dock=()=>document.querySelector<HTMLElement>('.conversation-dock');
 const scrollTop=()=>compact?(section.current?.scrollTop||0):window.scrollY;
 const viewportBottom=()=>compact?(section.current?.getBoundingClientRect().bottom||0):Math.min(window.innerHeight,dock()?.getBoundingClientRect().top??window.innerHeight);
 const edge=()=>end.current?.getBoundingClientRect().bottom??0;
 const setTracking=(value:boolean)=>{if(tracking.current!==value){tracking.current=value;setFollowing(value)}};

 function scrollToEnd(force=false){
  if(!section.current||!end.current)return;
  const delta=edge()-viewportBottom()+PAD;
  // Do not pull the reader backwards when content shrinks or a status row disappears.
  if(!force&&delta<=1)return;
  const start=scrollTop();
  if(compact)section.current.scrollTop=start+delta;
  else window.scrollTo({top:start+delta,behavior:'instant'});
  const actual=scrollTop();
  if(Math.abs(actual-start)>1)expectedTop.current=actual;
 }

 // A reader can scroll with a mouse, touch, a key or by dragging the scrollbar.
 // Only a changed scroll position matters, not an incidental wheel over another control.
 useLayoutEffect(()=>{
  const el=section.current;
  if(!el||!enabled)return;
  const surface=compact?el:window;
  let last=scrollTop();
  const onScroll=()=>{
   const now=scrollTop();
   if(Math.abs(now-last)<1)return;
   last=now;
   if(expectedTop.current!==null&&Math.abs(now-expectedTop.current)<2){expectedTop.current=null;return}
   expectedTop.current=null;
   const gap=edge()-viewportBottom();
   const top=compact?el.getBoundingClientRect().top:(dock()?.closest('.app')?.querySelector('.task-sticky-header')?.getBoundingClientRect().bottom||0);
   setTracking(gap<=EDGE&&edge()>top);
  };
  surface.addEventListener('scroll',onScroll,{passive:true});
  return()=>surface.removeEventListener('scroll',onScroll);
 },[compact,enabled,present]);

 // Observe actual layout changes, including a streaming paragraph growing in place,
 // and an image/diagram gaining height after the text has already arrived.
 useLayoutEffect(()=>{
  const el=section.current,tail=end.current;
  if(!enabled||!el||!tail||!live)return;
  const update=()=>{if(tracking.current)scrollToEnd()};
  const observer=new ResizeObserver(update);
  observer.observe(tail.parentElement!);
  if(compact)observer.observe(el);
  else {const composer=dock();if(composer)observer.observe(composer)}
  window.addEventListener('resize',update);
  update();
  return()=>{observer.disconnect();window.removeEventListener('resize',update)};
 },[compact,enabled,live,present]);

 const seenRequest=useRef(0),wasLive=useRef(false);
 useLayoutEffect(()=>{
  if(!section.current||!end.current||!enabled)return;
  if(request>0&&seenRequest.current!==request){seenRequest.current=request;setTracking(true);scrollToEnd(true)}
  // Include the final update when the run switches from running to complete.
  else if(wasLive.current&&!live&&tracking.current)scrollToEnd();
  wasLive.current=live;
 });
 return {section,end,following,followLatest:()=>{setTracking(true);scrollToEnd(true)}};
}
