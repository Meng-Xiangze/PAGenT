import React,{useEffect,useRef,useState} from 'react'
import {Maximize,Minimize,Activity,ArrowLeft,ChevronRight,Clock,Cpu,Download,FlaskConical,Play,Plus,RotateCcw} from 'lucide-react'
import {Modal,type Service} from './ResearchDesk'
import type {Language} from './i18n'

export type RecordItem={id:string,template:string,question:string,action:string,state:string,updated:number,calculation?:any,related?:number,requests?:{template:string,question:string}[],request?:any,result?:any}
type Queue={worker_error?:string,records:RecordItem[],available:boolean,working:boolean,auto:boolean,cores:number,memory_mb:number}
type Props={lang:Language,api:Service}
type Point={xyz_angstrom:number[][],frequencies_cm1:number[],energy_Eh:number}
const labels:Record<string,string[]>={queued:['等待计算','Queued'],running:['计算中','Running'],computed:['已算完','Computed'],failed:['计算失败','Failed']}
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

export type EnergyRow={point:string,single_point_Eh?:number|null,zpe_Eh?:number|null,zpe_scale?:number|null,corrected_Eh?:number|null}
export function EnergyTable({rows,zh,local=false}:{rows?:EnergyRow[],zh:boolean,local?:boolean}){
 const names:Record<string,string>={minimum:'极小点',saddle:'鞍点',reactants:'反应物',products:'产物'}
 const fmt=(n?:number|null)=>n==null?'—':String(+n.toFixed(10))
 if(!rows?.length)return <p className="rd-muted">{zh?'单点能 · 暂无驻点数据':'Single-point energies unavailable'}</p>
 return <div className="rd-energies"><table>
  <thead><tr>{(zh?['驻点','单点能 / Eh','零点能 / Eh','零点校正因子','校正后总能 / Eh']:['Point','Single point / Eh','ZPE / Eh','ZPE factor','Corrected / Eh']).map(s=><th key={s}>{s}</th>)}</tr></thead>
  <tbody>{rows.map((r,i)=><tr key={i}><th scope="row">{zh&&local?names[r.point]||r.point.replace(/^isolated /,'分离分子 '):r.point}</th>
   <td>{fmt(r.single_point_Eh)}</td><td>{fmt(r.zpe_Eh)}</td><td>{fmt(r.zpe_scale)}</td><td>{fmt(r.corrected_Eh)}</td></tr>)}</tbody>
 </table></div>
}

