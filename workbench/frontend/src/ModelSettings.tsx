import {useEffect, useState} from 'react'
import {ArrowLeft, ArrowUpRight, Check, ChevronRight, CircleCheck, Eye, EyeOff, Globe2, KeyRound, LoaderCircle, LockKeyhole, RefreshCw, SlidersHorizontal} from 'lucide-react'
import type {Language} from './i18n'
import './model-settings.css'

type Mode = 'api' | 'chatgpt'
type Config = {base_url:string, model:string, api_format:string, reasoning_effort:string, extra_body:string}
type Plan = {pending:boolean, signed_in:boolean, error?:string}
type Saved = Config & {profiles?:Record<Mode,Config>, plan?:Plan, key_saved:boolean, key_source?:string, model_ready:boolean}
type Props = {
  lang:Language, language:(l:Language)=>void, api:(path:string,method?:string,body?:unknown)=>Promise<any>,
  back?:()=>void
}
const deepseek:Config={base_url:'https://api.deepseek.com', model:'deepseek-flash', api_format:'chat', reasoning_effort:'low',extra_body:'{"thinking":{"type":"enabled"}}'}
const custom:Config={base_url:'', model:'', api_format:'chat', reasoning_effort:'', extra_body:''}
const planDefault:Config={base_url:'https://api.openai.com/v1', model:'gpt-6.3-astra', api_format:'chatgpt', reasoning_effort:'low',extra_body:''}
const addr=(url:string)=>url.trim().replace(/\/+$/,'')
const isDS=(url:string)=>[deepseek.base_url,deepseek.base_url+'/v1'].includes(addr(url))
export function modelName(id:string) {
  return ({'deepseek-flash':'DeepSeek Flash','gpt-6.3-astra':'GPT-6.3 Astra'} as Record<string,string>)[id] || id
}
function connection(c:Saved,mode:Mode):Config {
  if(c.profiles?.[mode])return c.profiles[mode]
  if((c.api_format==='chatgpt')!==(mode==='chatgpt'))return mode==='api'?deepseek:planDefault
  const {base_url,model,api_format,reasoning_effort='',extra_body=''}=c
  return {base_url,model,api_format,reasoning_effort,extra_body}
}
function PlanMark(){
  return <svg width="27" height="27" viewBox="0 0 32 32" fill="none" stroke="currentColor" strokeWidth="1.65" aria-hidden>
    {[0,60,120,180,240,300].map(a=><path key={a} transform={'rotate('+a+' 16 16)'} d="M12.5 18V8.7a6 6 0 0 1 11.7-1.8L24.8 9"/>)}
  </svg>
}

