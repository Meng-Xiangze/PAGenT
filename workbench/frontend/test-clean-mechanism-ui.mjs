import assert from 'node:assert/strict';
import React from 'react';
import {renderToStaticMarkup} from 'react-dom/server';
import {createServer} from 'vite';

const vite=await createServer({server:{middlewareMode:true},appType:'custom',logLevel:'error',optimizeDeps:{noDiscovery:true,include:[]}});
try{
 const {default:Panel}=await vite.ssrLoadModule('/src/MechanismPanel.tsx');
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
  task.research_sources={...task.research_sources,confirmed:false,unresolved:[],missing:['chain X']};
  assert.match(panel(),/Target not met/);
  task.research_sources={confirmed:true,endpoint_verified:true,endpoint:{chain:['C=O']},
    across_units:['chain C=O'],repeat_units:[{id:'1',smiles:'*CC*'}]};
  assert.match(panel(),/Linear repeat/);
  assert.match(panel(),/Checked across declared repeat boundaries/);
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
