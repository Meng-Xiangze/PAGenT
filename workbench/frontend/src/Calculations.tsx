import React,{useEffect,useRef,useState} from 'react'
import {Maximize,Minimize,Activity,ArrowLeft,ChevronRight,Clock,Cpu,Download,FlaskConical,Play,Plus,RotateCcw} from 'lucide-react'
import type {Service} from './ResearchDesk'
import {Modal} from './Modal'
import {EnergyTable,PaperEnergies,paperRows} from './EnergyTable'
import type {Language} from './i18n'

export type RecordItem={id:string,template:string,question:string,progress?:Progress,started?:number,action:string,state:string,updated:number,calculation?:any,related?:number,requests?:{template:string,question:string}[],request?:any,result?:any}
type Queue={worker_error?:string,records:RecordItem[],available:boolean,working:boolean,auto:boolean,cores:number,memory_mb:number}
type Props={lang:Language,api:Service}
type Point={xyz_angstrom:number[][],frequencies_cm1:number[],energy_Eh:number}
export const labels:Record<string,string[]>={queued:['等待计算','Queued'],running:['计算中','Running'],computed:['已算完','Computed'],failed:['计算失败','Failed']}
const Molecule3D=React.lazy(()=>import('./Molecule3D'))
const colors:Record<string,string>={C:'#375262',H:'#ffffff',N:'#5475cf',O:'#db6556',F:'#8fcf80',Cl:'#63b96b',S:'#edb12f',P:'#e78d44',Si:'#a797cd'}
const distance=(a:number[],b:number[])=>Math.hypot(...a.map((x,i)=>x-b[i]))
function Coordinates({elements,xyz,reference,lang}:{elements:string[],xyz:number[][],reference:number[][],lang:Language}){
 const [flat,disable]=useState(false),[reset,again]=useState(0),[full,expand]=useState(false)
 const viewer=useRef<HTMLDivElement>(null)
 useEffect(()=>{
  const changed=()=>expand(!!document.fullscreenElement)
  document.addEventListener('fullscreenchange',changed)
  return()=>document.removeEventListener('fullscreenchange',changed)
 },[])
 const zh=lang==='zh'
 const prev=useRef<number[]|undefined>(undefined)
 const center=[0,1,2].map(i=>xyz.reduce((sum,p)=>sum+p[i],0)/xyz.length)
 function project([a,b]:number[]){
  return xyz.map((v,i)=>{
   const [x,y,z]=v.map((q,j)=>q-center[j])
   const h=x*Math.sin(a)+z*Math.cos(a)
   return {x:x*Math.cos(a)-z*Math.sin(a),y:y*Math.cos(b)-h*Math.sin(b),z:y*Math.sin(b)+h*Math.cos(b),i}
  })
 }
 // Start with a readable view even when the molecule lies edge-on in the input.
 const [axis,rotate]=useState(()=>{
  function overlap(angles:number[]){
   const points=project(angles)
   return points.reduce((s,p,i)=>s+points.slice(0,i).reduce((v,q)=>v+1/(.01+(p.x-q.x)**2+(p.y-q.y)**2),0),0)
  }
  return [[0,0],[0,1.57],[1.57,0],[.65,1.1],[-.65,1.1],[.65,-.5],[-.65,-.5]].sort((a,b)=>overlap(a)-overlap(b))[0]
 })
 const [marked,mark]=useState<number[]>([])
 const [a,b]=axis
 const points=project(axis)
 const scale=Math.min(180/Math.max(...points.map(p=>Math.abs(p.x)),.7),93/Math.max(...points.map(p=>Math.abs(p.y)),.7))
 const dots=points.map(p=>({...p,x:200+p.x*scale,y:114+p.y*scale}))
 const radii:Record<string,number>={H:.31,C:.76,N:.71,O:.66,Si:1.11,P:1.07,F:.57,Cl:1.02,S:1.05}
 const label=(i:number)=>elements[i]+(i+1)
 const pick=(i:number)=>mark(marked.length===1&&marked[0]!==i?[marked[0],i]:[i])
 const metrics=marked.length===2?[xyz,reference].map(positions=>distance(positions[marked[0]],positions[marked[1]])):null
 return <div className="rd-coords" ref={viewer}>
  <div className="rd-stage">
   <div className="rd-view-controls">
    {!flat&&<button title={zh?'重置视角':'Reset view'} onClick={()=>again(n=>n+1)}><RotateCcw size={16}/></button>}
    {document.fullscreenEnabled&&<button title={full?(zh?'退出全屏':'Exit fullscreen'):(zh?'全屏':'Fullscreen')} onClick={async()=>{
     if(full)await document.exitFullscreen()
     else await viewer.current?.closest('.rd-result')?.requestFullscreen()
    }}>{full?<Minimize size={16}/>:<Maximize size={16}/>}</button>}
   </div>
   {!flat?<React.Suspense fallback={<span className="rd-caption">{zh?'载入三维结构…':'Loading 3D structure…'}</span>}>
    <Molecule3D elements={elements} xyz={xyz} reset={reset} reference={reference} marked={marked} pick={pick}
     fallback={()=>disable(true)} description={zh?'三维结构，可旋转、缩放和测距':'3D structure with rotation, zoom and distance measurement'}/>
   </React.Suspense>:<svg viewBox="0 0 400 228" aria-label={zh?'三维坐标近邻示意':'3D proximity view'}
  onPointerDown={e=>{prev.current=[e.clientX,e.clientY];e.currentTarget.setPointerCapture(e.pointerId)}}
  onPointerUp={()=>prev.current=undefined} onPointerCancel={()=>prev.current=undefined}
  onPointerMove={e=>{if(prev.current){const [x,y]=prev.current;rotate([a+(e.clientX-x)/64,b-(e.clientY-y)/64]);prev.current=[e.clientX,e.clientY]}}}>
  {dots.map(p=>dots.slice(0,p.i).map(q=>distance(xyz[p.i],xyz[q.i])<1.22*(radii[elements[p.i]]+radii[elements[q.i]])?
   <line key={p.i+'-'+q.i} x1={p.x} x2={q.x} y1={p.y} y2={q.y} stroke="#9eaeb7" strokeWidth="3"/>:null))}
  {marked.length===2&&<line x1={dots[marked[0]].x} x2={dots[marked[1]].x} y1={dots[marked[0]].y} y2={dots[marked[1]].y} stroke="#222" strokeDasharray="4 3" strokeWidth="2"/>}
  {[...dots].sort((p,q)=>p.z-q.z).map(({x,y,i})=><g key={i} transform={'translate('+x+' '+y+')'} role="button" tabIndex={0} aria-label={label(i)}
   onPointerDown={e=>e.stopPropagation()} onClick={()=>pick(i)}
   onKeyDown={e=>{if(e.key==='Enter')e.currentTarget.dispatchEvent(new MouseEvent('click',{bubbles:true}))}}>
   <circle r={elements[i]==='H'?8:14} fill={colors[elements[i]]} stroke={marked.includes(i)?'#161616':'#c8d4db'} strokeWidth={marked.includes(i)?3:1}/>
   <text textAnchor="middle" y="3.6" fill={elements[i]==='H'?'#486065':'white'} fontSize={elements[i]==='H'?9:11}>{elements[i]}</text><title>{label(i)}</title>
  </g>)}
  </svg>}
   <div className="rd-legend">{[...new Set(elements)].map(el=><span key={el}><i style={{background:colors[el]}}/>{el}</span>)}</div>
  </div>
  <div className="rd-distance">
   {[0,1].map(i=><select aria-label={(zh?'原子 ':'Atom ')+(i+1)} key={i} value={marked[i]??''}
    disabled={i===1&&!marked.length} onChange={e=>{
     const v=e.target.value
     if(!v)mark(marked.slice(0,i))
     else {const next=marked.slice();next[i]=Number(v);mark(next)}
    }}>
    <option value="">{zh?'原子 ':'Atom '}{i+1}</option>
    {elements.map((_,j)=><option key={j} value={j} disabled={marked[1-i]===j}>{label(j)}</option>)}
   </select>)}
   <output aria-live="polite">{metrics?<><strong>{metrics[0].toFixed(3)} Å</strong> {Math.abs(metrics[0]-metrics[1])>.0005&&<span>{zh?'初始 ':'Start '}{metrics[1].toFixed(3)} Å</span>}</>:zh?'选两个原子测距':'Pick two atoms'}</output>
  </div>
  <small>{flat?(zh?'WebGL 不可用，已切到可旋转投影。':'WebGL unavailable. Using a rotatable projection.'):zh?'拖动旋转，滚轮或双指缩放。':'Drag to rotate. Scroll or pinch to zoom.'} {zh?'连线只表示近邻。':'Sticks indicate proximity only.'}</small>
 </div>
}