export function ModelSettings({lang,language,api,back}:Props){
  const zh=lang==='zh', t=(a:string,b:string)=>zh?a:b
  const [saved,setSaved]=useState<Saved>()
  const [mode,setMode]=useState<Mode>('api')
  const [forms,setForms]=useState({api:deepseek,chatgpt:planDefault})
  const [other,setOther]=useState(false)
  const [secret,setSecret]=useState(''),[reveal,show]=useState(false)
  const [plan,setPlan]=useState<Plan>({pending:false,signed_in:false})
  const [models,setModels]=useState<{id:string,name:string,levels:string[],default?:string}[]>([])
  const [manual,setManual]=useState(false)
  const [refresh,reload]=useState(0),[listing,setListing]=useState(false)
  const [busy,setBusy]=useState(''),[error,fail]=useState(''),[note,notify]=useState('')
  const [listError,setListError]=useState('')
  const isPlan=mode==='chatgpt', cfg=forms[mode]
  const dirty=!!saved && ((isPlan&&plan.signed_in&&!saved.model_ready) || saved.api_format!==cfg.api_format ||
    (Object.keys(cfg) as (keyof Config)[]).some(k=>cfg[k]!==connection(saved,mode)[k]) || (!isPlan && !!secret))
  const hasKey=saved?.key_saved && addr(connection(saved,'api').base_url)===addr(cfg.base_url)
  const clear=()=>{fail('');notify('')}
  function populate(c:Saved){
    setSaved(c)
    const api=connection(c,'api')
    setForms({api,chatgpt:connection(c,'chatgpt')})
    setOther(!isDS(api.base_url))
    setMode(c.api_format==='chatgpt'?'chatgpt':'api')
    if(c.plan)setPlan(c.plan)
    setSecret('');show(false)
  }
  function update(patch:Partial<Config>){
    clear()
    setForms(f=>({...f,[mode]:{...f[mode],...patch}}))
    if(patch.base_url!==undefined){setSecret('');show(false)}
  }
  useEffect(()=>{
    let alive=true
    api('/settings').then(c=>{if(alive)populate(c)}).catch(e=>{if(alive)fail(e.message)})
    return ()=>{alive=false}
  },[api])
  useEffect(()=>{
    if(!dirty)return
    function leave(e:BeforeUnloadEvent){e.preventDefault();e.returnValue=''}
    window.addEventListener('beforeunload',leave)
    return ()=>window.removeEventListener('beforeunload',leave)
  },[dirty])
  useEffect(()=>{
    if(!plan.pending)return
    const timer=setTimeout(()=>api('/settings/chatgpt').then(setPlan).catch(e=>{fail(e.message);setPlan(p=>({...p,pending:false}))}),950)
    return ()=>clearTimeout(timer)
  },[plan,api])
  useEffect(()=>{
    setModels([]);setListing(false);setListError('');setManual(false)
    if(!saved || (isPlan ? !plan.signed_in || plan.pending : !cfg.base_url.trim() || !(secret.trim()||hasKey)))return
    let alive=true
    setListing(true);setListError('')
    const timer=setTimeout(()=>api('/settings/models','POST',isPlan?{api_format:'chatgpt'}:{base_url:cfg.base_url,api_key:secret.trim()}).then(list=>{
      if(!alive)return
      setModels(list)
      if(!list.length)setListError('empty')
    }).catch(e=>{if(alive){setModels([]);setListError(e.message)}})
      .finally(()=>{if(alive)setListing(false)}),!isPlan&&secret?800:0)
    return ()=>{alive=false;clearTimeout(timer)}
  },[isPlan,plan.signed_in,plan.pending,refresh,api,saved,cfg.base_url,secret,hasKey])
  async function action(id:string){
    if(busy)return
    setBusy(id);clear()
    try{
      if(id==='login'||id==='cancel'){
        setPlan(await api('/settings/chatgpt/'+id,'POST'))
      }else if(id==='save'){
        const c=await api('/settings','PUT',isPlan?cfg:{...cfg,api_key:secret.trim()})
        populate(c)
        notify(t('已保存，研究将使用 ','Saved. Research will use ')+modelName(c.model))
      }else{
        const r=await api('/settings/test','POST')
        notify(r.configured_model_listed?t('已找到当前模型。仅检查了模型列表。','Model found. Only the model list was checked.'):t('已连接，但服务返回的列表中没有这个模型。','Connected, but this model was not listed.'))
      }
    }catch(e:any){fail(e.message)}
    finally{setBusy('')}
  }
  const selected=models.find(m=>m.id===cfg.model)
  const levels=selected?.levels??[]
  const unsupported=!!cfg.reasoning_effort&&!!levels.length&&!levels.includes(cfg.reasoning_effort)
  const pick=(model:string)=>{
    const options=models.find(m=>m.id===model)?.levels||[]
    update({model,reasoning_effort:options.includes(cfg.reasoning_effort)?cfg.reasoning_effort:''})
  }
  const unavailable=isPlan && !!models.length && !models.some(m=>m.id===cfg.model)
  const ready=!listing&&!unsupported&&cfg.model.trim() && (isPlan?plan.signed_in&&!plan.pending&&!unavailable&&!!selected:cfg.base_url.trim()&&(hasKey||secret.trim()))
  const list=<select aria-label={t('模型','Model')} disabled={listing||!models.length} value={selected?cfg.model:''}
    onChange={e=>{if(e.target.value==='__manual__'){setManual(true);update({model:'',reasoning_effort:''})}else pick(e.target.value)}}>
    {!selected&&<option value="" disabled>{listing?t('读取中…','Loading…'):t('请选择模型','Choose a model')}</option>}
    {models.map(m=><option key={m.id} value={m.id}>{m.name===m.id?modelName(m.id):m.name}</option>)}
    {!isPlan&&<option value="__manual__">{t('手动填写…','Enter manually…')}</option>}
  </select>
  const refreshButton=<button type="button" className="mc-link" disabled={listing} onClick={()=>reload(x=>x+1)}><RefreshCw size={13} className={listing?'mc-spin':''}/>{listing?t('读取中','Loading'):t('刷新列表','Refresh')}</button>
  const languageLabel=t('全局语言','Language')
  return <main className="mc-page">
    <div className="mc-title">
      <h1>{t('设置','Settings')}</h1>
      </div>
    <div className="mc-language">
      <span><strong>{languageLabel}</strong><small>{t('界面、助手回复和导出使用同一种语言。','Applies to the interface, assistant replies and exports.')}</small></span>
      <label className="mc-lang"><Globe2 size={15}/><select aria-label={languageLabel} value={lang} onChange={e=>language(e.target.value as Language)}>
        <option value="zh">中文</option><option value="en">English</option>
      </select></label>
    </div>
    <h2>{t('模型连接','Model connection')}</h2>
    <p className="mc-sub">{back?t('研究草稿已保留。设置好模型后，返回草稿即可继续。','Your draft is saved. Return to it after setting up a model.'):t('选择研究和绘图助手使用的模型。','Choose the model for research and drawing assistance.')}</p>
    {saved&&<>
      <div className="mc-choices" role="group" aria-label={t('连接方式','Connection method')}>
        {(['api','chatgpt'] as const).map(id=><button key={id} className="mc-choice" aria-pressed={mode===id} disabled={!!busy} onClick={()=>{setMode(id);show(false);clear()}}>
          <span className="mc-mark">{id==='api'?<KeyRound size={24} strokeWidth={1.8}/>:<PlanMark/>}</span>
          <span><strong>{id==='api'?t('API 密钥','API key'):'ChatGPT'}</strong>
          <small>{id==='api'?t('DeepSeek 等兼容服务','DeepSeek & compatible APIs'):t('使用订阅额度','Use your subscription')}</small></span>
          <i>{mode===id&&<Check size={12} strokeWidth={3}/>}</i>
        </button>)}
      </div>
      <fieldset disabled={!!busy} className="mc-body">
        {isPlan?<div className="mc-account">
          <div><strong>{plan.pending?t('等待浏览器授权','Waiting for authorization'):plan.signed_in?t('已登录 ChatGPT','Signed in to ChatGPT'):t('使用 ChatGPT 账号','Use your ChatGPT account')}</strong>
            <small>{plan.pending?t('在浏览器完成登录，此页会自动更新。','Finish signing in in the browser. This page will update.'):plan.signed_in?t('可用模型由账号权限决定。','Available models depend on your account.'):t('在浏览器中授权，无需填写 API 密钥。','Sign in through your browser. No API key needed.')}</small>
          </div>
          <button className={plan.signed_in||plan.pending?'mc-quiet':'mc-primary'} onClick={()=>action(plan.pending?'cancel':'login')}>
            {plan.pending?t('取消登录','Cancel'):plan.signed_in?t('重新登录','Sign in again'):t('登录 ChatGPT','Sign in with ChatGPT')}{!plan.pending&&<ArrowUpRight size={16}/>}
          </button>
        </div>:<>
          <div className="mc-grid">
            <label>{t('服务商','Provider')}<select value={other?'custom':'ds'} onChange={e=>{
              const next=e.target.value==='custom'
              setOther(next)
              const stored=connection(saved,'api')
              update(isDS(stored.base_url)===!next?stored:next?custom:deepseek)
            }}><option value="ds">DeepSeek</option><option value="custom">{t('自定义兼容服务','Custom provider')}</option></select></label>
            {models.length&&!manual&&(selected||!cfg.model)?<label>{t('模型','Model')}{list}</label>:<label>{t('模型 ID','Model ID')}<input spellCheck={false} value={cfg.model} onChange={e=>update({model:e.target.value})} placeholder={t('服务商提供的模型名称','Provider model ID')}/></label>}
          </div>
          {other&&<div className="mc-url"><label>{t('服务地址','Base URL')}<input type="url" spellCheck={false} placeholder="https://…/v1" value={cfg.base_url} onChange={e=>update({base_url:e.target.value})}/></label><small>{t('地址填到版本号即可，省略 /chat/completions 或 /responses。','Omit /chat/completions or /responses from the base URL.')}</small></div>}
          <div><label htmlFor="mc-key">{t('API 密钥','API key')}</label>
            <div className="mc-password"><input id="mc-key" type={reveal?'text':'password'} value={secret} autoComplete="new-password" spellCheck={false}
              placeholder={hasKey?t('已配置，留空沿用','Configured. Leave blank to keep'):t('粘贴服务商提供的密钥','Paste your provider key')}
              onChange={e=>{clear();setSecret(e.target.value)}}/>
              <button type="button" disabled={!secret} aria-label={reveal?t('隐藏密钥','Hide key'):t('显示密钥','Show key')} onClick={()=>show(!reveal)}>{reveal?<EyeOff size={17}/>:<Eye size={17}/>}</button>
            </div>
            <div className="mc-between"><small className="mc-key-hint"><LockKeyhole size={13}/>{hasKey&&saved.key_source==='environment'&&!secret?t('正在使用本机环境变量 DEEPSEEK_API_KEY','Using DEEPSEEK_API_KEY from this computer'):t('密钥仅存本机，填写后自动读取模型列表。','Your key is stored locally. Enter it to load models.')}</small>{(hasKey||secret.trim())&&cfg.base_url&&refreshButton}</div>
            {listError&&<small>{listError!=='empty'?listError+' ':''}{t('未获取到列表，可手动填写模型 ID 和推理强度。','You can enter the model ID and effort manually.')}</small>}
            {models.length>0&&(manual||(!selected&&!!cfg.model))&&<button className="mc-link" onClick={()=>{setManual(false);update({model:''})}}>{t('从服务商列表中选择','Choose from provider list')}</button>}
          </div>
        </>}
        {isPlan && plan.error&&!plan.pending&&<div role="alert">{plan.error==='scope'?t('订阅使用权限未获授权，请重新登录。','Subscription access was not granted. Sign in again.'):t('授权未完成，请重新登录。','Authorization did not complete. Sign in again.')}</div>}
        {isPlan&&plan.signed_in&&!plan.pending&&<div>
          <div className="mc-between"><span>{t('订阅模型','Subscription model')}</span>{refreshButton}</div>
          {list}
          {listError&&<small role="alert">{listError==='empty'?t('账号未返回可选模型。','No models returned for this account.'):listError}</small>}
        </div>}
        {(!isPlan||plan.signed_in&&!plan.pending)&&<>
          <div className="mc-effort">
            <label htmlFor="mc-effort">{t('推理强度','Reasoning effort')}</label>
            {levels.length?<select id="mc-effort" value={cfg.reasoning_effort} onChange={e=>update({reasoning_effort:e.target.value})}>
              <option value="">{t('默认','Default')}{selected?.default?' · '+selected.default:''}</option>
              {unsupported&&<option disabled value={cfg.reasoning_effort}>{cfg.reasoning_effort} · {t('不可用','Unavailable')}</option>}
              {levels.map(x=><option value={x} key={x}>{x}</option>)}
            </select>:<input id="mc-effort" disabled={listing} spellCheck={false} value={cfg.reasoning_effort} placeholder={t('留空使用默认值','Leave blank for default')} onChange={e=>update({reasoning_effort:e.target.value})}/>}
          </div>
          {selected&&!levels.length&&<small>{t('服务未提供推理档位，可手动填写或留空。','No effort levels supplied. Enter a value or leave blank.')}</small>}
          {!isPlan&&<details className="mc-advanced" key={String(other)}>
            <summary><SlidersHorizontal size={15}/>{t('高级设置','Advanced settings')}<ChevronRight size={15}/></summary>
            <div className="mc-more">
              <label>{t('接口格式','API format')}<select value={cfg.api_format} onChange={e=>update({api_format:e.target.value})}><option value="chat">Chat Completions</option><option value="responses">Responses</option></select></label>
              <label>{t('额外请求参数（JSON）','Extra request parameters (JSON)')}<textarea rows={3} value={cfg.extra_body} spellCheck={false} onChange={e=>update({extra_body:e.target.value})}/></label>
              <small>{t('按服务商文档填写。清空推理强度或额外参数即可省略对应字段。','Use provider values. Clear effort or extra parameters to omit them.')}</small>
            </div>
          </details>}
        </>}
      </fieldset>
    </>}
    {error&&<div role="alert">{error}</div>}
    {saved&&<footer>
      {back?<button className="mc-link" onClick={back}><ArrowLeft size={15}/>{t('回到研究草稿','Return to research draft')}</button>:
        <span className="mc-current">{saved.model_ready?<><CircleCheck size={15}/>{t('当前','Active')} · {modelName(saved.model)}</>:t('尚未连接模型','No model configured')}</span>}
      {(!isPlan||plan.signed_in)&&<div className="mc-actions">
        {saved.model_ready&&!dirty&&<button className="mc-quiet" disabled={!!busy} onClick={()=>action('test')}>{busy==='test'?t('测试中…','Checking…'):t('测试连接','Test connection')}</button>}
        <button className="mc-primary" disabled={!ready||!dirty||!!busy||!!(isPlan&&listError)} onClick={()=>action('save')}>
          {busy==='save'?<LoaderCircle size={15} className="mc-spin"/>:null}{dirty||!saved.model_ready?t('保存并使用','Save and use'):t('已保存','Saved')}
        </button>
      </div>}
    </footer>}
    {note&&<p role="status">{note}</p>}
  </main>
}
