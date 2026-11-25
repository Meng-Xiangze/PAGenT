import {useEffect,useState} from 'react';
import {Plus,Search,BookOpen,AlertCircle,X,Check} from 'lucide-react';

type Any=Record<string,any>;

async function api(path:string,body?:any){
 const response=await fetch('/api'+path,{method:body?'POST':'GET',headers:body?{'Content-Type':'application/json'}:undefined,body:body?JSON.stringify(body):undefined});
 const payload=await response.json().catch(()=>({}));
 if(!response.ok)throw Error(typeof payload.detail==='string'?payload.detail:JSON.stringify(payload.detail||payload));
 return payload;
}

function citationText(item:Any){return item?.formatted_citation||item?.citation||item?.doi||''}

export default function Rules({language}:{language:'zh'|'en'}){
 const zh=language==='zh';
 const text=zh?{
  title:'规则库',intro:'这里列出内置规则和你添加的规则。点加号，用平常的话描述一步反应，和模型一起写成规则。',
  add:'新规则',search:'搜索名称、说明或文献',all:'全部',builtin:'内置',added:'已添加',empty:'没有匹配的规则',
  literature:'文献规则',user:'用户断言',enabled:'已启用',disabled:'已停用',validation:'检查',warning:'有提醒',passed:'已通过',rejected:'未通过',
  citations:'文献',description:'说明',confirm:'确认保存',sending:'发送',placeholder:'用平常的话描述你要的那一步反应。',
  close:'关闭对话',saved:'这条规则已保存。',waiting:'模型正在检查…',none:'还没有添加的规则。',
  userLabel:'用户断言，未经文献核验',
 }:{
  title:'Rule library',intro:'Built-in rules and rules you add are listed here. Use + to describe a step in plain language and draft it with the model.',
  add:'New rule',search:'Search name, description or citation',all:'All',builtin:'Built in',added:'Added',empty:'No matching rules',
  literature:'Literature',user:'User-asserted',enabled:'Enabled',disabled:'Off',validation:'Check',warning:'Warning',passed:'Passed',rejected:'Rejected',
  citations:'Citations',description:'Description',confirm:'Save this rule',sending:'Send',placeholder:'Describe the one step you want, in plain language.',
  close:'Close chat',saved:'This rule is saved.',waiting:'The model is checking…',none:'No added rules yet.',
  userLabel:'user-asserted, not literature-verified',
 };
 const [catalog,setCatalog]=useState<Any[]>([]);
 const [added,setAdded]=useState<Any[]>([]);
 const [query,setQuery]=useState('');
 const [filter,setFilter]=useState('all');
 const [error,setError]=useState('');
 const [chatOpen,setChatOpen]=useState(false);
 const [chatId,setChatId]=useState<string|null>(()=>sessionStorage.getItem('pagent-rule-chat'));
 const [task,setTask]=useState<Any|null>(null);
 const [draft,setDraft]=useState('');
 const [busy,setBusy]=useState(false);
 const [savedNote,setSavedNote]=useState('');

 async function reload(){
  const [library,extra]=await Promise.all([api('/rules'),api('/added-rules')]);
  setCatalog(library);setAdded(extra);
 }
 useEffect(()=>{reload().catch(reason=>setError(String(reason)))},[]);
 useEffect(()=>{
  if(!chatId)return;
  let stop=false;
  const pull=()=>api('/tasks/'+chatId).then(row=>{if(!stop)setTask(row)}).catch(()=>{});
  pull();
  const timer=setInterval(pull,1000);
  return ()=>{stop=true;clearInterval(timer)};
 },[chatId]);

 const builtin=catalog.filter(rule=>rule.builtin&&!String(rule.rule_id||rule.id||'').startsWith('module:'));
 const uniqueBuiltin=builtin.filter((rule,index,all)=>!rule.documentation_id||all.findIndex(item=>item.documentation_id===rule.documentation_id)===index);
 const needle=query.toLowerCase();
 const shownBuiltin=uniqueBuiltin.filter(rule=>JSON.stringify(rule).toLowerCase().includes(needle));
 const shownAdded=added.filter(rule=>JSON.stringify(rule).toLowerCase().includes(needle));
 const pending=task?.pending_added_rule;

 async function send(){
  const message=draft.trim();
  if(!message||busy)return;
  setBusy(true);setError('');setSavedNote('');
  try{
   if(!chatId){
    const created=await api('/tasks',{text:message,language,origin:'rule_intake'});
    sessionStorage.setItem('pagent-rule-chat',created.id);setChatId(created.id);
   }else await api('/tasks/'+chatId+'/message',{text:message,language});
   setDraft('');
  }catch(reason){setError(String(reason))}
  finally{setBusy(false)}
 }
 async function confirm(){
  if(!chatId||busy)return;
  setBusy(true);setError('');
  try{
   await api('/tasks/'+chatId+'/added-rule/confirm',{confirmed:true});
   setSavedNote(text.saved);await reload();
  }catch(reason){setError(String(reason))}
  finally{setBusy(false)}
 }
 async function toggle(rule:Any){
  setError('');
  try{await api('/added-rules/'+encodeURIComponent(rule.id)+'/enabled',{enabled:!rule.enabled});await reload()}
  catch(reason){setError(String(reason))}
 }

 return <main className="rules-page">
  <div className="eyebrow">RULE LIBRARY</div>
  <div className="page-heading"><h1>{text.title}</h1><button className="primary" onClick={()=>{setChatOpen(true);setSavedNote('')}}><Plus size={14}/>{text.add}</button></div>
  <p className="muted">{text.intro}</p>
  {error&&<div className="error-card"><AlertCircle size={16}/>{error}</div>}
  <div className="rule-toolbar"><label><Search size={14}/><input placeholder={text.search} value={query} onChange={event=>setQuery(event.target.value)}/></label>
   <select value={filter} onChange={event=>setFilter(event.target.value)}><option value="all">{text.all}</option><option value="builtin">{text.builtin}</option><option value="added">{text.added}</option></select>
  </div>
  {filter!=='builtin'&&<section className="added-rules">
   <h2>{text.added}</h2>
   {!shownAdded.length&&<p className="muted">{text.none}</p>}
   <div className="rule-list">{shownAdded.map(rule=>{
    const validation=rule.validation||{};
    const warned=validation.status==='passed_with_warning'||(validation.warnings||[]).length;
    return <article key={rule.id}>
     <div className="rule-title"><BookOpen size={16}/><div><h3>{rule.template?.name||rule.id}</h3><code>{rule.id}</code></div>
      <span className={'status '+(rule.kind==='user'?'user-asserted':'')}>{rule.kind==='literature'?text.literature:text.user}</span></div>
     <p className="rule-description">{rule.description}</p>
     {rule.kind==='user'&&<p className="added-rule-label">{text.userLabel}</p>}
     <p><strong>{text.validation}：</strong>{validation.status==='rejected'?text.rejected:warned?text.warning:text.passed}
      {(validation.warnings||validation.elementary_issues||[]).length?` — ${(validation.warnings||validation.elementary_issues).join(' ')}`:''}</p>
     <div className="rule-references"><h4>{text.citations}</h4>{rule.citations?.length?rule.citations.map((item:Any,index:number)=><p key={index}>{citationText(item)}</p>):<span className="muted">—</span>}</div>
     <footer><span>{rule.enabled?text.enabled:text.disabled}</span><button onClick={()=>toggle(rule)}>{rule.enabled?text.disabled:text.enabled}<Check size={12}/></button></footer>
    </article>})}
   </div>
  </section>}
  {filter!=='added'&&<section>
   <h2>{text.builtin}</h2>
   <div className="rule-list">{shownBuiltin.map(rule=><article key={rule.rule_id||rule.id}>
    <div className="rule-title"><BookOpen size={16}/><div><h3>{rule.human?.[language]?.name||rule.name||rule.family}</h3></div><span className="status">{text.builtin}</span></div>
    <p className="rule-description">{rule.human?.[language]?.summary}</p>
    <div className="rule-references"><h4>{text.citations}</h4>{rule.references?.length?rule.references.map((item:Any,index:number)=><p key={index}>{citationText(item)}</p>):<span className="muted">—</span>}</div>
   </article>)}</div>
   {!shownBuiltin.length&&!shownAdded.length&&<p>{text.empty}</p>}
  </section>}
  {chatOpen&&<div className="modal-backdrop"><div className="modal rule-chat">
   <header><h2>{text.add}</h2><button onClick={()=>setChatOpen(false)} aria-label={text.close}><X size={17}/></button></header>
   <div className="rule-chat-log">
    {(task?.messages||[]).map((message:Any)=><p key={message.id} className={message.role==='user'?'rule-chat-user':'rule-chat-assistant'}>{message.content}</p>)}
    {task?.live&&<p className="muted">{text.waiting}</p>}
    {pending&&<div className="rule-proposal">
     <strong>{pending.kind==='literature'?text.literature:text.user}</strong>
     <p>{pending.description}</p>
     {pending.kind==='user'&&<p className="added-rule-label">{text.userLabel}</p>}
     {(pending.validation?.warnings||[]).map((warning:string,index:number)=><p key={index} className="rule-warning">{warning}</p>)}
     <button className="primary" disabled={busy||task?.live} onClick={confirm}><Check size={13}/>{text.confirm}</button>
    </div>}
    {savedNote&&<p>{savedNote}</p>}
   </div>
   <label className="rule-chat-compose"><textarea rows={3} value={draft} placeholder={text.placeholder} onChange={event=>setDraft(event.target.value)}/>
    <button className="primary" disabled={busy||task?.live||!draft.trim()} onClick={send}>{text.sending}</button></label>
  </div></div>}
 </main>;
}
