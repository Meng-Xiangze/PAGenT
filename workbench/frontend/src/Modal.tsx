import React,{useEffect,useRef} from 'react'
import {X} from 'lucide-react'

export function Modal({title,close,children,wide=false}:{title:string,close:()=>void,children:React.ReactNode,wide?:boolean}){
 const ref=useRef<HTMLDialogElement>(null)
 useEffect(()=>{const d=ref.current!;d.showModal();return()=>d.close()},[])
 return <dialog className={wide?"rd-modal rd-wide":"rd-modal"} aria-label={title} ref={ref} onCancel={e=>{e.preventDefault();close()}}
  onClick={e=>{if(e.target===e.currentTarget)close()}}><div>
  <header><h2>{title}</h2><button aria-label={document.documentElement.lang==='zh'?'关闭':'Close'} onClick={close}><X size={19}/></button></header>
  {children}</div></dialog>
}
