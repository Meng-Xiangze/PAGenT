// Render the real activity component without launching a browser or a model.
import assert from 'node:assert/strict';
import React from 'react';
import {renderToStaticMarkup} from 'react-dom/server';
import {createServer} from 'vite';

const vite=await createServer({server:{middlewareMode:true},appType:'custom',logLevel:'error',optimizeDeps:{noDiscovery:true,include:[]}});
try{
 const {default:ModelActivity}=await vite.ssrLoadModule('/src/ModelActivity.tsx');
 const {activityRecords,toolName}=await vite.ssrLoadModule('/src/activity.ts');
 const {friendlyError,disconnectedMessage}=await vite.ssrLoadModule('/src/errors.ts');
 const {presentReply,taskTiming}=await vite.ssrLoadModule('/src/presentation.ts');
 const now=100;
 const events=[
  {kind:'model_start',turn:'first',time:1,thinking:false},
  {kind:'model_text',turn:'first',time:2,text:'unfinished fragment'},
  {kind:'model_interrupted',turn:'first',time:3},
  {kind:'model_start',turn:'retry',time:5,thinking:false},
  {kind:'model_text',turn:'retry',time:6,text:'finished answer'},
  {kind:'model_end',turn:'retry',time:7},
 ];
 assert.equal(activityRecords(events)[0].state,'interrupted');
 const task={live:false,status:'reported',started:5,turn_started:1,model_events:events,messages:[]};
 const html=renderToStaticMarkup(React.createElement(ModelActivity,{task,lang:'zh',clock:now,compact:true}));
 assert.match(html,/<details class="model-text interrupted-output"><summary>未完成的输出<\/summary>/);
 assert.match(html,/unfinished fragment/);assert.match(html,/finished answer/);
 const en=renderToStaticMarkup(React.createElement(ModelActivity,{task,lang:'en',clock:now,compact:true}));
 assert.match(en,/<summary>Interrupted output<\/summary>/);

 const toolEvents=[
  {kind:'model_start',turn:'tool-turn',time:10,thinking:true},
  {kind:'model_text',turn:'tool-turn',time:11,text:'private tool-call guess'},
  {kind:'model_tool_preparing',turn:'tool-turn',time:12,tool:'catalog'},
  {kind:'model_end',turn:'tool-turn',time:13,tools:['catalog']},
  {kind:'model_start',turn:'final-turn',time:14,thinking:false},
  {kind:'model_complete',turn:'final-turn',time:15,text:'Verified final answer',tools:[]},
 ];
 const toolRows=activityRecords(toolEvents);
 assert.equal(toolRows[0].text,'');assert.equal(toolRows[0].pendingTool,'catalog');
 const toolHtml=renderToStaticMarkup(React.createElement(ModelActivity,{task:{...task,started:10,turn_started:10,model_events:toolEvents},lang:'en',clock:now}));
 assert.doesNotMatch(toolHtml,/private tool-call guess/);assert.match(toolHtml,/Verified final answer/);
 const earlyToolHtml=renderToStaticMarkup(React.createElement(ModelActivity,{task:{...task,live:true,started:10,turn_started:10,phase:'model_tool_preparing',model_events:toolEvents.slice(0,3)},lang:'en',clock:14}));
 assert.doesNotMatch(earlyToolHtml,/private tool-call guess/);
 const completeTool=activityRecords([{kind:'model_start',turn:'t',time:20},{kind:'model_complete',turn:'t',time:21,text:'another tool-call guess',tools:['catalog']}]);
 assert.equal(completeTool[0].text,'');assert.equal(completeTool[0].pendingTool,'catalog');
 const drawingEvent={kind:'tool_end',time:22,tool:'propose_drawing_edit',call_id:'drawing',awaiting_user:true,result:{status:'drawing_proposed'}};
 assert.equal(activityRecords([drawingEvent])[0].state,'complete');
 const adoptedDrawing=renderToStaticMarkup(React.createElement(ModelActivity,{task:{...task,started:20,turn_started:20,status:'drawing_working',model_events:[drawingEvent]},lang:'zh',clock:now,compact:true}));
 assert.match(adoptedDrawing,/结构修改草稿已生成/);assert.doesNotMatch(adoptedDrawing,/等待确认|请核对后继续/);
 const drawingEn=renderToStaticMarkup(React.createElement(ModelActivity,{task:{...task,started:20,turn_started:20,status:'drawing_working',model_events:[drawingEvent]},lang:'en',clock:now,compact:true}));
 assert.match(drawingEn,/structure edit draft was generated/);assert.doesNotMatch(drawingEn,/Awaiting input|Ready for your review/);
 assert.equal(activityRecords([{...drawingEvent,tool:'request_user_decision'}])[0].state,'waiting');
 const appliedDrawing=renderToStaticMarkup(React.createElement(ModelActivity,{task:{...task,started:20,turn_started:20,status:'drawing_working',model_events:[{...drawingEvent,result:{status:'drawing_working'}}]},lang:'zh',clock:now,compact:true}));
 assert.match(appliedDrawing,/画布已更新/);assert.doesNotMatch(appliedDrawing,/等待确认|请核对后继续|草稿已生成/);
 const preparingEvents=[{kind:'model_start',turn:'reply',time:80,thinking:true},{kind:'model_reasoning',turn:'reply',time:90,text:'A real reasoning update'},{kind:'model_reply_preparing',turn:'reply',time:96}];
 assert.equal(activityRecords(preparingEvents)[0].replyPreparing,true);
 const preparing=renderToStaticMarkup(React.createElement(ModelActivity,{task:{...task,live:true,started:80,turn_started:80,phase:'model_reply',phase_since:95,model_events:preparingEvents},lang:'zh',clock:100}));
 assert.match(preparing,/正在整理回复/);assert.match(preparing,/>5s</);assert.doesNotMatch(preparing,/正在思考/);

 const raw='结果：`photons=0`。';
 const dedupTask={...task,started:1,turn_started:1,model_events:[{kind:'model_start',turn:'p',time:1},{kind:'model_text',turn:'p',time:2,text:raw},{kind:'model_end',turn:'p',time:3}],messages:[{role:'assistant',content:'结果：未吸光。',created_at:4}],response:{report:'结果：未吸光。'}};
 const dedup=renderToStaticMarkup(React.createElement(ModelActivity,{task:dedupTask,lang:'zh',clock:now}));
 assert.equal((dedup.match(/未吸光/g)||[]).length,1);assert.doesNotMatch(dedup,/photons/);
 const userInput=renderToStaticMarkup(React.createElement(ModelActivity,{task:{...task,model_events:[],messages:[{role:'user',content:'输入 photons=0',created_at:1}]},lang:'zh',clock:now}));
 assert.match(userInput,/输入 photons=0/);
 assert.equal(presentReply('`photons=0`、photons=2、max_photons=0、max_photons=3','zh'),'未吸光、吸光2次、不涉及光照、最多 3 个光子');
 assert.equal(presentReply('photons=0; photons=2; max_photons=0; max_photons=3','en'),'No photon absorbed; 2 photon absorption(s); no light; up to 3 photons');
 const code='文字 `photons=0`\n```python\nphotons=0\n```\n    max_photons=2\n``photons=1``';
 assert.equal(presentReply(code,'zh'),'文字 未吸光\n```python\nphotons=0\n```\n    max_photons=2\n``photons=1``');
 const proposalTask={...task,status:'drawing_proposed',started:1,turn_started:1,model_events:[],drawing_proposal:{explanation:'建议 `photons=0`'},messages:[{role:'assistant',content:'建议 未吸光',created_at:2}]};
 const proposalHtml=renderToStaticMarkup(React.createElement(ModelActivity,{task:proposalTask,lang:'zh',clock:now,compact:true}));
 assert.equal((proposalHtml.match(/建议 未吸光/g)||[]).length,1);assert.doesNotMatch(proposalHtml,/结构修改草稿已生成/);
 const proposalFallback=renderToStaticMarkup(React.createElement(ModelActivity,{task:{...proposalTask,messages:[]},lang:'zh',clock:now,compact:true}));
 assert.match(proposalFallback,/结构修改草稿已生成/);assert.match(proposalFallback,/建议 未吸光/);
 assert.equal(toolName('inspect_structure',true),'inspect_structure');assert.equal(toolName('use_drawn_structure',false),'use_drawn_structure');
 const failedTool=activityRecords([{kind:'tool_start',time:30,tool:'build_search_task',call_id:'bad',arguments:{material:'PET',path_count:1}},{kind:'tool_error',time:31,tool:'build_search_task',call_id:'bad',error:'missing target'},{kind:'tool_start',time:32,tool:'build_search_task',call_id:'retry',arguments:{material:'PET',target_smiles:'O=C(O)c1ccc(C(=O)O)cc1'}},{kind:'tool_end',time:33,tool:'build_search_task',call_id:'retry',result:{validated:true}}]);
 assert.equal(failedTool[0].state,'error');assert.equal(failedTool[0].error,'missing target');assert.equal(failedTool[1].state,'complete');assert.equal(failedTool[0].tool,'build_search_task');
 const duplicateThinking=activityRecords([{kind:'model_start',turn:'a',time:40,thinking:true},{kind:'model_reasoning',turn:'a',time:41,text:'same thought'},{kind:'model_end',turn:'a',time:42,tools:[]},{kind:'model_start',turn:'b',time:43,thinking:true},{kind:'model_reasoning',turn:'b',time:44,text:'same thought'},{kind:'model_end',turn:'b',time:45,tools:[]}]);
 assert.equal(duplicateThinking.filter(row=>row.type==='model').length,1);
 const failedRow=renderToStaticMarkup(React.createElement(ModelActivity,{task:{...task,started:30,turn_started:30,model_events:[{kind:'tool_error',time:31,tool:'build_search_task',call_id:'bad',arguments:{material:'PET'},error:'missing target'}],messages:[]},lang:'en',clock:now,compact:true}));
 assert.match(failedRow,/build_search_task/);assert.match(failedRow,/missing target/);assert.match(failedRow,/Failed/);
 assert.deepEqual(taskTiming({live:true,phase:'model_reply',started:90,progress:{total_elapsed_seconds:800,time:10}},100),{kind:'turn',seconds:10});
 assert.deepEqual(taskTiming({live:true,phase:'model_reply',started:90,progress:{total_elapsed_seconds:800,time:10}},103),{kind:'turn',seconds:13});
 assert.deepEqual(taskTiming({live:true,phase:'search',started:90,phase_since:94,progress:{total_elapsed_seconds:42,time:98}},100),{kind:'search',seconds:44});
 assert.deepEqual(taskTiming({live:false,elapsed_seconds:7,progress:{total_elapsed_seconds:800,time:10}},100),{kind:'turn',seconds:7});

 const history={...task,turn_started:5,model_events:[],messages:[{role:'user',content:'First request',created_at:1},{role:'assistant',content:'First question',created_at:2},{role:'user',content:'Follow-up',created_at:6}]};
 const conversation=renderToStaticMarkup(React.createElement(ModelActivity,{task:history,lang:'en',clock:now,compact:true}));
 assert.match(conversation,/First request/);assert.match(conversation,/First question/);assert.match(conversation,/Follow-up/);

 const waiting={...task,live:true,started:1,turn_started:1,phase:'model_reply',phase_since:1,model_events:events.slice(0,2)};
 const stalled=renderToStaticMarkup(React.createElement(ModelActivity,{task:waiting,lang:'en',clock:now}));
 assert.match(stalled,/No new output yet/);
 const disconnected=renderToStaticMarkup(React.createElement(ModelActivity,{task:waiting,lang:'en',clock:now,connectionLost:true}));
 assert.doesNotMatch(disconnected,/is-streaming|No new output yet/);
 assert.match(disconnectedMessage(true),/默认配置运行 python PAGenT\.py.*自定义配置.*终端/);
 assert.match(disconnectedMessage(false),/default settings.*python PAGenT\.py.*custom settings.*terminal/);

 const failed=renderToStaticMarkup(React.createElement(ModelActivity,{task:{...task,error:'private/path and token'},lang:'en',clock:now}));
 assert.match(failed,/The operation did not finish/);assert.doesNotMatch(failed,/private\/path|token/);
 const scope='More than two formal unpaired electrons in one connected component';
 assert.match(friendlyError(scope,true),/真实续链后同一连通结构超过两个形式未配对电子/);
 assert.match(friendlyError(scope,false),/real continuation.*more than two formal unpaired electrons/);
 assert.match(friendlyError('Unsupported element: R',true),/续链端点未能正确读取/);
 assert.match(friendlyError('Editor atom records differ from the drawing at a10',false),/canvas and saved structure are out of sync/);
 assert.match(friendlyError('Invalid continuation ports: a10',true),/续链连接引用了已移除的端点/);
 const candidate='Oxidation first, then chain cleavage.';
 const proposalEvent={kind:'tool_start',time:20,tool:'verify_step',call_id:'proposal',arguments:{route_hypothesis:candidate}};
 const planHtml=renderToStaticMarkup(React.createElement(ModelActivity,{task:{...task,live:true,started:20,turn_started:20,phase:'tool',model_events:[proposalEvent],messages:[]},lang:'en',clock:25,compact:true}));
 assert.match(planHtml,/<strong>Candidate route: <\/strong>Oxidation first, then chain cleavage\./);
 console.log('PASS reply projection and deduplication, tool labels, timers, proposal history, interrupted output, status, and localized errors');
}finally{await vite.close()}