const differences=[
 ['electronic_only_kJ_mol','ΔE'],['internal_energy_kJ_mol','ΔU'],['enthalpy_kJ_mol','ΔH'],
 ['gibbs_free_energy_kJ_mol','ΔG'],['with_unscaled_zpe_kJ_mol','ΔE₀']
] as const
type Delta={forward:number,reverse:number,products_minus_reactants:number}
type ReactionEntry={complex_side?:'reactants'|'products'|'both'}&Partial<Record<typeof differences[number][0],
 {optimized_endpoints:Delta,separated_molecules?:Delta,binding_by_side?:{reactants:number,products:number},complex_minus_separated?:number}>>

function ReactionTable({entry,zh}:{entry:ReactionEntry,zh:boolean}){
 const side=entry.complex_side
 const separated=!!entry.electronic_only_kJ_mol?.separated_molecules
 const labels=side==='both'?(zh?['两侧复合物','两侧分离分子']:['Complexes on both sides','Separated on both sides']):side==='reactants'?(zh?['反应物复合物','分离反应物']:['Reactant complex','Separated reactants'])
                                :(zh?['产物复合物','分离产物']:['Product complex','Separated products'])
 const title=zh?'能垒与反应热力学':'Barriers and reaction thermodynamics'
 const directions=[['forward',zh?'正向能垒 ‡':'Forward ‡'],['reverse',zh?'逆向能垒 ‡':'Reverse ‡'],
                   ['products_minus_reactants',zh?'产物 − 反应物':'Products − reactants']] as const
 const columns=differences.filter(([key])=>entry[key])
 function group(ref:'optimized_endpoints'|'separated_molecules',label:string){
  return <tbody>
   <tr className="rd-ref"><th scope="rowgroup" colSpan={columns.length+1}><span>{label}</span></th></tr>
   {directions.map(([dir,name])=><tr key={dir}><th scope="row">{name}</th>
    {columns.map(([key,symbol])=><td key={key} title={dir==='products_minus_reactants'?symbol:symbol+'‡'}>
     {entry[key]?.[ref]?.[dir].toFixed(2)??'—'}</td>)}
   </tr>)}
  </tbody>
 }
 return <section className="rd-deltas">
  <strong>{title} · kJ/mol</strong>
  <div className="rd-energies" role="region" aria-label={title} tabIndex={0}>
   <table aria-label={title}>
    <thead><tr><th scope="col">{zh?'参照与方向':'Reference'}</th>
     {columns.map(([key,symbol])=><th key={key} scope="col">{symbol}</th>)}</tr></thead>
    {group('optimized_endpoints',side?labels[0]:(zh?'优化端点':'Optimized endpoints'))}
    {separated&&group('separated_molecules',labels[1])}
    {separated&&side==='both'?<tfoot>{(['reactants','products'] as const).map(key=>
     <tr key={key}><th scope="row">{zh?(key==='reactants'?'反应物':'产物'):key} · {zh?'复合物 − 分离分子':'Complex − separated'}</th>
      {columns.map(([k])=><td key={k}>{entry[k]?.binding_by_side?.[key]?.toFixed(2)??'—'}</td>)}</tr>)}</tfoot>:separated&&<tfoot><tr><th scope="row">{zh?'复合物 − 分离分子':'Complex − separated'}</th>
     {columns.map(([key])=><td key={key}>{entry[key]?.complex_minus_separated?.toFixed(2)??'—'}</td>)}</tr></tfoot>}
   </table>
  </div>
  <small>{zh?'E 为电子能，E₀ 为零点校正后总能。U、H、G 已含零点能。':'E is electronic. E₀, U, H and G include ZPE.'}
   {side&&!separated&&(zh?' 本记录缺少分离分子数据。':' No isolated molecules in this record.')}
  </small>
 </section>
}

