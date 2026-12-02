import {disconnectedMessage} from './errors';
import React,{useRef,useState} from 'react';
import KetcherCanvas,{SketchHandle} from './KetcherCanvas';
import ModelActivity from './ModelActivity';
import {presentReply} from './presentation';
import {Language} from './i18n';
import type {Drawing,DrawAtom} from './DrawingTypes';
export type {Drawing,DrawAtom} from './DrawingTypes';
 export default function StructureEditor({value,onChange,onClose,onApply,lang,busy,error,connectionLost,aiOutput,aiBusy,activityTask,clock,onStop,onAssist,onUndo,canUndo}:{value:Drawing,onChange:(d:Drawing)=>void,onClose:()=>void,onApply:()=>void,lang:Language,busy:boolean,error?:string,connectionLost:boolean,aiOutput?:string,aiBusy?:boolean,activityTask?:any,clock:number,onStop:()=>void,onAssist:(text:string)=>Promise<boolean>,onUndo:()=>void,canUndo:boolean}){
 const [aiText,setAiText]=useState('');
 const sketch=useRef<SketchHandle>(null);
 const zh=lang==='zh',[selected,setSelected]=useState<string|null>(null);
 const words=(cn:string,en:string)=>zh?cn:en;
 const commit=onChange;
 const displayValue:Drawing=value;
 const atom=displayValue.atoms.find(a=>a.id===selected);
 function patchAtom(changes:Partial<DrawAtom>){if(atom&&!aiBusy&&!busy)sketch.current?.patchAtom(atom.id,changes)}
 return <div className="modal-backdrop structure-backdrop"><section className="structure-editor" role="dialog" aria-modal="true" aria-label={words('绘制分子结构','Draw a molecular structure')}><header><div><h2>{words('绘制结构','Draw a structure')}</h2></div><div className="drawing-header-actions">{canUndo&&!aiBusy&&<button disabled={busy} onClick={onUndo}>{words('撤销AI修改','Undo AI edit')}</button>}<button onClick={onClose} disabled={busy} aria-label={words('取消绘图','Cancel drawing')}>×</button></div></header>
 {error&&<div className="error-banner" role="alert">{error}</div>}
  {connectionLost&&<div className="error-banner" role="status">{disconnectedMessage(lang==='zh')}</div>}
 <div className={atom?"sketch-editing-area has-atom":"sketch-editing-area"}><KetcherCanvas ref={sketch} value={displayValue} onChange={onChange} onSelect={setSelected} readOnly={!!aiBusy||busy} zh={zh} onValidity={()=>{}}/>
 {atom&&<fieldset disabled={busy||aiBusy} className="sketch-atom-fields" role="region" aria-label={words('原子属性','Atom properties')}><strong>{words('所选原子','Selected atom')} · {atom.id}</strong><label>{words('元素','Element')}<select value={atom.element} onChange={e=>patchAtom({element:e.target.value})}>{['C','H','O','N','S','F','Cl','Br','Si','*'].map(x=><option key={x}>{x}</option>)}</select></label><label>{words('电荷','Charge')}<input type="number" min="-3" max="3" value={atom.charge||0} onChange={e=>patchAtom({charge:+e.target.value})}/></label><label>{words('未配对电子','Unpaired electrons')}<select value={atom.radical||0} onChange={e=>patchAtom({radical:+e.target.value})}>{[0,1,2].map(n=><option key={n}>{n}</option>)}</select></label><label>{words('氢原子','Hydrogens')}<select value={atom.hydrogen_mode||'auto'} onChange={e=>patchAtom({hydrogen_mode:e.target.value as 'auto'|'manual'})}><option value="auto">{words('自动补齐','Automatic')}</option><option value="manual">{words('手动指定','Specify count')}</option></select></label>{atom.hydrogen_mode==='manual'&&<label>{words('连接氢数','Attached hydrogens')}<input type="number" min="0" max="8" value={atom.hydrogens||0} onChange={e=>patchAtom({hydrogens:+e.target.value})}/></label>}<label>{words('同位素质量数（0为默认）','Isotope mass (0 = default)')}<input type="number" min="0" max="300" value={atom.isotope||0} onChange={e=>patchAtom({isotope:+e.target.value})}/></label></fieldset>}
 {displayValue.atoms.some(a=>a.element==='*')&&<p className="continuation-legend">{words('＊ 表示此处继续连接高分子链，延长链段也可以在这里接上。','＊ marks where the polymer chain continues, and it is where the segment can be extended.')}</p>}
 </div>
 <section className="sketch-assistant"><h3>{words('绘图助手','Drawing assistant')}</h3><small className="drawing-input-hint">{words('描述想画什么或想改哪里，Ctrl / ⌘ + Enter 发送','Describe a structure or an edit. Ctrl / ⌘ + Enter to send')}</small>{aiOutput&&<div className="drawing-ai-reply">{presentReply(aiOutput,lang)}</div>}{activityTask&&<div className="drawing-live-activity"><ModelActivity task={activityTask} lang={lang} clock={clock} compact connectionLost={connectionLost}/></div>}{busy&&!aiBusy&&<div className="agent-live-status" role="status"><span className="status-orbit"><i/></span>{words('正在发送…','Sending…')}</div>}<textarea maxLength={12000} disabled={busy||aiBusy} aria-label={words('绘图协作要求','Drawing assistance request')} placeholder={aiBusy?words('本轮协作处理中，完成后可继续修改','This run is working; continue after it finishes'):words('描述想改的骨架、侧基或续链连接。','Describe the backbone, side group, or continuation to change.')} value={aiText} onChange={e=>setAiText(e.target.value)} onKeyDown={async e=>{if((e.ctrlKey||e.metaKey)&&e.key==='Enter'&&!e.nativeEvent.isComposing&&!busy&&!aiBusy&&aiText.trim()){e.preventDefault();if(await onAssist(aiText))setAiText('')}}}/>{activityTask?.question?.options?.length>0&&<div className="drawing-answer-options">{activityTask.question.options.map((o:string)=><button key={o} disabled={busy||aiBusy} onClick={()=>onAssist(o)}>{presentReply(o,lang)}</button>)}</div>}<button disabled={busy||aiBusy||!aiText.trim()} onClick={async()=>{if(await onAssist(aiText))setAiText('')}}>{words('让PAGenT协助','Ask PAGenT')}</button></section>
 <details className="sketch-options"><summary>{words('结构名称与说明（可选）','Structure name & notes (optional)')}</summary>
 <fieldset disabled={busy||aiBusy} className="sketch-edit-settings"><div className="sketch-metadata"><label>{words('结构名称','Structure name')}<input value={value.name} onChange={e=>onChange({...value,name:e.target.value})}/></label></div>
 <label className="sketch-notes">{words('结构说明','Structure notes')}<textarea value={value.notes} onChange={e=>onChange({...value,notes:e.target.value})} placeholder={words('例如：星号处链继续，延长链段也可以在这里接上。','For example: the chain continues at a star, and the segment can be extended there.')}/></label>
 </fieldset></details>
 <footer>{aiBusy?<button disabled={busy||activityTask?.stop_requested} onClick={onStop}>{activityTask?.stop_requested?words('正在停止并保存…','Stopping and saving…'):words('停止并保存','Stop and save')}</button>:null}<button className="primary" disabled={busy} onClick={onApply}>{words('保存画布','Save canvas')}</button></footer>
 </section></div>
}
