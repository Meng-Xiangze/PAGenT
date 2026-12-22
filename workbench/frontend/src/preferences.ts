// A workspace can reopen on a different localhost port. Keep drafts with its data.
// Only changed keys travel back, so writing a reply doesn't replace other drafts.
let values:Record<string,string>|undefined
let changes:Record<string,string|null>={}
let timer:number|undefined
let sending=false
export const languageKey='polymer-language'

export async function loadPreferences(){
 const response=await fetch('/api/preferences')
 if(response.status===404)return
 if(!response.ok)throw Error('Cannot load workspace')
 values=(await response.json()).values
 window.addEventListener('pagehide',()=>void save(true))
 window.addEventListener('storage',event=>{
  if(values&&event.key===languageKey&&event.newValue)values[languageKey]=event.newValue
 })
}

async function save(leaving=false){
 if((sending&&!leaving)||!Object.keys(changes).length)return
 sending=true
 const patch=changes
 changes={}
 try{
  const response=await fetch('/api/preferences',{method:'PUT',headers:{'Content-Type':'application/json'},
   body:JSON.stringify(patch),keepalive:leaving})
  if(!response.ok)throw Error()
  window.dispatchEvent(new CustomEvent('draft-save',{detail:true}))
 }catch{
  changes={...patch,...changes}
  window.dispatchEvent(new CustomEvent('draft-save',{detail:false}))
 }finally{
  sending=false
  if(Object.keys(changes).length&&!leaving)schedule(1200)
 }
}
function schedule(delay:number){
 window.clearTimeout(timer)
 timer=window.setTimeout(()=>void save(),delay)
}
function update(key:string,value:string|null){
 if(!values||key===languageKey){
  if(value===null)localStorage.removeItem(key)
  else localStorage.setItem(key,value)
 }
 if(!values||value===(values[key]??null))return
 if(value===null)delete values[key]
 else values[key]=value
 changes[key]=value
 schedule(value&&key!==languageKey?180:0)
}
export const preferences={
 getItem:(key:string)=>values?values[key]??null:localStorage.getItem(key),
 setItem:(key:string,value:string)=>update(key,value||null),
 removeItem:(key:string)=>update(key,null)
}
