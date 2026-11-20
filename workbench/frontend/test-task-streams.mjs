import assert from 'node:assert/strict';
import {createTaskStreams} from './src/taskStreams.ts';

const calls=new Map(),cache=new Map(),errors=[];
function load(id){
 return new Promise((resolve,reject)=>{
  const requests=calls.get(id)||[];requests.push({resolve,reject});calls.set(id,requests);
 });
}
const streams=createTaskStreams(load,snapshot=>cache.set(snapshot.id,snapshot),(id,error)=>errors.push([id,error]),60_000);
const settle=()=>new Promise(resolve=>setImmediate(resolve));
const publish=async(id,seq,live=true)=>{calls.get(id)[seq-1].resolve({id,seq,live});await settle()};
try{
 streams.setLive(['A']);
 streams.select('A');
 await settle();assert.equal(calls.get('A').length,1);
 streams.select('B');
 await settle();assert.equal(calls.get('B').length,1,'B must load even while A is pending');
 await publish('B',1,false);
 await publish('A',1);
 assert.deepEqual(cache.get('B'),{id:'B',seq:1,live:false});
 let refresh=streams.refresh('A');
 await settle();assert.equal(calls.get('A').length,2,'A stays subscribed while B is displayed');
 await publish('A',2);await refresh;
 streams.select('A');
 assert.equal(cache.get('A').seq,2,'A catches up before the user navigates back');
 refresh=streams.refresh('A');
 await settle();
 streams.select('B');
 await settle();
 await publish('A',3,false);await refresh;
 streams.setLive([]);
 streams.select('A');
 await settle();
 assert.equal(cache.get('A').live,false,'completion while away is kept');
 // An abandoned snapshot with the wrong identity cannot replace A or leak into B.
 calls.get('A')[3].resolve({id:'B',live:true});
 await settle();
 assert.equal(errors[0][0],'A');
 assert.equal(cache.get('B').seq,1);
 console.log('PASS independent A/B task streams, background completion, and ID isolation');
} finally {streams.stop()}
