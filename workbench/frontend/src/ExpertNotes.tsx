import React,{useEffect,useReducer,useRef,useState} from 'react';
import {ArrowUpRight,X,PanelRightOpen,PanelRightClose} from 'lucide-react';
import Markdown from './Markdown';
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
type Turn={role:'user'|'bot',text:string,trace?:any[]};
type Pending={id:string,after:State,src:string,evAdds:{id:string,ev:Ev}[]};
type Dlg={turns:Turn[],scope:string|null};

const CAPS={zh:1500,en:1000};
const T={zh:{
 title:'专家笔记',sw_on:'开启',sw_off:'关闭',upd:'更新于',ev:'依据',ev_n:'条',ev_empty:'这一句还没有挂依据。',
 k_own:'个人',k_lit:'文献',f_doi:'DOI',f_quote:'原句',f_title:'标题',f_qchk:'原句核对',tr_s:'搜索',tr_o:'打开',tr_l:'列出对话',tr_r:'读取对话',pend:'待确认',ok_btn:'确认',drop_btn:'丢弃',ev_add_own:'添加个人依据',ev_find:'帮我找文献',
 p_correct:'更正',p_delete:'删除',d_title:'审阅修改',d_add:'新增',d_del:'删除',d_ok:'确认写入',d_no:'放弃',
 d_over:'写入后{x}将超出上限（中文版 1,500 字 / 英文版 1,000 词），无法确认。请先合并或压缩现有条目。',d_merge:'提出合并方案',
 ov_close:'关闭',dock_ph:'提问或更新',send:'发送',thinking:'正在思考',open_panel:'展开依据面板',close_panel:'收起依据面板',resize:'拖动调整依据面板宽度，双击恢复默认'
},en:{
 title:'Expert Notes',sw_on:'On',sw_off:'Off',upd:'Updated',ev:'Evidence',ev_n:'',ev_empty:'No evidence is attached to this sentence yet.',
 k_own:'Personal',k_lit:'Literature',f_doi:'DOI',f_quote:'Quote',f_title:'Title',f_qchk:'Quote check',tr_s:'Search',tr_o:'Open',tr_l:'List sessions',tr_r:'Read session',pend:'Pending',ok_btn:'Confirm',drop_btn:'Discard',ev_add_own:'Add personal evidence',ev_find:'Find literature',
 p_correct:'Correct',p_delete:'Delete',d_title:'Review changes',d_add:'Added',d_del:'Removed',d_ok:'Confirm and write',d_no:'Discard',
 d_over:'After writing, {x} would go over its cap (Chinese 1,500 characters / English 1,000 words), so it cannot be confirmed. Merge or compress existing notes first.',d_merge:'Propose a merge',
 ov_close:'Close',dock_ph:'Ask or update',send:'Send',thinking:'Thinking',open_panel:'Open the evidence panel',close_panel:'Close the evidence panel',resize:'Drag to resize the evidence panel; double-click to reset'
}};

const Bp=(zh:string,en:string):B=>({zh,en});
const clone=<X,>(o:X):X=>JSON.parse(JSON.stringify(o));
function nowStr(){const d=new Date();const p=(n:number)=>('0'+n).slice(-2);return d.getFullYear()+'-'+p(d.getMonth()+1)+'-'+p(d.getDate())+' '+p(d.getHours())+':'+p(d.getMinutes())}

