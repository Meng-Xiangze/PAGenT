// Run against an isolated headless browser and fake local API; no model is called.
// Set PLAYWRIGHT_CORE_PATH to a local playwright-core package if it is not installed here.
import assert from 'node:assert/strict';
import {createServer} from 'node:http';
import {createReadStream,existsSync} from 'node:fs';
import {fileURLToPath} from 'node:url';
import path from 'node:path';
import {createRequire} from 'node:module';

const require=createRequire(import.meta.url);
const {chromium}=require(process.env.PLAYWRIGHT_CORE_PATH||'playwright-core');
const staticRoot=path.resolve(path.dirname(fileURLToPath(import.meta.url)),'../polymer_pathway_ui/static');
const mime={'.html':'text/html','.js':'text/javascript','.css':'text/css','.svg':'image/svg+xml','.woff2':'font/woff2','.woff':'font/woff','.ttf':'font/ttf','.json':'application/json'};
const server=createServer((req,res)=>{
 const name=decodeURIComponent(new URL(req.url,'http://localhost').pathname);
 const file=name==='/'?path.join(staticRoot,'index.html'):path.resolve(staticRoot,'.'+name);
 if(!file.startsWith(staticRoot+path.sep)||!existsSync(file)){res.writeHead(404);res.end();return}
 res.setHeader('Content-Type',mime[path.extname(file)]||'application/octet-stream');createReadStream(file).pipe(res);
});
await new Promise(resolve=>server.listen(0,'127.0.0.1',resolve));
const origin=`http://127.0.0.1:${server.address().port}`;
const browser=await chromium.launch({headless:true,executablePath:process.env.PLAYWRIGHT_CHROMIUM_EXECUTABLE_PATH||undefined});
const empty={version:'pagent-drawing-v1',name:'',mode:'finite',atoms:[],bonds:[],connections:[],notes:''};
const atom={id:'a1',element:'C',x:450,y:250,charge:0,radical:0,isotope:0,hydrogen_mode:'auto'};
const drawn={...empty,atoms:[atom]};
const incomplete={...drawn,atoms:[{...atom,hydrogen_mode:'manual',hydrogens:8}]};
const id='a12345678901';
let state,connected=true,requests=[];
function reset(){
 const now=Date.now()/1000;
 state={id,title:'Drawing test',status:'ready',live:false,interaction:'drawing',started:now,turn_started:now,phase_since:now,phase:'model_waiting',drawing_document:null,drawing_working_document:empty,drawing_proposal:null,messages:[],model_events:[],question:null};
 connected=true;requests=[];
}
reset();
async function routeApi(route){
 const req=route.request(),url=new URL(req.url()),method=req.method(),pathname=url.pathname;
 if(!connected){await route.abort();return}
 const body=req.postDataJSON?.();
 if(method!=='GET')requests.push({method,path:pathname,body});
 let result={};
 if(pathname==='/api/tasks'&&method==='GET')result=[];
 else if(pathname==='/api/materials'||pathname==='/api/examples')result=[];
 else if(pathname===`/api/tasks/${id}`&&method==='GET')result=state;
 else if(pathname==='/api/structures/assist'){
  const now=Date.now()/1000;
  state={...state,live:true,status:'running',started:now,turn_started:now,phase_since:now,phase:'model_waiting',action:'ask',interaction:'drawing',question:null};
  result={id,status:'running'};
 }else if(pathname===`/api/tasks/${id}/drawing/undo`){state={...state,live:false,status:'drawing_working',drawing_working_document:empty,can_undo_drawing:false};result={document:empty,receipt:{undone:true}}}
 else if(pathname===`/api/tasks/${id}/drawing`&&method==='PUT'){
  const invalid=body.document.atoms.some(a=>a.hydrogen_mode==='manual'&&a.hydrogens>4);
  state={...state,live:false,status:invalid?'drawing_saved':'structure_confirmed',drawing_working_document:body.document,...(!invalid?{drawing_document:body.document}:{})};
  result=invalid?{status:'drawing_saved',receipt:{saved_draft:true}}:{status:'structure_confirmed'};
 }
 else {await route.fulfill({status:404,contentType:'application/json',body:JSON.stringify({detail:'Unexpected fixture request'})});return}
 await route.fulfill({status:200,contentType:'application/json',body:JSON.stringify(result)});
}
async function newPage(){const context=await browser.newContext();const page=await context.newPage();await page.route('**/api/**',routeApi);return {context,page}}
async function openEditor(page){await page.getByRole('button',{name:'绘制结构',exact:true}).click();await page.getByRole('dialog',{name:'绘制分子结构'}).waitFor();await page.locator('.native-sketch [data-testid=canvas]').waitFor({state:'visible',timeout:30000});await page.waitForTimeout(1000)}
async function atomCount(page){return await page.locator('.native-sketch [data-testid=canvas] [data-testid=atom]').count()}
async function waitAtoms(page,count){await page.waitForFunction(n=>document.querySelectorAll('.native-sketch [data-testid=canvas] [data-testid=atom]').length===n,count,{timeout:30000})}