export function LocalResult({item,lang}:{item:RecordItem,lang:Language}){
 const [view,set]=useState(1),zh=lang==='zh'
 const r=item.result,t=r.thermochemistry
 const conditions=t?{temperature:t.temperature_K+' K',pressure:t.pressure_Pa/100000+' bar',
                     state:zh?(r.medium==='water'?'水溶液 · 1 mol/L':'理想气体'):t.standard_state}:undefined
 if(r.kind==='scan')return <ScanResult item={item} lang={lang}/>
 const accepted=[r.stationary,...r.endpoints||[],...r.displaced_minima||[],...r.fragments||[]]
 const lowest=Math.min(...accepted.flatMap(p=>p.frequencies_cm1.filter((v:number)=>v>0)))
 const softMode=t&&lowest<100&&<p className="rd-soft-mode">{zh?'最低实频 ':'Lowest real mode '}{lowest.toFixed(2)} cm⁻¹{zh?'。RRHO 保留全部实频，G 对低频振动敏感。':'. RRHO retains all real modes. G is sensitive to soft vibrations.'}</p>
 const ends=r.entry?['reactants','products'].map(side=>r.endpoints.find((e:any)=>e.side===side)):r.displaced_minima||[]
 const points:Point[]=[{xyz_angstrom:r.start_angstrom.map((p:any)=>p[1])},r.stationary,...ends]
 const labels=zh?['初始结构',r.kind==='minimum'?'极小点':'鞍点',...(r.entry?['反应物','产物']:['端点 A','端点 B'])]
                 :['Start',r.kind==='minimum'?'Minimum':'Saddle',...(r.entry?['Reactants','Products']:['End A','End B'])]
 const relaxed=ends.flatMap((e:any,i:number)=>{
  if(!e.relaxation)return []
  const {original,alternative}=e.relaxation
  const side=labels[2+i]
  points.push(original,alternative)
  labels.push(side+(zh?' · 优化前':' · before descent'),side+(zh?' · 另一构型':' · other minimum'))
  return [side]
 })
 const p=points[view]
 const freqs=p.frequencies_cm1||[]
 function save(){
  const a=document.createElement('a');a.href=URL.createObjectURL(new Blob([JSON.stringify(item,null,2)],{type:'application/json'}));a.download='PAGenT-'+item.id+'.json';a.click();setTimeout(()=>URL.revokeObjectURL(a.href),2000)
 }
 return <section className="rd-result">
  {r.entry&&<><strong>{relaxed.length?(zh?'自算 · 双向 IRC 与端点再优化':'Local · IRC with endpoint relaxation'):(zh?'自算 · 双向 IRC 核验通过':'Local · Both IRC branches verified')}</strong>
   <p><code>{r.entry.reaction.replace('>>',' → ')}</code></p>
   <ReactionTable entry={r.entry} zh={zh}/>
   {t&&<p className="rd-muted">{t.model} · {conditions?.temperature} · {conditions?.pressure} · {conditions?.state}</p>}
   {softMode}
   {relaxed.length>0&&<p className="rd-muted">{relaxed.join(' / ')}{zh?'端初次优化后仍有一个虚频。沿振型双向再优化，两个极小点键图均保持不变，采用电子能较低者。':' had one imaginary mode. Both displacements relaxed to minima with the same mapped bonds. The lower electronic energy was used.'}</p>}</>}
  <div className="rd-tabs">{points.map((_,i)=><button key={i} aria-pressed={view===i} onClick={()=>set(i)}>{labels[i]}</button>)}</div>
  <Coordinates reference={points[0].xyz_angstrom} lang={lang} elements={r.start_angstrom.map((p:any)=>p[0])} xyz={p.xyz_angstrom}/>
  {freqs.length>0&&<dl><div><dt>{zh?'虚频个数':'Imaginary modes'}</dt><dd>{freqs.filter(f=>f<0).length}</dd></div><div><dt>{zh?'最低频率':'Lowest mode'}</dt><dd>{Math.min(...freqs).toFixed(1)} cm⁻¹</dd></div>
   <div><dt>{zh?'电子能':'Electronic energy'}</dt><dd>{p.energy_Eh.toFixed(8)} Eh</dd></div></dl>}
  <p className="rd-muted">{r.method}</p>
  <p className="rd-muted">{!r.scf_stability
   ? (zh?'未记录轨道稳定性检查':'Orbital stability not recorded')
   : (zh?'SCF 内部稳定':'SCF internally stable')+(r.scf_stability.rks_to_uks?(zh?' · RKS → UKS 稳定':' · stable against RKS → UKS'):'')
   +(zh?' · 驻点数 ':' · points ')+r.scf_stability.points+(zh?' · 轨道重启 ':' · orbital restarts ')+r.scf_stability.restarts}</p>
  {r.spin_check&&<p>{zh?'多重度 ':'Multiplicity '}{r.spin_check.multiplicity} · ⟨S²⟩ {r.spin_check.s2.toFixed(5)}
   {zh?'，理论值 ':' · expected '}{r.spin_check.expected_s2} · {zh?'筛查容差':'tolerance'} ±{r.spin_check.tolerance}</p>}
  <EnergyTable rows={r.energies} zh={zh} local conditions={conditions}/>
  {!r.entry&&softMode}
  <details className="rd-basis"><summary>{zh?'条件与依据':'Conditions and evidence'}</summary>
   <p>{t&&zh?(r.medium==='water'?'全程 C-PCM 水。G 按每个独立平移的组分从 1 bar 转换到 1 mol/L。':'气相，1 bar 标准态。')+
    '自旋多重度 '+(r.multiplicity||1)+'。单点能与优化同级。RRHO 排除虚频，保留全部实频。U、H、G 均含未缩放的零点能。':zh?'本记录尚未进行热化学后处理。':r.conditions}</p>
   {t&&<p>{'PySCF '+t.pyscf+' · '+t.model+' · '+t.pressure_Pa+' Pa'}<br/>{zh?'按表中顺序，旋转对称数为 ':'Rotational symmetry numbers in table order '}{accepted.map(p=>p.thermal.symmetry_number).join(' / ')}</p>}
   {r.entry&&<p>{zh?'已核对唯一虚频、双向 IRC、两端极小点与逐原子键图。':r.entry.protocol}</p>}
  </details>
  {r.entry?null:r.delta_E_from_each_minimum_kJ_mol?<p>{zh?'鞍点相对 A、B 两端的电子能差分别为 ':'Electronic gaps from ends A and B '}{r.delta_E_from_each_minimum_kJ_mol.map((v:number)=>v.toFixed(2)).join(' / ')} kJ/mol. {zh?'需核实振动方向和端点归属。':'Verify the mode and both endpoints.'}</p>:
   <p className="rd-muted">{zh?'仅检查一个构象的局部极小点。电子能不能当作反应能垒。':'One local minimum. Electronic energy alone cannot establish a barrier.'}</p>}
  <button className="rd-link" onClick={save}><Download size={15}/>{zh?'下载计算记录':'Download calculation'}</button>
 </section>
}

