import assert from 'node:assert/strict';
import {createServer} from 'node:http';
import {createReadStream,existsSync} from 'node:fs';
import {fileURLToPath} from 'node:url';
import path from 'node:path';
import {chromium} from 'playwright-core';

const root=fileURLToPath(new URL('../polymer_pathway_ui/static/',import.meta.url));
const mime={'.html':'text/html','.js':'text/javascript','.css':'text/css','.woff2':'font/woff2','.ttf':'font/ttf'};
const server=createServer((req,res)=>{
 const pathname=decodeURIComponent(new URL(req.url,'http://localhost').pathname);
 const file=path.resolve(root,'.'+(pathname==='/'?'/index.html':pathname));
 if(!file.startsWith(root)||!existsSync(file)){res.writeHead(404).end();return}
 res.setHeader('Content-Type',mime[path.extname(file)]||'application/octet-stream');createReadStream(file).pipe(res);
});
if(!process.env.PAGENT_TEST_ORIGIN)await new Promise(resolve=>server.listen(0,'127.0.0.1',resolve));
const origin=process.env.PAGENT_TEST_ORIGIN||`http://127.0.0.1:${server.address().port}`;
const browser=await chromium.launch({headless:true,executablePath:process.env.PAGENT_CHROMIUM||undefined});

const id='111111cccccc',time=Date.now()/1000-50;
const conversation=(tag)=>Array.from({length:10},(_,n)=>({role:n%2?'assistant':'user',content:`${tag}历史 ${n}：这里是一段供向上滚动阅读的聊天记录。`,created_at:time+n}));
for(const width of [1440,390]){
 let state={id,title:'对话顺序测试',status:'reported',live:false,started:time,turn_started:time+8,messages:conversation('原有'),model_events:[]};
 const ctx=await browser.newContext({viewport:{width,height:820}});
 try{
 const page=await ctx.newPage(),errs=[];
 page.on('pageerror',e=>errs.push(e.message));
 await page.route('**/api/**',async route=>{
  const req=route.request(),url=new URL(req.url());
  let result=[];
  if(url.pathname===`/api/tasks/${id}`)result=state;
  else if(url.pathname==='/api/tasks')result=[state];
  else if(url.pathname===`/api/tasks/${id}/message`&&req.method()==='POST'){
   const t=time+25;
   state={...state,started:t,turn_started:t,phase:'model_reply',phase_since:t,live:true,status:'running',
    messages:[...state.messages,{role:'user',content:req.postDataJSON().text,created_at:t}],
    model_events:[{kind:'model_start',turn:'a',time:t+1},{kind:'model_text',turn:'a',time:t+2,text:'正在回答'}]};
   result={id,status:'running'};
  }
  await route.fulfill({status:200,json:result});
 });
 await page.goto(origin+'?task='+id);
 const box=page.locator('.conversation-dock textarea');
 const convo=page.locator('.task-conversation .model-activity');
 const endNear=()=>page.waitForFunction(()=>{
  const tail=document.querySelector('.conversation-end'),dock=document.querySelector('.conversation-dock');
  if(!tail||!dock)return false;
  const gap=dock.getBoundingClientRect().top-tail.getBoundingClientRect().bottom;
  return gap>=0&&gap<35;
 });
 await convo.getByText('原有历史 9：这里是一段供向上滚动阅读的聊天记录。').waitFor();
 const type='先说明你的判断，再去核对。';
 await box.focus();
 await page.keyboard.insertText(type);
 await box.press('Enter');
 await convo.getByText('正在回答',{exact:true}).waitFor();
 await endNear();
 assert.equal(await box.inputValue(),'');
 assert.equal(await box.evaluate(e=>e===document.activeElement),true);
 assert.equal(await convo.getByText(type,{exact:true}).count(),1);
 const long='这是同一条正在增长的回复。\n\n'.repeat(21)+'回复继续显示';
 state={...state,model_events:[state.model_events[0],{...state.model_events[1],text:long}]};
 await convo.getByText('回复继续显示',{exact:true}).waitFor();
 await endNear();
 await page.mouse.move(width-50,Math.round(820*.55));
 await page.mouse.wheel(0,-420);
 await page.waitForFunction(()=>document.querySelector('.conversation-end').getBoundingClientRect().bottom>window.innerHeight+100);
 const before=await page.evaluate(()=>window.scrollY);
 const t=state.started;
 state={...state,model_events:[...state.model_events,{kind:'model_complete',turn:'a',time:t+3,text:long},
  {kind:'tool_start',tool:'verify_step',call_id:'tool-1',time:t+4,arguments:{step_summary:'核对步骤'}},
  {kind:'tool_end',tool:'verify_step',call_id:'tool-1',time:t+5,result:{status:'rejected',reason:'No enumerated event has those bond changes or products'}},
  {kind:'model_start',turn:'b',time:t+6},{kind:'model_text',turn:'b',time:t+7,text:'继续说明核对结果'}]};
 await convo.getByText('规则未匹配',{exact:true}).waitFor();
 await convo.getByText('继续说明核对结果',{exact:true}).waitFor();
 assert.ok(Math.abs(await page.evaluate(()=>window.scrollY)-before)<4,'a new tool and reply moved a reader browsing older content');
 const ordered=await convo.evaluate(node=>[...node.querySelectorAll('.user-message,.legacy-reply,.verify-step-card')].map(e=>e.textContent));
 assert.ok(ordered.findIndex(s=>s.includes(type))<ordered.findIndex(s=>s.includes('回复继续显示')));
 assert.ok(ordered.findIndex(s=>s.includes('回复继续显示'))<ordered.findIndex(s=>s.includes('核对步骤')));
 assert.ok(ordered.findIndex(s=>s.includes('核对步骤'))<ordered.findIndex(s=>s.includes('继续说明核对结果')));
 // The tool card and streamed reply can grow while the reader is scrolled up.
 const distance=await page.evaluate(()=>document.scrollingElement.scrollHeight-window.innerHeight-window.scrollY);
 await page.mouse.wheel(0,distance);
 await page.waitForFunction(()=>document.querySelector('.conversation-end').getBoundingClientRect().bottom<=document.querySelector('.conversation-dock').getBoundingClientRect().top+20);
 state={...state,status:'reported',live:false,messages:[...state.messages,{role:'assistant',content:'最终答复',created_at:t+9,activity_turn:'b'}],
  model_events:[...state.model_events,{kind:'model_complete',turn:'b',time:t+8,text:'最终答复'}]};
 await convo.getByText('最终答复',{exact:true}).waitFor();
 await endNear();
 assert.equal(await convo.getByText('最终答复',{exact:true}).count(),1);
 assert.equal(await page.locator('.task-conversation .model-activity').count(),1);
 assert.equal(await box.isEditable(),true);
 assert.deepEqual(errs,[]);
 console.log(`PASS send, same-row streaming, ordered tool output, mouse scroll, no duplicate final reply (${width}px)`);
 }finally{await ctx.close()}
}
await browser.close();
if(server.listening)await new Promise(resolve=>server.close(resolve));
