import React,{useEffect,useState} from 'react'
import {Box, Hexagon, RotateCcw, X} from 'lucide-react'
import {speciesURL} from './ChatChemistry'
import type {Language} from './i18n'
import './structure-viewer.css'

const Molecule3D=React.lazy(()=>import('./Molecule3D'))
type Conformer={elements:string[],numbers:number[],xyz:number[][],bonds:number[][]}

export default function StructureViewer({smiles,src,lang,onClose}:{smiles:string;src?:string;lang:Language;onClose:()=>void}){
 const zh=lang==='zh'
 const [show3D,set3D]=useState(false)
 const [structure,load]=useState<Conformer|null>(null)
 const [failed,fail]=useState(false)
 const [atoms,mark]=useState<number[]>([])
 const [pose,reset]=useState(0)
 useEffect(()=>{
  if(!show3D||structure||failed)return
  const request=new AbortController()
  fetch('/api/structures/conformer?smiles='+encodeURIComponent(smiles),{signal:request.signal}).then(res=>{
   if(!res.ok)throw Error()
   return res.json()
  }).then(value=>load(value)).catch(()=>{if(!request.signal.aborted)fail(true)})
  return ()=>request.abort()
 },[show3D,structure,failed,smiles])
 useEffect(()=>{
  const handle=(e:KeyboardEvent)=>{if(e.key==='Escape'){e.stopPropagation();onClose()}}
  document.addEventListener('keydown',handle)
  return ()=>document.removeEventListener('keydown',handle)
 },[onClose])
 const title=zh?'查看结构':'View structure'
 const pending=<p role="status">{zh?'正在生成空间构象…':'Building a conformer…'}</p>
 const name=(i:number)=>structure!.elements[i]+(structure!.numbers[i]?' #'+structure!.numbers[i]:'')
 const distance=structure&&atoms.length===2?Math.hypot(...structure.xyz[atoms[0]].map((v,i)=>v-structure.xyz[atoms[1]][i])).toFixed(2)+' Å':''
 return <div className="modal-backdrop structure-viewer-backdrop" onClick={e=>{if(e.target===e.currentTarget)onClose()}}>
  <section className="structure-viewer" role="dialog" aria-modal="true" aria-label={title}>
   <header><h2>{title}</h2><nav aria-label={zh?'结构视图':'Representation'}>
    <button type="button" aria-pressed={!show3D} onClick={()=>set3D(false)}><Hexagon size={15}/>2D</button>
    <button type="button" aria-pressed={show3D} onClick={()=>set3D(true)}><Box size={15}/>3D</button>
   </nav>
   <button type="button" autoFocus onClick={onClose} aria-label={zh?'关闭查看器':'Close the viewer'}><X size={17}/></button></header>
   <div className="viewer-canvas">
    {!show3D?<img src={src??speciesURL(smiles)} alt={smiles}/>:failed?
     <p role="alert">{zh?'当前结构或设备无法生成三维视图。可切回 2D 查看。':'3D unavailable for this structure or device. Switch back to 2D.'}</p>
     :structure?<React.Suspense fallback={pending}>
      <Molecule3D {...structure} reference={structure.xyz} reset={pose} marked={atoms} fallback={()=>fail(true)}
       pick={i=>mark(a=>a.includes(i)?a.filter(n=>n!==i):[...a.slice(-1),i])} description={zh?'可旋转的三维构象':'Interactive conformer'}/>
      <button className="viewer-reset" title={zh?'复位':'Reset'} onClick={()=>{mark([]);reset(n=>n+1)}}><RotateCcw size={15}/></button>
      <span className="viewer-measure">{atoms.length?atoms.map(name).join(' – ')+'  '+distance:
       (zh?'拖动旋转 · 滚轮缩放 · 选两原子测距':'Drag to rotate · Scroll to zoom · Select two atoms to measure')}</span>
     </React.Suspense>:pending}
   </div>
   <footer>{show3D&&<p>{zh?'RDKit 示意构象，仅供查看空间关系。':'RDKit display conformer for spatial orientation.'}
    {smiles.includes('*')&&(zh?' 灰色端点表示续链位置。':' Grey tips mark continuation sites.')}</p>}<code>{smiles}</code></footer>
  </section>
 </div>
}
