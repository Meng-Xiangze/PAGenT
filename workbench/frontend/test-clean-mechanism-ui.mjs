import assert from 'node:assert/strict';
import React from 'react';
import {renderToStaticMarkup} from 'react-dom/server';
import {createServer} from 'vite';

const vite=await createServer({server:{middlewareMode:true},appType:'custom',logLevel:'error',optimizeDeps:{noDiscovery:true,include:[]}});
try{
 const {default:Panel}=await vite.ssrLoadModule('/src/MechanismPanel.tsx');
 const {toolSummary}=await vite.ssrLoadModule('/src/activity.ts');
 const expanded={added:{cell:[1,1,0],atoms:[4],joins:[{},{}]}};
 assert.match(toolSummary('expand_chain',{},expanded,true),/新增 1 个原子，接通 2 个已有端口/);
 assert.match(toolSummary('expand_chain',{},expanded,false),/Added 1 atom, joined 2 existing ports/);
 const events=[{kind:'tool_end',tool:'summarize_step',call_id:'legacy',
  result:{status:'recorded',step:1,step_call_id:'current',title:'Old annotation'}}];
 const step={n:1,callId:'current',time:1,verified:null,title:'Relay',summary:'Break O2–H5',scheme:''};
 for(const confirmed of [false,true]){
  const task={id:'current',status:'reported',model_events:events,mechanism_steps:[step],
   research_sources:{confirmed,endpoint:{cleaved:['[O:1]-[C:2]']},endpoint_verified:confirmed}};
  const panel=()=>renderToStaticMarkup(React.createElement(Panel,{task,lang:'en'}));
  const html=panel();
  assert.match(html,confirmed?/Declared endpoint verified/:/Path unconfirmed/);
  assert.match(html,/Break O2–H5/);
  assert.doesNotMatch(html,/Old annotation/);
  task.research_sources={...task.research_sources,confirmed:false,unresolved:['chain X']};
  assert.match(panel(),/Unknown neighbours/);
  task.research_sources={...task.research_sources,refinement:{pattern:'[N]',quote:'a primary amine'}};
  assert.match(panel(),/Before refinement.*a primary amine/);
  task.research_sources={...task.research_sources,limited:['chain X']};
  assert.match(panel(),/Verification limit reached/);
  assert.doesNotMatch(panel(),/Unknown neighbours/);
  assert.match(toolSummary('confirm_path',{},task.research_sources,true),/超出核对上限 chain X/);
  task.research_sources={...task.research_sources,confirmed:false,unresolved:[],missing:['chain X']};
  assert.match(panel(),/Target not met/);
  task.research_sources={confirmed:true,endpoint_verified:true,endpoint:{chain:['C=O']},
    endpoint_quotes:{chain:['form a carbonyl']},assumptions:['One representative site.'],
    across_units:['chain C=O'],repeat_units:[{id:'1',smiles:'*CC*',junction:'C-C',element_counts:{C:2,H:4}}]};
  assert.match(panel(),/form a carbonyl.*Outside the target check.*One representative site/);
  assert.match(panel(),/Inter-unit bond.*C-C/);
  assert.match(panel(),/Repeat unit 1.*Composition.*C<sub>2<\/sub>H<sub>4<\/sub>/);
  task.research_sources.endpoint.present=['O'];
  assert.match(panel(),/Present at end/);
  assert.match(renderToStaticMarkup(React.createElement(Panel,{task,lang:'zh'})),/终池存在 · 不要求净增/);
  assert.match(panel(),/Checked across declared repeat boundaries/);
  task.research_sources.endpoint.chain.push({ring_size:5,path:'N-O',from_groups:['N','C=O']});
  assert.match(panel(),/5-membered ring · on ring N-O/);
  assert.match(panel(),/Atoms from.*N.*C=O/);
  task.research_sources.repeat_units=[{id:'1',smiles:'*CC*',connections:[{a:'s1',b:'s2',offset:[1,0,0]}],cells:[[0,0,0],[1,0,0]]}];
  assert.match(panel(),/2 cells in pool/);
  task.research_sources={confirmed:true,endpoint_verified:true,sample:{id:'example',seed:7,junction_fraction:0.1,
    composition:[{name:'A',degree:3,count:10}],nodes:[{name:'A',id:0}]}};
  assert.match(panel(),/Target verified in this sample/);
  assert.match(panel(),/Only saved neighbours are known/);
  const sample={...task.research_sources.sample,sample_size:100,component_size:40,
    backbone:{ports:['L','R'],lengths:[40,60],cyclic:false},
    composition:[{name:'A',degree:2,count:60},{name:'B',degree:2,count:30},{name:'B',degree:3,count:10}]};
  task.research_sources={...task.research_sources,sample,across_units:['chain C=O']};
  assert.match(panel(),/A 3 ∶ B 2/);
  assert.match(panel(),/1 \/ 40 residues in view/);
  assert.match(panel(),/Sample size<\/dt><dd>100 residues/);
  assert.match(panel(),/Starting component<\/dt><dd>40 residues/);
  assert.match(panel(),/Open segments · 40 \+ 60/);
  assert.match(panel(),/Crosslinks<\/dt><dd>5/);
  assert.match(panel(),/Checked across known material connections/);
  sample.backbone=null;
  assert.match(panel(),/No preformed chain/);
  assert.match(panel(),/Paired edges<\/dt><dd>105/);
  assert.match(panel(),/10%/);
  assert.match(toolSummary('expand_chain',{}, {added:{sample_id:'example',residue:'A',node:1}},true),/展开样本单元 A #1/);
  task.research_sources={confirmed:true,endpoint_verified:true,endpoint:{chain:['C=O'],same:true},
   operations:{steps:2,expansions:1,supplies:0,withdrawals:1,rejected_step_checks:0},
   checks:[{field:'chain',index:1,matched:true,atoms:[2,3]}],light:{cap:2,recorded:1},
   endpoint_quotes:{chain:[['product','on chain']]},refinement:[{pattern:'C',quote:'product'},{pattern:'O',quote:'on chain'}]};
  assert.match(panel(),/2 reaction steps.*1 expansions.*1 withdrawals.*0 rejected step checks/);
  assert.match(panel(),/Recorded photon count 1 of at most 2.*electronic evolution are unverified/);
  assert.match(panel(),/product.*on chain.*Pool atoms 2, 3/);
  assert.equal((panel().match(/Before refinement/g)||[]).length,2);
  task.research_sources={confirmed:true,endpoint_verified:null};
  assert.match(panel(),/No structural target/);
  task.mechanism_steps=[];
  assert.doesNotMatch(panel(),/Old annotation|Break O2/);
 }
 console.log('PASS panel uses retained receipts and distinguishes open, unconfirmed and checked targets.');
 const {default:CleanMechanism}=await vite.ssrLoadModule('/src/CleanMechanism.tsx');
 const drawing={svg:'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 20 20"><text x="1" y="10">H</text></svg>'};
 const physical={index:4,chemical_index:1,physical:true,photons:1,
  title:{zh:'过氧化物光解',en:'Peroxide photolysis'},
  edits:[{before:1,after:0,maps:[9,14]}], equation:{legend:'change legend'},
  reactants:[drawing],products:[drawing,drawing]};
 const hidden={...physical,index:5,physical:false,title:{en:'Non-chemical representation',zh:'非反应变化'}};
 for(const lang of ['zh','en']){
  const rendered=renderToStaticMarkup(React.createElement(CleanMechanism,{steps:[physical,hidden],lang,
   titleFor:step=>step.title[lang],onEnlarge:()=>{}}));
  assert.match(rendered,lang==='zh'?/第 1 步.*过氧化物光解.*反应前.*反应后/s:/Step 1.*Peroxide photolysis.*Before reaction.*After reaction/s);
  assert.equal((rendered.match(/class="clean-mechanism-molecule"/g)||[]).length,3);
  assert.equal((rendered.match(/class="clean-mechanism-step"/g)||[]).length,1);
  assert.equal((rendered.match(/class="clean-mechanism-arrow"/g)||[]).length,1);
  assert.match(rendered,/<small>hν<\/small>/);
  assert.match(rendered,/(放大反应前|Enlarge before reaction) 1/);
  assert.doesNotMatch(rendered,/representation|非反应变化|change legend|键级|#9|\bSMILES\b/);
 }
 console.log('PASS plain before-and-after reactions with all products, optional hν, and enlarged structures (both languages).');
}finally{await vite.close()}