export function RequestDialog({lang,api,compute,close,saved}:Props&{compute:boolean,close:()=>void,saved:(id:string)=>void}){
 const zh=lang==='zh'
 const [kind,set]=useState(compute?'minimum':'gap'),[error,report]=useState(''),[busy,wait]=useState(false)
 async function submit(e:React.FormEvent<HTMLFormElement>){
  e.preventDefault()
  const form=new FormData(e.currentTarget)
  const v=(k:string)=>String(form.get(k)||'').trim()
  const data:any={action:compute?'compute':kind,template:v('template'),question:v('question')}
  if(compute)data.medium=v('medium')
  if(kind==='reaction'){
   if(v('mode')==='scan')data.scan=true
   data.mapped_smiles=v('mapped_smiles')
   data.rule_id=v('rule_id')
   try{data.atom_roles=JSON.parse(v('atom_roles'))}catch{report(zh?'请用 JSON 对象填写原子角色。':'Enter atom roles as a JSON object.');return}
  }
  if(kind==='minimum'){
   data.smiles=v('smiles')
   data.multiplicity=Number(v('multiplicity'))
  }
  if(kind==='saddle'){
   data.charge=Number(v('charge'))
   data.geometry=v('xyz').split(/\r?\n/).map(l=>{const [element,...xyz]=l.trim().split(/\s+/);return {element,xyz:xyz.map(Number)}})
   if(data.geometry.some((a:any)=>a.xyz.length!==3||!a.xyz.every(Number.isFinite))){report(zh?'每行应有一个元素和三个坐标。':'Expected one element and three coordinates per line.');return}
  }
  if(kind==='paper'){
   data.theory=Object.fromEntries(['doi','location','method','system_conditions','finding_and_reference'].map(k=>[k,v(k)]))
   const rows=paperRows(form)
   if(rows.some(row=>Object.keys(row).length===1||(row.zpe_scale!=null&&row.zpe_scale<=0))){
    report(zh?'请为每个驻点填写至少一个数值。零点校正因子须大于零。':'Enter at least one value per point and a positive ZPE scale if known.')
    return
   }
   if(rows.length)data.theory.energies=rows
  }
  if(kind==='paper'&&!/^10\.\d{4,9}\/\S+$/.test(data.theory.doi)){report(zh?'请填写完整的 DOI 编号。':'Enter a complete DOI.');return}
  wait(true);report('')
  try{saved((await api('/evidence','POST',data)).id)}catch(e:any){
   // Expose only known validation messages. Keep server and provider details private.
   const reasons:Record<string,string>={
    'Expected one connected molecule':'请输入一个连通的小分子的 SMILES。',
    'Unsupported element or isotope':'模型含不支持的元素或同位素。',
    'Multiplicity must match the explicit radical count plus one':'多重度须等于 SMILES 标出的未配对电子数加一。仅限闭壳层单重态或高自旋模型。',
    'Model needs at least 2 atoms including H, total charge -1, 0 or 1':'开壳层模型含氢需至少 2 个原子，总电荷只能是 −1、0 或 +1。',
    'Model needs at least 3 atoms including H, total charge -1, 0 or 1':'含氢需至少 3 个原子，总电荷只能是 −1、0 或 +1。',
    'A saddle needs at least 3 explicit atoms and total charge -1, 0 or 1':'请给出至少 3 个原子（含氢）的坐标和总电荷。',
    'An even electron count is required':'闭壳层模型需要偶数个电子。',
    'Overlapping atoms':'存在重叠的原子，请核对坐标。'
   }
   report(Object.hasOwn(reasons,e.code)?(zh?reasons[e.code]:e.code):e.message)
  }finally{wait(false)}
 }
 function field(name:string,title:string,len:number,placeholder=''){return <label key={name}>{title}<input name={name} required maxLength={len} placeholder={placeholder}/></label>}
 return <Modal title={compute?(zh?'添加计算':'Add calculation'):(zh?'记录线索':'Record a lead')} close={close}>
 <form className="rd-form" onSubmit={submit}>
  <div className="rd-tabs">{(compute?['minimum','saddle','reaction']:['gap','paper']).map((k,i)=><button type="button" key={k} aria-pressed={kind===k} onClick={()=>{set(k);report('')}}>{(compute?(zh?['极小点','鞍点','反应能垒']:['Minimum','Saddle','Barrier']):(zh?['待查问题','理论计算文献']:['Open question','Computed literature']))[i]}</button>)}</div>
  {field('template',zh?'官能团反应':'Functional reaction',120)}
  {field('question',zh?'想核对的问题':'Research question',400)}
  {compute&&<><label>{zh?'计算介质':'Medium'}<select name="medium"><option value="gas">{zh?'气相':'Gas'}</option><option value="water">{zh?'水溶液 · 全程 C-PCM':'Aqueous · C-PCM throughout'}</option></select></label>
   <p className="rd-muted">{zh?'从反应中心出发，选能回答问题的最小原型。请说明继续缩小会丢掉什么。参与反应的水需显式写入。':'Start at the reaction centre. Use the smallest model that answers your question and say what further trimming would lose. Include reacting water explicitly.'}</p></>}
  {kind==='reaction'&&<><label>{zh?'研究方式':'Method'}<select name="mode"><option value="path">{zh?'过渡态与双向 IRC':'Saddle and IRC'}</option><option value="scan">{zh?'单一连接键的松弛扫描':'Relaxed interfragment distance scan'}</option></select></label>
   <p className="rd-muted">{zh?'沿用基元核验的编号和角色。支持中性双重态、闭壳层单重态（总电荷 0 或 ±1）。':'Use the same maps and roles as a primitive. Neutral doublet or closed-shell singlet (charge 0 or ±1).'}</p>
   {field('mapped_smiles',zh?'反应物的带编号 SMILES':'Mapped reactant SMILES',240)}
   {field('rule_id',zh?'基元 ID':'Primitive ID',100)}
   {field('atom_roles',zh?'原子角色 JSON':'Atom roles JSON',400)}</>}
  {kind==='minimum'&&<>{field('smiles',zh?'小模型 SMILES':'Model SMILES',160)}
   <label>{zh?'自旋多重度':'Spin multiplicity'}<select name="multiplicity" defaultValue="1">
    <option value="1">{zh?'1 · 闭壳层单重态':'1 · Closed-shell singlet'}</option>
    <option value="2">{zh?'2 · 双重态':'2 · Doublet'}</option>
    <option value="3">{zh?'3 · 三重态':'3 · Triplet'}</option>
   </select></label>
   <p className="rd-muted">{zh?'在 SMILES 中标明未配对电子。三重态氧可写 O=O 并选多重度 3。指定多重度不代表已确定基态或激发态。':'Mark unpaired electrons in SMILES. Triplet O₂ accepts O=O with multiplicity 3. Multiplicity alone does not identify an electronic state.'}</p></>}
  {kind==='saddle'&&<><label>{zh?'近鞍点坐标，含氢，每行元素 x y z（Å）':'Near-saddle guess including H, element x y z in Å'}<textarea rows={5} required name="xyz" maxLength={1800}/></label><label>{zh?'总电荷':'Total charge'}<select name="charge"><option>0</option><option>-1</option><option>1</option></select></label></>}
  {kind==='paper'&&<>{field('doi','DOI',160,'10.…')}{field('location',zh?'图表或页码':'Figure, table or page',120)}{field('method',zh?'计算方法':'Method',240)}<label>{zh?'条件与依据 · 温度、压力、标准态、介质和验证过程':'Conditions · T, p, standard state, medium and verification'}<textarea name="system_conditions" required rows={3} maxLength={800}/></label>
  <PaperEnergies zh={zh}/>{field('finding_and_reference',zh?'计算发现、物理量与参照':'Finding, quantity and reference',600)}</>}
  {error&&<p role="alert" className="rd-alert">{error}</p>}
  <button className="rd-primary" type="submit" disabled={busy}>{compute?(zh?'加入计算队列':'Queue calculation'):(zh?'保存到待查线索':'Save lead')}</button>
 </form></Modal>
}

