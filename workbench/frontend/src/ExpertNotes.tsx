import React,{useEffect,useReducer,useRef,useState} from 'react';
import {ArrowUpRight,X,PanelRightOpen,PanelRightClose} from 'lucide-react';
import Markdown from './Markdown';
import {Reasoning,ToolLine} from './ModelActivity';
import {activityRecords,activityKey,ActivityRecord} from './activity';
import {PaneResizeHandle} from './panelResize';
import {Language} from './i18n';
import './expert-notes.css';

type B={zh:string,en:string};
type Lit={kind:'lit',title:B,doi:B,quote:B,ok:boolean,chk?:B,qok?:boolean,qchk?:B,qurl?:string};
type Own={kind:'own',body:B};
type Ev=Lit|Own;
type Sentence={id:string,txt:B,ev:Ev[]};
type Sec={id:string,h:B};
type State=Record<string,string[]>;
type Turn={role:'user'|'bot',text:string,events?:any[],live?:boolean};
type Dlg={turns:Turn[],scope:string|null};

const CAPS={zh:1500,en:1000};
const T={zh:{
 title:'专家笔记',sw_on:'开启',sw_off:'关闭',upd:'更新于',ev:'依据',ev_n:'条',ev_empty:'这一句还没有挂依据。',
 k_own:'个人',k_lit:'文献',f_doi:'DOI',f_quote:'原句',f_title:'标题',f_qchk:'原句核对',tr_s:'搜索',tr_o:'打开',tr_l:'列出对话',tr_r:'读取对话',pend:'待确认',ok_btn:'确认',drop_btn:'丢弃',ev_add_own:'添加个人依据',ev_find:'帮我找文献',
 p_correct:'更正',p_delete:'删除',d_title:'对话',d_add:'新增',d_del:'删除',d_move:'移动',d_rewrite:'改写',d_ok:'确认写入',d_no:'放弃',
 d_over:'写入后{x}将超出上限（中文版 1,500 字 / 英文版 1,000 词），无法确认。请先合并或压缩现有条目。',d_merge:'提出合并方案',
 ov_close:'关闭',dock_ph:'提问或更新',send:'发送',thinking:'正在思考',open_panel:'展开依据面板',close_panel:'收起依据面板',resize:'拖动调整依据面板宽度，双击恢复默认'
},en:{
 title:'Expert Notes',sw_on:'On',sw_off:'Off',upd:'Updated',ev:'Evidence',ev_n:'',ev_empty:'No evidence is attached to this sentence yet.',
 k_own:'Personal',k_lit:'Literature',f_doi:'DOI',f_quote:'Quote',f_title:'Title',f_qchk:'Quote check',tr_s:'Search',tr_o:'Open',tr_l:'List sessions',tr_r:'Read session',pend:'Pending',ok_btn:'Confirm',drop_btn:'Discard',ev_add_own:'Add personal evidence',ev_find:'Find literature',
 p_correct:'Correct',p_delete:'Delete',d_title:'Chat',d_add:'Added',d_del:'Removed',d_move:'Moved',d_rewrite:'Rewritten',d_ok:'Confirm and write',d_no:'Discard',
 d_over:'After writing, {x} would go over its cap (Chinese 1,500 characters / English 1,000 words), so it cannot be confirmed. Merge or compress existing notes first.',d_merge:'Propose a merge',
 ov_close:'Close',dock_ph:'Ask or update',send:'Send',thinking:'Thinking',open_panel:'Open the evidence panel',close_panel:'Close the evidence panel',resize:'Drag to resize the evidence panel; double-click to reset'
}};

const Bp=(zh:string,en:string):B=>({zh,en});
const clone=<X,>(o:X):X=>JSON.parse(JSON.stringify(o));
function nowStr(){const d=new Date();const p=(n:number)=>('0'+n).slice(-2);return d.getFullYear()+'-'+p(d.getMonth()+1)+'-'+p(d.getDate())+' '+p(d.getHours())+':'+p(d.getMinutes())}

