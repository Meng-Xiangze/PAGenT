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
}finally{await browser?.close();await new Promise(resolve=>server.close(resolve))}
