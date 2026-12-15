import 'katex/dist/katex.min.css';
import React,{useState,useEffect,useLayoutEffect,useRef} from 'react';
import {createRoot} from 'react-dom/client';
import {PanelLeft,SquarePen,Plus,ArrowUpRight,ArrowRight,FlaskConical,History,Settings,ChevronRight,ChevronDown,Download,GitBranch,Layers,Check,AlertCircle,MoreHorizontal,Upload,FileText,Activity,RotateCcw,X,Atom,Pencil,Archive,ArchiveRestore,Search,BookOpen} from 'lucide-react';
import {zh,en,Language} from './i18n';
import './style.css';
import MechanismPanel from './MechanismPanel';
import {exportConversationHTML} from './exportConversation';
import {PaneResizeHandle,usePaneWidths} from './panelResize';
import Rules,{AddedRuleProposal} from './Rules';
import ExpertNotes from './ExpertNotes';
import Markdown from './Markdown';
import WrittenMechanism from './WrittenMechanism';
import CleanMechanism from './CleanMechanism';
import VerifiedPrefix from './VerifiedPrefix.tsx';
import ModelActivity from './ModelActivity';
import {createTaskStreams} from './taskStreams';
import {friendlyError,disconnectedMessage,MODEL_KEY_MISSING,MODEL_CONFIG_UNREADABLE} from './errors';
import {lightLabel,presentReply,stopLabel,targetPrimary,targetSecondary,taskTiming} from './presentation';
import {Drawing,emptyDrawing} from './DrawingTypes';
import './grok-surface.css';
import {Database,Cpu,Menu,Globe2,ArrowUp,Hexagon} from 'lucide-react'
import {Guide,Sources,LibraryPage, type Library} from './ResearchDesk'
import {Calculations} from './Calculations'
import './research-desk.css'
const StructureEditor=React.lazy(()=>import('./StructureEditor'));
import SelectorList,{SelectorFields} from './SelectorEditor';
type Any=Record<string,any>;
type Section='library'|'calculations'|'history'|'archive'|'rules'|'notes'|'settings';
function pageFromLocation(query:URLSearchParams){
 const view=query.get('view');
 return query.has('task')?'task':view==='library'||view==='calculations'||view==='history'||view==='archive'||view==='rules'||view==='notes'||view==='settings'?view:'new';
}
class LocalConnectionError extends Error {}
async function api(url:string,method='GET',data?:any){
 const zh=document.documentElement.lang!=='en';let r:Response;
 try{r=await fetch('/api'+url,{method,headers:data?{'Content-Type':'application/json'}:undefined,body:data?JSON.stringify(data):undefined})}catch{throw new LocalConnectionError(disconnectedMessage(zh))}
 const raw=await r.text();let value:any;try{value=JSON.parse(raw)}catch{throw Error(zh?'服务返回的内容无法读取，请重试。':'The service returned an unreadable response. Please retry.')}
 if(!r.ok){const detail=Array.isArray(value.detail)?value.detail.map((e:any)=>e.msg).join('; '):value.detail;throw Object.assign(Error(friendlyError(detail,zh)),{code:detail})}return value
}