class Model{
 secs:Sec[]=[];state:State={};sentences:Record<string,Sentence>={};enabled=true;uid=100;newSecs:string[]=[];secUpd:Record<string,string>={};
 load(n:any){this.secs=n.secs||[];this.state=n.state||{};this.sentences=n.sentences||{};this.enabled=n.enabled!==false;
  let max=100;for(const k of [...Object.keys(this.sentences),...this.secs.map(s=>s.id)]){const m=/(\d+)$/.exec(k);if(m)max=Math.max(max,+m[1])}this.uid=max}
 injectedText(s:State,lg:Language){const out:string[]=[];this.secs.forEach(sec=>{const ids=s[sec.id]||[];if(!ids.length)return;out.push('## '+sec.h[lg]);out.push(ids.map(i=>this.sentences[i].txt[lg]).join(lg==='zh'?'':' '))});return out.join('\n')}
 count(s:State,lg:Language){const txt=this.injectedText(s,lg).replace(/\n/g,'');if(lg==='en')return txt.trim().split(/\s+/).filter(x=>x&&x!=='#'&&x!=='##').length;return Array.from(txt).length}
 over(a:State){const r={zh:this.count(a,'zh')>CAPS.zh,en:this.count(a,'en')>CAPS.en,any:false};r.any=r.zh||r.en;return r}
 diff(a:State,b:State){const out:{sec:Sec,rows:{k:'add'|'del'|'ctx',id:string}[]}[]=[];
  this.secs.forEach(sec=>{const A=a[sec.id]||[],Bb=b[sec.id]||[];const rows:{k:'add'|'del'|'ctx',id:string}[]=[];let changed=false;
   Bb.forEach(id=>{if(A.indexOf(id)<0){rows.push({k:'add',id});changed=true}else rows.push({k:'ctx',id})});
   A.forEach(id=>{if(Bb.indexOf(id)<0){rows.push({k:'del',id});changed=true}});
   if(changed)out.push({sec,rows})});return out}
 dropNewSecs(){this.newSecs.forEach(id=>{if(this.state[id]&&this.state[id].length===0){this.secs=this.secs.filter(s=>s.id!==id);delete this.state[id]}});this.newSecs=[]}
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

async function api(path:string,method='GET',body?:any){
 const r=await fetch('/api'+path,{method,headers:body?{'Content-Type':'application/json'}:undefined,body:body?JSON.stringify(body):undefined});
 const j=await r.json().catch(()=>({}));
 if(!r.ok)throw Error(typeof j.detail==='string'?j.detail:String(r.status));
 return j}

export default function ExpertNotes({language,setLanguage}:{language:Language,setLanguage:(l:Language)=>void}){
 const lang=language;const t=T[lang];const zh=lang==='zh';
 const M=useRef(new Model()).current;
 const [,force]=useReducer((x:number)=>x+1,0);
 const [loaded,setLoaded]=useState(false),[error,setError]=useState('');
 const [selected,setSelected]=useState<string|null>(null);
 const [pop,setPop]=useState<{id:string,x:number,y:number}|null>(null);
 const [evOpen,setEvOpen]=useState(true);
 const [input,setInput]=useState(''),[ovInput,setOvInput]=useState('');
 const [busy,setBusy]=useState(false);
 const pending=useRef<Pending|null>(null);const dlg=useRef<Dlg|null>(null);const reqSeq=useRef(0);const just=useRef<Record<string,1>>({});
 const dockInput=useRef<HTMLTextAreaElement>(null),ovRef=useRef<HTMLTextAreaElement>(null),thread=useRef<HTMLDivElement>(null);
 useEffect(()=>{api('/expert-notes').then(n=>{M.load(n);setLoaded(true)}).catch(e=>setError(String(e.message||e)))},[]);
 useEffect(()=>{document.body.classList.toggle('mechanism-panel-open',evOpen);return()=>document.body.classList.remove('mechanism-panel-open')},[evOpen]);
 useEffect(()=>{const th=thread.current;if(th)th.scrollTop=th.scrollHeight});
 useEffect(()=>{const k=(e:KeyboardEvent)=>{if(e.key==='Escape'){setPop(null);if(dlg.current)clearDlg()}};window.addEventListener('keydown',k);return()=>window.removeEventListener('keydown',k)},[]);
 useEffect(()=>{if(!pop)return;const c=(e:MouseEvent)=>{const el=e.target as HTMLElement;if(!el.closest('.notes-pop')&&!el.closest('.notes-sent'))setPop(null)};document.addEventListener('mousedown',c);return()=>document.removeEventListener('mousedown',c)},[pop]);

 async function persist(){try{const n=await api('/expert-notes','PUT',M.payload());M.enabled=n.enabled!==false;setError('')}catch(e:any){setError(String(e.message||e))}}
 function openDlg(scope:string|null){if(!dlg.current)dlg.current={turns:[],scope:scope||null};else if(scope)dlg.current.scope=scope;force();setTimeout(()=>ovRef.current?.focus(),30)}
 function clearDlg(){reqSeq.current++;M.dropNewSecs();dlg.current=null;pending.current=null;setBusy(false);setOvInput('');force()}
 function propose(after:State,src:string,evAdds:{id:string,ev:Ev}[]=[]){pending.current={id:'d'+(++M.uid),after,src,evAdds};return pending.current}
 function resolveSec(c:any,ns:State){
  if(c.section&&M.state[c.section]!==undefined)return c.section;
  if(c.section_zh||c.section_en){const id='x'+(++M.uid);M.secs.push({id,h:Bp(c.section_zh||c.section_en,c.section_en||c.section_zh)});M.state[id]=[];ns[id]=[];M.newSecs.push(id);return id}
  return null}
 function notesPayload(){
  return {count_zh:M.count(M.state,'zh'),count_en:M.count(M.state,'en'),sections:M.secs.map(sec=>({id:sec.id,zh:sec.h.zh,en:sec.h.en,sentences:(M.state[sec.id]||[]).map(i=>{const x=M.sentences[i];return {id:i,zh:x.txt.zh,en:x.txt.en,evidence:(x.ev||[]).map(e=>e.kind==='lit'?{kind:'lit',confirmed:!!e.ok,doi:e.doi.zh}:{kind:'own',body:e.body.zh})}})}))}}
 function draftPayload(){
  const p=pending.current;if(!p)return null;const out:any[]=[];
  M.diff(M.state,p.after).forEach(g=>g.rows.forEach(r=>{if(r.k!=='ctx')out.push({op:r.k==='add'?'add':'delete',section:g.sec.id,zh:M.sentences[r.id].txt.zh,en:M.sentences[r.id].txt.en})}));
  p.evAdds.forEach(a=>out.push(a.ev.kind==='lit'?{op:'add_evidence',target_id:a.id,kind:'lit',doi:a.ev.doi.zh,title:a.ev.title.zh,quote:a.ev.quote.zh}:{op:'add_evidence',zh:a.ev.body.zh}));
  return out}
 function applyResp(j:any){
  const ns=clone(M.state);let evAdds:{id:string,ev:Ev}[]=[];let any=false;const delEv:Ev[]=[];let lastRepl:string|null=null;
  (j.changes||[]).forEach((c:any)=>{
   if(!c||typeof c!=='object')return;
   const evs=(c.evidence||[]).map(mkEv).filter(Boolean) as Ev[];
   if(c.op==='add'&&c.zh&&c.en){const sid=resolveSec(c,ns);if(!sid)return;const id='n'+(++M.uid);M.sentences[id]={id,txt:Bp(c.zh,c.en),ev:evs};ns[sid].push(id);any=true}
   else if(c.op==='replace'&&M.sentences[c.target_id]&&c.zh&&c.en){
    const old=M.sentences[c.target_id];const id2='n'+(++M.uid);M.sentences[id2]={id:id2,txt:Bp(c.zh,c.en),ev:dedupe((old.ev||[]).concat(evs))};
    let found=false;M.secs.forEach(sec=>{ns[sec.id]=(ns[sec.id]||[]).map(i=>{if(i===c.target_id){found=true;return id2}return i})});
    if(found){any=true;lastRepl=id2}}
   else if(c.op==='delete'&&M.sentences[c.target_id]){delEv.push(...(M.sentences[c.target_id].ev||[]));M.secs.forEach(sec=>{ns[sec.id]=(ns[sec.id]||[]).filter(i=>i!==c.target_id)});any=true}
   else if(c.op==='add_evidence'&&M.sentences[c.target_id]){
    evs.forEach(e=>{if(e.kind==='lit'&&dedupe(M.sentences[c.target_id].ev.concat([e])).length===M.sentences[c.target_id].ev.length)return;evAdds.push({id:c.target_id,ev:e})})}
  });
  if(lastRepl&&delEv.length)M.sentences[lastRepl].ev=dedupe(M.sentences[lastRepl].ev.concat(delEv));
  if(any||evAdds.length){const prev=pending.current?.evAdds||[];const seen:Record<string,1>={};evAdds=prev.concat(evAdds).filter(a=>{const k=a.id+'|'+evKey(a.ev);if(seen[k])return false;seen[k]=1;return true});propose(ns,'chat',evAdds)}
  if(!dlg.current)dlg.current={turns:[],scope:null};
  dlg.current.turns.push({role:'bot',text:j.reply||'',trace:j._trace||[]});
  force()}
 function callModel(sent:string){
  const turns=dlg.current?dlg.current.turns:[];
  const hist=turns.slice(0,-1).filter(m=>typeof m.text==='string').slice(-10).map(m=>({role:m.role,text:m.text}));
  const my=++reqSeq.current;setBusy(true);
  api('/expert-notes/chat','POST',{text:sent,history:hist,notes:notesPayload(),draft:draftPayload(),selected,lang})
   .then(j=>{if(my!==reqSeq.current||!dlg.current)return;setBusy(false);applyResp(j)})
   .catch(e=>{if(my!==reqSeq.current||!dlg.current)return;setBusy(false);dlg.current.turns.push({role:'bot',text:(zh?'调用失败：':'Request failed: ')+e.message});force()})}
 function send(){const v=input.trim();if(!v||busy||dlg.current)return;setInput('');openDlg(null);dlg.current!.turns.push({role:'user',text:v});callModel(v)}
 function ovSend(){const v=ovInput.trim();const d=dlg.current;if(!v||busy||!d)return;setOvInput('');d.turns.push({role:'user',text:v});
  if(d.scope){const s=d.scope;callModel('【本次对话只针对这一句（id '+s+'）：'+M.sentences[s].txt.zh+' / '+M.sentences[s].txt.en+'。其它句子不要改动。】\n'+v)}else callModel(v);force()}
 function askFind(){if(busy||!selected)return;const m=zh?'帮我找这一句的文献依据。':'Find literature evidence for this sentence.';openDlg(null);dlg.current!.turns.push({role:'user',text:m});callModel(m)}
 function askMerge(){
  const p=pending.current;if(busy||!p||!dlg.current)return;const adds:string[]=[];
  M.diff(M.state,p.after).forEach(g=>g.rows.forEach(r=>{if(r.k==='add')adds.push('- zh: '+M.sentences[r.id].txt.zh+'\n  en: '+M.sentences[r.id].txt.en)}));
  const m=zh?'请提出合并方案，让总字数回到上限以内。':'Propose a merge so the total fits under the cap.';
  dlg.current.turns.push({role:'user',text:m});force();
  callModel(m+'\n刚才的草稿会超出上限，已放弃。请把下面这些新句子一并写入，同时合并或压缩现有条目，使中文版不超过 1500 字、英文版不超过 1000 词：\n'+adds.join('\n'))}
 function confirmPending(){
  const p=pending.current;if(!p||M.over(p.after).any||busy)return;
  const d=M.diff(M.state,p.after),ts=nowStr();
  p.evAdds.forEach(a=>{if(M.sentences[a.id]){if(a.ev.kind==='lit')a.ev.ok=true;M.sentences[a.id].ev.push(a.ev)}});
  d.forEach(g=>{M.secUpd[g.sec.id]=ts;g.rows.forEach(r=>{if(r.k==='add'){just.current[r.id]=1;(M.sentences[r.id].ev||[]).forEach(e=>{if(e.kind==='lit')e.ok=true})}})});
  M.state=clone(p.after);M.newSecs=[];
  M.secs.forEach(s=>(M.state[s.id]||[]).forEach(i=>{if(M.sentences[i])M.sentences[i].ev=litWins(M.sentences[i].ev)}));
  M.secs=M.secs.filter(s=>(M.state[s.id]||[]).length>0);
  const ids=M.secs.flatMap(s=>M.state[s.id]);if(selected&&ids.indexOf(selected)<0)setSelected(null);
  clearDlg();void persist()}
 function deleteSentence(id:string){setPop(null);const ns=clone(M.state);M.secs.forEach(s=>{ns[s.id]=(ns[s.id]||[]).filter(i=>i!==id)});propose(ns,'del');openDlg(null)}

 if(!loaded)return <main className="rules-page expert-notes-page">{error&&<p className="muted">{error}</p>}</main>;
 const cnt=M.count(M.state,lang),cap=CAPS[lang],over=cnt>cap;
 const unitOf=(lg:Language)=>lg==='zh'?(zh?'字':'chars'):(zh?'词':'words');
 const langName=(lg:Language)=>lg==='zh'?(zh?'中文版':'Chinese version'):(zh?'英文版':'English version');
 const fmt=(n:number)=>n.toLocaleString(zh?'zh-CN':'en-US');
 const evs=selected&&M.sentences[selected]?litWins(M.sentences[selected].ev):[];
 const shownJust=just.current;just.current={};
 const p=pending.current,d=dlg.current;const ov=p?M.over(p.after):{zh:false,en:false,any:false};
 function litDl(e:Lit){return <dl>{e.title&&e.title.zh&&<><dt>{t.f_title}</dt><dd>{e.title[lang]}</dd></>}<dt>{t.f_doi}</dt><dd>{e.doi[lang]}</dd><dt>{t.f_quote}</dt><dd>{e.quote[lang]}</dd>{e.qchk&&<><dt>{t.f_qchk}</dt><dd className={e.qok?'':'qbad'}>{e.qchk[lang]}</dd></>}{e.chk&&<><dt>Crossref</dt><dd>{e.chk[lang]}</dd></>}</dl>}
 function traceView(m:Turn,i:number){
  const tr=m.trace||[];if(!tr.length)return null;
  const n=(k:string)=>tr.filter(x=>x.tool===k).length;const ns=n('web_search'),nf=n('web_fetch'),nl=n('list_sessions'),nr=n('read_session');
  const parts=zh?[ns?'检索 '+ns+' 次':'',nf?'打开 '+nf+' 个网页':'',nl?'列出历史对话 '+nl+' 次':'',nr?'读取历史对话 '+nr+' 次':'']:[ns?ns+(ns>1?' searches':' search'):'',nf?nf+(nf>1?' pages opened':' page opened'):'',nl?nl+(nl>1?' session listings':' session listing'):'',nr?nr+(nr>1?' sessions read':' session read'):''];
  return <details className="earlier-activity notes-trace" key={'tr'+i}><summary>{parts.filter(Boolean).join(' · ')}</summary>{tr.map((x,k)=><div key={k}><b>{x.tool==='web_search'?t.tr_s:x.tool==='list_sessions'?t.tr_l:x.tool==='read_session'?t.tr_r:t.tr_o}</b> {x.tool==='web_search'?(x.args||{}).query||'':x.tool==='list_sessions'?(x.args||{}).query||'—':x.tool==='read_session'?(x.args||{}).id||'':((x.args||{}).url||'')+(x.status&&x.status!==200?' ('+x.status+')':'')}</div>)}</details>}
 function line(r:{k:string,id:string}){const s=M.sentences[r.id];const txt=s.txt[lang];
  if(r.k==='add')return <div className="notes-dl add" key={r.k+r.id}><span className="tag">+ {t.d_add}</span>{txt}{litWins(s.ev).map((e,i)=><div className="notes-dl-ev" key={i}>{e.kind==='own'?t.k_own+'：'+e.body[lang]:t.k_lit+'：'+e.doi[lang]}</div>)}</div>;
  if(r.k==='del')return <div className="notes-dl del" key={r.k+r.id}><span className="tag">− {t.d_del}</span>{txt}</div>;
  return <div className="notes-dl ctx" key={r.k+r.id}>{txt}</div>}
 function evRow(a:{id:string,ev:Ev},i:number){const e=a.ev;const tg=M.sentences[a.id]?M.sentences[a.id].txt[lang]:'';
  return <div className="notes-dl add" key={i}><span className="tag">+ {e.kind==='lit'?t.k_lit:t.k_own}</span>{e.kind==='lit'?<><span className="notes-pend">{t.pend}</span>{litDl(e)}</>:e.body[lang]}<div className="notes-dl-ev">{tg}</div></div>}
 const evAddsShown=p?p.evAdds.filter(a=>!(a.ev.kind==='own'&&litWins((M.sentences[a.id]?.ev||[]).concat(p.evAdds.filter(b=>b.id===a.id).map(b=>b.ev))).every(e=>e.kind!=='own'))):[];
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
    {d.turns.map((m,i)=>m.role==='user'?<article className="user-message" key={i}><div>{m.text}</div></article>:<React.Fragment key={i}><article className="model-text legacy-reply"><Markdown text={m.text}/></article>{traceView(m,i)}</React.Fragment>)}
    {busy&&<div className="agent-live-status"><span className="status-orbit"><i/></span><div><strong className="status-shimmer">{t.thinking}</strong></div></div>}
   </div></div>
   {p&&<div className="notes-draft">
    {M.diff(M.state,p.after).map(g=><div className="notes-diff-sec" key={g.sec.id}><h4>{g.sec.h[lang]}</h4>{g.rows.map(line)}</div>)}
    {evAddsShown.length>0&&<div className="notes-diff-sec"><h4>{t.ev}</h4>{evAddsShown.map(evRow)}</div>}
    <div className="notes-diff-meta">{(['zh','en'] as Language[]).map(lg=><span key={lg} className={ov[lg]?'over':''}>{langName(lg)+' '+fmt(M.count(M.state,lg))+' → '+fmt(M.count(p.after,lg))+' / '+fmt(CAPS[lg])+' '+unitOf(lg)}</span>)}</div>
    {ov.any&&<div className="notes-warn"><span>{t.d_over.replace('{x}',overWho)}</span><button disabled={busy} onClick={askMerge}>{t.d_merge}</button></div>}
   </div>}
   <div className="reply-row notes-reply"><textarea ref={ovRef} rows={1} aria-label={t.dock_ph} placeholder={t.dock_ph} value={ovInput} onChange={e=>setOvInput(e.target.value)} onKeyDown={e=>{if(e.key==='Enter'&&!e.shiftKey&&!e.nativeEvent.isComposing){e.preventDefault();ovSend()}}}/><button className="primary" aria-label={t.send} disabled={busy||!ovInput.trim()} onClick={ovSend}><ArrowUpRight size={17}/><span className="composer-send-label">{t.send}</span></button></div>
   <footer><button onClick={clearDlg}>{t.d_no}</button><button className="primary" disabled={!p||ov.any||busy} onClick={confirmPending}>{t.d_ok}</button></footer>
  </section></div>}
 </main>
}
