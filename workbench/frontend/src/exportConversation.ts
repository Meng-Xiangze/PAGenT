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

function sleep(ms:number){return new Promise(resolve=>setTimeout(resolve,ms))}

/** SMILES shown by a structure thumbnail, from the viewer's own label or the image alt text. */
function structureSmiles(img:HTMLImageElement){
 const button=img.closest('button.mechanism-panel-structure');
 const label=button?button.getAttribute('aria-label')||'':img.getAttribute('alt')||'';
 const m=/[:：]\s*(\S.*)$/.exec(label);
 return m?m[1].trim():'';
}
function structureImages(root:Element){
 return Array.from(root.querySelectorAll('img')).filter(img=>img.closest('button.mechanism-panel-structure, .verify-species-structure, .chat-chemistry-species')&&structureSmiles(img));
}

/**
 * Draw each structure once with the same Ketcher viewer the workbench opens, parked off screen,
 * and keep its canvas SVG at three times the viewer's canvas size.
 */
async function renderViewerStructures(list:string[],lang:string){
 const images:Record<string,string>={};
 if(!list.length)return images;
 const [{createRoot},React,viewer]=await Promise.all([import('react-dom/client'),import('react'),import('./StructureViewer')]);
 const host=document.createElement('div');
 host.className='export-prerender-host';
 host.setAttribute('aria-hidden','true');
 host.style.cssText='position:fixed;left:-20000px;top:0;width:'+window.innerWidth+'px;height:'+window.innerHeight+'px;overflow:hidden;pointer-events:none';
 document.body.append(host);
 const park=document.createElement('style');
 park.textContent='.export-prerender-host .structure-viewer-backdrop{position:absolute!important;inset:0!important;background:transparent!important;backdrop-filter:none!important}';
 document.head.append(park);
 const root=createRoot(host);
 const noop=()=>{};
 try{
  for(let i=0;i<list.length;i++){
   const smiles=list[i];
   root.render(React.createElement(viewer.default,{key:i,smiles,lang:lang==='en'?'en':'zh',onClose:noop}));
   const started=Date.now();
   let svg:SVGSVGElement|null=null;
   while(Date.now()-started<20000){
    await sleep(120);
    if(host.querySelector('.viewer-error'))break;
    const sketch=host.querySelector('.native-sketch');
    const canvas=sketch&&!sketch.classList.contains('is-loading')?sketch.querySelector<SVGSVGElement>('svg[data-testid="canvas"]'):null;
    if(canvas&&canvas.querySelector('path, text')&&Date.now()-started>600){svg=canvas;break}
   }
   if(!svg)continue;
   await sleep(200);
   const copy=svg.cloneNode(true) as SVGSVGElement;
   const box=(svg.getAttribute('viewBox')||'').split(/[\s,]+/).map(Number);
   const w=box.length===4&&box[2]>0?box[2]:svg.getBoundingClientRect().width;
   const h=box.length===4&&box[3]>0?box[3]:svg.getBoundingClientRect().height;
   copy.setAttribute('xmlns','http://www.w3.org/2000/svg');
   copy.setAttribute('width',String(Math.round(w*3)));
   copy.setAttribute('height',String(Math.round(h*3)));
   copy.removeAttribute('style');
   images[smiles]='data:image/svg+xml;charset=utf-8,'+encodeURIComponent(new XMLSerializer().serializeToString(copy));
  }
 } finally {
  root.unmount();
  host.remove();
  park.remove();
 }
 return images;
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
 const targets=structureImages(app);
 for(const img of targets){img.setAttribute('data-export-smiles',structureSmiles(img));img.style.cursor='zoom-in'}
 const viewerImages=await renderViewerStructures([...new Set(targets.map(img=>img.getAttribute('data-export-smiles')||''))],document.documentElement.lang);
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

// Clicking a structure thumbnail opens the pre-rendered viewer image in a lightbox.
 const lightboxStyle=[
  '[data-export-smiles]{cursor:zoom-in}',
  '.export-lightbox{position:fixed;inset:0;z-index:90;display:flex;align-items:center;justify-content:center;padding:24px;background:#293b2f33;backdrop-filter:blur(3px)}',
  '.export-lightbox .structure-viewer{height:auto;max-height:92vh}',
  '.export-lightbox-body{flex:1;min-height:0;overflow:auto;display:flex;align-items:center;justify-content:center;background:#fff}',
  '.export-lightbox-body img{display:block;max-width:100%;max-height:85vh;width:auto;height:auto;object-fit:contain}',
  '.mechanism-panel-scheme-button,.mechanism-panel-scheme-button img{cursor:zoom-in}',
  '.export-lightbox-smiles{margin:8px 4px 0;font:12px ui-monospace,SFMono-Regular,Menlo,Consolas,monospace;color:#5c564c;white-space:pre-wrap;overflow-wrap:anywhere}'
 ].join('\n');
 const lightboxScript=`(function(){
  var data=document.getElementById('export-viewer-images'),images={};
  try{images=JSON.parse(data?data.textContent:'{}')}catch(e){}
  var zh=document.documentElement.lang!=='en',open=null;
  function close(){if(open){open.remove();open=null}}
  function show(smiles){
   close();
   var box=document.createElement('div');box.className='modal-backdrop structure-viewer-backdrop export-lightbox';
   var card=document.createElement('section');card.className='structure-viewer';card.setAttribute('role','dialog');card.setAttribute('aria-modal','true');
   var title=zh?'查看结构':'View structure';card.setAttribute('aria-label',title);
   var head=document.createElement('header'),h=document.createElement('h2'),x=document.createElement('button');
   h.textContent=title;x.type='button';x.textContent='\u00d7';x.setAttribute('aria-label',zh?'关闭查看器':'Close the viewer');x.onclick=close;
   head.appendChild(h);head.appendChild(x);card.appendChild(head);
   var body=document.createElement('div');body.className='export-lightbox-body';
   if(images[smiles]){var img=document.createElement('img');img.src=images[smiles];img.alt=title+': '+smiles;body.appendChild(img)}
   else{var miss=document.createElement('div');miss.className='viewer-error';miss.textContent=zh?'这个结构无法在查看器中打开。':'This structure cannot be opened in the viewer.';body.appendChild(miss)}
   card.appendChild(body);
   var code=document.createElement('div');code.className='export-lightbox-smiles';code.textContent=smiles;card.appendChild(code);
   box.appendChild(card);
   box.addEventListener('click',function(e){if(e.target===box)close()});
   document.body.appendChild(box);open=box;x.focus();
  }
  document.addEventListener('click',function(e){
   var t=e.target;if(!t||!t.closest)return;
   var el=t.closest('[data-export-smiles]');
   if(!el||el.closest('.export-lightbox'))return;
   e.preventDefault();e.stopPropagation();
   show(el.getAttribute('data-export-smiles')||'');
  },true);
  document.addEventListener('keydown',function(e){if(e.key==='Escape')close()});
  // Clicking a transition-state scheme opens it at natural size, as in the workbench.
  var schemeOpen=null;
  function closeScheme(){if(schemeOpen){schemeOpen.remove();schemeOpen=null}}
  function showScheme(src){
   closeScheme();
   var box=document.createElement('div');box.className='modal-backdrop mechanism-scheme-backdrop';
   var card=document.createElement('section');card.className='mechanism-scheme-viewer';card.setAttribute('role','dialog');card.setAttribute('aria-modal','true');
   var title=zh?'\u53cd\u5e94\u7269 \u2192 \u8fc7\u6e21\u6001 \u2192 \u4ea7\u7269':'Reactants \u2192 transition state \u2192 products';card.setAttribute('aria-label',title);
   var x=document.createElement('button');x.type='button';x.className='mechanism-scheme-close';x.textContent='\u00d7';x.setAttribute('aria-label',zh?'\u5173\u95ed':'Close');x.onclick=closeScheme;
   var img=document.createElement('img');img.src=src;img.alt=title;
   card.appendChild(x);card.appendChild(img);box.appendChild(card);
   box.addEventListener('click',function(e){if(e.target===box)closeScheme()});
   document.body.appendChild(box);schemeOpen=box;x.focus();
  }
  document.addEventListener('click',function(e){
   var t=e.target;if(!t||!t.closest)return;
   var button=t.closest('.mechanism-panel-scheme-button');
   if(!button||button.closest('.mechanism-scheme-backdrop'))return;
   var img=button.querySelector('img');
   if(!img||!img.getAttribute('src'))return;
   e.preventDefault();e.stopPropagation();
   showScheme(img.getAttribute('src'));
  },true);
  document.addEventListener('keydown',function(e){if(e.key==='Escape')closeScheme()});
 })();`;
 const lang=document.documentElement.lang||'zh';
 const rootStyle=document.documentElement.getAttribute('style');
 // Same columns as the workbench with the mechanism panel open, without the chat list on the left.
 const layout=[
  'body.export-body{--sidebar-width:0px}',
  'body.export-body .workspace{margin-left:0;width:calc(100% - var(--mechanism-panel-width))}',
  'body.export-body .task-sticky-header{position:static}',
  'body.export-body .task-page{padding-bottom:40px}',
  '@media (max-width:900px){body.export-body .workspace{width:100%}body.export-body .mechanism-panel{position:static;width:auto;border-left:0;border-top:1px solid #e6e6e6;box-shadow:none;overflow:visible;min-width:0}}',
 ].join('\n');
 const html='<!doctype html>\n<html lang="'+lang+'"'+(rootStyle?' style="'+rootStyle.replace(/"/g,'&quot;')+'"':'')+'><head><meta charset="UTF-8"/><meta name="viewport" content="width=device-width,initial-scale=1.0"/><title>'+
  cleanName(title).replace(/&/g,'&amp;').replace(/</g,'&lt;')+'</title>\n<style>\n'+css.replace(/<\/style/gi,'<\\/style')+'\n'+layout+'\n'+lightboxStyle+'\n</style></head><body class="export-body mechanism-panel-open">'+
  app.outerHTML+'<script type="application/json" id="export-viewer-images">'+JSON.stringify(viewerImages).replace(/</g,'\\u003c')+'</script><script>'+resizeScript+'</script><script>'+lightboxScript+'</script></body></html>\n';
 const blob=new Blob([html],{type:'text/html;charset=utf-8'});
 const a=document.createElement('a');
 a.download='PAGenT-'+cleanName(title)+'.html';
 a.href=URL.createObjectURL(blob);
 document.body.append(a);a.click();a.remove();
 setTimeout(()=>URL.revokeObjectURL(a.href),5000);
}