function chatListDate(value:unknown,lang:Language){
 if(typeof value!=='number'||!Number.isFinite(value)||value<=0)return null;
 const date=new Date(value*1000);if(Number.isNaN(date.getTime()))return null;
 const older=date.getFullYear()!==new Date().getFullYear();
 const short=date.toLocaleDateString(lang==='zh'?'zh-CN':'en-US',{month:'short',day:'numeric',...(older?{year:'numeric'}:{})});
 return {short,iso:date.toISOString()};
}
const number=(v:any)=>v===null||v===undefined?'—':Number(v).toLocaleString();
function duration(s:number){const value=Math.max(0,Number(s)||0);if(value>=60)return `${Math.floor(value/60)}m ${Math.round(value%60)}s`;if(value>0&&value<0.5)return '<1s';return `${Math.round(value)}s`}
function Logo(){return <svg width="34" height="34" viewBox="0 0 36 36" fill="none" aria-hidden="true"><rect width="36" height="36" rx="10" fill="#191919"/><g stroke="white" strokeWidth="2.1" strokeLinecap="round" strokeLinejoin="round"><path d="M10 27V13l8-5 8 5v10l-8 5-8-5M18 18l8-5"/></g><circle cx="18" cy="18" r="3" fill="#fff"/></svg>}
function reactionName(step:Any,lang:Language){
 if(step.title?.[lang])return step.title[lang];
 const family=(step.raw_event?.family||step.rule.split('.').slice(-1)[0]).replaceAll('_',' ');
 const names:Any={'sigma homolysis':'单键均裂','beta scission':'β 裂解','radical addition to pi bond':'自由基加成','H atom abstraction':'氢原子转移','triplet O2 radical capture':'三重态氧捕获','triplet O2 H abstraction':'三重态氧夺氢','proton transfer':'质子转移','proton transfer hetero':'质子转移','nucleophilic carbonyl addition':'亲核加成羰基','carbonyl nucleophilic addition':'亲核加成羰基','tetrahedral carbonyl elimination':'四面体中间体消除','carbonyl-forming elimination':'成羰基消除','1,3-dipolar cycloaddition':'1,3-偶极环加成','ozone alkene cycloaddition':'臭氧对烯烃环加成','protonated acetal heterolysis':'质子化缩醛异裂','tetracoordinate silicon addition':'四配位硅亲核加成','pentacoordinate silicon ligand departure':'五配位硅配体离去','thermal 6pi electrocyclic':'热6π电环化','protonated siloxane addition':'质子化硅氧烷加成','pentacoordinate silicon collapse':'五配位硅中间体解离','anionic silicon addition':'阴离子对硅加成','anionic pentacoordinate silicon collapse':'五配位硅阴离子离去','thermal 6pi electrocyclic closure':'热6π电环化','nucleophilic substitution':'亲核取代','sp3 nucleophilic substitution':'亲核取代','carbonyl electronic excitation':'羰基吸光激发','excited carbonyl alpha cleavage':'激发态羰基 α 断键','real polymer continuation expansion':'真实续链展开','E2 elimination':'E2 消除','acid-assisted siloxane substitution':'酸促进硅氧键取代','base-assisted siloxane substitution':'碱促进硅氧键取代','complete multiple-bond dissociation':'多重键完全断裂','intramolecular H migration':'分子内氢迁移','neutral beta-HCl elimination':'中性 β-HCl 消除','neutral beta-HX elimination':'中性 β-HX 消除','polymer reaction window activation':'反应区域展开','radical disproportionation':'自由基歧化','radical recombination':'自由基复合','siloxane substitution':'硅氧键取代','singlet O2 radical capture':'单线态氧捕获自由基','sulfide peroxide oxygen transfer':'过氧化物向硫醚转氧','product electronic relaxation':'产物电子弛豫','conditional electronic deactivation':'条件电子失活','conditional internal conversion':'条件内转换','conditional intersystem crossing':'条件系间窜越','conditional triplet energy transfer':'条件三线态能量转移','O2 electronic representation normalization':'氧气电子态表示整理','fragment correlation release':'关联碎片释放','closed-shell six-center elimination':'闭壳层六中心消除','peroxide photodissociation':'过氧化物光解','excited peroxide O-O cleavage':'激发态过氧键断裂','carbonyl diradical excitation':'羰基双自由基激发','peroxy radical addition to CO':'过氧自由基对一氧化碳加成','atom abstraction':'原子夺取','acyl radical decarbonylation':'酰基自由基脱羰'};
 return lang==='zh'?(names[family]||family):family;
}
function App(){
 const [lang,setLang]=useState<Language>(()=>{const stored:Language=localStorage.getItem('polymer-language')==='en'?'en':'zh';document.documentElement.lang=stored;return stored});const t=lang==='zh'?zh:en;const tr=(v:string)=>(t as Any)[v]||v;
 useEffect(()=>{document.documentElement.lang=lang},[lang]);
 usePaneWidths();
 const initialQuery=new URLSearchParams(location.search),initialId=initialQuery.get('task');const [page,setPage]=useState(()=>pageFromLocation(initialQuery)),[tasks,setTasks]=useState<Any[]>([]),[id,setId]=useState<string|null>(initialId),[taskCache,setTaskCache]=useState<Record<string,Any>>({}),[view,setView]=useState<Any|null>(null),[input,setInput]=useState(''),[busy,setBusy]=useState(false),[error,setError]=useState(''),[tab,setTab]=useState('mechanism'),[rank,setRank]=useState(1),[maps,setMaps]=useState(false),[compact,setCompact]=useState(true),[atom,setAtom]=useState<number|null>(null),[horizontal,setHorizontal]=useState(false),[editor,setEditor]=useState<Any|null>(null),[exporting,setExporting]=useState(false),[resumeDialog,setResumeDialog]=useState(false),[reply,setReply]=useState(()=>initialId?localStorage.getItem('pagen-draft-'+initialId)||'':''),[settings,setSettings]=useState<Any|null>(null),[key,setKey]=useState(''),[notice,setNotice]=useState(''),[mono,setMono]=useState(false),[figure,setFigure]=useState<Any>({width_mm:180,font_size:9,language:lang,orientation:'vertical',label_offset:0,checkpoint:false,dpi:300}),[networkFilter,setNetworkFilter]=useState({family:'',phase:'',network_limit:24,max_depth:100}),[figureSVG,setFigureSVG]=useState(''),[processKind,setProcessKind]=useState('history');
 const task=id?taskCache[id]||null:null;
 const [library,setLibrary]=useState<Library>(),[menu,setMenu]=useState(false)
 const [collapsed,collapse]=useState(()=>localStorage.getItem('pagent-sidebar')==='hidden')
 function toggleSide(){localStorage.setItem('pagent-sidebar',collapsed?'visible':'hidden');collapse(!collapsed)}
 const [libraryError,setLibraryError]=useState('')
 useEffect(()=>{let done=false
  if(page==='new'||page==='library'){
   setLibraryError('')
   api('/research-library').then(v=>{if(!done&&v?.cards)setLibrary(v)}).catch(e=>{if(!done)setLibraryError(e.message)})
  }
  return()=>{done=true}
 },[page])
 useEffect(()=>{setMenu(false)},[page,id])
 useEffect(()=>{if(!menu)return;const esc=(e:KeyboardEvent)=>{if(e.key==='Escape')setMenu(false)};document.addEventListener('keydown',esc);return()=>document.removeEventListener('keydown',esc)},[menu])
 const here=lang==='zh'
 const libraryTitle=here?'计算资料':'Evidence library',calcTitle=here?'本地计算':'Local calculations'
 const pageLabel=page==='library'?libraryTitle:page==='calculations'?calcTitle:page==='rules'?t.rules:page==='notes'?(here?'专家笔记':'Expert Notes'):page==='settings'?t.settings:page==='history'?t.history:page==='archive'?t.archivedChats:page==='new'?t.newTask:t.workspace
 const [drawingOpen,setDrawingOpen]=useState(()=>!!initialId&&sessionStorage.getItem('pagent-drawing-open')===initialId),[drawDraft,setDrawDraft]=useState<Drawing>(emptyDrawing);
 const hydrateOpenDrawing=useRef(!!initialId&&sessionStorage.getItem('pagent-drawing-open')===initialId);
 const drawingDraftAtOpen=useRef<string|null>(null);
 useEffect(()=>{if(!drawingOpen)return;const root=document.documentElement,body=document.body,rootOverflow=root.style.overflow,bodyOverflow=body.style.overflow;root.style.overflow='hidden';body.style.overflow='hidden';return()=>{root.style.overflow=rootOverflow;body.style.overflow=bodyOverflow}},[drawingOpen]);
 const [attachedDrawing,setAttachedDrawing]=useState<Drawing|null>(null);
 const [zoomDrawing,setZoomDrawing]=useState<Any|null>(null),[drawingScale,setDrawingScale]=useState(1);
 const [renameDialog,setRenameDialog]=useState<Any|null>(null),[renameTitle,setRenameTitle]=useState('');
 const [chatQuery,setChatQuery]=useState('');
 const [sidebarSearch,setSidebarSearch]=useState(false);
 const [sidebarQuery,setSidebarQuery]=useState('');
 const [fromResearchPreflight,setFromResearchPreflight]=useState(false);
 const [clock,setClock]=useState(Date.now()/1000);
 useEffect(()=>{if(!task?.live)return;setClock(Date.now()/1000);const timer=setInterval(()=>setClock(Date.now()/1000),1000);return()=>clearInterval(timer)},[task?.id,task?.live]);
 const activeId=useRef(id);activeId.current=id;const listRequest=useRef<Promise<void>|null>(null);const [connectionLost,setConnectionLost]=useState(false);const savedSettings=useRef('');
 const file=useRef<HTMLInputElement>(null);const loaded=useRef('');const layoutLoaded=useRef('');
 const actionInFlight=useRef(false),navigationEpoch=useRef(0);
 const [htmlExporting,setHtmlExporting]=useState(false);
 const exportHtml=async(title:string)=>{if(htmlExporting)return;setHtmlExporting(true);setError('');try{await new Promise(resolve=>requestAnimationFrame(()=>setTimeout(resolve,0)));await exportConversationHTML(title)}catch(e){setError(String((e as Error).message))}finally{setHtmlExporting(false)}};
 const act=async(fn:()=>Promise<any>)=>{if(actionInFlight.current)return;actionInFlight.current=true;setBusy(true);setError('');try{return await fn()}catch(e){if(e instanceof LocalConnectionError)setConnectionLost(true);else setError(String((e as Error).message))}finally{actionInFlight.current=false;setBusy(false)}};
 function language(l:Language){setLang(l);localStorage.setItem('polymer-language',l);document.documentElement.lang=l;setFigure((f:Any)=>({...f,language:l}))}
 function openSection(section:Section){
  if(page===section)return;
  navigationEpoch.current++;closeDrawing();
  if(id)localStorage.setItem('pagen-draft-'+id,reply);
  window.history.pushState({},'',`?view=${section}`);
  if(section==='archive'){selectTask(null);setView(null);setEditor(null);setExporting(false);setResumeDialog(false);setRenameDialog(null);setZoomDrawing(null)}
  setPage(section);setChatQuery('');setError('');
 }
 async function manageChat(a:Any,changes:Any){
  const navigation=navigationEpoch.current;
  const updated=await api(`/tasks/${a.id}/archive`,'PATCH',changes);
  await listRequest.current;
  setTasks(rows=>rows.map(row=>row.id===updated.id?{...row,title:updated.title,archived:updated.archived,archived_at:updated.archived_at}:row));
  acceptTask(updated);
  if(changes.archived===true&&activeId.current===a.id&&navigationEpoch.current===navigation){if(page==='task')openSection('archive');else selectTask(null)}
  await refresh(a.id);
 }
 async function renameChat(a:Any){setRenameDialog(a);setRenameTitle(a.title)}
 function acceptTask(snapshot:Any){setTaskCache(old=>({...old,[snapshot.id]:snapshot}))}
 const streams=useRef<ReturnType<typeof createTaskStreams<Any & {id:string}>>|null>(null);
 if(!streams.current)streams.current=createTaskStreams(target=>api('/tasks/'+encodeURIComponent(target)),acceptTask,(target,e)=>{
  if(activeId.current!==target)return;
  if(e instanceof LocalConnectionError)setConnectionLost(true);else setError((e as Error).message)
 });
 const feeds=streams.current;
 function selectTask(target:string|null){activeId.current=target;setId(target);feeds.select(target)}
 function refreshList(){
  if(listRequest.current)return listRequest.current;
  const request=api('/tasks?brief=true').then(rows=>{
   setTasks(rows);feeds.setLive(rows.filter((row:Any)=>row.live).map((row:Any)=>row.id));setConnectionLost(false)
  }).catch(e=>{if(e instanceof LocalConnectionError)setConnectionLost(true);else if(!activeId.current)setError((e as Error).message)}).finally(()=>{listRequest.current=null});
  listRequest.current=request;return request;
 }
 async function refresh(target=id){await Promise.all([refreshList(),target?feeds.refresh(target):Promise.resolve()])}
 useEffect(()=>{feeds.start();feeds.select(activeId.current);void refreshList();const timer=setInterval(()=>void refreshList(),1000);return()=>{clearInterval(timer);feeds.stop()}},[feeds]);
 
 useEffect(()=>{if(connectionLost||!task?.has_result||!id)return;const k=[id,maps,compact,mono,task.finished,task.status].join(':');if(loaded.current===k)return;loaded.current=k;api(`/tasks/${id}/result?maps=${maps}&compact=${compact}&mono=${mono}`).then(v=>{if(activeId.current===id&&loaded.current===k)setView(v)}).catch(e=>{if(activeId.current===id&&loaded.current===k){loaded.current='';setError(String(e))}})},[id,maps,compact,mono,task?.has_result,task?.finished,task?.status,connectionLost]);
 useEffect(()=>{if(page==='settings'&&!settings){setNotice('');api('/settings').then(c=>{savedSettings.current=JSON.stringify(c);setSettings(c)}).catch(e=>setError(String(e))) }},[page]);
 useEffect(()=>{if(!view||!id||tab!=='process')return;let cancelled=false;setFigureSVG('');const q=new URLSearchParams({kind:processKind,rank:String(rank),language:lang,...Object.fromEntries(Object.entries(networkFilter).map(([k,v])=>[k,String(v)]))});fetch(`/api/tasks/${id}/figure?${q}`).then(async r=>{if(!r.ok)throw Error(await r.text());return r.text()}).then(svg=>{if(!cancelled)setFigureSVG(svg)}).catch(e=>{if(!cancelled)setError(String(e))});return()=>{cancelled=true}},[view,id,tab,rank,lang,processKind,networkFilter]);
 useEffect(()=>{if(!task||layoutLoaded.current===task.id)return;layoutLoaded.current=task.id;const l=task.layout||{};setMaps(l.maps??false);setCompact(l.compact??true);setHorizontal(l.horizontal??false);if(l.figure)setFigure(l.figure);if(l.rank)setRank(l.rank)},[task?.id]);
 useEffect(()=>{if(view?.job?.mode==='network'){setTab('process');setProcessKind('network')}},[view?.job?.mode,id]);
 useEffect(()=>{if(view&&!view.paths.some((p:Any)=>p.rank===rank))setRank(view.paths[0]?.rank||1)},[view,rank]);
 function open(taskId:string){navigationEpoch.current++;closeDrawing();if(id)localStorage.setItem('pagen-draft-'+id,reply);setReply(localStorage.getItem('pagen-draft-'+taskId)||'');setZoomDrawing(null);setRenameDialog(null);setNetworkFilter({family:'',phase:'',network_limit:24,max_depth:100});setFigureSVG('');setExporting(false);setAtom(null);setResumeDialog(false);setEditor(null);setError('');window.history.pushState({},'',`?task=${taskId}`);selectTask(taskId);setView(null);setRank(1);setPage('task');setTab('mechanism');loaded.current=''}
 useEffect(()=>{const pop=()=>{navigationEpoch.current++;const query=new URLSearchParams(location.search),next=query.get('task');closeDrawing();selectTask(next);setPage(pageFromLocation(query));setChatQuery('');setView(null);setEditor(null);setExporting(false);setResumeDialog(false);setRenameDialog(null);setZoomDrawing(null);setFigureSVG('');setNetworkFilter({family:'',phase:'',network_limit:24,max_depth:100});setReply(next?localStorage.getItem('pagen-draft-'+next)||'':'');loaded.current=''};window.addEventListener('popstate',pop);return()=>window.removeEventListener('popstate',pop)},[]);
 useEffect(()=>{const escape=(e:KeyboardEvent)=>{if(e.key!=='Escape'||busy||e.defaultPrevented)return;if(drawingOpen){cancelDrawing();return}if(zoomDrawing)setZoomDrawing(null);else if(renameDialog)setRenameDialog(null);else if(exporting)setExporting(false);else if(resumeDialog)setResumeDialog(false);else if(editor)setEditor(null);};window.addEventListener('keydown',escape);return()=>window.removeEventListener('keydown',escape)},[drawingOpen,zoomDrawing,renameDialog,exporting,resumeDialog,editor,busy]);
 const [followConversation,setFollowConversation]=useState({id:'',request:0});
 function jumpToConversation(){if(id)setFollowConversation(prev=>({id,request:prev.request+1}))}
 const openedTask=useRef(''),wasLiveTask=useRef(false),seenQuestion=useRef(''),pinScroll=useRef('');
 useLayoutEffect(()=>{
  if(page!=='task'||!id||!task||task.id!==id)return;
  if(task.live){wasLiveTask.current=true;pinScroll.current='';return}
  const opening=openedTask.current!==id,justFinished=wasLiveTask.current;
  if(!opening&&!justFinished&&pinScroll.current!==id)return;
  const end=document.querySelector<HTMLElement>('#research-dialogue .conversation-end');
  const dock=document.querySelector('.conversation-dock');
  const limit=()=>dock?.getBoundingClientRect().top??window.innerHeight;
  const near=!!end&&end.getBoundingClientRect().bottom<=limit()+80;
  if(justFinished&&!opening&&!near){wasLiveTask.current=false;openedTask.current=id;pinScroll.current='';return}
  const panel=document.getElementById('result-panel');
  if(task.has_result&&!panel)return;
  wasLiveTask.current=false;openedTask.current=id;pinScroll.current=id;
  let expected=window.scrollY,timer=0,adjusting=false;
  const place=()=>{
   if(pinScroll.current!==id)return;
   const headerEl=taskHeader.current;
   if(headerEl?.parentElement)headerEl.parentElement.style.setProperty('--task-sticky-height',`${headerEl.offsetHeight}px`);
   const header=headerEl?.getBoundingClientRect().bottom||0;
   const node=document.getElementById('result-panel');
   const top=Math.max(0,node?node.getBoundingClientRect().top+window.scrollY-header-8:(end?window.scrollY+end.getBoundingClientRect().bottom-limit()+12:window.scrollY));
   adjusting=true;
   expected=top;
   if(Math.abs(window.scrollY-top)>2)window.scrollTo({top,behavior:'instant'});
   expected=window.scrollY;
   adjusting=false;
   window.clearTimeout(timer);
   timer=window.setTimeout(()=>{if(pinScroll.current===id)pinScroll.current=''},400);
  };
  place();
  const root=document.querySelector('.task-page');
  const observer=new ResizeObserver(place);
  if(root)observer.observe(root);
  const onScroll=()=>{if(!adjusting&&Math.abs(window.scrollY-expected)>4)pinScroll.current=''};
  window.addEventListener('scroll',onScroll,{passive:true});
  return()=>{observer.disconnect();window.removeEventListener('scroll',onScroll);window.clearTimeout(timer)};
 },[page,id,task?.id,task?.live,task?.finished,task?.has_result,view,task?.messages?.length,task?.model_events?.length]);
 useLayoutEffect(()=>{
  const key=task?.question?(task.question.id||task.question.question||''):'';
  if(!key||seenQuestion.current===key)return;
  seenQuestion.current=key;
  const card=document.querySelector<HTMLElement>('.question-card');
  if(!card)return;
  const dock=document.querySelector('.conversation-dock')?.getBoundingClientRect().top??window.innerHeight;
  const header=taskHeader.current?.getBoundingClientRect().bottom||0;
  const box=card.getBoundingClientRect();
  if(box.bottom>dock-8)window.scrollBy({top:box.bottom-dock+12,behavior:'instant'});
  const top=card.getBoundingClientRect().top;
  if(top<header+8)window.scrollBy({top:top-header-8,behavior:'instant'});
 },[task?.question]);
 useEffect(()=>{
  if(!id||!task||task.id!==id||task.live||task.archived||task.status!=='task_ready'||!task.job||!task.task_digest)return;
  const key='autosearch:'+id+':'+task.task_digest;
  if(sessionStorage.getItem(key))return;
  sessionStorage.setItem(key,'1');
  act(()=>api(`/tasks/${id}/search`,'POST',{task_digest:task.task_digest,language:lang})).catch(()=>sessionStorage.removeItem(key));
 },[id,task?.id,task?.status,task?.live,task?.archived,task?.task_digest,lang]);
 async function sendReply(){if(!id||task?.live||task?.archived||!reply.trim())return;const target=id;await api(`/tasks/${target}/message`,'POST',{text:reply,language:lang});if(activeId.current===target){setReply('');jumpToConversation()}localStorage.removeItem('pagen-draft-'+target);await refresh(target)}
 async function decideAddedRule(confirmed:boolean){if(!id||task?.live||task?.archived||!task?.pending_added_rule)return;await api(`/tasks/${id}/added-rule/confirm`,'POST',confirmed?{confirmed:true}:{discard:true});setNotice(confirmed?(lang==='zh'?'这条规则已保存。之后新建的任务会用到它。':'This rule is saved. A task built after this can use it.'):(lang==='zh'?'这条提议已放弃，没有保存。':'This proposal was discarded and was not saved.'));await refresh()}
 async function create(text=input){
  if(!text.trim()&&!attachedDrawing)return;
  const navigation=navigationEpoch.current;
  function showModelSettings(issue:unknown,current?:Any){
   if(navigation!==navigationEpoch.current)return;
   if(current){savedSettings.current=JSON.stringify(current);setSettings(current)}
   changeNewInput(text);setFromResearchPreflight(true);setError(friendlyError(issue,lang==='zh'));setPage('settings')
  }
  if(text.trim()){
   const connection=await api('/settings');
   if(!(connection.model_ready??connection.key_saved)){
    showModelSettings(connection.model_issue||MODEL_KEY_MISSING,connection);return
   }
  }
  if(navigation!==navigationEpoch.current)return;
  let d;
  try{d=await api('/tasks','POST',{text:text.trim(),language:lang,...(attachedDrawing?{drawing_document:attachedDrawing}:{})})}
  catch(e){if([MODEL_KEY_MISSING,MODEL_CONFIG_UNREADABLE].includes((e as Any).code)){showModelSettings((e as Any).code);return}throw e}
  if(navigation!==navigationEpoch.current)return;
  localStorage.removeItem('pagent-attached-drawing');setAttachedDrawing(null);localStorage.removeItem('pagen-new-draft');setInput('');open(d.id)
 }
 function openDrawing(restore=false){setError('');hydrateOpenDrawing.current=false;drawingDraftAtOpen.current=localStorage.getItem('pagent-drawing-draft-'+(id||'new'));const saved=readSavedDrawing('pagent-drawing-draft-'+(id||'new'));const base:Drawing=id?(task?.drawing_working_document||task?.drawing_document||emptyDrawing()):(attachedDrawing||emptyDrawing());const usableSaved=saved?.atoms?.some((a:Any)=>a.element==='R')&&base.atoms.some(a=>a.element==='*')?null:saved;const draft=restore?(usableSaved||(!id&&readSavedDrawing('pagent-attached-drawing'))||base):(id?(usableSaved||base):base);setDrawDraft(draft);sessionStorage.setItem('pagent-drawing-open',id||'new');setDrawingOpen(true)}
 useEffect(()=>{if(!hydrateOpenDrawing.current||!drawingOpen||!id||task?.id!==id)return;hydrateOpenDrawing.current=false;drawingDraftAtOpen.current=localStorage.getItem('pagent-drawing-draft-'+id);const base:Drawing=task.drawing_working_document||task.drawing_document||emptyDrawing(),saved=readSavedDrawing('pagent-drawing-draft-'+id);setDrawDraft(saved?.atoms?.some((a:Any)=>a.element==='R')&&base.atoms.some(a=>a.element==='*')?base:saved||base)},[drawingOpen,id,task?.id]);
 const workingDrawing=JSON.stringify(task?.drawing_working_document),lastWorkingDrawing=useRef<{id:string|null,document:string}>({id:null,document:''});
 useEffect(()=>{if(task?.id!==id)return;const previous=lastWorkingDrawing.current;lastWorkingDrawing.current={id,document:workingDrawing};if(previous.id===id&&previous.document!==workingDrawing&&task?.drawing_working_document){if(drawingOpen)setDrawDraft(task.drawing_working_document);localStorage.setItem('pagent-drawing-draft-'+id,workingDrawing)}},[id,workingDrawing]);
 function readSavedDrawing(key:string){try{return JSON.parse(localStorage.getItem(key)||'null')}catch{return null}}
 function changeNewInput(value:string){setInput(value);if(value)localStorage.setItem('pagen-new-draft',value);else localStorage.removeItem('pagen-new-draft')}
 function newResearch(){navigationEpoch.current++;if(id)localStorage.setItem('pagen-draft-'+id,reply);hydrateOpenDrawing.current=false;closeDrawing();window.history.pushState({},'','/');setPage('new');selectTask(null);setView(null);setReply('');setInput('');setAttachedDrawing(null);setDrawDraft(emptyDrawing());setEditor(null);setExporting(false);setResumeDialog(false);setRenameDialog(null);setZoomDrawing(null);setError('');loaded.current=''}
 async function answerQuestion(text:string){if(!id||task?.live||task?.archived)return;const target=id;await api(`/tasks/${target}/message`,'POST',{text,language:lang});if(activeId.current===target){setReply('');jumpToConversation()}await refresh(target)}
 const taskHeader=useRef<HTMLDivElement>(null);
 const taskComposer=useRef<HTMLDivElement>(null);
 useEffect(()=>{
  const header=taskHeader.current,composer=taskComposer.current,parent=header?.parentElement;
  if(!header||!composer||!parent)return;
  const update=()=>{
   parent.style.setProperty('--task-sticky-height',`${header.offsetHeight}px`);
   parent.style.setProperty('--task-composer-height',`${composer.offsetHeight}px`);
  };
  const observer=new ResizeObserver(update);
  update();observer.observe(header);observer.observe(composer);
  return()=>observer.disconnect();
 },[page,id,!!task]);
 function closeDrawing(){sessionStorage.removeItem('pagent-drawing-open');setDrawingOpen(false)}
 function cancelDrawing(){const key='pagent-drawing-draft-'+(id||'new');if(drawingDraftAtOpen.current==null)localStorage.removeItem(key);else localStorage.setItem(key,drawingDraftAtOpen.current);setDrawDraft(id?(task?.drawing_working_document||task?.drawing_document||emptyDrawing()):(attachedDrawing||emptyDrawing()));closeDrawing()}
 function changeDrawing(d:Drawing){setDrawDraft(d);localStorage.setItem('pagent-drawing-draft-'+(id||'new'),JSON.stringify(d))}
 async function assistDrawing(text:string){if(task?.live)throw Error(lang==='zh'?'请等待本轮完成，或先停止并保存。':'Wait for this run to finish, or stop and save it first.');const navigation=navigationEpoch.current,basis=drawDraft;const d=await api('/structures/assist','POST',{text,document:basis,task_id:id,language:lang,research_text:!id?input:undefined});localStorage.setItem('pagent-drawing-draft-'+d.id,JSON.stringify(drawDraft));if(navigation!==navigationEpoch.current)return;sessionStorage.setItem('pagent-drawing-open',d.id);if(!id){if(JSON.stringify(readSavedDrawing('pagent-drawing-draft-new'))===JSON.stringify(drawDraft))localStorage.removeItem('pagent-drawing-draft-new');if(JSON.stringify(readSavedDrawing('pagent-attached-drawing'))===JSON.stringify(drawDraft))localStorage.removeItem('pagent-attached-drawing');localStorage.removeItem('pagen-new-draft');setInput('');setAttachedDrawing(null);window.history.replaceState({},'',`?task=${d.id}`);selectTask(d.id);setPage('task')}const started=Date.now()/1000;setTaskCache(old=>({...old,[d.id]:{...old[d.id],id:d.id,live:true,action:'ask',interaction:'drawing',started,phase:'model_waiting',phase_since:started,model_events:old[d.id]?.model_events||[],messages:old[d.id]?.messages||[]}}));setDrawingOpen(true);await refresh(d.id)}
 async function undoDrawing(){if(!id)return;const d=await api(`/tasks/${id}/drawing/undo`,'POST',{document:drawDraft});changeDrawing(d.document);await refresh()}
 async function saveDrawing(){const sketchDocument=drawDraft;if(!id&&!sketchDocument.atoms.length){closeDrawing();return}localStorage.setItem('pagent-drawing-draft-'+(id||'new'),JSON.stringify(sketchDocument));closeDrawing();if(task?.live)return;if(id){await api(`/tasks/${id}/drawing`,'PUT',{document:sketchDocument,language:lang});await refresh()}else{setAttachedDrawing(sketchDocument.atoms.length?sketchDocument:null);if(sketchDocument.atoms.length)localStorage.setItem('pagent-attached-drawing',JSON.stringify(sketchDocument))}localStorage.removeItem('pagent-drawing-draft-'+(id||'new'));if(id)setTimeout(()=>document.querySelector<HTMLTextAreaElement>('.reply-row textarea')?.focus({preventScroll:true}),0)}
 function beginEdit(){if(!task?.job||!id)return;let draft=null;try{const saved=JSON.parse(sessionStorage.getItem('pagen-task-editor-'+id)||'null');if(saved?.task_digest===task.task_digest)draft=saved.draft}catch{}setEditor(structuredClone(draft||task.job));setNotice(draft?(lang==='zh'?'已恢复未保存的编辑草稿':'Restored unsaved edits'):'')}
 function discardEdits(){if(id)sessionStorage.removeItem('pagen-task-editor-'+id);setEditor(null)}
 useEffect(()=>{if(editor&&id&&task?.task_digest)sessionStorage.setItem('pagen-task-editor-'+id,JSON.stringify({task_digest:task.task_digest,draft:editor}))},[editor,id,task?.task_digest]);
 useEffect(()=>{const leave=(e:BeforeUnloadEvent)=>{if(key.trim()||(settings&&savedSettings.current&&JSON.stringify(settings)!==savedSettings.current)){e.preventDefault();e.returnValue=''}};window.addEventListener('beforeunload',leave);return()=>window.removeEventListener('beforeunload',leave)},[key,settings]);
 function formUpdate(key:string,value:any){setEditor((j:Any)=>({...j,[key]:value}))}
 async function saveJob(){await api(`/tasks/${id}/job`,'PUT',editor);if(id)sessionStorage.removeItem('pagen-task-editor-'+id);setEditor(null);await refresh()}
 function exportAvailable(kind:string){
  if(kind==='zip')return !!view;
  if(kind==='html')return !!view?.paths?.length;
  if(figure.language==='both')return false;
  return !!view&&(kind!=='print'&&tab==='process'||!!view?.paths?.length);
 }
 async function download(kind:string){if(!id||!exportAvailable(kind))return;setBusy(true);setError('');try{
  const q=new URLSearchParams({kind:tab==='process'?processKind:'path',rank:String(rank),language:figure.language,width_mm:String(figure.width_mm),font_size:String(figure.font_size),orientation:figure.orientation,mono:String(mono),maps:String(maps),label_offset:String(figure.label_offset),...Object.fromEntries(Object.entries(networkFilter).map(([k,v])=>[k,String(v)]))});
  if(kind==='print'){
   const path=`/api/tasks/${id}/print?${q}`;
   window.open(path,'_blank');
   return;
  }
  let blob:Blob;let ext=kind;
  if(kind==='zip'||kind==='html'){const r=await fetch(`/api/tasks/${id}/export`,{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({...figure,...networkFilter,maps,mono,compact,ranks:view?.paths?.length?[rank]:[],format:kind})});if(!r.ok)throw Error(await r.text());blob=await r.blob()}
  else {const svgResponse=await fetch(`/api/tasks/${id}/figure?${q}`);if(!svgResponse.ok)throw Error(await svgResponse.text());const svg=await svgResponse.text();if(kind==='svg')blob=new Blob([svg],{type:'image/svg+xml'});else{
   const doc=new DOMParser().parseFromString(svg,'image/svg+xml'),box=doc.documentElement.getAttribute('viewBox')!.split(' ').map(Number);const fittedMm=/^([\d.]+)mm$/.exec(doc.documentElement.getAttribute('width')||'');const width=Math.round((fittedMm?+fittedMm[1]:figure.width_mm)/25.4*figure.dpi);const height=Math.round(width*box[3]/box[2]);const sized=svg.replace(/<svg\b([^>]*)>/,(tag,attrs)=>'<svg'+attrs.replace(/\swidth="[^"]+"/,' width="'+width+'"').replace(/\sheight="[^"]+"/,' height="'+height+'"')+'>');const source=new Blob([sized],{type:'image/svg+xml'}),url=URL.createObjectURL(source),image=new Image();image.width=width;image.height=height;await new Promise((resolve,reject)=>{image.onload=resolve;image.onerror=reject;image.src=url});const canvas=document.createElement('canvas');canvas.width=width;canvas.height=height;const context=canvas.getContext('2d')!;context.imageSmoothingEnabled=true;context.fillStyle='white';context.fillRect(0,0,width,height);context.drawImage(image,0,0,width,height);URL.revokeObjectURL(url);const r=await fetch('/api/png',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({data:canvas.toDataURL('image/png'),dpi:figure.dpi})});if(!r.ok)throw Error(await r.text());blob=await r.blob();ext='png';
  }}
  const a=document.createElement('a');
  a.download=`PAGenT-${id}-${rank}.${ext}`;
  a.href=URL.createObjectURL(blob);
  const objectUrl=a.href;
  setTimeout(()=>URL.revokeObjectURL(objectUrl),5000);
  document.body.append(a);a.click();a.remove();
 }catch(e){setError(String(e))}finally{setBusy(false)}}
 const researchTasks=tasks.filter(a=>a.purpose!=='rule_intake');
 const chatRows=researchTasks.filter(a=>!!a.archived===(page==='archive')&&a.title.toLocaleLowerCase().includes(chatQuery.toLocaleLowerCase()));
 const material=task?.material_draft;
 const materialDrawings=(Array.isArray(task?.material_preview)?task.material_preview:[]).filter((drawing:Any)=>typeof drawing?.svg==='string'&&drawing.svg.trim());
 const materialNeedsConfirmation=!!(material&&!task?.live&&task?.status==='structure_ready'&&task?.structure_pending&&!task?.drawing_proposal);
 const showSavedMaterial=!!(material&&!task?.drawing_pending&&!task?.structure_pending&&!task?.job);
 const path=view?.paths[rank-1]||view?.paths[0];const timing=taskTiming(task,clock);
 function renderDrawing({d}:{d:Any}){return <div className={'drawing '+(d.polymer?'polymer-drawing':'small-molecule')} style={{width:'100%',maxWidth:680}} title={lang==='zh'?'点击放大；选择原子可追踪':'Click to enlarge; select an atom to track'} onClick={e=>{const circle=(e.target as Element).closest('[data-map]');if(circle)setAtom(Number(circle.getAttribute('data-map')));else{setZoomDrawing(d);setDrawingScale(1)}}}><button className="enlarge-structure" onClick={e=>{e.stopPropagation();setZoomDrawing(d);setDrawingScale(1)}} aria-label={lang==='zh'?'放大结构':'Enlarge structure'}><ArrowUpRight size={12}/>{lang==='zh'?'放大':'Enlarge'}</button><div style={{maxWidth:d.natural_width||680,margin:'0 auto'}} dangerouslySetInnerHTML={{__html:d.svg}}/>{(d.electronic_label||d.charge||d.radical_count>0)&&<div className="species-state">{d.electronic_label&&<span>{d.electronic_label[lang]}</span>}{!!d.charge&&<span>{lang==='zh'?'总电荷':'Charge'} {d.charge>0?'+':''}{d.charge}</span>}{d.radical_count>0&&!d.electronic_label&&<span>{d.radical_count===1?(lang==='zh'?'单自由基':'Monoradical'):d.radical_count===2?(lang==='zh'?'双自由基':'Diradical'):(lang==='zh'?`${d.radical_count} 个未配对电子`:`${d.radical_count} unpaired electrons`)}</span>}</div>}{d.polymer&&<div className="continuation-caption">{lang==='zh'?'虚线：无限续链；双斜杠：省略的有限链段。':'Dashed line: infinite continuation. Double slash: omitted finite segment.'}</div>}</div>}
 return <div className={"app desk"+(collapsed?" rd-collapsed":"")+(menu?" menu-open":"")}>{drawingOpen&&<React.Suspense fallback={<div className="modal-backdrop"><section className="structure-editor">{lang==='zh'?'正在加载结构编辑器…':'Loading structure editor…'}</section></div>}><StructureEditor value={drawDraft} onChange={changeDrawing} onClose={cancelDrawing} onApply={()=>act(saveDrawing)} lang={lang} busy={busy} error={error} connectionLost={connectionLost} aiBusy={task?.live} activityTask={task||undefined} clock={clock} onStop={()=>act(async()=>{if(id){await api(`/tasks/${id}/stop`,'POST');await refresh()}})} aiOutput={!task?.live&&task?.question?.question&&!task?.messages?.some((m:Any)=>m.role==='assistant'&&presentReply(m.content||'',lang)===presentReply(task.question.question,lang))?task.question.question:undefined} onAssist={async text=>(await act(async()=>{await assistDrawing(text);return true}))===true} onUndo={()=>act(undoDrawing)} canUndo={!!task?.can_undo_drawing&&JSON.stringify(drawDraft)===JSON.stringify(task?.drawing_working_document)}/></React.Suspense>} {atom&&<style>{`.drawing circle.map-${atom}{fill:#dcab6055;stroke:#ad8140;stroke-width:1.5}`}</style>}
  <div className="rd-mobile"><button aria-label={here?'导航':'Navigation'} aria-expanded={menu} onClick={()=>setMenu(!menu)}><Menu size={19}/></button><b>PAGenT</b><span>{pageLabel}</span><button aria-label={t.newTask} onClick={newResearch}><Plus size={18}/></button></div>
  {menu&&<button className="rd-shade" aria-label={here?'关闭导航':'Close navigation'} onClick={()=>setMenu(false)}/>}
  <aside className="sidebar" inert={drawingOpen||undefined} onClick={e=>{if((e.target as HTMLElement).closest('nav button,.recent-open,.new-button,.sidebar-bottom button'))setMenu(false)}}>
   <div className="rd-brand"><Logo/><strong>PAGenT</strong><button className="rd-fold" onClick={toggleSide} aria-label={here?'收起侧栏':'Collapse sidebar'}><PanelLeft size={18}/></button><button aria-label={here?'关闭':'Close'} onClick={()=>setMenu(false)}><X size={17}/></button></div>
   <div className="sidebar-tools">
    <button className="new-button" title={t.newTask} aria-label={t.newTask} onClick={newResearch}><SquarePen size={17}/>{t.newTask}</button>
   </div>
   <nav>
    {page!=='new'&&page!=='task'&&<button title={t.workspace} aria-label={t.workspace} onClick={()=>{navigationEpoch.current++;if(id){window.history.pushState({},'',`?task=${id}`);setPage('task')}else{window.history.pushState({},'','/');setFromResearchPreflight(false);setError('');setPage('new')}}}><FlaskConical size={16}/>{t.workspace}</button>}
    <button title={t.history} aria-label={t.history} className={page==='history'?'active':''} onClick={()=>openSection('history')}><History size={16}/>{t.history}<small>{researchTasks.filter(a=>!a.archived).length}</small></button>
    <button title={t.archivedChats} aria-label={t.archivedChats} className={page==='archive'?'active':''} onClick={()=>openSection('archive')}><Archive size={16}/>{t.archivedChats}<small>{tasks.filter(a=>a.archived).length}</small></button>
    <div className="sidebar-label">{here?'研究工具':'Research tools'}</div>
    <button className={page==='library'?'active':''} onClick={()=>openSection('library')}><Database size={16}/>{libraryTitle}</button>
    <button className={page==='calculations'?'active':''} onClick={()=>openSection('calculations')}><Cpu size={16}/>{calcTitle}</button>
    <button title={lang==='zh'?'专家笔记':'Expert Notes'} aria-label={lang==='zh'?'专家笔记':'Expert Notes'} className={page==='notes'?'active':''} onClick={()=>openSection('notes')}><BookOpen size={16}/>{lang==='zh'?'专家笔记':'Expert Notes'}</button>
    <button title={t.rules} aria-label={t.rules} className={page==='rules'?'active':''} onClick={()=>openSection('rules')}><Layers size={16}/>{t.rules}</button>
   </nav>
   <div className="sidebar-label rd-recent">{t.recent}
    <button type="button" className={'sidebar-icon'+(sidebarSearch?' active':'')} aria-label={t.searchChats} aria-pressed={sidebarSearch} title={t.searchChats} onClick={()=>setSidebarSearch(open=>{if(open)setSidebarQuery('');return !open})}><Search size={16}/></button></div>
   {sidebarSearch&&<input className="sidebar-filter" autoFocus aria-label={`${t.recent} · ${t.searchChats}`} placeholder={t.searchChats} value={sidebarQuery} onChange={e=>setSidebarQuery(e.target.value)}/>}
   <div className="recent-tasks">{researchTasks.filter(a=>!a.archived&&a.title.toLocaleLowerCase().includes(sidebarQuery.trim().toLocaleLowerCase())).slice(0,sidebarQuery.trim()?24:9).map(a=><div key={a.id} className={'recent-row'+(id===a.id&&page==='task'?' selected':'')}><button type="button" className="recent-open" title={a.title} aria-label={a.title} onClick={()=>open(a.id)}><span className="chat-title">{a.title}</span><span className="chat-preview">{tr(a.status)}</span></button><button type="button" className="recent-archive" aria-label={`${t.archive}: ${a.title}`} title={a.live?t.archiveRunning:t.archive} disabled={a.live||busy} onClick={()=>act(()=>manageChat(a,{archived:true}))}><Archive size={15} aria-hidden="true"/></button></div>)}</div>
   <div className="sidebar-bottom">
    <button className="rd-lang" aria-label={here?'Switch to English':'切换到中文'} onClick={()=>language(here?'en':'zh')}><Globe2 size={16}/>{here?'English':'中文'}</button>
    <button title={t.settings} aria-label={t.settings} className={page==='settings'?'active':''} onClick={()=>{setFromResearchPreflight(false);openSection('settings')}}><Settings size={16}/>{t.settings}</button>
   </div>
   <PaneResizeHandle edge="sidebar" label={lang==='zh'?'拖动调整侧栏宽度，双击恢复默认':'Drag to resize the sidebar; double-click to reset'}/>
  </aside>
  <div className="workspace" inert={drawingOpen||undefined}>{connectionLost&&<div className="error-banner" role="status">{disconnectedMessage(lang==='zh')}</div>}<header className="topbar"><div>{collapsed&&<button className="rd-fold" onClick={toggleSide} aria-label={here?'展开侧栏':'Show sidebar'}><PanelLeft size={18}/></button>}{page!=='new'&&<strong>{pageLabel}</strong>}</div>

   </header>
  {error&&<div className="error-banner"><AlertCircle size={15}/><span>{error}</span><button onClick={()=>setError('')}><X size={14}/></button></div>}
  {page==='rules'&&<Rules language={lang}/>}
  {page==='notes'&&<ExpertNotes language={lang} setLanguage={language}/>}
  {page==='library'&&<>{libraryError&&<p className="rd-alert">{libraryError}</p>}<LibraryPage lang={lang} api={api} library={library}/></>}
  {page==='calculations'&&<Calculations lang={lang} api={api}/>}
  {page==='new'&&<main className="new-page"><div className="new-chat">
   <h1>{here?'想研究什么？':"What would you like to explore?"}</h1>
   <div className="new-composer">
   {attachedDrawing&&<div className="attached-structure"><Atom size={14}/><span>{attachedDrawing.name||(lang==='zh'?'手绘结构':'Drawn structure')}</span><div className="attachment-actions"><button aria-label={lang==='zh'?'编辑结构':'Edit structure'} title={lang==='zh'?'编辑结构':'Edit structure'} onClick={()=>openDrawing()}><Pencil size={13}/></button><button aria-label={lang==='zh'?'移除结构':'Remove structure'} title={lang==='zh'?'移除结构':'Remove structure'} onClick={()=>{setAttachedDrawing(null);localStorage.removeItem('pagent-attached-drawing')}}><X size={14}/></button></div></div>}
   <textarea maxLength={12000} aria-label={t.request} placeholder={here?'描述材料、反应条件和你想解释的现象…':'Describe the material, conditions and what you want to explain…'} value={input} onChange={e=>{changeNewInput(e.target.value)}} onKeyDown={e=>{if(e.key==='Enter'&&!e.shiftKey&&!e.nativeEvent.isComposing&&!busy){e.preventDefault();act(()=>create())}}}/>
   <div className="rd-compose-tools"><button type="button" className="composer-add" aria-label={attachedDrawing?(lang==='zh'?'查看结构':'View structure'):(lang==='zh'?'绘制结构':'Draw structure')} title={attachedDrawing?(lang==='zh'?'查看结构':'View structure'):(lang==='zh'?'绘制结构':'Draw structure')} disabled={busy} onClick={()=>openDrawing()}><Pencil size={15}/>{attachedDrawing?(here?"查看结构":"View structure"):(here?"绘制结构":"Draw structure")}</button><Guide lang={lang}/>{library?.model&&<button className="rd-model" title={t.settings} onClick={()=>openSection('settings')}>{library.model.toLowerCase()==='deepseek-flash'?'DeepSeek Flash':library.model}{library.effort&&<small>{library.effort}</small>}<ChevronDown size={14}/></button>}<button type="button" className="primary" title={t.send} aria-label={t.send} disabled={busy||(!input.trim()&&!attachedDrawing)} onClick={()=>act(()=>create())}><ArrowUp size={21} strokeWidth={2.3}/></button></div>
   </div>{!attachedDrawing&&(readSavedDrawing('pagent-drawing-draft-new')?.atoms?.length||readSavedDrawing('pagent-attached-drawing')?.atoms?.length)>0&&<button type="button" className="draft-resume" title={lang==='zh'?'继续上次保存的绘图':'Resume the last saved drawing'} onClick={()=>openDrawing(true)}>{lang==='zh'?'继续草稿':'Resume draft'}</button>}{!input&&localStorage.getItem('pagen-new-draft')&&<button type="button" className="text-draft-resume" title={lang==='zh'?'恢复上次保存的研究需求':'Restore the saved research request'} onClick={()=>setInput(localStorage.getItem('pagen-new-draft')||'')}>{lang==='zh'?'恢复文字':'Restore text'}</button>}
  </div></main>}
  {(page==='history'||page==='archive')&&<main className="history-page">
   {page==='history'&&<div className="page-heading"><h1>{t.history}</h1><button onClick={()=>file.current?.click()}><Upload size={14}/>{t.import}</button></div>}
   <div className="archive-tools"><input aria-label={t.searchChats} placeholder={t.searchChats} value={chatQuery} onChange={e=>setChatQuery(e.target.value)}/></div>
   <ul className="history-list">{chatRows.map(a=>{
    const archived=page==='archive',date=chatListDate(archived?(a.archived_at??a.created):a.created,lang);
    const unarchive=lang==='zh'?'取消归档':'Unarchive';
    return <li className={'chat-list-row '+(archived?'archived-chat-row':'history-chat-row')} key={a.id}>
     <button className="archive-open" title={a.title} onClick={()=>open(a.id)}><span>{a.title}</span></button>
     {date?<time className="chat-list-date" dateTime={date.iso}>{date.short}</time>:<span className="chat-list-date">—</span>}
     {archived?<div className="archive-actions">
      <button className="restore-chat" disabled={busy} aria-label={`${unarchive}: ${a.title}`} onClick={()=>act(()=>manageChat(a,{archived:false}))}>{unarchive}</button>
      <button disabled={busy||a.live} aria-label={`${t.deleteTask}: ${a.title}`} onClick={()=>act(async()=>{if(!window.confirm(t.deleteConfirm))return;await api('/tasks/'+a.id,'DELETE');if(activeId.current===a.id)selectTask(null);await refresh()})}>{t.deleteTask}</button>
     </div>:
     <div className="archive-actions">
      <button disabled={busy} onClick={()=>act(()=>renameChat(a))}>{t.rename}</button>
      <button disabled={busy||a.live} aria-label={`${t.archive}: ${a.title}`} title={a.live?t.archiveRunning:t.archive} onClick={()=>act(()=>manageChat(a,{archived:true}))}>{t.archive}</button>
      <button disabled={busy||a.live} onClick={()=>act(async()=>{if(!window.confirm(t.deleteConfirm))return;await api('/tasks/'+a.id,'DELETE');if(activeId.current===a.id)selectTask(null);await refresh()})}>{t.deleteTask}</button>
     </div>}
    </li>;
   })}</ul>{!chatRows.length&&<p>{page==='archive'&&!chatQuery?t.emptyArchive:t.emptyHistory}</p>}
  </main>}
  {page==='settings'&&settings&&<main className="settings-page"><h1>{t.settings}</h1><section className="settings-group"><h2>{lang==='zh'?'通用':'General'}</h2><div className="settings-form"><label>{lang==='zh'?'界面语言':'Interface language'}<select aria-label={lang==='zh'?'界面语言':'Interface language'} value={lang} onChange={e=>language(e.target.value==='en'?'en':'zh')}><option value="zh">中文</option><option value="en">English</option></select></label></div></section><section className="settings-group"><h2>{lang==='zh'?'模型':'Model'}</h2><p>{t.settingsIntro}</p><div className="settings-form">{(key.trim()||(savedSettings.current&&JSON.stringify(settings)!==savedSettings.current))&&<p className="unsaved-note">{lang==='zh'?'设置已修改，尚未保存。':'Settings changed; not saved yet.'}</p>}{[['base_url',t.baseURL],['model',t.model]].map(([k,label])=><label key={k}>{label}<input value={settings[k]} onChange={e=>setSettings({...settings,[k]:e.target.value})}/></label>)}<label>{t.format}<select value={settings.api_format} onChange={e=>setSettings({...settings,api_format:e.target.value})}><option>chat</option><option>responses</option></select></label><label>{t.effort}<input aria-label="reasoning_effort" value={settings.reasoning_effort??''} placeholder={lang==='zh'?'留空则不发送':'Leave blank to omit'} onChange={e=>setSettings({...settings,reasoning_effort:e.target.value})}/><small className="settings-hint">{lang==='zh'?'按厂商文档原样填写 reasoning_effort 的值，例如 low、high、max、xhigh。':'Type the reasoning_effort value exactly as the vendor documents it, e.g. low, high, max, xhigh.'}</small></label><label>{lang==='zh'?'额外请求参数（JSON）':'Extra request parameters (JSON)'}<textarea className="settings-json" aria-label="extra_body" rows={3} spellCheck={false} value={settings.extra_body??''} placeholder='{"thinking": {"type": "enabled"}}' onChange={e=>setSettings({...settings,extra_body:e.target.value})}/><small className="settings-hint">{lang==='zh'?'按厂商文档原样填写思考开关等参数，会原样并入每次请求，例如 {"thinking": {"type": "enabled"}} 或 {"enable_thinking": true}。留空则不发送。':'Parameters such as the thinking switch, typed as the vendor documents them and merged into every request as-is, e.g. {"thinking": {"type": "enabled"}} or {"enable_thinking": true}. Leave blank to send none.'}</small></label><label>{t.key}<div className="saved-key"><input type="password" placeholder={settings.key_saved?'••••••••':''} value={key} onChange={e=>setKey(e.target.value)} autoComplete="new-password"/><small><Check size={12}/>{settings.key_saved?t.keySaved:t.keyMissing}</small></div></label><button className="primary" disabled={busy||!(key.trim()||(savedSettings.current&&JSON.stringify(settings)!==savedSettings.current))} onClick={()=>act(async()=>{const c=await api('/settings','PUT',{...settings,api_key:key});savedSettings.current=JSON.stringify(c);setSettings(c);setKey('');setNotice(t.successful)})}>{t.save}<Check size={14}/></button><button type="button" disabled={busy||!settings.model_ready||!!key.trim()||JSON.stringify(settings)!==savedSettings.current} onClick={()=>act(async()=>{setNotice('');const result=await api('/settings/test','POST');setNotice(result.configured_model_listed?(lang==='zh'?'连接通过，已在模型列表中找到当前模型。未测试余额或生成。':'Connection passed and the configured model is listed. Balance and generation were not tested.'):(lang==='zh'?'已连通模型服务，但模型列表里没有当前配置的模型。':'The model service is reachable, but the configured model is not in the returned list.'))})}>{lang==='zh'?'测试已保存的连接':'Test saved connection'}</button>{fromResearchPreflight&&<button type="button" onClick={()=>{setFromResearchPreflight(false);setError('');setPage('new')}}>{lang==='zh'?'回到研究草稿':'Return to research draft'}</button>}{notice&&<p className="save-banner" role="status">{notice}</p>}</div></section></main>}
  {page==='task'&&task&&<main className="task-page"><MechanismPanel key={task.id} task={task} lang={lang}/><div className="task-sticky-header" ref={taskHeader}><div className="task-heading"><div><div className="eyebrow">{lang==='zh'?'研究':'Research'} / {id?.slice(0,6).toUpperCase()}</div><h1>{task.title}</h1><div className="task-tags"><span className={'status '+(task.stop_requested?'stopping':task.status)}>{task.stop_requested?(lang==='zh'?'正在停止':'Stopping'):tr(task.status)}</span>{task.job&&<><span className="target-label"><span className="target-chip-text">{targetPrimary(task.job,lang)}</span>{targetSecondary(task.job)&&<details className="target-structure"><summary>{lang==='zh'?'结构':'Structure'}</summary><code>{targetSecondary(task.job)}</code></details>}</span><span>{lightLabel(task.job.conditions?.max_photons,lang)}</span>{task.job.conditions?.oxygen_reservoir&&<span>{lang==='zh'?'持续供氧':'Open oxygen supply'}</span>}<span>{stopLabel(task.job,lang)}</span>{task.job.assumptions?.[0]&&<span>{task.job.assumptions[0]}</span>}</>}</div></div><div className="task-actions"><button onClick={jumpToConversation}>{lang==='zh'?'回到最新':'Latest message'}</button><button onClick={()=>act(()=>renameChat(task))}>{t.rename}</button><button type="button" className="export-html" disabled={busy||htmlExporting} aria-busy={htmlExporting} onClick={()=>exportHtml(task.title)}>{htmlExporting?<><span className="export-html-spinner" aria-hidden="true"/>{lang==='zh'?'导出中…':'Exporting…'}</>:<><Download size={14}/>{lang==='zh'?'导出 HTML':'Export HTML'}</>}</button>{task.archived&&<button disabled={busy} onClick={()=>act(()=>manageChat(task,{archived:false}))}><ArchiveRestore size={15} aria-hidden="true"/>{t.restoreArchive}</button>}{task.live?<button disabled={busy||task.stop_requested} onClick={()=>act(async()=>{await api(`/tasks/${id}/stop`,'POST');await refresh()})}><svg width="13" height="13" viewBox="0 0 13 13" aria-hidden="true"><rect x="1.5" y="1.5" width="10" height="10" rx="1.5" fill="currentColor"/></svg>{task.stop_requested?(lang==='zh'?'正在停止…':'Stopping…'):t.stop}</button>:(task.checkpoint_exists||['paused','error','interrupted','needs_attention','api_limit_reached'].includes(task.status))&&<button disabled={task.archived||busy||task.stop_requested} onClick={()=>task.recovery_action==='search'?setResumeDialog(true):act(async()=>{await api(`/tasks/${id}/resume`,'POST',{changes:{},language:lang});await refresh()})}><RotateCcw size={14}/>{task.recovery_action==='review'?(lang==='zh'?'重试审阅':'Retry review'):task.recovery_action==='agent'?(lang==='zh'?'继续处理':'Continue'):task.recovery_source==='checkpoint'?(lang==='zh'?'从保存处继续':'Continue from checkpoint'):task.recovery_source==='saved_job'?(lang==='zh'?'重新开始搜索':'Restart search'):t.resume}</button>}{view&&<button className="primary" onClick={()=>{setNotice('');setExporting(true)}}><Download size={14}/>{t.export}</button>}</div></div>
   {!task.job&&!view&&task.research_sources?<div className="rd-panel-source">
    <span><Check size={14}/>{lang==='zh'?'已接受 '+task.research_sources.steps+' 步':task.research_sources.steps+' accepted steps'}{task.research_sources.pending&&(lang==='zh'?' · 有一步待定':' · One provisional step')}</span>
    {timing.seconds>0&&<small>{lang==='zh'?'本轮用时':'Turn time'} {duration(timing.seconds)}</small>}
    <Sources task={task} lang={lang}/>
   </div>:<div className="progress-strip"><div><Activity size={15} className={task.live?'pulsing':''}/><span>{task.stop_requested?(lang==='zh'?'正在停止':'Stopping'):(task.live?t.running:tr(task.status))}</span>{task.live&&task.phase==='search'&&Number(task.progress?.silent_seconds)>15&&<small className="strip-heartbeat">{lang==='zh'?`仍在搜索 · ${Math.round(task.progress.silent_seconds)}s 无新状态`:`Still searching · ${Math.round(task.progress.silent_seconds)}s`}</small>}</div><div><small>{timing.kind==='search'?(lang==='zh'?'搜索用时':'Search time'):(lang==='zh'?'本轮用时':'Turn time')}</small><strong>{duration(timing.seconds)}</strong></div><div><small>{t.expanded}</small><strong>{number(task.progress?.expanded??view?.expanded)}</strong></div><div><small>{task.job?.mode==='network'?(lang==='zh'?'反应事件':'Reaction events'):t.candidate}</small><strong>{number(task.job?.mode==='network'?(view?.network_counts?.events??task.progress?.events):(view?.paths.length??task.search_summary?.path_count??task.progress?.candidate_paths))}</strong></div><div><small>{t.checkpoint}</small><strong>{task.checkpoint_exists?t.saved:'—'}</strong></div></div>}{view&&<div className="view-tabs" id="result-tabs">{[['mechanism',GitBranch],['process',Activity],['record',FileText]].map(([name,Icon]:any)=><button key={name} disabled={view.job.mode==='network'&&name==='mechanism'} className={tab===name?'active':''} onClick={()=>{setTab(name);requestAnimationFrame(()=>{const panel=document.getElementById('result-panel');const header=taskHeader.current?.getBoundingClientRect().bottom||0;if(!panel)return;window.scrollTo({top:Math.max(0,panel.getBoundingClientRect().top+window.scrollY-header-8),behavior:'instant'})})}}><Icon size={15}/>{tr(name)}</button>)}<div className={'verified '+view.verification.status}>{view.verification.status==='passed'?<Check size={12}/>:<AlertCircle size={12}/>}{view.verification.status==='pending'&&(task.status==='paused'||task.status==='interrupted'||view.stop_reason==='user_stopped')?(lang==='zh'?'已停止，尚未核验':'Stopped before checks'):tr(view.verification.status)}</div></div>}</div>
   {task.error&&<div className="error-card"><AlertCircle size={18}/><div><strong>{t.error}</strong><p>{lang==='zh'?'本轮未完成，已保留现有进度。':'This run did not finish. Existing progress is saved.'}</p><details><summary>{lang==='zh'?'查看原因':'View reason'}</summary><p>{friendlyError(task.error,lang==='zh')}</p></details></div></div>}
   <div className="research-main">
    {(materialDrawings.length>0||materialNeedsConfirmation||showSavedMaterial)&&<section className="ready-card material-card" aria-label={lang==='zh'?'研究结构':'Research structure'}>
     {materialNeedsConfirmation?<><div><h2>{t.structureReady}</h2><span>{t.confirmStructureHint}</span></div><h3>{material.name}</h3><p className="muted">{material.description}</p>{material.repeat_smiles&&<code>{material.repeat_smiles}</code>}</>:<><h2>{material?.name||(lang==='zh'?'研究结构':'Research structure')}</h2>{showSavedMaterial&&<><span className="status">{material.confirmed?(lang==='zh'?'结构已确认':'Structure confirmed'):(lang==='zh'?'待确认结构':'Structure awaiting confirmation')}</span><p className="muted">{lang==='zh'?'结构已随对话保存；可继续补充研究任务。':'Structure saved with this conversation; continue with a research request.'}</p></>}</>}
     {materialDrawings.map((d:Any,i:number)=><React.Fragment key={i}>{renderDrawing({d})}</React.Fragment>)}
     {materialNeedsConfirmation&&<>{material.assumptions?.length>0&&<ul>{material.assumptions.map((a:string,i:number)=><li key={i}>{a}</li>)}</ul>}<footer><span className="muted">{t.noSearchYet}</span><button className="primary" disabled={busy||task.archived} onClick={()=>act(async()=>{await api(`/tasks/${id}/structure/confirm`,'POST',{confirmed:true,structure_sha256:material.structure_sha256,language:lang});await refresh();document.querySelector<HTMLTextAreaElement>('.reply-row textarea')?.focus({preventScroll:true})})}>{t.confirmStructure}<Check size={14}/></button></footer></>}
    </section>}
    <div id="research-dialogue" className="task-conversation">
     <ModelActivity key={task.id} task={task} lang={lang} clock={clock} connectionLost={connectionLost}
      followEnabled={!drawingOpen&&!zoomDrawing&&!editor&&!exporting&&!renameDialog&&!resumeDialog}
      followRequest={followConversation.id===task.id?followConversation.request:0}/>
     {task.pending_added_rule&&<AddedRuleProposal rule={task.pending_added_rule} language={lang} busy={busy||!!task.live||!!task.archived} onConfirm={()=>act(()=>decideAddedRule(true))} onDiscard={()=>act(()=>decideAddedRule(false))}/>}
    </div>
   {!task.live&&task.status==='drawing_proposed'&&task.drawing_proposal&&<section className="ready-card"><h2>{lang==='zh'?'结构草稿已生成':'Structure draft ready'}</h2><p>{presentReply(task.drawing_proposal.explanation||'',lang)}</p><button className="primary" disabled={busy||task.archived} onClick={()=>openDrawing()}>{lang==='zh'?'查看结构':'Review structure'}</button></section>}
   {task.question&&<div className="question-card"><span><AlertCircle size={18}/>{t.question}</span><p>{presentReply(task.question.question,lang)}</p>{task.question.options?.map((o:string)=><button key={o} disabled={busy||task.live||task.archived} onClick={()=>act(()=>answerQuestion(o))}>{presentReply(o,lang)}</button>)}</div>}
   {!task.live&&(!task.has_result||view)&&!path&&<VerifiedPrefix events={task.model_events||[]} lang={lang} titleFor={e=>reactionName({raw_event:e,rule:e?.rule_id||'reaction'},lang)}/>}
   {view?<><div id="result-panel">
    {tab==='mechanism'&&<>
     {view.paths.length>1&&<div className="path-controls"><div className="path-select">{view.paths.map((p:Any)=><button type="button" key={p.rank} className={rank===p.rank?'active':''} aria-pressed={rank===p.rank} onClick={()=>setRank(p.rank)}>{t.path} {String(p.rank).padStart(2,'0')}<span>{p.steps.filter((s:Any)=>s.physical).length} {t.events}</span></button>)}</div></div>}
     {path?<CleanMechanism steps={path.steps} lang={lang} titleFor={step=>reactionName(step,lang)} onEnlarge={drawing=>{setZoomDrawing({...drawing,clean:true});setDrawingScale(1)}}/>:<div className="empty-result"><GitBranch size={30}/><h2>{t.no_hit}</h2><p>{tr(view.stop_reason)}</p></div>}
     {id&&path&&<WrittenMechanism taskId={id} rank={path.rank} lang={lang} replayStatus={view.verification.status} resultDigest={view.verification.result_sha256} revision={task.finished}/>}
    </>}
    {tab==='process'&&<div className="process-panel"><div className="plot-controls"><div className="segmented"><button className={processKind==='history'?'active':''} onClick={()=>setProcessKind('history')}>{t.historyPlot}</button><button className={processKind==='network'?'active':''} onClick={()=>setProcessKind('network')}>{t.networkPlot}</button></div>{processKind==='network'&&<><select aria-label={t.family} value={networkFilter.family} onChange={e=>setNetworkFilter({...networkFilter,family:e.target.value})}><option value="">{t.family}: {t.all}</option>{[...new Set(view.network.links.map((l:Any)=>l.family))].map((v:any)=><option key={v}>{v}</option>)}</select><select aria-label={t.phase} value={networkFilter.phase} onChange={e=>setNetworkFilter({...networkFilter,phase:e.target.value})}><option value="">{t.phase}: {t.all}</option>{[...new Set(view.network.nodes.map((n:Any)=>n.phase))].filter(Boolean).map((v:any)=><option key={v}>{v}</option>)}</select><label>{t.depthFilter}<input type="number" min={0} max={100} value={networkFilter.max_depth} onChange={e=>setNetworkFilter({...networkFilter,max_depth:+e.target.value})}/></label><label>{t.networkLimit}<input type="number" min={10} max={1000} value={networkFilter.network_limit} onChange={e=>setNetworkFilter({...networkFilter,network_limit:+e.target.value})}/></label></>}</div><div className="plot" dangerouslySetInnerHTML={{__html:figureSVG}}/>{processKind==='history'&&!view.trace.length&&<p>{t.historyMissing}</p>}<p className="muted">{processKind==='network'?t.networkHint:t.viewOnly}</p><details><summary>{t.truncation}</summary><pre>{JSON.stringify(view.truncation,null,2)}</pre></details></div>}
    {tab==='record'&&<div className="record-panel"><h2>{lang==='zh'?'模型说明与研究记录':'Model notes and research record'}</h2><div className="agent-report"><Markdown text={presentReply(task.research_report||task.response?.report||t.none,lang)}/></div><details><summary>{t.verification}</summary><pre>{JSON.stringify(view.verification,null,2)}</pre></details><details><summary>{t.conditions}</summary><pre>{JSON.stringify(view.job,null,2)}</pre></details><details><summary>{t.source}</summary><pre>{JSON.stringify(view.source_sha256,null,2)}</pre></details></div>}
   </div></>:!task.live&&!['task_ready','structure_ready','structure_confirmed','drawing_proposed'].includes(task.status)&&!(task.status==='reported'&&(task.messages?.length||task.model_events?.length||task.response?.report))&&!task.question&&<div className="waiting-canvas"><div className="waiting-symbol"><Logo/></div><p>{(()=>{const stopped=['paused','interrupted','no_hit'].includes(task.status);const known=task.search_summary?.path_count??task.progress?.candidate_paths;if(stopped&&known===0){const n=Number(task.progress?.expanded??0);const sec=Math.max(0,Math.round(Number(task.progress?.total_elapsed_seconds)||0));return lang==='zh'?`已停止，没有候选路径。已展开 ${n} 个状态，搜索 ${sec} 秒。`:`Stopped with no candidate path. ${n} states expanded, ${sec} s of search.`;}if(task.has_result)return lang==='zh'?'正在载入机理图…':'Loading mechanism figures…';if(task.status==='reported')return lang==='zh'?'本轮回复已完成，可在下方继续对话。':'Reply complete. Continue the conversation below.';if(task.status==='not_achievable')return lang==='zh'?'模型判断：任务无法完成。':'Model concluded: not achievable.';if(['paused','interrupted','no_hit'].includes(task.status))return lang==='zh'?'本轮已停止，进度已保存。可继续处理或发送新的要求。':'This run stopped and progress is saved. Continue or send a new request.';return t.noResult;})()}</p></div>}
   {task.material_history?.length>0&&<details className="material-history"><summary>{lang==='zh'?'历史结构版本':'Material version history'}</summary>{task.material_history.map((d:Any)=><div key={d.structure_sha256}><strong>{lang==='zh'?'版本':'Version'} {d.version||1} · {d.name}</strong><code>{d.repeat_smiles}</code><small>{d.confirmed?(lang==='zh'?'此版本曾确认':'Previously confirmed'):(lang==='zh'?'未确认':'Unconfirmed')}</small></div>)}</details>}
   </div>
   <div className="conversation-dock" ref={taskComposer}><div className="conversation"><div className="reply-row"><button type="button" className="composer-add" aria-label={(task.drawing_working_document||task.drawing_document)?(lang==='zh'?'查看结构':'View structure'):(lang==='zh'?'绘制结构':'Draw structure')} disabled={busy||!!task.archived} onClick={()=>openDrawing()}><Plus size={18}/></button><textarea maxLength={12000} readOnly={task.live||busy||task.archived} aria-label={t.chat} placeholder={task.live?'':t.chat} value={reply} onChange={e=>{setReply(e.target.value);if(id)localStorage.setItem('pagen-draft-'+id,e.target.value)}} onKeyDown={e=>{if(e.key==='Enter'&&!e.shiftKey&&!e.nativeEvent.isComposing&&!task.live&&!busy){e.preventDefault();act(sendReply)}}}/><button className="primary" aria-label={t.send} disabled={!reply.trim()||busy||task.live||task.archived} onClick={()=>act(async()=>{await sendReply()})}><ArrowUpRight size={17}/><span className="composer-send-label">{t.send}</span></button></div></div></div>
  </main>}
  </div>
  {zoomDrawing&&<div className="modal-backdrop" onClick={e=>{if(e.target===e.currentTarget)setZoomDrawing(null)}}><div className={"modal structure-zoom"+(zoomDrawing.clean?" clean-structure-zoom":"")}><header><h2>{lang==='zh'?'结构放大':'Structure detail'}</h2><button aria-label={t.cancel} onClick={()=>setZoomDrawing(null)}><X size={18}/></button></header><div className="zoom-controls"><button disabled={drawingScale<=.5} onClick={()=>setDrawingScale(Math.max(.5,drawingScale-.25))}>−</button><span>{Math.round(drawingScale*100)}%</span><button disabled={drawingScale>=3} onClick={()=>setDrawingScale(Math.min(3,drawingScale+.25))}>+</button><button onClick={()=>setDrawingScale(1)}>{lang==='zh'?'适应窗口':'Fit'}</button></div><div className="zoom-scroll"><div style={{width:`${drawingScale*100}%`,minWidth:zoomDrawing.clean?0:300}} dangerouslySetInnerHTML={{__html:zoomDrawing.svg}}/></div>{!zoomDrawing.clean&&<><details><summary>{lang==='zh'?'映射结构文本':'Mapped structure text'}</summary><code>{zoomDrawing.mapped_smiles}</code></details><p>{zoomDrawing.polymer?(lang==='zh'?'虚线：无限续链；双斜杠：省略的有限链段。':'Dashed line: infinite continuation. Double slash: omitted finite segment.'):(lang==='zh'?'独立连通组分；原子编号与当前步骤一致。':'Separate connected component; atom mapping matches the step.')}</p></>}</div></div>}
  {renameDialog&&<div className="modal-backdrop"><form className="modal" onSubmit={e=>{e.preventDefault();act(async()=>{await manageChat(renameDialog,{title:renameTitle.trim()});setRenameDialog(null)})}}><header><h2>{t.rename}</h2><button type="button" aria-label={t.cancel} onClick={()=>setRenameDialog(null)}><X size={18}/></button></header><label>{t.title}<input autoFocus maxLength={200} value={renameTitle} onChange={e=>setRenameTitle(e.target.value)}/></label><footer><button type="button" onClick={()=>setRenameDialog(null)}>{t.cancel}</button><button className="primary" disabled={busy||!renameTitle.trim()} type="submit">{t.save}</button></footer></form></div>}
  {editor&&<div className="modal-backdrop"><div className="modal editor"><header><h2>{t.edit}</h2><button aria-label={lang==='zh'?'关闭并保留编辑草稿':'Close and retain draft'} onClick={()=>setEditor(null)}><X size={18}/></button></header><p>{lang==='zh'?'更改在保存后才生效。关闭会保留编辑草稿，放弃修改则清除草稿。':'Changes take effect after saving. Closing retains your draft; discarding clears it.'}</p>{notice&&<p>{notice}</p>}<div className="form-grid"><label>{t.oxygen}<input type="number" min={0} max={10} value={editor.reactants.filter((r:Any)=>r.smiles==='[O][O]').reduce((a:number,r:Any)=>a+(r.count||1),0)} onChange={e=>formUpdate('reactants',[...editor.reactants.filter((r:Any)=>r.smiles!=='[O][O]'),...(+e.target.value>0?[{smiles:'[O][O]',count:+e.target.value,role:'oxidant'}]:[])])}/></label><fieldset className="selector-list" disabled={editor.mode==='network'}><legend>{t.target}</legend><SelectorFields value={editor.target||{smiles:'',scope:'molecule'}} onChange={v=>formUpdate('target',v)} lang={lang} disabled={editor.mode==='network'}/></fieldset><label>{t.mode}<select disabled={editor.mode==='network'} value={editor.mode==='network'||editor.search.stop_after_paths===2147483647?'fixed_depth':'min_paths'} onChange={e=>formUpdate('search',{...editor.search,stop_after_paths:e.target.value==='fixed_depth'?2147483647:1})}><option value="min_paths">{t.min_paths}</option><option value="fixed_depth">{t.fixed_depth}</option></select></label><label>{t.depth}<input type="number" min={1} max={24} value={editor.search.depth} onChange={e=>formUpdate('search',{...editor.search,depth:+e.target.value})}/></label><label>{t.paths}<input type="number" min={1} max={100} disabled={editor.mode==='network'||editor.search.stop_after_paths===2147483647} value={editor.search.stop_after_paths===2147483647?1:editor.search.stop_after_paths} onChange={e=>formUpdate('search',{...editor.search,stop_after_paths:+e.target.value,max_paths:Math.max(16,+e.target.value)})}/></label><label className="check"><input type="checkbox" checked={editor.conditions.allow_thermal} onChange={e=>formUpdate('conditions',{...editor.conditions,allow_thermal:e.target.checked})}/>{t.thermal}</label><label>{t.light}<input type="number" min={0} placeholder={lang==='zh'?'不限':'Unlimited'} value={editor.conditions.max_photons??''} onChange={e=>formUpdate('conditions',{...editor.conditions,max_photons:e.target.value===''?null:+e.target.value})}/></label><label className="check"><input type="checkbox" checked={editor.search.time_budget_seconds!=null} onChange={e=>formUpdate('search',{...editor.search,time_budget_seconds:e.target.checked?120:null})}/>{t.timeout}</label><label>{t.seconds}<input type="number" disabled={editor.search.time_budget_seconds==null} value={editor.search.time_budget_seconds??120} onChange={e=>formUpdate('search',{...editor.search,time_budget_seconds:+e.target.value})}/></label><label>{lang==='zh'?'必经条件的位置':'Intermediate requirement location'}<select disabled={editor.mode==='network'} value={editor.constraints?.scope||'target_dependency'} onChange={e=>formUpdate('constraints',{...editor.constraints,scope:e.target.value})}><option value="target_dependency">{lang==='zh'?'位于目标生成依赖链上':'On the target dependency chain'}</option><option value="appearance">{lang==='zh'?'体系中曾出现':'Appeared anywhere in the system'}</option></select></label><SelectorList title={t.via} values={editor.constraints?.via||[]} onChange={v=>formUpdate('constraints',{...editor.constraints,via:v})} lang={lang} disabled={editor.mode==='network'}/><SelectorList title={t.ordered} values={editor.constraints?.ordered||[]} onChange={v=>formUpdate('constraints',{...editor.constraints,ordered:v})} lang={lang} disabled={editor.mode==='network'}/></div><details><summary>{t.advanced}</summary><div className="form-grid">{['budget','beam'].map(k=><label key={k}>{tr(k)}<input type="number" min={1} value={editor.search[k]} onChange={e=>formUpdate('search',{...editor.search,[k]:+e.target.value})}/></label>)}</div><pre>{JSON.stringify(editor.conditions,null,2)}</pre></details><footer><button onClick={discardEdits}>{lang==='zh'?'放弃修改':'Discard changes'}</button><button className="primary" disabled={busy} onClick={()=>act(saveJob)}>{t.save}<Check size={14}/></button></footer></div></div>}
  {resumeDialog&&<Resume task={task!} t={t} busy={busy} onClose={()=>setResumeDialog(false)} onConfirm={changes=>act(async()=>{await api(`/tasks/${id}/resume`,'POST',{changes,confirmed:true,language:lang});setResumeDialog(false);await refresh()})}/>}
  {exporting&&<div className="modal-backdrop"><div className="modal export-modal"><header><h2>{t.export}</h2><button aria-label={lang==='zh'?'关闭导出':'Close export'} onClick={()=>setExporting(false)}><X size={18}/></button></header><div className="form-grid"><label>{t.width}<select value={figure.width_mm} onChange={e=>setFigure({...figure,width_mm:+e.target.value})}><option value={85}>{t.single}</option><option value={180}>{t.double}</option></select></label><label>{t.font}<input type="number" min={6} max={18} value={figure.font_size} onChange={e=>setFigure({...figure,font_size:+e.target.value})}/></label><label>{t.orientation}<select value={figure.orientation} onChange={e=>setFigure({...figure,orientation:e.target.value})}><option value="vertical">{t.vertical}</option><option value="horizontal">{t.horizontal}</option></select></label><label>{t.language}<select value={figure.language} onChange={e=>setFigure({...figure,language:e.target.value})}><option value="zh">中文</option><option value="en">English</option><option value="both">{lang==='zh'?'中英双语（仅 HTML / ZIP）':'Chinese & English (HTML / ZIP)'}</option></select></label><label>{t.labelOffset}<input type="number" min={-30} max={30} value={figure.label_offset} onChange={e=>setFigure({...figure,label_offset:+e.target.value})}/></label><label>DPI<select value={figure.dpi} onChange={e=>setFigure({...figure,dpi:+e.target.value})}><option>300</option><option>600</option></select></label><label className="check"><input type="checkbox" checked={mono} onChange={e=>setMono(e.target.checked)}/>{t.mono}</label><label className="check"><input type="checkbox" checked={figure.checkpoint} onChange={e=>setFigure({...figure,checkpoint:e.target.checked})}/>{t.includeCheckpoint}</label></div><div className="export-actions">{[['svg',t.svg],['png',t.png],['print',t.print],['html',lang==='zh'?'独立 HTML':'Standalone HTML'],['zip',t.package]].map(([kind,label])=><button key={kind} disabled={busy||!exportAvailable(kind)} onClick={()=>download(kind)}><Download size={15}/>{label}<ArrowUpRight size={13}/></button>)}</div><button className="save-layout" onClick={()=>act(async()=>{await api(`/tasks/${id}/layout`,'PUT',{maps,compact,horizontal,figure,rank});setNotice(t.successful)})}>{t.save} · {t.figure}</button>{busy&&<small>{t.downloadBusy}</small>}{notice&&<small>{notice}</small>}</div></div>}
  <input ref={file} type="file" accept=".json,.gz" hidden onChange={e=>{const f=e.target.files?.[0];if(f)act(async()=>{const r=await fetch('/api/import',{method:'POST',body:f});if(!r.ok)throw Error(await r.text());open((await r.json()).id)});e.target.value=''}}/>
 </div>
}
function Resume({task,t,busy,onClose,onConfirm}:{task:Any,t:typeof zh,busy:boolean,onClose:()=>void,onConfirm:(c:Any)=>void}){const old=task.job?.search||{};const [change,setChange]=useState(false),[depth,setDepth]=useState(old.depth||12),[budget,setBudget]=useState(old.budget||2500),[pathCount,setPathCount]=useState(old.stop_after_paths||1);return <div className="modal-backdrop"><div className="modal small"><header><h2>{t.proposed}</h2><button onClick={onClose}><X size={18}/></button></header><p>{t.restoreHint}</p>{task.search_summary?.stop_reason==='path_limit'&&<p>{t.pathLimitResumeHint}</p>}<label className="check"><input type="checkbox" checked={change} onChange={e=>setChange(e.target.checked)}/>{t.advanced}</label>{change?<div className="form-grid"><label>{t.depth}<input type="number" min={old.depth} max={24} value={depth} onChange={e=>setDepth(+e.target.value)}/></label><label>{t.budget}<input type="number" min={old.budget} value={budget} onChange={e=>setBudget(+e.target.value)}/></label>{old.stop_after_paths!==2147483647&&<label>{t.paths}<input type="number" min={old.stop_after_paths} max={100} value={pathCount} onChange={e=>setPathCount(+e.target.value)}/></label>}</div>:<p>{t.unchanged}</p>}<p className="muted">{t.approval}</p><footer><button onClick={onClose}>{t.cancel}</button><button className="primary" disabled={busy||task.live||(change&&(!Number.isInteger(depth)||!Number.isInteger(budget)||depth<old.depth||budget<old.budget||!Number.isInteger(pathCount)||pathCount<old.stop_after_paths))} onClick={()=>onConfirm(change?{depth,budget,...(pathCount!==old.stop_after_paths?{stop_after_paths:pathCount}:{})}:{})}>{t.confirmResume}<ArrowRight size={14}/></button></footer></div></div>}

createRoot(document.getElementById('root')!).render(<App/>);
