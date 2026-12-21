// Render the real activity component without launching a browser or a model.
import assert from 'node:assert/strict';
import React from 'react';
import {renderToStaticMarkup} from 'react-dom/server';
import {createServer} from 'vite';

const vite=await createServer({server:{middlewareMode:true},appType:'custom',logLevel:'error',optimizeDeps:{noDiscovery:true,include:[]}});
try{
 const {default:ModelActivity}=await vite.ssrLoadModule('/src/ModelActivity.tsx');
 const {activityRecords,activityTimeline,activityKey,formatEventDuration,toolName}=await vite.ssrLoadModule('/src/activity.ts');
 const {friendlyError,disconnectedMessage}=await vite.ssrLoadModule('/src/errors.ts');
 const {lightLabel,presentReply,taskTiming}=await vite.ssrLoadModule('/src/presentation.ts');
 assert.deepEqual([undefined,0,null,1,2].map(n=>lightLabel(n,'en')),['Unspecified','Dark','Open illumination','Up to 1 photon','Up to 2 photons']);
 assert.deepEqual([undefined,0,null,2].map(n=>lightLabel(n,'zh')),['未指定光照','无光','光照','最多 2 个光子']);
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
 assert.match(html,/<details class="model-text interrupted-output"><summary>未完成的输出<span class="activity-duration">1s<\/span><\/summary>/);
 assert.match(html,/unfinished fragment/);assert.match(html,/finished answer/);
 const en=renderToStaticMarkup(React.createElement(ModelActivity,{task,lang:'en',clock:now,compact:true}));
 assert.match(en,/<summary>Interrupted output<span class="activity-duration">1s<\/span><\/summary>/);
 assert.equal(formatEventDuration(8.4),'8.4s');
 assert.equal(formatEventDuration(42),'42s');
 assert.equal(formatEventDuration(192),'3m 12s');
 assert.equal(formatEventDuration(3903),'1h 05m 03s');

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
 assert.equal(toolName('inspect_structure',true),'查看结构');assert.equal(toolName('use_drawn_structure',false),'Use the drawing');
 assert.equal(toolName('report_infeasible',true),'报告无法完成');assert.equal(toolName('report_infeasible',false),'Report not achievable');
 const failedTool=activityRecords([{kind:'tool_start',time:30,tool:'build_search_task',call_id:'bad',arguments:{material:'PET',path_count:1}},{kind:'tool_error',time:31,tool:'build_search_task',call_id:'bad',error:'missing target'},{kind:'tool_start',time:32,tool:'build_search_task',call_id:'retry',arguments:{material:'PET',target_smiles:'O=C(O)c1ccc(C(=O)O)cc1'}},{kind:'tool_end',time:33,tool:'build_search_task',call_id:'retry',result:{validated:true}}]);
 assert.equal(failedTool[0].state,'error');assert.equal(failedTool[0].error,'missing target');assert.equal(failedTool[1].state,'complete');assert.equal(failedTool[0].tool,'build_search_task');
 const duplicateThinking=activityRecords([{kind:'model_start',turn:'a',time:40,thinking:true},{kind:'model_reasoning',turn:'a',time:41,text:'same thought'},{kind:'model_end',turn:'a',time:42,tools:[]},{kind:'model_start',turn:'b',time:43,thinking:true},{kind:'model_reasoning',turn:'b',time:44,text:'same thought'},{kind:'model_end',turn:'b',time:45,tools:[]}]);
 assert.equal(duplicateThinking.filter(row=>row.type==='model').length,2);
 const failedRow=renderToStaticMarkup(React.createElement(ModelActivity,{task:{...task,started:30,turn_started:30,model_events:[{kind:'tool_error',time:31,tool:'build_search_task',call_id:'bad',arguments:{material:'PET'},error:'missing target'}],messages:[]},lang:'en',clock:now,compact:true}));
 assert.match(failedRow,/Build search task/);assert.match(failedRow,/missing target/);assert.match(failedRow,/Failed/);assert.doesNotMatch(failedRow,/build_search_task/);
 assert.deepEqual(taskTiming({live:true,phase:'model_reply',started:90,progress:{total_elapsed_seconds:800,time:10}},100),{kind:'turn',seconds:10});
 assert.deepEqual(taskTiming({live:true,phase:'model_reply',started:90,progress:{total_elapsed_seconds:800,time:10}},103),{kind:'turn',seconds:13});
 assert.deepEqual(taskTiming({live:true,phase:'search',started:90,phase_since:94,progress:{total_elapsed_seconds:42,time:98}},100),{kind:'search',seconds:44});
 assert.deepEqual(taskTiming({live:false,elapsed_seconds:7,progress:{total_elapsed_seconds:800,time:10}},100),{kind:'turn',seconds:7});

 const history={...task,turn_started:5,model_events:[],messages:[{role:'user',content:'First request',created_at:1},{role:'assistant',content:'First question',created_at:2},{role:'user',content:'Follow-up',created_at:6}]};
 const conversation=renderToStaticMarkup(React.createElement(ModelActivity,{task:history,lang:'en',clock:now,compact:true}));
 assert.match(conversation,/First request/);assert.match(conversation,/First question/);assert.match(conversation,/Follow-up/);
 const mixedEvents=[
  {kind:'model_start',turn:'first-model',time:11,thinking:true},
  {kind:'model_reasoning',turn:'first-model',time:12,text:'Read evidence'},
  {kind:'model_end',turn:'first-model',time:13,tools:['lookup_earlier']},
  {kind:'tool_start',call_id:'earlier',tool:'lookup_earlier',time:14},
  {kind:'tool_end',call_id:'earlier',tool:'lookup_earlier',time:15},
  {kind:'model_start',turn:'first-reply',time:16},
  {kind:'model_text',turn:'first-reply',time:17,text:'Repeated reply'},
  {kind:'model_end',turn:'first-reply',time:18},
  {kind:'model_start',turn:'second-model',time:21,thinking:true},
  {kind:'model_end',turn:'second-model',time:22,tools:['lookup_current']},
  {kind:'tool_start',call_id:'current',tool:'lookup_current',time:23},
  {kind:'tool_end',call_id:'current',tool:'lookup_current',time:24},
  {kind:'model_start',turn:'second-reply',time:25},
 ];
 const mixedMessages=[
  {id:'message-0',role:'user',content:'First query',created_at:10},
  {id:'message-2',role:'assistant',content:'Repeated reply',created_at:19},
  {id:'message-3',role:'user',content:'Second query',created_at:20},
 ];
 const finalMessage={id:'message-5',role:'assistant',content:'Repeated reply',created_at:27,activity_turn:'second-reply'};
 const project=(events,messages)=>activityTimeline(activityRecords(events),messages,t=>t);
 const before=project(mixedEvents,mixedMessages),after=project([...mixedEvents,
    {kind:'model_end',turn:'second-reply',time:26},
    {kind:'model_text',turn:'second-reply',time:28,text:'Repeated reply'},
 ],[...mixedMessages,finalMessage]);
 assert.deepEqual(before.map(activityKey),after.map(activityKey));
 assert.equal(after.filter(row=>row.text==='Repeated reply').length,2);
 assert.equal(after.some(row=>row.id==='message-5'),false);
 assert.deepEqual(project([],[
  {role:'user',content:'old query'}, {role:'assistant',content:'old answer'},
  {role:'user',content:'old query 2'}, {role:'assistant',content:'old answer 2'},
 ]).map(row=>row.message.content),['old query','old answer','old query 2','old answer 2']);
 const mixed=renderToStaticMarkup(React.createElement(ModelActivity,{task:{...task,turn_started:20,started:20,model_events:[...mixedEvents,{kind:'model_end',time:26,turn:'second-reply'},{kind:'model_text',time:28,turn:'second-reply',text:'Repeated reply'}],messages:[...mixedMessages,finalMessage]},lang:'en',clock:now}));
 assert.match(mixed,/First query.*Tool.*Repeated reply.*Second query.*Tool.*Repeated reply/s);assert.doesNotMatch(mixed,/lookup_earlier|lookup_current/);
 assert.doesNotMatch(mixed,/Earlier activity/);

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
 const attemptEvents=[
  {kind:'tool_start',time:111,tool:'verify_step',call_id:'accepted',arguments:{products:['untrusted guess'],step_summary:'本步按原文显示。'}},
  {kind:'tool_end',time:112,tool:'verify_step',call_id:'accepted',result:{status:'accepted',reaction_view:{before:['CC','O'],after:['CCO']},event:{family:'radical recombination',bond_changes:[{atom_maps:[1,3],before:0,after:1}]}}},
  {kind:'tool_start',time:113,tool:'verify_step',call_id:'rejected',arguments:{family:'beta scission',products:['C=C','O'],step_summary:'This wording says accepted; the receipt still rejects it.'}},
  {kind:'tool_end',time:114,tool:'verify_step',call_id:'rejected',result:{status:'rejected',reason:'No enumerated event has those bond changes or products',nearby_legal_events:[{products:['nearby but not selected']}]}},
  {kind:'tool_start',time:115,tool:'verify_step',call_id:'ambiguous',arguments:{family:'beta scission'}},
  {kind:'tool_end',time:116,tool:'verify_step',call_id:'ambiguous',result:{status:'ambiguous',matching_event_count:2,reason:'More than one legal event matches. Choose the mapped bond_changes or one returned event_id.',reaction_view:{before:['CC','O=O','O=O'],after:[],before_kind:'mixture'}}},
  {kind:'tool_start',time:117,tool:'verify_step',call_id:'error'},
  {kind:'tool_error',time:118,tool:'verify_step',call_id:'error',error:'Missing polymer state descriptor: identifier',result:{reaction_view:{before:['[OH]'],after:[]}}},
  {kind:'tool_start',time:119,tool:'verify_step',call_id:'legacy'},
  {kind:'tool_end',time:120,tool:'verify_step',call_id:'legacy',result:{status:'accepted',event:{products:['legacy accepted product']}}},
  {kind:'tool_start',time:121,tool:'verify_step',call_id:'stopped',arguments:{products:['C']}},
 ];
 const {default:VerifyStepActivity}=await vite.ssrLoadModule('/src/VerifyStepActivity.tsx');
 const poolCard=(result,zh=true)=>renderToStaticMarkup(React.createElement(VerifyStepActivity,{
  row:{type:'tool',tool:'verify_step',result:{pool:{},n:3,...result}},zh,duration:'1s',connectionLost:false,
 }));
 assert.match(poolCard({status:'waiting_for_commit'}),/第 3 步.*待提交/s);
 assert.match(poolCard({status:'waiting_for_rearrangement_decision'},false),/Pending commit/);
 const committed=poolCard({status:'accepted',accepted_step:2,commit_reason:'Proximity is uncertain.'});
 assert.match(committed,/第 2 步.*保留依据.*Proximity is uncertain/s);
 assert.doesNotMatch(committed,/不需要重排|待提交/);
 const edited=poolCard({status:'accepted',accepted_step:2,commit_reason:'Charge is stabilized.',
  electron_rearrangement:{requested:{bonds:[{atoms:[1,2],order:2}]}}},false);
 assert.match(edited,/Rationale.*Charge is stabilized.*Electronic rearrangement.*#1–#2 → 2/s);
 assert.match(poolCard({status:'accepted',rearrangement_decision:'none_needed',reason_no_rearrangement:'Old reason'},false),/Old reason/);
 const verificationTask={...task,started:110,turn_started:110,model_events:attemptEvents};
 for(const [lang,words] of [['zh',/已通过.*规则未匹配.*当前规则和状态下没有枚举到这一步.*待选定位点.*匹配 2 个候选反应.*验证前混合物.*工具错误.*引擎未能读取聚合物状态.*已中断/s],['en',/Accepted.*No rule match.*No event matched.*Site selection needed.*2 event matches.*Mixture before check.*Tool error.*Missing polymer state descriptor.*Interrupted/s]]){
  const markup=renderToStaticMarkup(React.createElement(ModelActivity,{task:verificationTask,lang,clock:now}));
  assert.match(markup,words);
  assert.match(markup,/<p class="verify-step-summary" dir="auto">本步按原文显示。<\/p>.*species\.svg\?smiles=CC"/s);
  assert.match(markup,/data-verify-outcome="unmatched"[^>]*>.*This wording says accepted; the receipt still rejects it\./s);
  assert.match(markup,/<details class="verify-step-details"><summary>.*<p class="verify-edits"><strong>.*#1–#3/s);
  assert.match(markup,/<details class="verify-step-details"><summary>[^<]+<\/summary><div class="verify-equation">.*<span class="o2-species">³O₂<\/span>/s);
  assert.doesNotMatch(markup,/<details class="verify-step-details" open/);
  assert.equal((markup.match(/class="verify-equation"/g)||[]).length,6);
  assert.equal((markup.match(/class="tool-io"/g)||[]).length,6);
  assert.equal((markup.match(/data-verify-outcome="unmatched"/g)||[]).length,1);
  assert.match(markup,/species\.svg\?smiles=CC".*species\.svg\?smiles=CCO"/s);
  assert.match(markup,/<span class="o2-species">³O₂<\/span><span class="verify-species-count"> × 2<\/span>/);
  assert.match(markup,/species\.svg\?smiles=C%3DC"/);
  assert.match(markup,/species\.svg\?smiles=%5BOH%5D"/);
  assert.match(markup,/species\.svg\?smiles=legacy%20accepted%20product"/);
  assert.doesNotMatch(markup,/species\.svg\?smiles=untrusted%20guess|species\.svg\?smiles=nearby%20but%20not%20selected/);
 }
 const chemEvents=[
  {kind:'tool_start',time:25,tool:'draw_chemistry',call_id:'diagram'},
  {kind:'tool_end',time:26,tool:'draw_chemistry',call_id:'diagram',result:{chemical_drawing:{kind:'reaction',
   reactants:['CC(=O)OCC'],products:['CC(=O)O[CH2]','[CH3]'],caption:'断开这根键会得到两个自由基。'}}},
  {kind:'tool_start',time:27,tool:'draw_chemistry',call_id:'molecule'},
  {kind:'tool_end',time:28,tool:'draw_chemistry',call_id:'molecule',result:{chemical_drawing:{kind:'structure',reactants:['[CH3]'],products:[]}}},
 ];
 const pending={...task,started:24,turn_started:24,status:'waiting_user',model_events:chemEvents,
  messages:[{role:'user',content:'这里怎么断裂？',created_at:24},{role:'assistant',content:'你想看的是这根键吗？',created_at:29}]};
 const newReply={...pending,started:38,turn_started:38,status:'reported',
  model_events:JSON.parse(JSON.stringify(chemEvents)),messages:[...pending.messages,{role:'user',content:'是这根。',created_at:38}]};
 const latestMarkup=renderToStaticMarkup(React.createElement(ModelActivity,{task:pending,lang:'zh',clock:33}));
 const historicalMarkup=renderToStaticMarkup(React.createElement(ModelActivity,{task:newReply,lang:'en',clock:42}));
 for(const markup of [latestMarkup,historicalMarkup]){
  assert.equal((markup.match(/<figure class="chat-chemistry"/g)||[]).length,2);
  assert.equal((markup.match(/class="lucide lucide-arrow-right chat-chemistry-arrow"/g)||[]).length,1);
  assert.match(markup,/断开这根键会得到两个自由基。.*species\.svg\?smiles=CC\(\%3DO\)OCC.*species\.svg\?smiles=CC\(\%3DO\)O\%5BCH2\%5D.*species\.svg\?smiles=\%5BCH3\%5D.*你想看的是这根键吗？/s);
  assert.doesNotMatch(markup,/draw_chemistry|data-verify-outcome|class="tool-io"/);
 }
 assert.match(latestMarkup,/反应前.*反应后/s);
 assert.match(historicalMarkup,/Before reaction.*After reaction/s);
 const badDiagram=renderToStaticMarkup(React.createElement(ModelActivity,{task:{...pending,model_events:[
  {kind:'tool_end',time:26,tool:'draw_chemistry',call_id:'bad-shape',result:{chemical_drawing:{kind:'reaction',reactants:['C'],products:[]}}},
  {kind:'tool_error',time:27,tool:'draw_chemistry',call_id:'failed-draw',error:'bad drawing'},
 ]},lang:'en',clock:33}));
 assert.match(badDiagram,/Could not draw this chemical structure/);
 assert.doesNotMatch(badDiagram,/chat-chemistry-body|draw_chemistry|bad drawing/);
 console.log('PASS activity rendering, including bilingual verification status, authoritative and proposed chemistry, no unselected products, and raw I/O');
}finally{await vite.close()}
