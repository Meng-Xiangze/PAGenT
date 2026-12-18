import {useState} from 'react'
import {Maximize,Plus,Trash2} from 'lucide-react'
import {Modal} from './Modal'

const fields=[
 ['single_point_Eh','SPE','单点电子能','Single-point electronic energy'],
 ['u_Eh','U','内能','Internal energy'],
 ['h_Eh','H','焓','Enthalpy'],
 ['g_Eh','G','吉布斯自由能','Gibbs free energy'],
 ['zpe_Eh','ZPE','零点能','Zero-point energy'],
 ['zpe_scale','ZPE_SCALE','零点校正因子（无量纲）','ZPE scaling factor (dimensionless)'],
 ['corrected_Eh','E₀','零点校正后总能','ZPE-corrected energy']
] as const
type Key=typeof fields[number][0]
export type EnergyRow={point:string,side?:string}&Partial<Record<Key,number|null>>
type Conditions={temperature?:string|null,pressure?:string|null,state?:string|null}
function display(value:number|null|undefined,compact:boolean){
 if(value==null)return ''
 if(!compact)return String(value)
 const rounded=Number(value.toFixed(6))
 return rounded===0&&value!==0?value.toExponential(3):String(rounded)
}
const names:Record<string,string>={minimum:'极小点',saddle:'鞍点',reactants:'反应物',products:'产物'}

export function EnergyTable({rows,zh,local=false,conditions}:{
 rows?:EnergyRow[],zh:boolean,local?:boolean,conditions?:Conditions
}){
 const [open,expand]=useState(false)
 const title=zh?'驻点能量 · Eh':'Stationary-point energies · Eh'
 const caption=conditions&&<div className="rd-thermo-state">
  {[[zh?'温度':'Temperature',conditions.temperature],[zh?'压力':'Pressure',conditions.pressure],
    [zh?'标准态':'Standard state',conditions.state]].map(([name,value])=>
   <span key={name}>{name} <b>{value||'—'}</b></span>)}
 </div>
 if(!rows?.length)return <>{caption}<p className="rd-muted">{zh?'暂无驻点绝对能量记录':'No absolute energies recorded'}</p></>
 const table=(compact:boolean)=><div className="rd-energies" tabIndex={0} role="region" aria-label={title}>
  <table aria-label={title}>
   <thead><tr><th scope="col">{zh?'驻点':'Point'}</th>
    {fields.map(([k,label,cn,en])=><th scope="col" title={zh?cn:en} key={k}>{label}</th>)}</tr></thead>
   <tbody>{rows.map((r,i)=><tr key={i}><th scope="row">{zh&&local?names[r.point]||r.point.replace(/^isolated /,'分离分子 '):r.point}{r.side&&<small> · {zh?(r.side==='reactants'?'反应端':'产物端'):r.side}</small>}</th>
    {fields.map(([k])=><td key={k} title={r[k]?.toString()}>{display(r[k],compact&&local)}</td>)}
   </tr>)}</tbody>
  </table>
 </div>
 const note=zh?'U 内能 · H 焓 · G 吉布斯自由能 · ZPE_SCALE 零点校正因子 · E₀ 校正后总能':'U internal energy · H enthalpy · G Gibbs free energy · ZPE_SCALE dimensionless · E₀ corrected total'
 return <div className="rd-energy">
  <div className="rd-energy-heading"><strong>{title}</strong>
   <button type="button" onClick={()=>expand(true)}><Maximize size={14}/>{zh?'展开表格':'Expand table'}</button>
  </div>
  {caption}{table(true)}
  <small>{note}{!local&&(zh?'。空白表示未取得原值。':'. Blank cells are unreported or unverified.')}</small>
  {open&&<Modal title={title} close={()=>expand(false)} wide>
   <div className="rd-guide">{caption}{table(false)}<p className="rd-muted">{note}</p></div>
  </Modal>}
 </div>
}

export function PaperEnergies({zh}:{zh:boolean}){
 const [ids,change]=useState<number[]>([])
 return <section className="rd-paper-energies">
  <strong>{zh?'驻点能量 · Eh（选填）':'Stationary-point energies · Eh (optional)'}</strong>
  <small>{zh?'按原文录入绝对能量，未报告的项留空。能垒写在下方的计算发现中。':'Enter absolute values as reported. Leave unknowns blank and record barriers in the findings below.'}</small>
  {ids.map((id,i)=><fieldset key={id}>
   <legend>{zh?'驻点 ':'Point '}{i+1}</legend>
   <div><input name="point" aria-label={zh?'驻点名称':'Point name'} placeholder={zh?'驻点名称':'Point name'} required pattern=".*\S.*" maxLength={120}/>
    <button type="button" onClick={()=>change(ids.filter(x=>x!==id))} aria-label={zh?'删除驻点':'Remove point'}><Trash2 size={15}/></button>
   </div>
   <div className="rd-energy-inputs">{fields.map(([k,label,cn,en])=><label title={zh?cn:en} key={k}>{label}
    <input name={k} type="number" step="any" min={k==='zpe_Eh'||k==='zpe_scale'?0:undefined}/>
   </label>)}</div>
  </fieldset>)}
  {ids.length<24&&<button type="button" onClick={()=>change([...ids,(ids.at(-1)??0)+1])}><Plus size={15}/>{zh?'添加驻点':'Add point'}</button>}
 </section>
}

export function paperRows(form:FormData):EnergyRow[]{
 return form.getAll('point').map((name,i)=>{
  const row:EnergyRow={point:String(name).trim()}
  for(const [k] of fields){
   const value=form.getAll(k)[i]
   if(value!=='')row[k]=Number(value)
  }
  return row
 })
}