try{
 // A fresh canvas is empty; an old text or drawing is offered, never loaded implicitly.
 {
  const {context,page}=await newPage();await page.goto(origin);await openEditor(page);assert.equal(await atomCount(page),0);
  await page.getByRole('button',{name:'关闭绘图'}).click();
  await page.evaluate(({empty,drawn})=>{localStorage.setItem('pagen-new-draft','Earlier research');localStorage.setItem('pagent-drawing-draft-new',JSON.stringify(drawn))},{empty,drawn});
  await page.reload();assert.equal(await page.getByLabel('研究需求').inputValue(),'');
  await page.getByRole('button',{name:'恢复文字'}).click();assert.equal(await page.getByLabel('研究需求').inputValue(),'Earlier research');
  await openEditor(page);assert.equal(await atomCount(page),0);await page.getByRole('button',{name:'关闭绘图'}).click();
  await page.getByRole('button',{name:'继续草稿'}).click();await waitAtoms(page,1);assert.equal(await atomCount(page),1);
  assert.equal(requests.length,0);
  await context.close();console.log('PASS blank drawing and explicit draft restoration');
 }
 reset();
 // AI updates the canvas directly; follow-ups, busy locking and reconnection keep it intact.
 {
  const {context,page}=await newPage();await page.goto(origin);await openEditor(page);
  const ask=page.getByLabel('绘图协作要求');await ask.fill('Draw the suggested unit');
  await page.getByRole('button',{name:'让PAGenT协助'}).click();
  await page.waitForURL(new RegExp(`task=${id}`));
  assert.equal(requests[0].path,'/api/structures/assist');assert.equal(requests[0].body.document.atoms.length,0);
  await page.locator('.native-sketch [inert]').waitFor();assert.equal(await ask.isDisabled(),true);
  const first=Date.now()/1000-3;
  state={...state,live:false,status:'drawing_working',drawing_working_document:drawn,can_undo_drawing:true,turn_started:first,started:first,messages:[{role:'user',content:'Draw the suggested unit',created_at:first+0.1},{role:'assistant',content:'First explanation',created_at:first+0.2}],model_events:[]};
  await waitAtoms(page,1);await page.getByRole('button',{name:'撤销AI修改'}).waitFor();
  assert.equal(await page.getByRole('button',{name:'采用修改'}).count(),0);
  await ask.fill('Why this unit?');await page.getByRole('button',{name:'让PAGenT协助'}).click();
  assert.equal(requests[1].body.document.atoms.length,1);
  assert.equal(await page.evaluate(id=>JSON.parse(localStorage.getItem('pagent-drawing-draft-'+id)).atoms.length,id),1);
  await page.locator('.native-sketch [inert]').waitFor();await page.keyboard.press('Delete');await page.keyboard.press('Control+z');assert.equal(await atomCount(page),1);
  connected=false;await page.getByRole('dialog').getByText('连接已断开。默认配置运行 python PAGenT.py。自定义配置请使用终端显示的重开命令，此页会自动重连。').waitFor({timeout:10000});
  assert.equal(await page.locator('.drawing-live-activity .agent-spinner').count(),0);connected=true;
  const second=Date.now()/1000-21;
  state={...state,live:true,started:second,turn_started:second,phase_since:second,phase:'model_reply',model_events:[{kind:'model_start',turn:'two',time:second,thinking:false},{kind:'model_text',turn:'two',time:second+1,text:'Partial reply'}]};
  await page.getByRole('dialog',{name:'绘制分子结构'}).getByText('暂时没有新输出').waitFor({timeout:10000});
  state={...state,live:false,status:'waiting_user',question:{question:'Which connection?',options:['A','B']},messages:[{role:'user',content:'Draw the suggested unit',created_at:first+0.1},{role:'assistant',content:'First explanation',created_at:first+0.2},{role:'user',content:'Why this unit?',created_at:second+0.1},{role:'assistant',content:'Which connection?',created_at:second+0.2}],model_events:[]};
  await page.locator('.drawing-answer-options').getByRole('button',{name:'A',exact:true}).waitFor();
  assert.equal(await page.getByRole('dialog',{name:'绘制分子结构'}).getByText('Draw the suggested unit').count(),1);assert.equal(await page.getByRole('dialog',{name:'绘制分子结构'}).getByText('Why this unit?').count(),1);
  const saveResponse=page.waitForResponse(r=>r.url().endsWith(`/api/tasks/${id}/drawing`)&&r.request().method()==='PUT');
  await page.getByRole('button',{name:'返回对话'}).click();await page.getByRole('dialog',{name:'绘制分子结构'}).waitFor({state:'hidden'});await saveResponse;
  assert.equal(state.drawing_document.atoms.length,1);assert.equal(requests.filter(r=>r.path==='/api/structures/assist').length,2);
  assert.equal(requests.filter(r=>r.path.endsWith('/drawing')&&r.method==='PUT').length,1);
  assert.equal(requests.filter(r=>r.path.endsWith('/drawing/adopt')||r.path.endsWith('/drawing/reject')||r.path==='/api/structures/preview'||r.path.endsWith('/search')||r.path.endsWith('/message')).length,0);
  await context.close();console.log('PASS direct canvas updates, follow-up, busy lock, reconnection and save on close');
 }
 // An incomplete drawing can be saved and the drawing assistant can undo its last edit.
 {
  reset();state={...state,drawing_working_document:incomplete,can_undo_drawing:true};
  const {context,page}=await newPage();await page.goto(`${origin}?task=${id}`);
  await page.getByRole('button',{name:'查看结构',exact:true}).click();await page.getByRole('dialog',{name:'绘制分子结构'}).waitFor();await waitAtoms(page,1);
  const saveResponse=page.waitForResponse(r=>r.url().endsWith(`/api/tasks/${id}/drawing`)&&r.request().method()==='PUT');
  await page.getByRole('button',{name:'关闭绘图'}).click();await page.getByRole('dialog',{name:'绘制分子结构'}).waitFor({state:'hidden'});await saveResponse;
  assert.equal(state.status,'drawing_saved');assert.equal(state.drawing_working_document.atoms[0].hydrogens,8);
  assert.equal(requests.filter(r=>r.path.endsWith('/drawing')&&r.method==='PUT').length,1);
  assert.equal(requests.filter(r=>r.path==='/api/structures/assist'||r.path==='/api/structures/preview'||r.path.endsWith('/drawing/adopt')).length,0);
  await context.close();console.log('PASS incomplete drawing is saved on close');
 }
 {
  reset();state={...state,drawing_working_document:drawn,can_undo_drawing:true};
  const {context,page}=await newPage();await page.goto(`${origin}?task=${id}`);
  await page.getByRole('button',{name:'查看结构',exact:true}).click();await page.getByRole('dialog',{name:'绘制分子结构'}).waitFor();await waitAtoms(page,1);
  await page.getByRole('button',{name:'撤销AI修改'}).click();await waitAtoms(page,0);
  assert.equal(requests.filter(r=>r.path.endsWith('/drawing/undo')).length,1);
  assert.equal(requests.filter(r=>r.path==='/api/structures/assist'||r.path.endsWith('/drawing/adopt')).length,0);
  await context.close();console.log('PASS undo AI edit');
 }
 // Running task A and idle task B have independent snapshot subscriptions.
 {
  reset();const context=await browser.newContext(),page=await context.newPage();
  const a='aaaaaaaaaaaa',b='bbbbbbbbbbbb',now=Date.now()/1000;
  let aState={id:a,title:'Task Alpha',status:'running',live:true,started:now,turn_started:now,phase:'model_waiting',phase_since:now,messages:[],model_events:[]};
  const bState={id:b,title:'Task Beta',status:'ready',live:false,messages:[],model_events:[]};
  const actions=[];let alphaReads=0,releaseFirst;
  const first=new Promise(resolve=>{releaseFirst=resolve});
  await page.route('**/api/**',async route=>{
   const req=route.request(),pathname=new URL(req.url()).pathname;
   if(req.method()!=='GET')actions.push(pathname);
   let value=[];
   if(pathname==='/api/tasks')value=[aState,bState];
   else if(pathname===`/api/tasks/${a}`){
    alphaReads++;if(alphaReads===1)await first;
    value=aState;
   }else if(pathname===`/api/tasks/${b}`)value=bState;
   await route.fulfill({status:200,contentType:'application/json',body:JSON.stringify(value)});
  });
  await page.goto(`${origin}?task=${a}`);
  const language=page.getByRole('button',{name:'Switch to English'});
  assert.equal(await language.textContent(),'中文');
  await language.click();
  assert.equal(await page.getByRole('button',{name:'切换到中文'}).textContent(),'EN');
  await page.locator('.recent-tasks').getByRole('button',{name:'Task Beta'}).click();
  // B must render before A's outstanding request is released.
  await page.getByRole('heading',{name:'Task Beta'}).waitFor({timeout:4000});
  releaseFirst();
  aState={...aState,model_events:[{kind:'model_complete',turn:'a-catchup',time:now+0.1,text:'Alpha update while away',tools:[]}]};
  for(let i=0;i<50&&alphaReads<2;i++)await page.waitForTimeout(50);
  assert.ok(alphaReads>=2,'A is still polled while B is selected');
  assert.equal(await page.getByRole('heading',{name:'Task Alpha'}).count(),0);
  assert.equal(await page.getByText('Alpha update while away').count(),0);
  await page.locator('.recent-tasks').getByRole('button',{name:'Task Alpha'}).click();
  await page.getByRole('heading',{name:'Task Alpha'}).waitFor({timeout:4000});
  await page.getByText('Alpha update while away').waitFor({timeout:4000});
  assert.equal(await page.getByRole('heading',{name:'Task Beta'}).count(),0);
  assert.deepEqual(actions,[],'navigation must never post a stop or other mutation');
  await context.close();console.log('PASS running-task navigation isolation and current-language badge');
 }
 // Persisted language affects the document and generic errors after reload.
 {
  reset();const {context,page}=await newPage();await page.goto(origin);await page.evaluate(()=>localStorage.setItem('polymer-language','en'));await page.reload();
  assert.equal(await page.locator('html').getAttribute('lang'),'en');
  await page.getByRole('button',{name:'Draw structure',exact:true}).click();await page.getByRole('dialog',{name:'Draw a molecular structure'}).waitFor();
  await page.route('**/api/structures/assist',route=>route.fulfill({status:422,contentType:'application/json',body:JSON.stringify({detail:'internal secret path'})}));
  await page.getByLabel('Drawing assistance request').fill('Draw a unit');await page.getByRole('button',{name:'Ask PAGenT'}).click();
  await page.getByText('The operation did not finish. Check your input and connection, then retry.').first().waitFor();assert.equal(await page.getByText('internal secret path').count(),0);
  await context.close();console.log('PASS language persistence and ordinary error messages');
 }
}finally{await browser.close();await new Promise(resolve=>server.close(resolve))}