class Model{
 secs:Sec[]=[];state:State={};sentences:Record<string,Sentence>={};enabled=true;uid=100;secUpd:Record<string,string>={};
 load(n:any){this.secs=n.secs||[];this.state=n.state||{};this.sentences=n.sentences||{};this.enabled=n.enabled!==false;
  let max=100;for(const k of [...Object.keys(this.sentences),...this.secs.map(s=>s.id)]){const m=/(\d+)$/.exec(k);if(m)max=Math.max(max,+m[1])}this.uid=max}
 injectedText(s:State,lg:Language){const out:string[]=[];this.secs.forEach(sec=>{const ids=s[sec.id]||[];if(!ids.length)return;out.push('## '+sec.h[lg]);out.push(ids.map(i=>this.sentences[i].txt[lg]).join(lg==='zh'?'':' '))});return out.join('\n')}
 count(s:State,lg:Language){const txt=this.injectedText(s,lg).replace(/\n/g,'');if(lg==='en')return txt.trim().split(/\s+/).filter(x=>x&&x!=='#'&&x!=='##').length;return Array.from(txt).length}
 over(a:State){const r={zh:this.count(a,'zh')>CAPS.zh,en:this.count(a,'en')>CAPS.en,any:false};r.any=r.zh||r.en;return r}
 payload(){return {enabled:this.enabled,secs:this.secs,state:this.state,sentences:this.sentences}}
}
function litWins(evs:Ev[]){evs=evs||[];return evs.some(e=>e.kind==='lit')?evs.filter(e=>e.kind!=='own'):evs}
function evKey(e:Ev){return e.kind+'|'+(e.kind==='lit'?e.doi.zh+'|'+e.quote.zh:e.body.zh)}
function dedupe(a:Ev[]){const seen:Record<string,1>={};return a.filter(e=>{const k=evKey(e);if(seen[k])return false;seen[k]=1;return true})}
function mkEv(e:any):Ev|null{
 if(!e||typeof e!=='object')return null;
 if(e.kind==='lit'&&(e.doi||e.title)){
  const c=e.check||{};let ck:B;
  if(c.status==='found'){const ti=(c.title||'')+(c.year?' ('+c.year+')':'');ck=c.match===false?Bp('Crossref 查到该 DOI，但标题与模型所述不符：'+ti,'DOI exists in Crossref but its title does not match what the model said: '+ti):Bp('Crossref 查到该 DOI：'+ti,'DOI found in Crossref: '+ti)}
  else if(c.status==='no_doi')ck=Bp('模型没有给出 DOI','The model gave no DOI');
  else if(c.status==='not_found')ck=Bp('Crossref 未查到该 DOI','DOI not found in Crossref');
  else if(c.status==='bad_format')ck=Bp('DOI 格式不对','Malformed DOI');
  else ck=Bp('Crossref 暂时无法访问，未核对','Crossref unreachable; not checked');
  const q=e.quote_check||{};const qok=q.status==='verified';
  const qc=qok?Bp('原句已在网页中核对','Quote found in a fetched page'):Bp('原句未能核对','Quote could not be verified');
  return {kind:'lit',title:Bp(e.title||'',e.title||''),doi:Bp(e.doi||'—',e.doi||'—'),quote:Bp(e.quote||'',e.quote||''),ok:false,chk:ck,qok,qchk:qc,qurl:q.url||''}}
 if(e.kind==='own'&&(e.body_zh||e.body_en))return {kind:'own',body:Bp(e.body_zh||e.body_en,e.body_en||e.body_zh)};
 return null}

const idleTask={live:false},liveTask={live:true};
async function api(path:string,method='GET',body?:any){
 const r=await fetch('/api'+path,{method,headers:body?{'Content-Type':'application/json'}:undefined,body:body?JSON.stringify(body):undefined});
 const j=await r.json().catch(()=>({}));
 if(!r.ok)throw Error(typeof j.detail==='string'?j.detail:String(r.status));
 return j}