export function Calculations({lang,api}:Props){
 const zh=lang==='zh'
 const [q,load]=useState<Queue>(),[active,select]=useState(''),[modal,add]=useState(false),[show,expand]=useState(false)
 const [detail,set]=useState<RecordItem>(),[failure,error]=useState(''),[revision,tick]=useState(0),[busy,wait]=useState(false)
 useEffect(()=>{
  let done=false
  function sync(){api<Queue>('/calculations').then(r=>{if(!done)load(r)}).catch(e=>{if(!done)error(e.message)})}
  sync();const timer=setInterval(sync,4000);return()=>{done=true;clearInterval(timer)}
 },[revision])
 const jobs=q?.records.filter(j=>j.action==='compute')||[],current=jobs.find(j=>j.id===active)||jobs[0]
 const running=q?.working||jobs.some(r=>r.state==='running')
 useEffect(()=>{
  let done=false;set(undefined)
  if(current)api<RecordItem>('/calculations/'+current.id).then(r=>{if(!done)set(r)}).catch(e=>{if(!done)error(e.message)})
  return()=>{done=true}
 },[current?.id,current?.state,current?.related])
 async function run(mode:string){
  error('');wait(true)
  try{await api(mode==='retry'?'/calculations/'+current?.id+'/retry':'/calculations/run','POST',{mode});tick(t=>t+1)}catch(e:any){error(e.message)}finally{wait(false)}
 }
 return <main className="rd-page"><div className="rd-title"><div><h1>{zh?'本地计算':'Local calculations'}</h1>
 <p>{zh?'机理研究可以继续，计算结果保存在这台电脑上。':'Keep exploring while calculations run on this computer.'}</p></div>
 <button className="rd-primary" onClick={()=>add(true)}><Plus size={16}/>{zh?'添加计算':'Add calculation'}</button></div>
 {q&&<><section className="rd-host"><Cpu size={22}/><div><strong>{q.available?(zh?'PySCF 已就绪':'PySCF available'):(zh?'未检测到计算环境':'PySCF unavailable')}</strong>
 <small>{q.cores} {zh?'个物理核心':'physical cores'} · {(q.memory_mb/1024).toFixed(1)} GB {zh?'可用内存':'available RAM'}</small></div>
 <button className="rd-link" role="switch" aria-checked={q.auto} disabled={!q.available||busy||q.working} onClick={()=>run(q.auto?'off':'auto')}>{zh?'自动计算':'Auto-run'}<i/></button>
 <button className="rd-outline" disabled={busy||!q.available||running||q.auto||!jobs.some(j=>j.state==='queued')} onClick={()=>run('once')}><Play size={14}/>{zh?'运行下一项':'Run next'}</button></section>
 <p className="rd-caption">{!q.available?(zh?'未安装时仍可查阅和排队。Windows 便携版可运行 Install-DFT.cmd，已有环境可设置 PAGENT_DFT_PYTHON 后重启。':'Browse or queue jobs without PySCF. In the Windows package run Install-DFT.cmd, or set PAGENT_DFT_PYTHON and restart.'):(zh?'研究中由模型提交的计算会自动启动。此开关控制手动队列。一次运行一项，按空闲核心与可用内存分配资源。':'Jobs submitted in a conversation start automatically. This switch controls the manual queue. One job runs at a time with available CPU and memory.')}</p></>}
 {q?.worker_error&&<p className="rd-alert" role="alert">{zh?'本地计算进程异常，队列已暂停。':'Local worker stopped. Queue paused.'} {q.worker_error}</p>}
 {failure&&<p className="rd-alert" role="alert">{failure}</p>}
 {!current?<div className="rd-empty"><FlaskConical size={34}/><h3>{zh?'还没有计算任务':'No calculations yet'}</h3><p>{zh?'研究中提出的计算请求会出现在这里，也可以手动添加小模型。':'Calculation requests appear here. You can also add a small model yourself.'}</p></div>:
 <div className={'rd-split'+(show?' show-detail':'')}><section className="rd-left"><div className="rd-search"><Clock size={15}/>{zh?'全部计算':'All calculations'}<span>{jobs.length}</span></div>
 <div className="rd-list">{jobs.map(item=><button key={item.id} aria-pressed={current.id===item.id} onClick={()=>{select(item.id);expand(true)}}>
 <span><b>{item.template}</b><small className={'rd-state '+item.state}>{labels[item.state]?.[zh?0:1]} · {new Date(item.updated*1000).toLocaleDateString(zh?'zh-CN':'en')}</small></span><ChevronRight size={16}/></button>)}</div></section>
 <article className="rd-detail" key={current.id}><button className="rd-back" onClick={()=>expand(false)}><ArrowLeft size={15}/>{zh?'返回列表':'Back to list'}</button>
 <div className="rd-kicker"><Activity size={15}/>{labels[current.state]?.[zh?0:1]}</div><h2>{current.template}</h2><p>{current.question}</p>
 {detail?.id===current.id&&detail.requests?.slice(1).map((r,i)=><p key={i}><b>{r.template}</b> · {r.question}</p>)}
 {current.calculation?.smiles&&<code>{current.calculation.smiles}</code>}
 <CalculationProgress item={current} zh={zh}/>
 {detail?.id===current.id&&detail.state==='computed'&&<LocalResult item={detail} lang={lang}/>}
 {current.state==='failed'&&<><p className="rd-alert">{detail?.result?.error}</p><FailureDetails item={detail} zh={zh}/><button className="rd-link" disabled={busy} onClick={()=>run('retry')}><RotateCcw size={15}/>{zh?'重新排队':'Retry'}</button></>}
 <p className="rd-muted">ID　{current.id}</p></article></div>}
 {modal&&<RequestDialog lang={lang} api={api} compute close={()=>add(false)} saved={id=>{select(id);tick(t=>t+1);expand(true);add(false)}}/>}
 </main>
}

