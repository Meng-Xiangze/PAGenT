/** Export the open conversation and the mechanism panel as one standalone HTML file.
 *  The page is a copy of what the workbench shows, with the same stylesheets, fonts and drawings inlined. */

async function dataURL(url:string,cache:Map<string,Promise<string>>){
 let pending=cache.get(url);
 if(!pending){
  pending=fetch(url).then(async r=>{
   if(!r.ok)throw Error(url);
   const blob=await r.blob();
   return await new Promise<string>((resolve,reject)=>{const reader=new FileReader();reader.onload=()=>resolve(String(reader.result));reader.onerror=()=>reject(reader.error);reader.readAsDataURL(blob)});
  });
  cache.set(url,pending);
 }
 try{return await pending}catch{return url}
}

async function inlineCSS(css:string,base:string,cache:Map<string,Promise<string>>){
 const jobs:Promise<string>[]=[];
 const parts:string[]=[];
 let last=0;
 for(const m of css.matchAll(/url\(\s*(['"]?)([^'")]+)\1\s*\)/g)){
  const ref=m[2].trim();
  parts.push(css.slice(last,m.index));
  last=m.index!+m[0].length;
  if(/^(data:|#)/i.test(ref)){parts.push(m[0]);continue}
  const absolute=new URL(ref,base).href;
  const slot=parts.length;parts.push('');
  jobs.push(dataURL(absolute,cache).then(d=>{parts[slot]='url("'+d+'")';return d}));
 }
 parts.push(css.slice(last));
 await Promise.all(jobs);
 return parts.join('');
}

async function pageCSS(cache:Map<string,Promise<string>>){
 const chunks:string[]=[];
 for(const sheet of Array.from(document.styleSheets)){
  let rules:CSSRuleList;
  try{rules=sheet.cssRules}catch{continue}
  const base=sheet.href||location.href;
  const text=Array.from(rules).map(rule=>rule.cssText).join('\n');
  chunks.push(await inlineCSS(text,base,cache));
 }
 return chunks.join('\n');
}

function copyLiveState(source:Element,clone:Element){
 const from=[source,...Array.from(source.querySelectorAll('*'))];
 const to=[clone,...Array.from(clone.querySelectorAll('*'))];
 from.forEach((node,i)=>{
  const copy=to[i];
  if(!copy)return;
  if(node instanceof HTMLDetailsElement)(copy as HTMLDetailsElement).open=node.open;
  else if(node instanceof HTMLTextAreaElement)copy.textContent=node.value;
  else if(node instanceof HTMLInputElement){copy.setAttribute('value',node.value);if(node.checked)copy.setAttribute('checked','');else copy.removeAttribute('checked')}
 });
}

async function inlineImages(root:Element,cache:Map<string,Promise<string>>){
 const images=Array.from(root.querySelectorAll('img'));
 await Promise.all(images.map(async img=>{
  const src=img.getAttribute('src')||'';
  img.removeAttribute('loading');
  if(!src||src.startsWith('data:'))return;
  img.setAttribute('src',await dataURL(new URL(src,location.href).href,cache));
  img.removeAttribute('srcset');
 }));
}

function cleanName(title:string){
 return (title||'PAGenT').replace(/[\\/:*?"<>|\u0000-\u001f]+/g,' ').replace(/\s+/g,' ').trim().slice(0,80)||'PAGenT';
}

export async function exportConversationHTML(title:string){
 const page=document.querySelector('.task-page');
 const main=page?.querySelector('.research-main');
 if(!page||!main)throw Error(document.documentElement.lang==='en'?'Nothing to export.':'没有可导出的内容。');
 const cache=new Map<string,Promise<string>>();
 const css=await pageCSS(cache);

 const app=document.createElement('div');app.className='app export-app';
 const workspace=document.createElement('div');workspace.className='workspace';
 const taskPage=document.createElement('main');taskPage.className=page.className;
 const header=page.querySelector('.task-sticky-header');
 if(header){const copy=header.cloneNode(true) as Element;copyLiveState(header,copy);copy.querySelector('.task-actions .export-html')?.remove();taskPage.append(copy)}
 const error=page.querySelector(':scope > .error-card');
 if(error)taskPage.append(error.cloneNode(true));
 const mainCopy=main.cloneNode(true) as Element;copyLiveState(main,mainCopy);taskPage.append(mainCopy);
 workspace.append(taskPage);app.append(workspace);

 const panel=document.getElementById('mechanism-panel');
 if(panel){
  const copy=panel.cloneNode(true) as HTMLElement;copyLiveState(panel,copy);
  copy.removeAttribute('hidden');
  app.append(copy);
 }
 app.querySelectorAll('script').forEach(node=>node.remove());
 await inlineImages(app,cache);

// Drag the mechanism panel's left edge to resize it, as in the workbench; double-click restores the default width.
 const resizeScript=`(function(){
  var panel=document.getElementById('mechanism-panel'),handle=panel&&panel.querySelector('.pane-resize-handle');
  if(!handle)return;
  var root=document.documentElement,DEFAULT=440,MIN=260,RATIO=0.6,CENTER_MIN=360,OVERLAY_MAX=900;
  function clamp(n,min,max){if(!isFinite(n))return Math.round(min);if(max<min)return Math.round(Math.max(0,max));return Math.round(Math.min(max,Math.max(min,n)))}
  function range(){var w=window.innerWidth,overlay=w<=OVERLAY_MAX,max=Math.min(Math.round(w*RATIO),Math.max(0,overlay?w:w-CENTER_MIN));return {min:Math.min(MIN,max),max:max}}
  function current(){var v=parseFloat(getComputedStyle(root).getPropertyValue('--mechanism-panel-width'));return isFinite(v)&&v>0?v:DEFAULT}
  var preferred=current();
  function set(value,keep){var r=range();if(keep)preferred=value;var v=clamp(value,r.min,r.max);root.style.setProperty('--mechanism-panel-width',v+'px');handle.setAttribute('aria-valuemin',r.min);handle.setAttribute('aria-valuemax',r.max);handle.setAttribute('aria-valuenow',v)}
  var dragging=false,grab=0;
  handle.addEventListener('pointerdown',function(e){if(e.button!==0)return;dragging=true;grab=e.clientX-(window.innerWidth-panel.getBoundingClientRect().width);try{handle.setPointerCapture(e.pointerId)}catch(x){}document.body.classList.add('is-resizing-panes');e.preventDefault()});
  handle.addEventListener('pointermove',function(e){if(dragging)set(window.innerWidth-(e.clientX-grab),true)});
  function stop(e){if(!dragging)return;dragging=false;document.body.classList.remove('is-resizing-panes');try{if(handle.hasPointerCapture(e.pointerId))handle.releasePointerCapture(e.pointerId)}catch(x){}}
  handle.addEventListener('pointerup',stop);handle.addEventListener('pointercancel',stop);
  handle.addEventListener('dblclick',function(){set(DEFAULT,true)});
  handle.addEventListener('keydown',function(e){var step=e.shiftKey?40:16,r=range(),w=current();if(e.key==='ArrowLeft'){e.preventDefault();set(w+step,true)}else if(e.key==='ArrowRight'){e.preventDefault();set(w-step,true)}else if(e.key==='Home'){e.preventDefault();set(r.max,true)}else if(e.key==='End'){e.preventDefault();set(r.min,true)}});
  window.addEventListener('resize',function(){set(preferred,false)});
  set(preferred,false);
 })();`;
 const lang=document.documentElement.lang||'zh';
 const rootStyle=document.documentElement.getAttribute('style');
 // Same columns as the workbench with the mechanism panel open, without the chat list on the left.
 const layout=[
  'body.export-body{--sidebar-width:0px}',
  'body.export-body .workspace{margin-left:0;width:calc(100% - var(--mechanism-panel-width))}',
  'body.export-body .task-sticky-header{position:static}',
  'body.export-body .task-page{padding-bottom:40px}',
  '@media (max-width:900px){body.export-body .workspace{width:100%}body.export-body .mechanism-panel{position:static;width:auto;border-left:0;border-top:1px solid #e6e6e6;box-shadow:none}}',
 ].join('\n');
 const html='<!doctype html>\n<html lang="'+lang+'"'+(rootStyle?' style="'+rootStyle.replace(/"/g,'&quot;')+'"':'')+'><head><meta charset="UTF-8"/><meta name="viewport" content="width=device-width,initial-scale=1.0"/><title>'+
  cleanName(title).replace(/&/g,'&amp;').replace(/</g,'&lt;')+'</title>\n<style>\n'+css.replace(/<\/style/gi,'<\\/style')+'\n'+layout+'\n</style></head><body class="export-body mechanism-panel-open">'+
  app.outerHTML+'<script>'+resizeScript+'</script></body></html>\n';
 const blob=new Blob([html],{type:'text/html;charset=utf-8'});
 const a=document.createElement('a');
 a.download='PAGenT-'+cleanName(title)+'.html';
 a.href=URL.createObjectURL(blob);
 document.body.append(a);a.click();a.remove();
 setTimeout(()=>URL.revokeObjectURL(a.href),5000);
}
