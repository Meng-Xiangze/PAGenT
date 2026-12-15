import {useEffect,useState} from 'react';
import {Plus,Search,BookOpen,AlertCircle,X,Check,Trash2} from 'lucide-react';

type Any=Record<string,any>;

async function api(path:string,body?:any){
 const response=await fetch('/api'+path,{method:body?'POST':'GET',headers:body?{'Content-Type':'application/json'}:undefined,body:body?JSON.stringify(body):undefined});
 const payload=await response.json().catch(()=>({}));
 if(!response.ok)throw Error(typeof payload.detail==='string'?payload.detail:JSON.stringify(payload.detail||payload));
 return payload;
}

function citationText(item:Any){return item?.formatted_citation||item?.citation||item?.doi||''}

type Recorded={catalog_rule_sources?:Record<string,string[]>;references?:Record<string,Any>};
// The recorded literature of a live builtin rule: its DOIs in the library, each expanded to the library's own citation, else the DOI.
function recordedReferences(rule:Any,recorded:Recorded|null):Any[]{
 const dois=recorded?.catalog_rule_sources?.[String(rule.documentation_id||'')]||[];
 return dois.map(doi=>recorded?.references?.[doi.toLowerCase()]||{doi});
}

function localizedRule(rule:Any, language:'zh'|'en', catalog:Any[]=[]){
 const id=String(rule.id||rule.rule_id||'');
 const documented=catalog.find(item=>[item.rule_id,item.id,item.documentation_id].includes(id));
 const human=rule.human?.[language]||rule.human_description?.[language]||documented?.human?.[language]||{};
 const translatedName=typeof human.name==='string'?human.name.trim():'';
 const translatedSummary=typeof human.summary==='string'?human.summary.trim():'';
 const modelDescription=typeof rule.description==='string'?rule.description:(rule.description?.[language]||rule.scope||'');
 return {
  name:translatedName||rule.template?.name||rule.name||rule.family||id,
  description:translatedSummary||modelDescription,
 };
}

const checkLabels={
 zh:['结构式可以解析','原子和电荷守恒','在测试分子上发生了这一步','产物与预期一致','计为一步基元反应'],
 en:['The template parses','Atoms and charge balance','The step fires on the test molecule','The product matches','Counted as one elementary step'],
};
function checkRows(validation:Any){
 const flags=['parsed','balanced','fired','product_match','elementary'];
 return flags.map((key,index)=>({key,ok:!!validation?.[key],index}));
}

export function AddedRuleProposal({rule,language,busy,onConfirm,onDiscard}:{rule:Any,language:'zh'|'en',busy:boolean,onConfirm:()=>void,onDiscard:()=>void}){
 const zh=language==='zh';
 const copy=localizedRule(rule, language);
 const validation=rule.validation||{};
 const warned=validation.status==='passed_with_warning'||(validation.warnings||[]).length||(rule.warnings||[]).length;
 const warnings=[...(validation.warnings||[]),...(rule.warnings||[])].filter((item,index,all)=>all.indexOf(item)===index);
 const labels=checkLabels[language];
 return <div className="rule-proposal" role="region" aria-label={zh?'待确认的规则':'Rule waiting for confirmation'}>
  <header><strong>{copy.name}</strong><span className={'status '+(rule.kind==='user'?'user-asserted':'')}>{rule.kind==='literature'?(zh?'文献规则':'Literature'):(zh?'用户断言':'User-asserted')}</span></header>
  <p>{copy.description}</p>
  {rule.kind==='user'&&<p className="added-rule-label">{zh?'用户断言，未经文献核验':'user-asserted, not literature-verified'}</p>}
  <p className="rule-check-status"><strong>{zh?'检查：':'Check: '}</strong>{validation.status==='rejected'?(zh?'未通过':'Rejected'):warned?(zh?'已通过，有提醒':'Passed with a warning'):(zh?'已通过':'Passed')}</p>
  <ul className="rule-checks">{checkRows(validation).map(row=><li key={row.key} className={row.ok?'pass':'fail'}>{row.ok?'✓':'×'} {labels[row.index]}</li>)}</ul>
  {warnings.map((warning,index)=><p key={index} className="rule-warning">{warning}</p>)}
  {(rule.citations||[]).length>0&&<div className="rule-references"><h4>{zh?'文献':'Citations'}</h4>{rule.citations.map((item:Any,index:number)=><p key={index}>{citationText(item)}</p>)}</div>}
  <p className="muted">{zh?'尚未保存。确认后才会写入规则库，并在之后新建的任务里生效。':'Not saved yet. Confirm writes it to the library. It applies to a task built after that.'}</p>
  <div className="rule-actions"><button type="button" disabled={busy} onClick={onDiscard}>{zh?'放弃':'Discard'}</button><button type="button" className="primary" disabled={busy} onClick={onConfirm}><Check size={13}/>{zh?'确认保存':'Save this rule'}</button></div>
 </div>;
}