type Progress={stage?:string,events?:number,threads?:number,peak_rss_MiB?:number}
const stages:Record<string,string>={curvature:'水相频率差分',start:'准备结构',saddle:'优化鞍点',optimization:'几何优化',point:'核对驻点',forward:'正向 IRC',backward:'反向 IRC',irc:'记录路径',fragment:'分离组分',scan:'约束优化',sample:'记录扫描点'}
function CalculationProgress({item,zh}:{item:RecordItem,zh:boolean}){
 if(item.state!=='running'&&item.state!=='queued')return null
 const p=item.progress||{},stage=p.stage||'start'
 const elapsed=item.started?Math.max(0,Math.round(Date.now()/1000-item.started)):0
 return <div className="rd-job-progress" role="status">
  {item.state==='queued'?(zh?'已排队，等待本机计算资源。':'Queued for local resources.'):
    <><Activity size={15}/>{zh?stages[stage]||stage:stage} · {Math.floor(elapsed/60)}m {elapsed%60}s
    {p.threads&&<small>{p.threads}{zh?' 线程':' threads'} · {p.events}{zh?' 条观测':' observations'} · {zh?'峰值内存 ':'peak '}{p.peak_rss_MiB} MiB</small>}</>}
 </div>
}

function FailureDetails({item,zh}:{item?:RecordItem,zh:boolean}){
 const r=item?.result
 if(!r)return null
 return <div className="rd-caption">
  {r.stage&&<strong>{zh?'最后阶段 ':'Last stage '}{zh?stages[r.stage]||r.stage:r.stage} · {r.resources?.events} {zh?'条观测':'observations'}</strong>}
  <p>{zh?'本次计算未完成核验，不能由此判定能垒高低。':'This attempt was not verified. The barrier remains unresolved.'}</p>
 </div>
}