export function LocalResult({item,lang}:{item:RecordItem,lang:Language}){
 const [view,set]=useState(1),zh=lang==='zh'
 const r=item.result
 const ends=r.entry?['reactants','products'].map(side=>r.endpoints.find((e:any)=>e.side===side)):r.displaced_minima||[]
 const points:Point[]=[{xyz_angstrom:r.start_angstrom.map((p:any)=>p[1])},r.stationary,...ends]
 const labels=zh?['初始结构',r.kind==='minimum'?'极小点':'鞍点',...(r.entry?['反应物','产物']:['端点 A','端点 B'])]
                 :['Start',r.kind==='minimum'?'Minimum':'Saddle',...(r.entry?['Reactants','Products']:['End A','End B'])]
 const separated=r.entry?.separated_kJ_mol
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
   <dl><div><dt>{zh?'正向电子能垒':'Forward ΔE‡'}</dt><dd>{r.entry.forward_kJ_mol.toFixed(2)} kJ/mol</dd></div>
       <div><dt>{zh?'逆向电子能垒':'Reverse ΔE‡'}</dt><dd>{r.entry.reverse_kJ_mol.toFixed(2)} kJ/mol</dd></div>
       <div><dt>{zh?'产物 − 反应物':'Products − reactants'}</dt><dd>{r.entry.products_minus_reactants_kJ_mol.toFixed(2)} kJ/mol</dd></div></dl>
   <p className="rd-muted">{zh?'参照各端极小点，多分子一侧以复合物为准。':r.entry.reference}</p>
   {r.entry.with_unscaled_zpe_kJ_mol&&<p>{zh?'计入零点能后，正向 / 逆向为 ':'With ZPE, forward / reverse '}{r.entry.with_unscaled_zpe_kJ_mol.forward} / {r.entry.with_unscaled_zpe_kJ_mol.reverse} kJ/mol</p>}
   {separated&&<p>{zh?'以分离'+(separated.side==='reactants'?'反应物':'产物')+'为参照，正向 / 逆向电子能垒为 ':('With separated '+separated.side+', forward / reverse ΔE‡ ')}
    {separated.forward.toFixed(2)} / {separated.reverse.toFixed(2)} kJ/mol{zh?'，反应能为 ':', reaction energy '}{separated.products_minus_reactants.toFixed(2)} kJ/mol</p>}
   {relaxed.length>0&&<p className="rd-muted">{relaxed.join(' / ')}{zh?'端初次优化后仍有一个虚频。沿振型双向再优化，两个极小点键图均保持不变，采用电子能较低者。':' had one imaginary mode. Both displacements relaxed to minima with the same mapped bonds. The lower electronic energy was used.'}</p>}</>}
  <div className="rd-tabs">{points.map((_,i)=><button key={i} aria-pressed={view===i} onClick={()=>set(i)}>{labels[i]}</button>)}</div>
  <Coordinates reference={points[0].xyz_angstrom} lang={lang} elements={r.start_angstrom.map((p:any)=>p[0])} xyz={p.xyz_angstrom}/>
  {freqs.length>0&&<dl><div><dt>{zh?'虚频个数':'Imaginary modes'}</dt><dd>{freqs.filter(f=>f<0).length}</dd></div><div><dt>{zh?'最低频率':'Lowest mode'}</dt><dd>{Math.min(...freqs).toFixed(1)} cm⁻¹</dd></div>
   <div><dt>{zh?'电子能':'Electronic energy'}</dt><dd>{p.energy_Eh.toFixed(8)} Eh</dd></div></dl>}
  <p className="rd-muted">{r.method}</p>
  <EnergyTable rows={r.energies} zh={zh} local/>
  <details className="rd-basis"><summary>{zh?'条件与依据':'Conditions and evidence'}</summary>
   <p>{zh?'气相单重态，未施加温度、压力。单点能与优化采用同一方法。只计实频，零点能未缩放，未加热校正。':r.conditions}</p>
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
  if(kind==='reaction'){
   data.mapped_smiles=v('mapped_smiles')
   data.rule_id=v('rule_id')
   try{data.atom_roles=JSON.parse(v('atom_roles'))}catch{report(zh?'请用 JSON 对象填写原子角色。':'Enter atom roles as a JSON object.');return}
  }
  if(kind==='minimum')data.smiles=v('smiles')
  if(kind==='saddle'){
   data.charge=Number(v('charge'))
   data.geometry=v('xyz').split(/\r?\n/).map(l=>{const [element,...xyz]=l.trim().split(/\s+/);return {element,xyz:xyz.map(Number)}})
   if(data.geometry.some((a:any)=>a.xyz.length!==3||!a.xyz.every(Number.isFinite))){report(zh?'每行应有一个元素和三个坐标。':'Expected one element and three coordinates per line.');return}
  }
  if(kind==='paper'){
   data.theory=Object.fromEntries(['doi','location','method','system_conditions','finding_and_reference'].map(k=>[k,v(k)]))
   if(v('energies')){
    try{
     data.theory.energies=v('energies').split(/\r?\n/).map(line=>{
      const [point,...values]=line.split('|').map(x=>x.trim())
      if(!point||values.length!==4)throw Error()
      const row:Record<string,number|string>={point}
      values.forEach((x,i)=>{
       if(x){if(!Number.isFinite(Number(x)))throw Error()
        row[['single_point_Eh','zpe_Eh','zpe_scale','corrected_Eh'][i]]=Number(x)}
      })
      return row
     })
    }catch{report(zh?'每行需五列，以 | 分隔。数值未知留空。':'Use five columns separated by |. Leave unknowns blank.');return}
   }
  }
  if(kind==='paper'&&!/^10\.\d{4,9}\/\S+$/.test(data.theory.doi)){report(zh?'请填写完整的 DOI 编号。':'Enter a complete DOI.');return}
  wait(true);report('')
  try{saved((await api('/evidence','POST',data)).id)}catch(e:any){
   // Expose only known validation messages. Keep server and provider details private.
   const reasons:Record<string,string>={
    'Expected one connected molecule':'请输入一个连通的小分子的 SMILES。',
    'Unsupported element, isotope or open shell':'模型含不支持的元素、同位素或开壳层。请检查元素及电子态。',
    'Model must contain 3–18 atoms including H, total charge -1, 0 or 1':'含氢共需 3–18 个原子，总电荷只能是 −1、0 或 +1。',
    'A saddle needs 3–18 explicit atoms and total charge -1, 0 or 1':'请给出包括氢在内的 3–18 个原子和总电荷。',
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
  {compute&&<p className="rd-muted">{zh?'使用本机 CPU，限气相闭壳层小模型，含氢共 3–18 个原子。开启自动计算后，排队的任务将依次运行。':'Local CPU, closed-shell gas models with 3–18 atoms including H. Jobs run in order when automatic processing is on.'}</p>}
  {kind==='reaction'&&<><p className="rd-muted">{zh?'沿用基元核验的编号和角色。各原子须中性，至少一端连通。':'Use the atom numbers and roles from the primitive check. Neutral atoms and one connected side required.'}</p>
   {field('mapped_smiles',zh?'反应物的带编号 SMILES':'Mapped reactant SMILES',240)}
   {field('rule_id',zh?'基元 ID':'Primitive ID',100)}
   {field('atom_roles',zh?'原子角色 JSON':'Atom roles JSON',400)}</>}
  {kind==='minimum'&&field('smiles',zh?'小模型 SMILES':'Model SMILES',160)}
  {kind==='saddle'&&<><label>{zh?'近鞍点坐标，含氢，每行元素 x y z（Å）':'Near-saddle guess including H, element x y z in Å'}<textarea rows={5} required name="xyz" maxLength={1800}/></label><label>{zh?'总电荷':'Total charge'}<select name="charge"><option>0</option><option>-1</option><option>1</option></select></label></>}
  {kind==='paper'&&<>{field('doi','DOI',160,'10.…')}{field('location',zh?'图表或页码':'Figure, table or page',120)}{field('method',zh?'计算方法':'Method',240)}<label>{zh?'条件与依据 · 体系、温压、介质、验证过程':'System, T, p, medium and evidence'}<textarea name="system_conditions" required rows={3} maxLength={800}/></label>
  <label>{zh?'驻点能量 · 可选，每行一组，未知留空':'Energies · optional, one point per line, blank if unknown'}<small>{zh?'驻点 | 单点能 (Eh) | 零点能 (Eh) | 零点校正因子 | 校正后总能 (Eh)':'Point | E (Eh) | ZPE (Eh) | scale | corrected (Eh)'}</small><textarea name="energies" rows={3} maxLength={4000}/></label>{field('finding_and_reference',zh?'计算发现、物理量与参照':'Finding, quantity and reference',600)}</>}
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
 <p className="rd-caption">{!q.available?(zh?'请按 dft/requirements.txt 安装计算依赖，或用 PAGENT_DFT_PYTHON 指定解释器后重启。仍可排队和查看已有结果。':'Install dft/requirements.txt or set PAGENT_DFT_PYTHON before restart. Queuing and past results remain available.'):q.auto?(zh?'工作台运行期间自动处理排队任务。关闭后，当前计算会继续至结束。':'Processes queued jobs while the server is running. Switching off lets the current job finish.'):(zh?'按需使用空闲核心，单任务内存上限 4 GiB，最长 30 分钟。':'Uses available CPU cores, up to 4 GiB and 30 minutes per job.')}</p></>}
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
 {detail?.id===current.id&&detail.state==='computed'&&<LocalResult item={detail} lang={lang}/>}
 {current.state==='failed'&&<><p className="rd-alert">{detail?.result?.error}</p><button className="rd-link" disabled={busy} onClick={()=>run('retry')}><RotateCcw size={15}/>{zh?'重新排队':'Retry'}</button></>}
 <p className="rd-muted">ID　{current.id}</p></article></div>}
 {modal&&<RequestDialog lang={lang} api={api} compute close={()=>add(false)} saved={id=>{select(id);tick(t=>t+1);expand(true);add(false)}}/>}
 </main>
}
