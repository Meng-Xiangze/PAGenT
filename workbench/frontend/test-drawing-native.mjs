import assert from 'node:assert/strict';
import {createServer} from 'vite';
import {Struct,Atom,Bond,Vec2,MolSerializer} from 'ketcher-core';

const vite=await createServer({server:{middlewareMode:true},appType:'custom',logLevel:'error',optimizeDeps:{noDiscovery:true,include:[]}});
try{
 const {drawingToStruct}=await vite.ssrLoadModule('/src/drawingNative.ts');
 const serializer=new MolSerializer(),s=new Struct();
 const left=s.atoms.add(new Atom({label:'R',pp:new Vec2(0,0),explicitValence:1,aam:1}));
 const carbon=s.atoms.add(new Atom({label:'C',pp:new Vec2(1,0),isotope:13,aam:37}));
 const right=s.atoms.add(new Atom({label:'R',pp:new Vec2(2,0),explicitValence:1,aam:2}));
 s.bonds.add(new Bond({begin:left,end:carbon,type:1}));
 s.bonds.add(new Bond({begin:carbon,end:right,type:1}));
 const document={version:'pagent-drawing-v1',name:'repeat',mode:'periodic',
  atoms:[{id:'a1',element:'*',x:0,y:0},{id:'a2',element:'C',x:40,y:0,isotope:13},{id:'a3',element:'*',x:80,y:0}],
  bonds:[{a:'a1',b:'a2',order:1},{a:'a2',b:'a3',order:1}],connections:[{a:'a1',b:'a3',offset:[1,0,0]}],notes:'',molfile:serializer.serialize(s)};
 const original=JSON.stringify(document),normalized=drawingToStruct(document);
 const read=[...serializer.deserialize(serializer.serialize(normalized)).atoms.values()];
 assert.deepEqual(read.map(a=>a.label),['*','C','*']);
 assert.deepEqual([read[0].aam,read[2].aam],[0,0]);
 assert.deepEqual([read[0].explicitValence,read[2].explicitValence],[-1,-1]);
 assert.equal(read[1].isotope,13);assert.equal(read[1].aam,37);
 assert.equal(JSON.stringify(document),original);
 assert.equal(normalized.bonds.size,2);
 const mismatch={...document,atoms:document.atoms.map((a,i)=>i===1?{...a,element:'*'}:a)};
 assert.throws(()=>drawingToStruct(mismatch),/structure and atom records differ/);
 console.log('PASS continuation ports normalize without changing graph or atom attributes');
}finally{await vite.close()}