function ScanResult({item,lang}:{item:RecordItem,lang:Language}){
 const [index,select]=useState(0),zh=lang==='zh',r=item.result,p=r.profile
 const samples=p.sampled_from==='reactants'?r.samples:[...r.samples].reverse()
 return <section className="rd-result"><strong>{zh?'松弛距离扫描':'Relaxed distance scan'}</strong>
  <p>{p.reaction.replace('>>',' → ')}</p>
  <p>{zh?'按反应方向列出。电子能以表中首点为参照。':'Shown in reaction order relative to the first sample.'}</p>
  <p>{p.interior_above_both_ends?(zh?'有内点高于两端。':'An interior point exceeds both ends.'):(zh?'采样点中未见高于两端的峰。':'No interior sample exceeds both ends.')}
   {zh?' 仅限这一朝向、间距和范围，点间仍可能有峰。':' One orientation and a finite grid. Peaks between samples remain possible.'}</p>
  <Coordinates lang={lang} reference={samples[0].xyz_angstrom} elements={r.start_angstrom.map((p:any)=>p[0])} xyz={samples[index].xyz_angstrom}/>
  <div className="rd-tabs">{p.distances_angstrom.map((d:number,i:number)=><button key={i} aria-pressed={index===i} onClick={()=>select(i)}>{d.toFixed(2)} Å</button>)}</div>
  <p>ΔE {p.relative_electronic_kJ_mol[index].toFixed(3)} kJ/mol · {samples[index].energy_Eh.toFixed(8)} Eh</p>
  <p className="rd-muted">{r.method}</p>
  <button className="rd-link" onClick={()=>{const a=document.createElement('a');a.href=URL.createObjectURL(new Blob([JSON.stringify(item,null,2)],{type:'application/json'}));a.download='PAGenT-'+item.id+'.json';a.click();setTimeout(()=>URL.revokeObjectURL(a.href),2000)}}><Download size={15}/>{zh?'下载计算记录':'Download calculation'}</button>
 </section>
}