export default function ExpertNotes({language,setLanguage}:{language:Language,setLanguage:(l:Language)=>void}){
 const lang=language;const t=T[lang];const zh=lang==='zh';
 const M=useRef(new Model()).current;
type Doc={secs:Sec[],state:State,sentences:Record<string,Sentence>};
type RowK='add'|'del'|'ctx'|'move'|'rewrite';
type DiffGroup={sec:Sec,rows:{k:RowK,id:string,evs?:Ev[]}[]};

function savedDoc():Doc{return clone({secs:M.secs,state:M.state,sentences:M.sentences})}
function evOut(e:Ev){return e.kind==='lit'?{kind:'lit',confirmed:!!e.ok,doi:e.doi.zh,title:e.title.zh,quote:e.quote.zh}:{kind:'own',body:e.body.zh}}
function docPayload(d:Doc){
 const sections:any[]=[];
 d.secs.forEach(sec=>{const ids=d.state[sec.id]||[];if(!ids.length)return;
  sections.push({id:sec.id,zh:sec.h.zh,en:sec.h.en,sentences:ids.map(i=>{const x=d.sentences[i];return {id:i,zh:x.txt.zh,en:x.txt.en,evidence:(x.ev||[]).map(evOut)}})})});
 return {count_zh:countDoc(d,'zh'),count_en:countDoc(d,'en'),sections}}
function overDoc(d:Doc){const r={zh:countDoc(d,'zh')>CAPS.zh,en:countDoc(d,'en')>CAPS.en,any:false};r.any=r.zh||r.en;return r}
function countDoc(d:{secs:Sec[],state:State,sentences:Record<string,Sentence>},lg:Language){const out:string[]=[];d.secs.forEach(sec=>{const ids=d.state[sec.id]||[];if(!ids.length)return;out.push('## '+sec.h[lg]);out.push(ids.map(i=>d.sentences[i].txt[lg]).join(lg==='zh'?'':' '))});const txt=out.join('\n').replace(/\n/g,'');if(lg==='en')return txt.trim().split(/\s+/).filter(x=>x&&x!=='#'&&x!=='##').length;return Array.from(txt).length}
function docSame(a:Doc,b:Doc){return JSON.stringify(docNorm(a))===JSON.stringify(docNorm(b))}
function docNorm(d:Doc){return d.secs.filter(s=>(d.state[s.id]||[]).length>0).map(s=>[s.id,s.h.zh,s.h.en,(d.state[s.id]||[]).map(i=>{const x=d.sentences[i];return [i,x.txt.zh,x.txt.en,(x.ev||[]).map(evKey)]})])}
function docWhere(d:Doc){const w:Record<string,{sec:string,pos:number}>={};d.secs.forEach(s=>(d.state[s.id]||[]).forEach((i,k)=>{w[i]={sec:s.id,pos:k}}));return w}
const txtOf=(x:Sentence)=>(x.txt.zh||'').trim()+'\u0000'+(x.txt.en||'').trim();

// Apply the model's full-document output on top of the current draft.
function applyDoc(out:any,base:Doc,saved:Doc):Doc{
 const nd:Doc={secs:[],state:{},sentences:{}};
 const usedS:Record<string,1>={},usedX:Record<string,1>={};
 (out.sections||[]).forEach((os:any)=>{
  if(!os||typeof os!=='object')return;
  let sid:string|null=typeof os.id==='string'&&!usedS[os.id]&&(base.secs.some(s=>s.id===os.id)||saved.secs.some(s=>s.id===os.id))?os.id:null;
  const old=sid?(base.secs.find(s=>s.id===sid)||saved.secs.find(s=>s.id===sid)):null;
  const hzh=os.zh!=null&&String(os.zh)!==''?String(os.zh):(old?old.h.zh:'');
  const hen=os.en!=null&&String(os.en)!==''?String(os.en):(old?old.h.en:'');
  if(!sid){
   const m=[...base.secs,...saved.secs].find(s=>!usedS[s.id]&&((hzh&&s.h.zh===hzh)||(hen&&s.h.en===hen)));
   sid=m?m.id:'x'+(++M.uid)}
  usedS[sid]=1;
  const ids:string[]=[];
  (Array.isArray(os.sentences)?os.sentences:[]).forEach((x:any)=>{
   if(!x||typeof x!=='object')return;
   const known:Sentence|undefined=typeof x.id==='string'?(base.sentences[x.id]||saved.sentences[x.id]):undefined;
   if(known&&!usedX[known.id]){
    const zh=x.zh!=null?String(x.zh):known.txt.zh,en=x.en!=null?String(x.en):known.txt.en;
    const changed=zh.trim()!==(known.txt.zh||'').trim()||en.trim()!==(known.txt.en||'').trim();
    const evs=(Array.isArray(x.evidence)?x.evidence:[]).map(mkEv).filter(Boolean) as Ev[];
    if(changed)nd.sentences[known.id]={id:known.id,txt:Bp(zh,en),ev:evs};
    else {const c=clone(known);if(evs.length)c.ev=dedupe((c.ev||[]).concat(evs));nd.sentences[known.id]=c}
    usedX[known.id]=1;ids.push(known.id)}
   else if(x.zh||x.en){
    const id='n'+(++M.uid);
    const evs=(Array.isArray(x.evidence)?x.evidence:[]).map(mkEv).filter(Boolean) as Ev[];
    nd.sentences[id]={id,txt:Bp(String(x.zh||x.en||''),String(x.en||x.zh||'')),ev:evs};
    usedX[id]=1;ids.push(id)}
  });
  if(!ids.length)return;
  nd.secs.push({id:sid,h:Bp(hzh,hen)});nd.state[sid]=ids;
 });
 return nd}

// Moved = not part of a longest common subsequence of the sentences both documents share
// (in the same section). A move across sections is always a move.
function movedSet(saved:Doc,draft:Doc){
 const ws=docWhere(saved),wd=docWhere(draft);const moved:Record<string,1>={};
 const A:string[]=[],B:string[]=[];
 saved.secs.forEach(s=>(saved.state[s.id]||[]).forEach(i=>{if(wd[i])A.push(i)}));
 draft.secs.forEach(s=>(draft.state[s.id]||[]).forEach(i=>{if(ws[i])B.push(i)}));
 const n=A.length,m=B.length;const dp:number[][]=Array.from({length:n+1},()=>new Array(m+1).fill(0));
 for(let i=n-1;i>=0;i--)for(let j=m-1;j>=0;j--)dp[i][j]=A[i]===B[j]?dp[i+1][j+1]+1:Math.max(dp[i+1][j],dp[i][j+1]);
 const keep:Record<string,1>={};let i=0,j=0;
 while(i<n&&j<m){if(A[i]===B[j]){keep[A[i]]=1;i++;j++}else if(dp[i+1][j]>=dp[i][j+1])i++;else j++}
 B.forEach(id=>{if(!keep[id]||ws[id].sec!==wd[id].sec)moved[id]=1});
 return moved}

function docDiff(saved:Doc,draft:Doc):DiffGroup[]{
 const ws=docWhere(saved),wd=docWhere(draft);const moved=movedSet(saved,draft);const out:DiffGroup[]=[];
 const done:Record<string,1>={};
 draft.secs.forEach(sec=>{
  const rows:DiffGroup['rows']=[];let changed=false;
  (draft.state[sec.id]||[]).forEach(id=>{
   const s=saved.sentences[id],x=draft.sentences[id];
   if(!ws[id]||!s){rows.push({k:'add',id});changed=true;return}
   if(txtOf(s)!==txtOf(x)){rows.push({k:'rewrite',id});changed=true;return}
   if(moved[id]){rows.push({k:'move',id});changed=true;return}
   const extra=(x.ev||[]).filter(e=>!(s.ev||[]).some(o=>evKey(o)===evKey(e)));
   if(extra.length){rows.push({k:'ctx',id,evs:extra});changed=true;return}
   if(JSON.stringify(s.ev.map(evKey))!==JSON.stringify(x.ev.map(evKey))){rows.push({k:'ctx',id,evs:[]});changed=true;return}
   rows.push({k:'ctx',id})});
  // sentences deleted from this saved section
  (saved.state[sec.id]||[]).forEach(id=>{if(!wd[id]){rows.push({k:'del',id});changed=true}});
  const oldSec=saved.secs.find(s=>s.id===sec.id);
  if(oldSec&&(oldSec.h.zh!==sec.h.zh||oldSec.h.en!==sec.h.en))changed=true;
  done[sec.id]=1;
  if(changed)out.push({sec,rows})});
 saved.secs.forEach(sec=>{
  if(done[sec.id])return;
  const rows= (saved.state[sec.id]||[]).filter(id=>!wd[id]).map(id=>({k:'del' as RowK,id}));
  if(rows.length)out.push({sec,rows})});
 return out}

 const [,force]=useReducer((x:number)=>x+1,0);
 const [loaded,setLoaded]=useState(false),[error,setError]=useState('');
 const [selected,setSelected]=useState<string|null>(null);
 const [pop,setPop]=useState<{id:string,x:number,y:number}|null>(null);
 const [evOpen,setEvOpen]=useState(true);
 const [input,setInput]=useState(''),[ovInput,setOvInput]=useState('');
 const [busy,setBusy]=useState(false);
 const [clock,setClock]=useState(()=>Date.now()/1000);
 useEffect(()=>{if(!busy)return;setClock(Date.now()/1000);const timer=setInterval(()=>setClock(Date.now()/1000),1000);return()=>clearInterval(timer)},[busy]);
 const draft=useRef<Doc|null>(null);const dlg=useRef<Dlg|null>(null);const reqSeq=useRef(0);const just=useRef<Record<string,1>>({});
 const dockInput=useRef<HTMLTextAreaElement>(null),ovRef=useRef<HTMLTextAreaElement>(null),thread=useRef<HTMLDivElement>(null);
 useEffect(()=>{api('/expert-notes').then(n=>{M.load(n);setLoaded(true)}).catch(e=>setError(String(e.message||e)))},[]);
 useEffect(()=>{document.body.classList.toggle('mechanism-panel-open',evOpen);return()=>document.body.classList.remove('mechanism-panel-open')},[evOpen]);
 // Scroll to the end only when the dialog opens or a message is added, so manual scrolling stays put.
 const dialogOpen=!!dlg.current,turnCount=dlg.current?dlg.current.turns.length:0;
 const eventCount=dlg.current?dlg.current.turns.reduce((n,m)=>n+(m.events?m.events.length:0),0):0;
 const follow=useRef(true),expectedTop=useRef<number|null>(null);
 useEffect(()=>{follow.current=true},[dialogOpen]);
 useEffect(()=>{
  const th=thread.current;if(!th)return;
  const onScroll=()=>{
   if(expectedTop.current!==null&&Math.abs(th.scrollTop-expectedTop.current)<2){expectedTop.current=null;return}
   follow.current=th.scrollHeight-th.scrollTop-th.clientHeight<32;
  };
  th.addEventListener('scroll',onScroll,{passive:true});
  return()=>th.removeEventListener('scroll',onScroll);
 },[dialogOpen]);
 // Scroll to the end only when the dialog opens or a message or streamed activity item is added,
 // and only while the reader is at the end, so manual scrolling stays put.
 useEffect(()=>{const th=thread.current;if(th&&follow.current){th.scrollTop=th.scrollHeight;expectedTop.current=th.scrollTop}},[dialogOpen,turnCount,eventCount]);
 useEffect(()=>{const k=(e:KeyboardEvent)=>{if(e.key==='Escape'){setPop(null);if(dlg.current)clearDlg()}};window.addEventListener('keydown',k);return()=>window.removeEventListener('keydown',k)},[]);
 useEffect(()=>{if(!pop)return;const c=(e:MouseEvent)=>{const el=e.target as HTMLElement;if(!el.closest('.notes-pop')&&!el.closest('.notes-sent'))setPop(null)};document.addEventListener('mousedown',c);return()=>document.removeEventListener('mousedown',c)},[pop]);
 useEffect(()=>{if(!selected)return;const c=(e:MouseEvent)=>{const el=e.target as HTMLElement;if(el.closest('.notes-pop')||el.closest('.notes-sent')||el.closest('.modal-backdrop'))return;setSelected(null)};document.addEventListener('mousedown',c);return()=>document.removeEventListener('mousedown',c)},[selected]);

 async function persist(){try{const n=await api('/expert-notes','PUT',M.payload());M.enabled=n.enabled!==false;setError('')}catch(e:any){setError(String(e.message||e))}}
 function openDlg(scope:string|null){if(!dlg.current){dlg.current={turns:[],scope:scope||null};draft.current=savedDoc()}else if(scope)dlg.current.scope=scope;force();setTimeout(()=>ovRef.current?.focus(),30)}
 function clearDlg(){reqSeq.current++;dlg.current=null;draft.current=null;setBusy(false);setOvInput('');force()}
 function applyResp(j:any){
  if(j.notes&&typeof j.notes==='object'&&Array.isArray(j.notes.sections)&&draft.current)draft.current=applyDoc(j.notes,draft.current,savedDoc());
  if(!dlg.current)dlg.current={turns:[],scope:null};
  const last=dlg.current.turns[dlg.current.turns.length-1];
  if(last&&last.role==='bot'&&last.live){last.live=false;last.text=j.reply||''}
  else dlg.current.turns.push({role:'bot',text:j.reply||''});
  force()}
 function callModel(sent:string){
  const turns=dlg.current?dlg.current.turns:[];
  const hist=turns.slice(0,-1).filter(m=>typeof m.text==='string'&&!(m.role==='bot'&&m.live)).slice(-10).map(m=>({role:m.role,text:m.text}));
  const my=++reqSeq.current;setBusy(true);
  // The turn's activity row is shown live while the backend works; the dialog polls it the way the main conversation polls a task.
  const live:Turn={role:'bot',text:'',events:[],live:true};
  if(dlg.current)dlg.current.turns.push(live);
  const body={text:sent,history:hist,notes:docPayload(savedDoc()),draft:docPayload(draft.current||savedDoc()),selected,lang};
  const fail=(msg:string)=>{if(my!==reqSeq.current||!dlg.current)return;setBusy(false);live.live=false;live.text=(zh?'调用失败：':'Request failed: ')+msg;force()};
  const poll=(id:string,next:number)=>{
   if(my!==reqSeq.current||!dlg.current)return;
   api('/expert-notes/chat/'+id+'?start='+next).then(j=>{
    if(my!==reqSeq.current||!dlg.current)return;
    if(Array.isArray(j.events)&&j.events.length){live.events=(live.events||[]).concat(j.events);force()}
    if(j.done){setBusy(false);if(j.error){live.live=false;live.text=(zh?'调用失败：':'Request failed: ')+j.error;force()}else applyResp(j.result||{});return}
    setTimeout(()=>poll(id,j.next||next),1000);
   }).catch(e=>fail(e.message));
  };
  api('/expert-notes/chat/start','POST',body).then(j=>poll(j.id,0)).catch(e=>fail(e.message));
  force()}
 function send(){const v=input.trim();if(!v||busy||dlg.current)return;setInput('');openDlg(null);dlg.current!.turns.push({role:'user',text:v});callModel(v)}
 function ovSend(){const v=ovInput.trim();const d=dlg.current;if(!v||busy||!d)return;setOvInput('');d.turns.push({role:'user',text:v});
  if(d.scope){const s=d.scope;callModel('【本次对话只针对这一句（id '+s+'）：'+M.sentences[s].txt.zh+' / '+M.sentences[s].txt.en+'。其它句子不要改动。】\n'+v)}else callModel(v);force()}
 function askFind(){if(busy||!selected)return;const m=zh?'帮我找这一句的文献依据。':'Find literature evidence for this sentence.';openDlg(null);dlg.current!.turns.push({role:'user',text:m});callModel(m)}
 function askMerge(){
  const p=draft.current;if(busy||!p||!dlg.current)return;
  const m=zh?'请提出合并方案，让总字数回到上限以内。':'Propose a merge so the total fits under the cap.';
  dlg.current.turns.push({role:'user',text:m});force();
  callModel(m)}
 function confirmPending(){
  const p=draft.current;if(!p||overDoc(p).any||busy)return;
  const saved=savedDoc(),groups=docDiff(saved,p),ts=nowStr();
  groups.forEach(g=>{M.secUpd[g.sec.id]=ts;g.rows.forEach(r=>{if(r.k==='add'||r.k==='rewrite'){just.current[r.id]=1;(p.sentences[r.id].ev||[]).forEach(e=>{if(e.kind==='lit')e.ok=true})}})});
  M.secs=clone(p.secs);M.state=clone(p.state);
  M.secs.forEach(s=>(M.state[s.id]||[]).forEach(i=>{const x=clone(p.sentences[i]);x.ev=litWins(x.ev);M.sentences[i]=x}));
  M.secs=M.secs.filter(s=>(M.state[s.id]||[]).length>0);
  const ids=M.secs.flatMap(s=>M.state[s.id]);if(selected&&ids.indexOf(selected)<0)setSelected(null);
  clearDlg();void persist()}
 function deleteSentence(id:string){setPop(null);openDlg(null);const nd=clone(draft.current||savedDoc());nd.secs.forEach(s=>{nd.state[s.id]=(nd.state[s.id]||[]).filter(i=>i!==id)});nd.secs=nd.secs.filter(s=>(nd.state[s.id]||[]).length>0);draft.current=nd;force()}
 if(!loaded)return <main className="rules-page expert-notes-page">{error&&<p className="muted">{error}</p>}</main>;
 const cnt=M.count(M.state,lang),cap=CAPS[lang],over=cnt>cap;
 const unitOf=(lg:Language)=>lg==='zh'?(zh?'字':'chars'):(zh?'词':'words');
 const langName=(lg:Language)=>lg==='zh'?(zh?'中文版':'Chinese version'):(zh?'英文版':'English version');
 const fmt=(n:number)=>n.toLocaleString(zh?'zh-CN':'en-US');
 const evs=selected&&M.sentences[selected]?litWins(M.sentences[selected].ev):[];
 const shownJust=just.current;just.current={};
 const p=draft.current&&!docSame(savedDoc(),draft.current)?draft.current:null,d=dlg.current;const ov=p?overDoc(p):{zh:false,en:false,any:false};
 const groups=p?docDiff(savedDoc(),p):[];
 function litDl(e:Lit){return <dl>{e.title&&e.title.zh&&<><dt>{t.f_title}</dt><dd>{e.title[lang]}</dd></>}<dt>{t.f_doi}</dt><dd>{e.doi[lang]}</dd><dt>{t.f_quote}</dt><dd>{e.quote[lang]}</dd>{e.qchk&&<><dt>{t.f_qchk}</dt><dd className={e.qok?'':'qbad'}>{e.qchk[lang]}</dd></>}{e.chk&&<><dt>Crossref</dt><dd>{e.chk[lang]}</dd></>}</dl>}
 function activityView(m:Turn){
  const rows=activityRecords(m.events||[]);
  const task=m.live?liveTask:idleTask;
  // Each thinking block and each tool call, in the order they happened, through the main conversation's own components.
  const nodes=rows.map(row=>{
   if(row.type==='tool')return <ToolLine key={activityKey(row)} row={row} task={task} clock={clock} zh={zh} connectionLost={false}/>;
   if(row.type!=='model')return null;
   const running=row.state==='running'&&!!m.live&&row.thinkingEnd==null;
   return <Reasoning key={activityKey(row)} row={row} running={running&&!row.pendingTool} clock={clock} zh={zh}/>;
  });
  return nodes.length?<>{nodes}</>:null}
 function line(r:{k:string,id:string,evs?:Ev[]}){const dd=draft.current;const s=(dd&&r.k!=='del'&&dd.sentences[r.id])||M.sentences[r.id];const txt=s.txt[lang];
  const evl=(evs:Ev[])=>litWins(evs).map((e,i)=><div className="notes-dl-ev" key={i}>{e.kind==='own'?t.k_own+'：'+e.body[lang]:t.k_lit+'：'+e.doi[lang]}</div>);
  if(r.k==='add'||r.k==='rewrite')return <div className="notes-dl add" key={r.k+r.id}><span className="tag">+ {r.k==='add'?t.d_add:t.d_rewrite}</span>{txt}{evl(s.ev)}</div>;
  if(r.k==='del')return <div className="notes-dl del" key={r.k+r.id}><span className="tag">− {t.d_del}</span>{txt}</div>;
  if(r.k==='move')return <div className="notes-dl move" key={r.k+r.id}><span className="tag">↕ {t.d_move}</span>{txt}</div>;
  return <div className="notes-dl ctx" key={r.k+r.id}>{txt}{r.evs&&r.evs.length>0&&<><span className="tag">+ {t.ev}</span>{evl(r.evs)}</>}</div>}
 const overWho=ov.zh&&ov.en?(zh?'中文版和英文版':'both language versions'):langName(ov.zh?'zh':'en');

 return <main className="rules-page expert-notes-page">
  <div className="page-heading"><h1>{t.title}</h1><div className="segmented notes-lang" role="group"><button className={lang==='zh'?'active':''} aria-pressed={lang==='zh'} onClick={()=>{setPop(null);setLanguage('zh')}}>中文</button><button className={lang==='en'?'active':''} aria-pressed={lang==='en'} onClick={()=>{setPop(null);setLanguage('en')}}>English</button></div></div>
  {error&&<div className="error-banner"><span>{error}</span><button onClick={()=>setError('')}><X size={14}/></button></div>}
  <div className="notes-meta">
   <div className="notes-switch-row"><button className="notes-switch" role="switch" aria-checked={M.enabled} aria-label={M.enabled?t.sw_on:t.sw_off} onClick={()=>{M.enabled=!M.enabled;force();void persist()}}/><span>{M.enabled?t.sw_on:t.sw_off}</span></div>
   <div className="notes-count"><b>{fmt(cnt)} / {fmt(cap)} {unitOf(lang)}</b><div className={'notes-capbar'+(over?' warn':'')}><i style={{width:Math.min(100,cnt/cap*100)+'%'}}/></div></div>
  </div>
  <div className={'notes-card'+(M.enabled?'':' off')}>{M.secs.map(sec=><section className="notes-sec" key={sec.id}><div className="notes-sec-h"><h2>{sec.h[lang]}</h2>{M.secUpd[sec.id]&&<small>{t.upd} {M.secUpd[sec.id]}</small>}</div><p className="notes-prose">{(M.state[sec.id]||[]).map((id,k)=><React.Fragment key={id}>{k>0&&!zh?' ':''}<span className={'notes-sent'+(selected===id?' sel':'')+(shownJust[id]?' just':'')} data-id={id} onClick={e=>{const r=(e.currentTarget as HTMLElement).getBoundingClientRect();setSelected(id);setPop({id,x:Math.min(e.clientX,r.right),y:r.bottom})}}>{M.sentences[id].txt[lang]}</span></React.Fragment>)}</p></section>)}</div>
  {pop&&<div className="notes-pop" style={{left:Math.max(8,Math.min(pop.x,innerWidth-200)),top:pop.y+8}}><button onClick={()=>{const id=pop.id;setPop(null);setSelected(id);openDlg(id)}}>{t.p_correct}</button><button className="danger" onClick={()=>deleteSentence(pop.id)}>{t.p_delete}</button></div>}

  <button type="button" className={'mechanism-panel-toggle'+(evOpen?' is-open':'')} aria-expanded={evOpen} aria-controls="mechanism-panel" aria-label={evOpen?t.close_panel:t.open_panel} onClick={()=>setEvOpen(!evOpen)}>{evOpen?<PanelRightClose size={16}/>:<PanelRightOpen size={16}/>}<span>{t.ev}</span>{selected&&<b>{evs.length}</b>}</button>
  {evOpen&&<aside id="mechanism-panel" className="mechanism-panel notes-evidence" aria-label={t.ev}>
   <PaneResizeHandle edge="mechanism" label={t.resize}/>
   <header><h2>{t.ev}</h2><span>{selected?evs.length+' '+t.ev_n:''}</span></header>
   {selected&&M.sentences[selected]&&<>
    <div className="notes-ev-quote">{M.sentences[selected].txt[lang]}</div>
    {!evs.length?<p className="mechanism-panel-empty">{t.ev_empty}</p>:<ol>{evs.map((e,i)=><li key={i} className={'mechanism-panel-step'+(e.kind==='lit'&&!e.ok?' pending':'')}><h3><span>{e.kind==='lit'?t.k_lit:t.k_own}</span>{e.kind==='lit'&&!e.ok&&<span className="notes-pend">{t.pend}</span>}</h3>
     {e.kind==='lit'?<>{litDl(e)}{!e.ok&&<div className="notes-ev-act"><button className="primary" onClick={()=>{e.ok=true;force();void persist()}}>{t.ok_btn}</button><button onClick={()=>{const all=M.sentences[selected].ev;all.splice(all.indexOf(e),1);force();void persist()}}>{t.drop_btn}</button></div>}</>:<p className="notes-own">{e.body[lang]}</p>}
    </li>)}</ol>}
    <div className="notes-ev-btns"><button onClick={()=>{setInput(zh?'给这一句补充个人依据：':'Add personal evidence to this sentence: ');dockInput.current?.focus()}}>{t.ev_add_own}</button><button disabled={busy} onClick={askFind}>{t.ev_find}</button></div>
   </>}
  </aside>}

  <div className="conversation-dock"><div className="conversation"><div className="reply-row"><textarea ref={dockInput} maxLength={12000} aria-label={t.dock_ph} placeholder={t.dock_ph} value={input} onChange={e=>setInput(e.target.value)} onKeyDown={e=>{if(e.key==='Enter'&&!e.shiftKey&&!e.nativeEvent.isComposing){e.preventDefault();send()}}}/><button className="primary" aria-label={t.send} disabled={!input.trim()||busy||!!d} onClick={send}><ArrowUpRight size={17}/><span className="composer-send-label">{t.send}</span></button></div></div></div>

  {d&&<div className="modal-backdrop"><section className="modal notes-dialog" role="dialog" aria-modal="true" aria-label={t.d_title}>
   <header><h2>{t.d_title}</h2><button aria-label={t.ov_close} onClick={clearDlg}><X size={18}/></button></header>
   {d.scope&&M.sentences[d.scope]&&<div className="notes-scope">{M.sentences[d.scope].txt[lang]}</div>}
   <div className="notes-thread task-conversation" ref={thread}><div className="agent-timeline">
    {d.turns.map((m,i)=>m.role==='user'?<article className="user-message" key={i}><div>{m.text}</div></article>:<React.Fragment key={i}>{activityView(m)}{m.text&&<article className="model-text legacy-reply"><Markdown text={m.text}/></article>}</React.Fragment>)}
    {busy&&<div className="agent-live-status"><span className="status-orbit"><i/></span><div><strong className="status-shimmer">{t.thinking}</strong></div></div>}
   </div></div>
   {p&&<div className="notes-draft">
    {groups.map(g=><div className="notes-diff-sec" key={g.sec.id}><h4>{g.sec.h[lang]}</h4>{g.rows.map(line)}</div>)}
    <div className="notes-diff-meta">{(['zh','en'] as Language[]).map(lg=><span key={lg} className={ov[lg]?'over':''}>{langName(lg)+' '+fmt(M.count(M.state,lg))+' → '+fmt(countDoc(p,lg))+' / '+fmt(CAPS[lg])+' '+unitOf(lg)}</span>)}</div>
    {ov.any&&<div className="notes-warn"><span>{t.d_over.replace('{x}',overWho)}</span><button disabled={busy} onClick={askMerge}>{t.d_merge}</button></div>}
   </div>}
   <div className="reply-row notes-reply"><textarea ref={ovRef} rows={1} aria-label={t.dock_ph} placeholder={t.dock_ph} value={ovInput} onChange={e=>setOvInput(e.target.value)} onKeyDown={e=>{if(e.key==='Enter'&&!e.shiftKey&&!e.nativeEvent.isComposing){e.preventDefault();ovSend()}}}/><button className="primary" aria-label={t.send} disabled={busy||!ovInput.trim()} onClick={ovSend}><ArrowUpRight size={17}/><span className="composer-send-label">{t.send}</span></button></div>
   <footer><button onClick={clearDlg}>{t.d_no}</button><button className="primary" disabled={!p||ov.any||busy} onClick={confirmPending}>{t.d_ok}</button></footer>
  </section></div>}
 </main>
}
