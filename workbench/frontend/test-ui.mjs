// Run against an isolated headless browser and fake local API; no model is called.
// Set PLAYWRIGHT_CORE_PATH to a local playwright-core package if it is not installed here.
import assert from 'node:assert/strict';
import {createServer} from 'node:http';
import {createReadStream,existsSync,readdirSync} from 'node:fs';
import {fileURLToPath} from 'node:url';
import path from 'node:path';
import {createRequire} from 'node:module';

const require=createRequire(import.meta.url);
const {chromium}=require(process.env.PLAYWRIGHT_CORE_PATH||'playwright-core');
const staticRoot=path.resolve(path.dirname(fileURLToPath(import.meta.url)),'../polymer_pathway_ui/static');
const mime={'.html':'text/html','.js':'text/javascript','.css':'text/css','.svg':'image/svg+xml','.woff2':'font/woff2','.woff':'font/woff','.ttf':'font/ttf','.json':'application/json','.wasm':'application/wasm'};
function assembledParts(file){
 const directory=path.dirname(file),base=path.basename(file);
 if(!existsSync(directory))return [];
 const escaped=base.replace(/[.*+?^${}()|[\]\\]/g,'\\$&');
 return readdirSync(directory).filter(name=>new RegExp(`^${escaped}\\.part\\d+$`).test(name)).sort().map(name=>path.join(directory,name));
}
const server=createServer((req,res)=>{
 const name=decodeURIComponent(new URL(req.url,'http://localhost').pathname);
 const file=name==='/'?path.join(staticRoot,'index.html'):path.resolve(staticRoot,'.'+name);
 if(!file.startsWith(staticRoot+path.sep)){res.writeHead(404);res.end();return}
 const type=mime[path.extname(file)]||'application/octet-stream';
 if(existsSync(file)){res.setHeader('Content-Type',type);createReadStream(file).pipe(res);return}
 const parts=assembledParts(file);
 if(!parts.length){res.writeHead(404);res.end();return}
 res.setHeader('Content-Type',type);
 let index=0;
 const next=()=>{
  if(index>=parts.length){res.end();return}
  const stream=createReadStream(parts[index++]);
  stream.on('error',()=>res.destroy());
  stream.on('end',next);
  stream.pipe(res,{end:false});
 };
 next();
});
await new Promise(resolve=>server.listen(0,'127.0.0.1',resolve));
const origin=`http://127.0.0.1:${server.address().port}`;
const browser=await chromium.launch({headless:true});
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
 else if(pathname==='/api/settings'&&method==='GET')result={base_url:'',model:'',api_format:'chat',reasoning_effort:'high',thinking:false,key_saved:false,model_ready:false};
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
  await page.getByRole('button',{name:'取消绘图'}).click();
  await page.evaluate(({empty,drawn})=>{localStorage.setItem('pagen-new-draft','Earlier research');localStorage.setItem('pagent-drawing-draft-new',JSON.stringify(drawn))},{empty,drawn});
  await page.reload();assert.equal(await page.getByLabel('研究需求').inputValue(),'');
  await page.getByRole('button',{name:'恢复文字'}).click();assert.equal(await page.getByLabel('研究需求').inputValue(),'Earlier research');
  await openEditor(page);assert.equal(await atomCount(page),0);await page.getByRole('button',{name:'取消绘图'}).click();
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
  await page.getByRole('button',{name:'保存画布'}).click();await page.getByRole('dialog',{name:'绘制分子结构'}).waitFor({state:'hidden'});await saveResponse;
  assert.equal(state.drawing_document.atoms.length,1);assert.equal(requests.filter(r=>r.path==='/api/structures/assist').length,2);
  assert.equal(requests.filter(r=>r.path.endsWith('/drawing')&&r.method==='PUT').length,1);
  assert.equal(requests.filter(r=>r.path.endsWith('/drawing/adopt')||r.path.endsWith('/drawing/reject')||r.path==='/api/structures/preview'||r.path.endsWith('/search')||r.path.endsWith('/message')).length,0);
  await context.close();console.log('PASS direct canvas updates, follow-up, busy lock, reconnection and save on close');
 }
 // An incomplete drawing can be saved and the drawing assistant can undo its last edit.
 {
  reset();state={...state,drawing_working_document:incomplete,can_undo_drawing:true};
  const {context,page}=await newPage();await page.goto(`${origin}?task=${id}`);
  await page.locator('.conversation-dock').getByRole('button',{name:'查看结构',exact:true}).click();await page.getByRole('dialog',{name:'绘制分子结构'}).waitFor();await waitAtoms(page,1);
  await page.getByRole('button',{name:'取消绘图'}).click();await page.getByRole('dialog',{name:'绘制分子结构'}).waitFor({state:'hidden'});
  await page.waitForTimeout(300);
  assert.equal(requests.filter(r=>r.path.endsWith('/drawing')&&r.method==='PUT').length,0);
  await page.locator('.conversation-dock').getByRole('button',{name:'查看结构',exact:true}).click();await page.getByRole('dialog',{name:'绘制分子结构'}).waitFor();await waitAtoms(page,1);
  const saveResponse=page.waitForResponse(r=>r.url().endsWith(`/api/tasks/${id}/drawing`)&&r.request().method()==='PUT');
  await page.getByRole('button',{name:'保存画布'}).click();await page.getByRole('dialog',{name:'绘制分子结构'}).waitFor({state:'hidden'});await saveResponse;
  assert.equal(state.status,'drawing_saved');assert.equal(state.drawing_working_document.atoms[0].hydrogens,8);
  assert.equal(requests.filter(r=>r.path.endsWith('/drawing')&&r.method==='PUT').length,1);
  assert.equal(requests.filter(r=>r.path==='/api/structures/assist'||r.path==='/api/structures/preview'||r.path.endsWith('/drawing/adopt')).length,0);
  await context.close();console.log('PASS cancel discards a drawing and Use structure saves it');
 }
 {
  reset();state={...state,drawing_working_document:drawn,can_undo_drawing:true};
  const {context,page}=await newPage();await page.goto(`${origin}?task=${id}`);
  await page.locator('.conversation-dock').getByRole('button',{name:'查看结构',exact:true}).click();await page.getByRole('dialog',{name:'绘制分子结构'}).waitFor();await waitAtoms(page,1);
  await page.getByRole('button',{name:'撤销AI修改'}).click();await waitAtoms(page,0);
  assert.equal(requests.filter(r=>r.path.endsWith('/drawing/undo')).length,1);
  assert.equal(requests.filter(r=>r.path==='/api/structures/assist'||r.path.endsWith('/drawing/adopt')).length,0);
  await context.close();console.log('PASS undo AI edit');
 }
 // Missing key preserves the new-research draft and never creates a failed task.
 {
  reset();
  const {context,page}=await newPage();
  await page.route('**/api/settings',route=>route.fulfill({status:200,contentType:'application/json',body:JSON.stringify({
   base_url:'https://api.deepseek.com',model:'deepseek-flash',api_format:'chat',reasoning_effort:'high',thinking:true,
   key_saved:false,model_ready:false,model_issue:'pagent_model_key_missing'
  })}));
  await page.goto(origin);
  const draft='Investigate a saved research draft';
  await page.getByLabel('研究需求').fill(draft);
  await page.getByLabel('研究需求').press('Enter');
  await page.getByText('研究草稿已保留。', {exact:false}).waitFor();
  assert.equal(await page.evaluate(()=>localStorage.getItem('pagen-new-draft')),draft);
  assert.equal(requests.filter(r=>r.path==='/api/tasks'&&r.method==='POST').length,0);
  await page.locator('nav').getByRole('button').first().click();
  assert.equal(await page.getByLabel('研究需求').inputValue(),draft);
  await context.close();
  console.log('PASS missing-key new-study preflight and draft preservation');
 }
 // Provider lists and effort controls without live accounts or inference.
 {
  reset()
  const {context,page}=await newPage()
  const settings={api_format:'chat',base_url:'https://api.deepseek.com',model:'deepseek-flash',key_saved:true,
   reasoning_effort:'low',extra_body:'',model_ready:true,plan:{signed_in:false,pending:false}}
  const respond=(route,data)=>route.fulfill({json:data})
  let saved
  await page.route('**/api/settings',route=>{
   if(route.request().method()==='PUT')saved=route.request().postDataJSON()
   return respond(route,{...settings,...saved})
  })
  await page.route('**/api/settings/chatgpt/login',route=>respond(route,{pending:true,signed_in:false}))
  await page.route('**/api/settings/chatgpt',route=>respond(route,{pending:false,signed_in:true}))
  await page.route('**/api/settings/models',route=>{
   const body=route.request().postDataJSON()
   if(body.api_format==='chatgpt'){
    assert.deepEqual(body,{api_format:'chatgpt'})
    return respond(route,[{id:'gpt-6.3-astra',levels:['low','medium','ultra'],default:'medium'}])
   }
   return respond(route,[{id:'deepseek-flash',levels:['low','high'],default:'high'},{id:'custom',levels:[]}])
  })
  await page.goto(origin+'/?view=settings')
  await page.locator('#mc-effort option[value=high]').waitFor({state:'attached'})
  await page.locator('select[aria-label="模型"]').selectOption('custom')
  await page.locator('input#mc-effort').waitFor()
  await page.locator('#mc-key').fill('fake-key')
  await page.locator('.mc-choice').last().click()
  await page.getByRole('button',{name:'登录 ChatGPT',exact:true}).click()
  await page.locator('#mc-effort option[value=ultra]').waitFor({state:'attached'})
  await page.locator('#mc-effort').selectOption('ultra')
  await page.getByRole('button',{name:'保存并使用'}).click()
  await page.getByRole('status').first().waitFor()
  assert.equal(saved.api_format,'chatgpt')
  assert.equal(saved.reasoning_effort,'ultra')
  assert.equal(saved.api_key,undefined)
  assert.equal(saved.extra_body,'')
  await context.close()
  console.log('PASS provider discovery, login and model-specific effort')
 }
 // Persisted language affects the document and generic errors after reload.
 {
  reset();const {context,page}=await newPage();await page.goto(origin);await page.getByRole('button',{name:'设置',exact:true}).click()
  await page.getByLabel('全局语言').selectOption('en')
  assert.equal(await page.locator('.rd-lang,.notes-lang').count(),0)
  const other=await context.newPage()
  await other.route('**/api/**',routeApi)
  await other.goto(origin+'/?view=settings')
  await other.getByLabel('Language',{exact:true}).selectOption('zh')
  await page.getByLabel('全局语言').waitFor()
  await other.close()
  await page.getByLabel('全局语言').selectOption('en')
  await page.reload();
  assert.equal(await page.locator('html').getAttribute('lang'),'en');
  assert.equal(await page.locator('button.language').count(),0);
  await page.getByRole('button',{name:'Settings'}).click();
  assert.equal(await page.getByLabel('Language',{exact:true}).inputValue(),'en');
  await page.getByRole('button',{name:'Research',exact:true}).click();
  await page.getByRole('button',{name:'Draw structure',exact:true}).click();await page.getByRole('dialog',{name:'Draw a molecular structure'}).waitFor();
  await page.route('**/api/structures/assist',route=>route.fulfill({status:422,contentType:'application/json',body:JSON.stringify({detail:'internal secret path'})}));
  await page.getByLabel('Drawing assistance request').fill('Draw a unit');await page.getByRole('button',{name:'Ask PAGenT'}).click();
  await page.getByText('The operation did not finish. Check your input and connection, then retry.').first().waitFor();assert.equal(await page.getByText('internal secret path').count(),0);
  await context.close();console.log('PASS language persistence and ordinary error messages');
 }
 // New studies keep their draft when checking model settings. Old studies keep their sources.
 {
  reset()
  const {context,page}=await newPage()
  const card={template:'R_O2_addition',zh:'先例｜新会话资料',en:'Precedent | New reference'}
  const respond=(route,body)=>route.fulfill({status:200,contentType:'application/json',body:JSON.stringify(body)})
  await page.route('**/api/research-library',r=>respond(r,{model:'deepseek-flash',effort:'low',enabled:true,catalog:true,cards:{A4:card}}))
  await page.route('**/api/research-library/catalog',r=>respond(r,[{id:card.template,template:'同类反应',findings:[{temperature:'350 K',pressure:'1 atm',energies:[{point:'Reactant',single_point_Eh:-2.1123,h_Eh:-2.09,g_Eh:-2.11,zpe_Eh:0}],conditions_evidence:'条件验证记录',optional:{zpe_scale:'未注明'}}]}]))
  const job={id:'job',state:'queued',template:'A',question:'第一项',related:1,action:'compute',updated:1}
  const reaction={...job,id:'irc',state:'computed',template:'水合'}
  const {result}=require('../../evidence/self-computed/25af40aa3b3bce16fdda.json')
  const points=(forward,reverse,products_minus_reactants)=>({optimized_endpoints:{forward,reverse,products_minus_reactants}})
  result.entry={...result.entry,complex_side:'reactants',electronic_only_kJ_mol:points(143.42,197.71,-54.29),
    internal_energy_kJ_mol:points(134.66,178.36,-43.70),enthalpy_kJ_mol:points(134.66,178.36,-43.70),
    gibbs_free_energy_kJ_mol:points(150.46,177.16,-26.70),with_unscaled_zpe_kJ_mol:points(141.29,178.77,-37.48)}
  await page.route('**/api/calculations/irc',r=>respond(r,{...reaction,result}))
  await page.route('**/api/calculations',r=>respond(r,{records:[job,reaction],available:false,auto:false,cores:2,memory_mb:4096}))
  await page.route('**/api/calculations/job',r=>respond(r,{...job,requests:[job,{template:'B',question:'第二项'}]}))
  await page.goto(origin)
  await page.getByLabel('研究需求').fill('保留我的输入')
  await page.locator('.rd-model').click()
  await page.getByRole('button',{name:'研究任务',exact:true}).click()
  assert.equal(await page.getByLabel('研究需求').inputValue(),'保留我的输入')
  await page.getByRole('button',{name:'计算资料',exact:true}).click()
  await page.getByText('新会话资料',{exact:true}).waitFor()
  await page.getByRole('button',{name:'查看同类反应的计算资料'}).click()
  await page.locator('.rd-detail h2').getByText('同类反应').waitFor()
  await page.getByText('-2.1123',{exact:true}).waitFor()
  const cells=()=>page.locator('.rd-detail .rd-energy .rd-energies tbody tr').first().locator('td').allTextContents()
  assert.deepEqual(await cells(),['-2.1123','','-2.09','-2.11','0','',''])
  await page.getByRole('button',{name:'展开表格'}).click()
  const sheet=page.getByRole('dialog',{name:'驻点能量 · Eh'})
  await sheet.getByText('350 K').waitFor()
  await sheet.getByText('1 atm').waitFor()
  await page.keyboard.press('Escape')
  await sheet.waitFor({state:'hidden'})
  await page.getByText('条件与依据',{exact:true}).click()
  await page.getByText('条件验证记录',{exact:true}).waitFor()
  await page.getByRole('button',{name:'本地计算',exact:true}).click()
  assert.equal(await page.getByRole('switch').getAttribute('aria-checked'),'false')
  assert.equal(await page.getByRole('switch').isDisabled(),true)
  await page.locator('.rd-detail').getByText(/第二项/).waitFor()
  await page.locator('.rd-list').getByText('水合',{exact:true}).click()
  const deltas=page.locator('.rd-deltas')
  await deltas.getByText('反应物复合物',{exact:true}).waitFor()
  assert.equal(await deltas.locator('tbody').count(),1)
  assert.deepEqual(await deltas.locator('tbody tr').nth(1).locator('td').allTextContents(),
   ['143.42','134.66','134.66','150.46','141.29'])
  assert.deepEqual(await deltas.locator('tbody tr').nth(2).locator('td').allTextContents(),
   ['197.71','178.36','178.36','177.16','178.77'])
  assert.deepEqual(await deltas.locator('tbody tr').nth(3).locator('td').allTextContents(),
   ['-54.29','-43.70','-43.70','-26.70','-37.48'])
  await page.getByText('ZPE_SCALE',{exact:true}).waitFor()
  await page.getByText('298.15 K',{exact:true}).waitFor()
  await page.getByText('1 bar',{exact:true}).waitFor()
  await page.getByText('理想气体',{exact:true}).waitFor()
  assert.deepEqual((await cells()).slice(1,4),['u_Eh','h_Eh','g_Eh'].map(k=>String(+result.energies[0][k].toFixed(6))))
  await page.getByRole('button',{name:'展开表格'}).click()
  await sheet.getByText(String(result.energies[0].g_Eh),{exact:true}).waitFor()
  await page.keyboard.press('Escape')
  await sheet.waitFor({state:'hidden'})
  for(const [tab,frequency] of [['鞍点','-1694.1'],['反应物','76.3'],['产物','391.1']]){
   await page.getByRole('button',{name:tab,exact:true}).click()
   await page.getByText(frequency+' cm⁻¹',{exact:true}).waitFor()
  }
  state={...state,status:'reported',research_sources:{steps:1,supplies:[{step:1,smiles:'O=O'}],cards:{A4:{...card,zh:'先例｜会话原版'}}},messages:[{role:'assistant',content:'A4',created_at:state.started+1}]}
  await page.goto(origin+'/?task='+id)
  await page.getByRole('button',{name:'本次依据'}).click()
  await page.getByText('先例｜会话原版',{exact:true}).waitFor()
  await page.getByText('本次补入的物料').click()
  await page.locator('.rd-guide code').filter({hasText:'O=O'}).waitFor()
  assert.equal(await page.locator('.rd-guide').getByText('新会话资料').count(),0)
  assert.equal(requests.length,0)
  await context.close()
  console.log('PASS research draft, library navigation, explicit local execution and archived sources')
 }
}finally{await browser.close();await new Promise(resolve=>server.close(resolve))}
