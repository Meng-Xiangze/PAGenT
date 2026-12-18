import React,{useEffect,useRef} from 'react'
import * as THREE from 'three'
import {OrbitControls} from 'three/addons/controls/OrbitControls.js'

type Props={
 elements:string[], bonds?:number[][], xyz:number[][], marked:number[], reference:number[][], reset:number,
 pick:(i:number)=>void, fallback:()=>void, description:string
}
const colors:Record<string,number>={'*':0xaaaeb5,C:0x404247,H:0xf9f9f9,N:0x345cd5,O:0xe33d35,F:0x80d861,Cl:0x58bd42,S:0xf5c534,P:0xf19435,Si:0xd2b19b}
const radii:Record<string,number>={H:.31,C:.76,N:.71,O:.66,Si:1.11,P:1.07,F:.57,Cl:1.02,S:1.05}
const axis=new THREE.Vector3(0,1,0)
function centered(xyz:number[][]){
 const pts=xyz.map(v=>new THREE.Vector3(...v))
 const middle=new THREE.Box3().setFromPoints(pts).getCenter(new THREE.Vector3())
 return pts.map(p=>p.sub(middle))
}

function studio(canvas:HTMLCanvasElement,reference:number[][],onPick:(i:number)=>void){
 const renderer=new THREE.WebGLRenderer({canvas,alpha:true,antialias:true,powerPreference:'low-power'})
 renderer.setPixelRatio(Math.min(devicePixelRatio||1,2))
 const scene=new THREE.Scene()
 const camera=new THREE.PerspectiveCamera(32,1,.05,160)
 scene.add(camera)
 const controls=new OrbitControls(camera,canvas)
 controls.enablePan=false
 controls.zoomSpeed=.8
 const points=centered(reference)
 // Prefer a view with distinct projected atoms. The camera persists across geometry changes.
 const directions=[[0,0,1],[0,1,.04],[1,0,0],[1,1,.4],[-1,1,.5],[.45,-.6,1],[-.6,-.45,1]].map(v=>new THREE.Vector3(...v).normalize())
 function overlap(dir:THREE.Vector3){
  return points.reduce((sum,p,i)=>sum+points.slice(0,i).reduce((s,q)=>{
   const d=p.clone().sub(q)
   return s+1/(.02+d.lengthSq()-d.dot(dir)**2)
  },0),0)
 }
 const direction=directions.sort((a,b)=>overlap(a)-overlap(b))[0]
 const radius=Math.max(1,...points.map(p=>p.length()))+.48
 const key=new THREE.DirectionalLight(0xfffaf5,2.35)
 key.position.set(-4,7,5)
 const rim=new THREE.DirectionalLight(0xe2ebff,2.05)
 rim.position.set(5,3,-6)
 camera.add(key,rim)
 scene.add(new THREE.HemisphereLight(0xffffff,0x747884,1.42))
 const sphere=new THREE.SphereGeometry(1,48,32)
 const cylinder=new THREE.CylinderGeometry(1,1,1,24)
 const stock=new Map<number,THREE.Material>()
 function material(color:number){
  if(!stock.has(color))stock.set(color,new THREE.MeshStandardMaterial({color,roughness:.28,metalness:.11}))
  return stock.get(color)!
 }
 const shell=new THREE.MeshBasicMaterial({color:0x191919,side:THREE.BackSide})
 const group=new THREE.Group()
 scene.add(group)
 let atoms:THREE.Mesh[]=[],symbols:string[]=[]
 const render=()=>renderer.render(scene,camera)
 function pose(){
  const fit=radius/Math.sin(THREE.MathUtils.degToRad(16))*1.03/Math.min(1,camera.aspect)
  controls.minDistance=radius*1.08
  controls.maxDistance=fit*3
  camera.position.copy(direction).multiplyScalar(fit)
  camera.up.set(0,1,0)
  controls.target.set(0,0,0)
  controls.update()
  render()
 }
 function resize(){
  const w=canvas.clientWidth,h=canvas.clientHeight
  if(!w||!h)return
  const first=!canvas.dataset.ready
  camera.aspect=w/h
  camera.updateProjectionMatrix()
  renderer.setSize(w,h,false)
  if(first){canvas.dataset.ready='true';pose()}
  else render()
 }
 const observer=new ResizeObserver(resize)
 observer.observe(canvas)
 resize()
 controls.addEventListener('change',render)
 const ray=new THREE.Raycaster()
 function hit(e:PointerEvent){
  const r=canvas.getBoundingClientRect()
  ray.setFromCamera(new THREE.Vector2(2*(e.clientX-r.left)/r.width-1,1-2*(e.clientY-r.top)/r.height),camera)
  const obj=ray.intersectObjects(atoms,false)[0]?.object
  return obj?.userData.index as number|undefined
 }
 let down:PointerEvent|undefined
 function start(e:PointerEvent){down=e.isPrimary?e:undefined}
 function end(e:PointerEvent){
  if(down&&Math.hypot(down.clientX-e.clientX,down.clientY-e.clientY)<5){
   const i=hit(e)
   if(i!=null)onPick(i)
  }
  down=undefined
 }
 function hover(e:PointerEvent){
  if(e.buttons)return
  const i=hit(e)
  canvas.style.cursor=i==null?'grab':'pointer'
  canvas.title=i==null?'':symbols[i]+(i+1)
 }
 canvas.addEventListener('pointerdown',start)
 canvas.addEventListener('pointerup',end)
 canvas.addEventListener('pointermove',hover)
 function rod(p:THREE.Vector3,q:THREE.Vector3,size:number,color:number){
  const stick=new THREE.Mesh(cylinder,material(color))
  stick.position.lerpVectors(p,q,.5)
  stick.scale.set(size,p.distanceTo(q),size)
  stick.quaternion.setFromUnitVectors(axis,q.clone().sub(p).normalize())
  group.add(stick)
 }
 function update(elements:string[],xyz:number[][],selected:number[],bonds?:number[][]){
  group.clear()
  symbols=elements
  const vectors=centered(xyz)
  const edges=new Map(bonds?.map(([a,b,k])=>[Math.max(a,b)*vectors.length+Math.min(a,b),k] as const))
  atoms=vectors.map((p,i)=>{
   const el=elements[i],r=el==='H'?.24:.38
   const atom=new THREE.Mesh(sphere,material(colors[el]??0x908c95))
   atom.scale.setScalar(r)
   atom.position.copy(p)
   atom.userData.index=i
   group.add(atom)
   if(selected.includes(i)){
    const ring=new THREE.Mesh(sphere,shell)
    ring.position.copy(p);ring.scale.setScalar(r+.055);group.add(ring)
   }
   for(let j=0;j<i;j++){
    const q=vectors[j],other=elements[j]
    const order=edges.get(i*vectors.length+j)
    if(bonds?!order:p.distanceTo(q)>1.22*((radii[el]??.75)+(radii[other]??.75)))continue
    const count=order===2||order===3?order:1
    const axis=p.clone().sub(q).normalize()
    const offset=axis.clone().cross(Math.abs(axis.y)<.9?new THREE.Vector3(0,1,0):new THREE.Vector3(1,0,0)).normalize()
    for(let k=0;k<count;k++){
     const a=p.clone().addScaledVector(offset,(k-(count-1)/2)*.15)
     const b=q.clone().addScaledVector(offset,(k-(count-1)/2)*.15)
     const mid=a.clone().lerp(b,.5),radius=count===1?.098:.054
     rod(a,mid,radius,colors[el]??0x908c95);rod(mid,b,radius,colors[other]??0x908c95)
    }
   }
   return atom
  })
  if(selected.length===2){
   const [p,q]=selected.map(i=>vectors[i])
   const n=Math.max(4,Math.ceil(p.distanceTo(q)*5))
   for(let i=1;i<n;i++)rod(p.clone().lerp(q,i/n),p.clone().lerp(q,(i+.53)/n),.024,0x181818)
  }
  render()
 }
 function dispose(){
  observer.disconnect()
  canvas.removeEventListener('pointerdown',start)
  canvas.removeEventListener('pointerup',end)
  canvas.removeEventListener('pointermove',hover)
  controls.removeEventListener('change',render)
  controls.dispose()
  sphere.dispose();cylinder.dispose();shell.dispose()
  stock.forEach(m=>m.dispose())
  renderer.dispose()
  delete canvas.dataset.ready
 }
 return {update,pose,dispose}
}

export default function Molecule3D(props:Props){
 const canvas=useRef<HTMLCanvasElement>(null)
 const viewer=useRef<ReturnType<typeof studio>|null>(null)
 const pick=useRef(props.pick)
 pick.current=props.pick
 useEffect(()=>{
  const node=canvas.current!
  const failed=()=>props.fallback()
  try{viewer.current=studio(node,props.reference,i=>pick.current(i))}catch{failed();return}
  node.addEventListener('webglcontextlost',failed)
  return()=>{node.removeEventListener('webglcontextlost',failed);viewer.current?.dispose();viewer.current=null}
 },[])
 useEffect(()=>{viewer.current?.update(props.elements,props.xyz,props.marked,props.bonds)},[props.elements,props.xyz,props.marked,props.bonds])
 useEffect(()=>{viewer.current?.pose()},[props.reset])
 return <canvas className="rd-gl" ref={canvas} aria-label={props.description}/>
}
