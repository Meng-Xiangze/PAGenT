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
const job={mode:'paths',target:{name:'Ethanol',smiles:'CCO'},conditions:{allow_thermal:true,max_photons:0},constraints:{},search:{depth:8,budget:100,stop_after_paths:1}};
const material={name:'Verified starting structure',structure_sha256:'fixture',description:'A confirmed test structure',assumptions:[]};
const preview=[{svg:'<svg xmlns="http://www.w3.org/2000/svg" width="80" height="40" aria-label="Fixture structure SVG"><line x1="4" y1="4" x2="40" y2="20" stroke="black"/></svg>'}];
let task={id,title:'Materials stay visible',status:'structure_ready',structure_pending:true,live:false,started:now,turn_started:now,phase_since:now,messages:[],model_events:[],material_draft:material,material_preview:preview};
const json=(res,status,value)=>{res.writeHead(status,{'Content-Type':'application/json'});res.end(JSON.stringify(value))};
const server=createServer(async(req,res)=>{
 const path=new URL(req.url,'http://localhost').pathname;
 if(path==='/api/tasks')return json(res,200,[{id,title:task.title,live:task.live,status:task.status}]);
 if(path===`/api/tasks/${id}`)return json(res,200,task);
 if(['/api/materials','/api/examples'].includes(path))return json(res,200,[]);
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
 const card=page.getByRole('region',{name:'研究结构',exact:true});
 const svg=card.locator('svg[aria-label="Fixture structure SVG"]');
 await svg.waitFor({state:'visible'});
 const oldNode=await card.elementHandle();
 task={...task,live:true,status:'running',structure_pending:false,phase:'model_tool_preparing',active_tool:'build_search_task'};
 await page.getByText(/准备.*build_search_task/).waitFor();
 assert.equal(await svg.isVisible(),true);
 task={...task,job,phase:'search',active_tool:'search_paths',model_events:[{time:now+1,kind:'tool_start',tool:'search_paths',call_id:'call_one'}]};
 await page.locator('[aria-label="search_paths"]').waitFor();
 assert.equal(await svg.isVisible(),true);
 assert.equal(await oldNode.evaluate(node=>node.isConnected),true);
 task={...task,live:false,status:'reported',phase:'model_reply'};
 await page.waitForFunction(()=>!document.querySelector('main.task-page').classList.contains('work-in-main'));
 assert.equal(await svg.isVisible(),true);
 assert.equal(await card.count(),1);
 assert.equal(await oldNode.evaluate(node=>node.isConnected),true);
 console.log('PASS one expanded material preview survives preparation, job creation, active search and completion');

 // Tall fixture keeps both the main column and the stacked conversation scrollable.
 task={...task,material_preview:Array.from({length:22},()=>({...preview[0],svg:preview[0].svg.replace('height="40"','height="120"')}))};
 await page.setViewportSize({width:1360,height:820});
 await svg.first().waitFor({state:'visible'});
 await page.waitForFunction(()=>document.documentElement.scrollHeight>window.innerHeight+600);
 const header=page.locator('.task-sticky-header');
 assert.equal(await header.locator('.task-heading').count(),1);
 assert.equal(await header.locator('.progress-strip').count(),1);
 assert.equal(await header.getByRole('button',{name:'对话',exact:true}).count(),1);
 assert.equal(await header.locator('.material-card').count(),0);
 await page.evaluate(()=>window.scrollTo(0,650));
 await page.waitForFunction(()=>window.scrollY>=640);
 const dock=page.locator('.conversation-dock');
 assert.equal(await page.locator('.sidebar-bottom .local').count(),0);
 assert.equal(await dock.locator('textarea').count(),1);
 assert.equal(await dock.locator('.conversation-label,.composer-hint').count(),0);
 const dockBox=await dock.boundingBox();
 assert.ok(Math.abs(dockBox.y+dockBox.height-820)<1);
 assert.equal(await dock.evaluate(el=>el.parentElement.style.getPropertyValue('--task-composer-height')),Math.round(dockBox.height)+'px');
 const pinned=await header.boundingBox();
 assert.equal(Math.round(pinned.y),61);
 assert.equal(Math.round((await page.locator('.workspace>.topbar').boundingBox()).y),0);
 const dialogue=page.locator('#research-dialogue');
 assert.ok((await dialogue.boundingBox()).y+1>=pinned.y+pinned.height);
 await header.getByRole('button',{name:'重命名',exact:true}).click();
 const modal=page.locator('.modal-backdrop');
 await modal.waitFor({state:'visible'});
 assert.equal(await dock.isVisible(),false);
 assert.equal(await page.evaluate(()=>!!document.elementFromPoint(750,80)?.closest('.modal-backdrop')),true);
 await page.keyboard.press('Escape');
 await modal.waitFor({state:'hidden'});
 assert.equal(await dock.isVisible(),true);

 await page.setViewportSize({width:1000,height:820});
 await page.emulateMedia({reducedMotion:'reduce'});
 await header.getByRole('button',{name:'对话',exact:true}).click();
 await page.waitForFunction(()=>{
   const header=document.querySelector('.task-sticky-header').getBoundingClientRect();
   const dialogue=document.querySelector('#research-dialogue').getBoundingClientRect();
   return dialogue.top>=header.bottom && dialogue.top<window.innerHeight;
 });
 await page.setViewportSize({width:390,height:780});
 await page.evaluate(()=>window.scrollTo(0,660));
 assert.equal(await header.evaluate(el=>getComputedStyle(el).position),'static');
 assert.ok((await header.boundingBox()).y<0);
 const mobileDock=await dock.boundingBox();
 assert.ok(Math.abs(mobileDock.y+mobileDock.height-780)<1);
 assert.ok(mobileDock.x>=0 && mobileDock.x+mobileDock.width<=390);
 await page.goto(`http://127.0.0.1:${server.address().port}/`);
 assert.equal(await page.locator('.conversation-dock').count(),0);
 console.log('PASS desktop task header stays above results and conversation but below modals; mobile scroll remains unobstructed');
}finally{await browser?.close();await new Promise(resolve=>server.close(resolve))}
