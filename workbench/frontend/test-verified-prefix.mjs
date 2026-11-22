import assert from 'node:assert/strict';
import {verifiedPrefix} from './src/verifiedPrefix.ts';
const build={kind:'tool_end',tool:'build_search_task',result:{validated:true,task_digest:'task'}};
const step=(id,before,after,chemical=true)=>({kind:'tool_end',tool:'verify_step',call_id:id,result:{
 status:'accepted',event:{family:id},prefix_digest:id,task_used:'task',chemical_step:chemical,
 reaction_view:{before:[before],after},
}});
const first=step('first','CCO',['C','CO']);
const second=step('second','CO',['O','[CH3]']);
const old=step('old','CO',['C=O']);
const picked={kind:'tool_end',tool:'select_intermediate',result:{status:'selected',prefix_digest:'first',task_digest:'task'}};
const rejected={kind:'tool_end',tool:'verify_step',result:{status:'rejected',reaction_view:{before:['CO'],after:['C=O']}}};
const schematic={kind:'tool_end',tool:'draw_chemistry',result:{status:'drawn',reaction_verified:false}};
const supply=step('oxygen','O=O',['O=O'],false);
const info=verifiedPrefix([build,supply,first,old,picked,rejected,second,second,schematic]);
assert.deepEqual(info.steps.map(s=>s.event.family),['first','second']);
assert.deepEqual(info.steps.at(-1).after,['O','[CH3]']);
assert.equal(info.targetReached,false);
assert.equal(info.missingEarlier,false);
const gap={kind:'tool_end',tool:'search_gap',result:{task_used:'task',target_reached:false,applied_steps:[
 {chemical_step:false,event_kind:'ambient_dioxygen_supply'},
 {chemical_step:true,family:'gap',reaction_view:{before:['O'],after:['[OH]']}},
]}};
assert.deepEqual(verifiedPrefix([build,first,gap]).steps.map(s=>s.event.family),['first','gap']);
assert.equal(verifiedPrefix([build,first,{...build,result:{validated:true,task_digest:'different'}},second]).steps.length,0);
console.log('verified drawings retain the current branch and both products, even without a target hit');