export default function Rules({language}:{language:'zh'|'en'}){
 const zh=language==='zh';
 const text=zh?{
  title:'规则库',intro:'这里列出内置规则和你添加的规则。点加号，用平常的话描述一步反应，和模型一起写成规则。',
  add:'新规则',search:'搜索名称、说明或文献',all:'全部',builtin:'内置',added:'已添加',empty:'没有匹配的规则',
  literature:'文献规则',user:'用户断言',enabled:'已启用',disabled:'已停用',validation:'检查',warning:'有提醒',passed:'已通过',rejected:'未通过',
  citations:'文献',description:'说明',confirm:'确认保存',sending:'发送',placeholder:'用平常的话描述你要的那一步反应。',
  close:'关闭对话',saved:'这条规则已保存。',discarded:'这条提议已放弃，没有保存。',waiting:'模型正在检查…',none:'还没有添加的规则。',
  userLabel:'用户断言，未经文献核验',
  delete:'删除',confirmDelete:'确认删除',cancelDelete:'取消',
 }:{
  title:'Rule library',intro:'Built-in rules and rules you add are listed here. Use + to describe a step in plain language and draft it with the model.',
  add:'New rule',search:'Search name, description or citation',all:'All',builtin:'Built in',added:'Added',empty:'No matching rules',
  literature:'Literature',user:'User-asserted',enabled:'Enabled',disabled:'Off',validation:'Check',warning:'Warning',passed:'Passed',rejected:'Rejected',
  citations:'Citations',description:'Description',confirm:'Save this rule',sending:'Send',placeholder:'Describe the one step you want, in plain language.',
  close:'Close chat',saved:'This rule is saved.',discarded:'This proposal was discarded and was not saved.',waiting:'The model is checking…',none:'No added rules yet.',
  userLabel:'user-asserted, not literature-verified',
  delete:'Delete',confirmDelete:'Confirm delete',cancelDelete:'Cancel',
 };
 const [catalog,setCatalog]=useState<Any[]>([]);
 const [recorded,setRecorded]=useState<Recorded|null>(null);
 const [added,setAdded]=useState<Any[]>([]);
 const [query,setQuery]=useState('');
 const [filter,setFilter]=useState('all');
 const [error,setError]=useState('');
 const [chatOpen,setChatOpen]=useState(false);
 const [chatId,setChatId]=useState<string|null>(()=>sessionStorage.getItem('pagent-rule-chat'));
 const [task,setTask]=useState<Any|null>(null);
 const [draft,setDraft]=useState('');
 const [busy,setBusy]=useState(false);
 const [pendingDelete,setPendingDelete]=useState<string|null>(null);
 const [savedNote,setSavedNote]=useState('');

 async function reload(){
  const [library,extra]=await Promise.all([api('/rules'),api('/added-rules')]);
  setCatalog(library);setAdded(extra);
 }
 useEffect(()=>{reload().catch(reason=>setError(String(reason)))},[]);
 useEffect(()=>{fetch('/assets/rule_citations.json',{cache:'no-store'}).then(r=>r.ok?r.json():null).then(data=>setRecorded(data)).catch(()=>{})},[]);
 useEffect(()=>{
  if(!chatId)return;
  let stop=false;
  const pull=()=>api('/tasks/'+chatId).then(row=>{if(!stop)setTask(row)}).catch(()=>{});
  pull();
  const timer=setInterval(pull,1000);
  return ()=>{stop=true;clearInterval(timer)};
 },[chatId]);

 // Only live library rules are builtin cards. Source-template and module-index rows have no library entry, name or literature.
 const builtin=catalog.filter(rule=>rule.builtin&&!!rule.documentation_id&&!String(rule.rule_id||rule.id||'').startsWith('module:'));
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
 async function decide(confirmed:boolean){
  if(!chatId||busy||task?.live||!pending)return;
  setBusy(true);setError('');
  try{
   await api('/tasks/'+chatId+'/added-rule/confirm',confirmed?{confirmed:true}:{discard:true});
   setSavedNote(confirmed?text.saved:text.discarded);await reload();
  }catch(reason){setError(String(reason))}
  finally{setBusy(false)}
 }
 async function toggle(rule:Any){
  setError('');
  try{await api('/added-rules/'+encodeURIComponent(rule.id)+'/enabled',{enabled:!rule.enabled});await reload()}
  catch(reason){await afterFailure(rule,reason)}
 }
 async function remove(rule:Any){
  if(pendingDelete!==rule.id){setPendingDelete(rule.id);return}
  setError('');
  try{
   await api('/added-rules/'+encodeURIComponent(rule.id)+'/delete',{confirmed:true});
   setPendingDelete(null);await reload()
  }
  catch(reason){setPendingDelete(null);await afterFailure(rule,reason)}
 }
 // After a failed change, read the list from the server again. A rule the server no longer lists leaves the page with no error.
 // A rule the server still lists keeps its card, and the server's own error text is shown.
 async function afterFailure(rule:Any,reason:unknown){
  let rows:Any[]|null=null;
  try{const [library,extra]=await Promise.all([api('/rules'),api('/added-rules')]);setCatalog(library);setAdded(extra);rows=extra}catch{}
  if(rows&&!rows.some(row=>row.id===rule.id))return;
  setError(String(reason));
 }

 return <main className="rules-page">
  <div className="eyebrow">{zh?'规则库':'Rule library'}</div>
  <div className="page-heading"><h1>{text.title}</h1><button className="primary" onClick={()=>{setChatOpen(true);setSavedNote('')}}><Plus size={14}/>{text.add}</button></div>
  <p className="muted">{text.intro}</p>
  <p className="muted">{zh?'开关只对之后开始的任务生效。':'Toggles apply to tasks started afterwards.'}</p>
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
    const copy=localizedRule(rule, language, catalog);
    return <article key={rule.id}>
     <div className="rule-title"><BookOpen size={16}/><div><h3>{copy.name}</h3><code>{rule.id}</code></div>
      <span className={'status '+(rule.kind==='user'?'user-asserted':'')}>{rule.kind==='literature'?text.literature:text.user}</span></div>
     <p className="rule-description">{copy.description}</p>
     {rule.kind==='user'&&<p className="added-rule-label">{text.userLabel}</p>}
     <p><strong>{text.validation}{zh?'：':': '}</strong>{validation.status==='rejected'?text.rejected:warned?text.warning:text.passed}
      {(validation.warnings||validation.elementary_issues||[]).length?` — ${(validation.warnings||validation.elementary_issues).join(' ')}`:''}</p>
     <div className="rule-references"><h4>{text.citations}</h4>{rule.citations?.length?rule.citations.map((item:Any,index:number)=><p key={index}>{citationText(item)}</p>):<span className="muted">—</span>}</div>
     <footer><span>{rule.enabled?text.enabled:text.disabled}</span><button type="button" onClick={()=>toggle(rule)}>{rule.enabled?(zh?'停用':'Turn off'):<><Check size={12}/>{zh?'启用':'Turn on'}</>}</button>
      {pendingDelete===rule.id?<>
       <button type="button" className="danger" onClick={()=>remove(rule)}>{text.confirmDelete}</button>
       <button type="button" onClick={()=>setPendingDelete(null)}>{text.cancelDelete}</button>
      </>:<button type="button" onClick={()=>remove(rule)}><Trash2 size={12}/>{text.delete}</button>}</footer>
    </article>})}
   </div>
  </section>}
  {filter!=='added'&&<section>
   <h2>{text.builtin}</h2>
   <div className="rule-list">{shownBuiltin.map(rule=>{const copy=localizedRule(rule, language),scheme=rule.scheme_display?.[language]||rule.scheme;return (<article key={rule.rule_id||rule.id}>
    <div className="rule-title"><BookOpen size={16}/><div><h3>{copy.name}</h3></div><span className="status">{text.builtin}</span></div>
    {scheme?.reactants&&scheme?.products&&<div className="rd-rule">{scheme.reactants}　→　{scheme.products}{scheme.caption&&<small>{scheme.caption}</small>}</div>}
    <p className="rule-description">{copy.description}</p>
    <div className="rule-references"><h4>{text.citations}</h4>{(()=>{const own=recordedReferences(rule,recorded),refs=own.length?own:(rule.references||[]);return refs.length?refs.map((item:Any,index:number)=><p key={index}>{citationText(item)}</p>):<span className="muted">—</span>})()}</div>
   </article>)})}</div>
   {!shownBuiltin.length&&!shownAdded.length&&<p>{text.empty}</p>}
  </section>}
  {chatOpen&&<div className="modal-backdrop"><div className="modal rule-chat">
   <header><h2>{text.add}</h2><button onClick={()=>setChatOpen(false)} aria-label={text.close}><X size={17}/></button></header>
   <div className="rule-chat-log">
    {(task?.messages||[]).map((message:Any)=><p key={message.id} className={message.role==='user'?'rule-chat-user':'rule-chat-assistant'}>{message.content}</p>)}
    {task?.live&&<p className="muted">{text.waiting}</p>}
    {pending&&<AddedRuleProposal rule={pending} language={language} busy={busy||!!task?.live} onConfirm={()=>decide(true)} onDiscard={()=>decide(false)}/>}
    {savedNote&&<p>{savedNote}</p>}
   </div>
   <label className="rule-chat-compose"><textarea rows={3} value={draft} placeholder={text.placeholder} onChange={event=>setDraft(event.target.value)}/>
    <button className="primary" disabled={busy||task?.live||!draft.trim()} onClick={send}>{text.sending}</button></label>
  </div></div>}
 </main>;
}
