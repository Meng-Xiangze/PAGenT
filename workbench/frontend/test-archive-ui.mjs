// Isolated browser regression for archive and restore; no live API or user data.
import assert from 'node:assert/strict';
import {createServer} from 'node:http';
import {readFile} from 'node:fs/promises';
import {dirname,extname,join} from 'node:path';
import {fileURLToPath} from 'node:url';
import {chromium} from 'playwright-core';

const root=join(dirname(fileURLToPath(import.meta.url)),'../polymer_pathway_ui/static');
const MIME={'.html':'text/html','.js':'text/javascript','.css':'text/css'};
const A='aaaaaaaaaaaa',B='bbbbbbbbbbbb';
let nextList,mutations=[];
const state=new Map([A,B].map((id,i)=>[id,{id,title:i?'Running chat':'Archive me',archived:false,created:1700000000,status:i?'running':'reported',live:!!i,messages:[],model_events:[]}]));
const headers={'Content-Type':'application/json'};
const json=(res,status,value)=>{res.writeHead(status,headers);res.end(JSON.stringify(value))};
const server=createServer(async(req,res)=>{
 const path=new URL(req.url,'http://localhost').pathname;
 if(path==='/api/tasks'){
  const snapshot=[...state.values()];
  if(nextList){const pending=nextList;nextList=null;pending.started();await pending.release}
  return json(res,200,snapshot);
 }
 const target=path.match(/^\/api\/tasks\/([a-f0-9]+)(\/archive)?$/);
 if(target&&state.has(target[1])){
  const row=state.get(target[1]);
  if(req.method==='GET')return json(res,200,row);
  if(req.method==='PATCH'&&target[2]){
   let raw='';for await(const chunk of req)raw+=chunk;
   const changes=JSON.parse(raw);
   if(changes.archived&&row.live)return json(res,409,{detail:'Stop and save first'});
   const updated={...row,...changes,archived_at:changes.archived?1700000001:null};
   state.set(row.id,updated);mutations.push([row.id,changes]);
   return json(res,200,updated);
  }
 }
 if(['/api/materials','/api/examples'].includes(path))return json(res,200,[]);
 if(path.startsWith('/api/'))return json(res,404,{detail:'Fixture route missing'});
 if(!path.match(/^\/$|^\/assets\/[\w.-]+$|^\/favicon\.ico$/)){res.writeHead(404);res.end();return}
 const file=join(root,path==='/'?'index.html':path);
 try{const body=await readFile(file);res.writeHead(200,{'Content-Type':MIME[extname(file)]||'application/octet-stream'});res.end(body)}
 catch{res.writeHead(404);res.end()}
});
await new Promise(resolve=>server.listen(0,'127.0.0.1',resolve));
let browser,release;
try{
 browser=await chromium.launch({executablePath:process.env.CHROMIUM_PATH,headless:true});
 const page=await browser.newPage({viewport:{width:1350,height:820}});
 let confirmations=0;
 page.on('dialog',async dialog=>{confirmations++;await dialog.dismiss()});
 await page.goto(`http://127.0.0.1:${server.address().port}`);
 const recent=page.locator('.recent-tasks');
 const open=recent.getByRole('button',{name:'Archive me',exact:true});
 const archive=recent.getByRole('button',{name:'归档: Archive me',exact:true});
 await open.click();
 await page.getByRole('heading',{name:'Archive me',exact:true}).waitFor();
 assert.equal(await recent.getByRole('button',{name:'归档: Running chat',exact:true}).isDisabled(),true);
 await open.focus();
 await page.keyboard.press('Tab');
 assert.equal(await page.evaluate(()=>document.activeElement.getAttribute('aria-label')),'归档: Archive me');
 assert.equal(await archive.evaluate(button=>getComputedStyle(button).opacity),'1');
 // Simulate a stale list requested just before the PATCH response.
 const started=Promise.withResolvers();
 const deferred=Promise.withResolvers();release=deferred.resolve;
 nextList={started:started.resolve,release:deferred.promise};
 await started.promise;
 const response=page.waitForResponse(res=>res.request().method()==='PATCH'&&res.status()===200);
 await page.keyboard.press('Enter');await response;
 release();
 await page.waitForURL(/view=archive/);
 await page.getByRole('textbox',{name:'检索对话标题'}).waitFor();
 assert.equal(await page.getByRole('heading',{name:'已归档',exact:true}).count(),0);
 assert.equal(await page.getByText(/^归档保留消息/).count(),0);
 const restore=page.getByRole('button',{name:'取消归档: Archive me',exact:true});
 await restore.waitFor();
 const archivedRow=page.locator('li.archived-chat-row');
 assert.equal(await archivedRow.count(),1);
 assert.equal(await archivedRow.locator('svg,.status').count(),0);
 assert.equal(await archivedRow.getByRole('button',{name:'Archive me',exact:true}).count(),1);
 assert.match(await archivedRow.locator('time').innerText(),/2023年11月1[45]日/);
 await page.setViewportSize({width:390,height:820});
 const rowBox=await archivedRow.boundingBox();
 assert.ok(rowBox.x+rowBox.width<=390);
 await page.setViewportSize({width:1350,height:820});
 assert.equal(await open.count(),0);
 assert.equal(await page.getByRole('button',{name:'删除',exact:true}).count(),0);
 await page.goBack();await page.waitForURL(new RegExp(`task=${A}`));
 await page.getByRole('button',{name:'恢复对话',exact:true}).waitFor();
 await page.goForward();await restore.click();
 await page.getByText('还没有归档的对话。').waitFor();
 await open.waitFor();assert.equal(await restore.count(),0);
 assert.deepEqual(mutations,[[A,{archived:true}],[A,{archived:false}]]);
 assert.equal(confirmations,0);
 await page.getByRole('button',{name:/^任务历史/}).click();
 await page.getByRole('heading',{name:'任务历史',exact:true}).waitFor();
 assert.equal(await page.locator('.page-heading button').count(),1);
 console.log('PASS archive and restore, stale refresh, running guard, Back/Forward, and History import');
}finally{
 release?.();await browser?.close();await new Promise(resolve=>server.close(resolve));
}
