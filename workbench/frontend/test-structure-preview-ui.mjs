// Browser regression with an isolated, simulated polling API; no model calls.
import assert from 'node:assert/strict';
import {createServer} from 'node:http';
import {readFile} from 'node:fs/promises';
import {dirname,extname,join} from 'node:path';
import {fileURLToPath} from 'node:url';
import {chromium} from 'playwright-core';

const staticRoot=join(dirname(fileURLToPath(import.meta.url)),'../polymer_pathway_ui/static');
const mime={'.html':'text/html','.js':'text/javascript','.css':'text/css'};
const id='aaaaaaaaaaaa';
const now=Date.now()/1000;
const preview='<svg xmlns="http://www.w3.org/2000/svg" width="440" height="130"><line x1="4" y1="4" x2="400" y2="20" stroke="black"/></svg>';
const start={name:'PEO',species:[{smiles:'*CCO*'}],repeats:[{id:1,smiles:'*CCO*',junction:1}]};
const task={id,title:'Materials stay visible',status:'running',live:true,started:now,turn_started:now,phase_since:now,
 messages:[],model_events:[],research_sources:{start,steps:0,waiting_for:[],calculations:[]}};
const summary={
 metrics:{title:'Polymer',reference:'matched',chemical_steps:'1',absorptions:'1',attempts:'0'},
 number:'02', numbers:['01','02','03'], question:'Which structure?', calculations:[],commit:'abc12345',
 record:{status:'reported',elapsed_s:73,answer:'A retained product.',turns:[
   {calls:[{id:'x',name:'withdraw_steps',arguments:'{"k":1}',finished_s:51,receipt:{withdrawn:true}}]},
   {calls:[]}],start:{...start,pool:{repeat_units:start.repeats}},final_pool:{},verification:{},
   path:{confirmed:true,steps:[{step:1,title:'Cleavage',call:'a',view:{before:['*CCO*'],after:['*C[CH2]','*[O]']}}]}}
};
const json=(res,status,value)=>{res.writeHead(status,{'Content-Type':'application/json'});res.end(JSON.stringify(value))};
const server=createServer(async(req,res)=>{
 const path=new URL(req.url,'http://localhost').pathname;
 if(path==='/api/studies')return json(res,200,{items:[{number:'01',question:'Blank',metrics:{title:'Second',reference:'control'}},summary]});
 if(path==='/api/studies/02')return json(res,200,summary);
 if(path==='/api/tasks')return json(res,200,[{id,title:task.title,live:task.live,status:task.status}]);
 if(path===`/api/tasks/${id}`)return json(res,200,task);
 if(path==='/api/structures/species.svg'){res.writeHead(200,{'Content-Type':'image/svg+xml'});res.end(preview);return}
 if(path==='/api/materials')return json(res,200,[]);
 if(path.startsWith('/api/'))return json(res,404,{detail:'Unexpected fixture route'});
 if(!path.match(/^\/$|^\/assets\/[\w.-]+$|^\/favicon\.ico$/)){res.writeHead(404);res.end();return}
 const file=join(staticRoot,path==='/'?'index.html':path);
 try{const body=await readFile(file);res.writeHead(200,{'Content-Type':mime[extname(file)]||'application/octet-stream'});res.end(body)}
 catch{res.writeHead(404);res.end()}
});
await new Promise(resolve=>server.listen(0,'127.0.0.1',resolve));
let browser;
try{
 browser=await chromium.launch({executablePath:process.env.CHROMIUM_PATH,headless:true});
 const page=await browser.newPage();
 await page.goto(`http://127.0.0.1:${server.address().port}/?task=${id}`);
 const startBlock=page.locator('.mechanism-start');
 const panel=page.locator('#mechanism-panel');
 const toggle=page.locator('.mechanism-panel-toggle');
 await toggle.click();
 await startBlock.getByRole('button',{name:/查看起始结构/}).waitFor();
 const before=await startBlock.elementHandle();
 const verified={reactants:['*CCO*'],products:['*C[CH2]','*[O]']};
 Object.assign(task,{live:false,status:'reported',finished:now+1,phase:'model_reply',
   research_sources:{...task.research_sources,steps:1,confirmed:true},
   mechanism_steps:[{callId:'abc',n:1,title:'Homolysis',verified}]});
 const row=panel.locator('.mechanism-panel-reaction');
 await row.waitFor();
 await page.waitForFunction(()=>[...document.querySelectorAll('.mechanism-panel img')].every(i=>i.naturalWidth>0));
 assert.equal(await before.evaluate(el=>el.isConnected),true);
 assert.equal(await panel.locator('img').count(),4);
 assert.equal(await row.evaluate(el=>el.scrollWidth<=el.clientWidth),true);
 assert.equal(await page.locator('.rd-panel-source').count(),1);
 await toggle.click();
 await panel.waitFor({state:'hidden'});
 await toggle.click();
 await panel.waitFor();
 console.log('PASS real starting structures remain accessible before and after the retained pathway');

 for(const width of [800,390]){
  await page.setViewportSize({width,height:780});
  await page.reload();
  await toggle.waitFor();
  await page.locator('.rd-panel-source').waitFor();
  assert.equal(await panel.isVisible(),false);
  const dock=await page.locator('.conversation-dock').boundingBox();
  assert.ok(dock.x>=0 && dock.x+dock.width<=width && dock.y+dock.height<=781);
  await toggle.click();
  await row.waitFor();
  await startBlock.locator('summary').click();
  await startBlock.getByRole('button',{name:/查看起始结构/}).waitFor();
  assert.equal(await row.evaluate(el=>el.scrollWidth<=el.clientWidth),true);
  assert.equal(await panel.evaluate(el=>el.scrollWidth<=el.clientWidth),true);
  await toggle.click();
  await panel.waitFor({state:'hidden'});
 }
 console.log('PASS narrow task starts with readable conversation and opens complete structures without horizontal scrolling');
 const writes=[];
 page.on('request',r=>{if(r.method()!=='GET')writes.push(r.method())});
 for(const lang of ['zh','en']){
  await page.evaluate(l=>localStorage.setItem('polymer-language',l),lang);
  for(const width of [1280,800,390,320]){
   await page.setViewportSize({width,height:720});
   await page.goto(`http://127.0.0.1:${server.address().port}/?case=all`);
   await page.locator('.rd-find input').fill('02 structure');
   assert.equal(await page.locator('.rd-entry').count(),1);
   await page.locator('.rd-find input').clear();
   await page.locator('.rd-find select').selectOption({value:'matched'});
   assert.equal(await page.locator('.rd-entry').count(),1);
   assert.equal(await page.locator('.rd-index').evaluate(el=>el.scrollWidth<=el.clientWidth),true);
   await page.locator('.rd-entry').click();
   await page.locator('.rd-review').getByText(summary.metrics.title).waitFor();
   await page.getByText(summary.question).waitFor();
   await page.getByText(summary.record.answer).waitFor();
   if(width>=1100)await panel.waitFor();
   const next=page.locator('.rd-case nav a[href="?case=03"]');
   const box=await next.boundingBox(), control=await toggle.boundingBox();
   assert.ok(box.x+box.width<=control.x,`Navigation overlaps at ${width}px in ${lang}`);
   await next.click({trial:true,timeout:3500});
   assert.equal(await page.locator('.rd-case nav select').inputValue(),'02');
   assert.equal(await page.locator('.rd-case').evaluate(el=>el.scrollWidth<=el.clientWidth),true);
   assert.equal(await page.locator('.rd-case nav').evaluate(el=>el.scrollWidth<=el.clientWidth),true);
   await page.locator('.rd-case>details>summary').click();
   await page.getByText(/withdraw_steps/).waitFor();
   await page.locator('.rd-case nav a[href="?case=01"]').click({trial:true,timeout:3500});
  }
 }
 assert.deepEqual(writes,[]);
 console.log('PASS study reader presents original answers and withdrawals with unobstructed read-only navigation');
}finally{await browser?.close();await new Promise(resolve=>server.close(resolve))}