export function StudyCalculations({ids,waiting,lang,api}:Props&{ids:string[],waiting:string[]}){
 const zh=lang==='zh',[records,set]=useState<RecordItem[]>([]),[open,toggle]=useState(false),[error,failed]=useState(false)
 const keys=ids.join(',')
 useEffect(()=>{
  let done=false,timer:number
  async function refresh(){
   try{
    const jobs=await Promise.all(keys.split(',').map(key=>api<RecordItem>('/calculations/'+key)))
    if(done)return
    set(jobs);failed(false)
    if(jobs.some(r=>r.state==='queued'||r.state==='running'))timer=window.setTimeout(refresh,4000)
   }catch{if(!done)failed(true)}
  }
  if(keys)refresh()
  return ()=>{done=true;clearTimeout(timer)}
 },[keys])
 const title=zh?'本次计算':'Calculations'
 const running=records.find(r=>r.state==='running')
 const state=running?.progress?.stage
 return <><button className="rd-study-calcs" onClick={()=>toggle(true)}><Cpu size={15}/>
  {waiting?.length?(zh?'等待计算':'Waiting for DFT'):title} {state?(zh?stages[state]||state:state):ids.length}</button>
  {open&&<Modal title={title} close={()=>toggle(false)} wide>
   {error&&<p>{zh?'当前工作区无法读取此任务的计算记录。':'This workspace cannot read the calculation record.'}</p>}
   {records.map(r=><div className="rd-detail" key={r.id}><h3>{r.request?.template} · {labels[r.state]?.[zh?0:1]}</h3>
    <p>{r.request?.question}</p><CalculationProgress item={r} zh={zh}/>
    {r.state==='computed'&&<LocalResult item={r} lang={lang}/>}
    {r.state==='failed'&&<><p>{r.result?.error}</p><FailureDetails item={r} zh={zh}/></>}
    <small>ID {r.id}</small></div>)}
  </Modal>}
 </>
}
